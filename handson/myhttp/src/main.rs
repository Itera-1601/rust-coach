use std::collections::HashMap;
use std::env;
use std::fs;
use std::io::{BufRead, BufReader, Read, Write};
use std::net::{TcpListener, TcpStream};
use std::thread;

struct Request {
    method: String,
    path: String,
    headers: HashMap<String, String>,
    body: Vec<u8>,
}

fn read_request(stream: &TcpStream) -> std::io::Result<Request> {
    let mut reader = BufReader::new(stream);

    // 1行目（リクエスト行）: "GET /echo/abc HTTP/1.1"
    let mut line = String::new();
    reader.read_line(&mut line)?;
    let mut it = line.split_whitespace();
    let method = it.next().unwrap_or("").to_string();
    let path = it.next().unwrap_or("/").to_string();

    // ヘッダ: 空行が来るまで "Name: value"
    let mut headers = HashMap::new();
    loop {
        let mut h = String::new();
        reader.read_line(&mut h)?;
        let h = h.trim_end();
        if h.is_empty() {
            break;
        }
        if let Some((k, v)) = h.split_once(':') {
            headers.insert(k.trim().to_lowercase(), v.trim().to_string());
        }
    }

    // ボディ: Content-Length バイトだけ読む
    let len: usize = headers
        .get("content-length")
        .and_then(|v| v.parse().ok())
        .unwrap_or(0);
    let mut body = vec![0; len];
    reader.read_exact(&mut body)?;

    Ok(Request { method, path, headers, body })
}

fn response(status: &str, content_type: &str, body: &[u8]) -> Vec<u8> {
    let mut res = format!(
        "HTTP/1.1 {status}\r\nContent-Type: {content_type}\r\nContent-Length: {}\r\n\r\n",
        body.len()
    )
    .into_bytes();
    res.extend_from_slice(body);
    res
}

fn handle(mut stream: TcpStream, dir: &str) -> std::io::Result<()> {
    let req = read_request(&stream)?;
    let res = match (req.method.as_str(), req.path.as_str()) {
        ("GET", "/") => response("200 OK", "text/plain", b""),
        ("GET", p) if p.starts_with("/echo/") => {
            response("200 OK", "text/plain", p["/echo/".len()..].as_bytes())
        }
        ("GET", "/user-agent") => {
            let ua = req.headers.get("user-agent").cloned().unwrap_or_default();
            response("200 OK", "text/plain", ua.as_bytes())
        }
        ("GET", p) if p.starts_with("/files/") => {
            let path = format!("{dir}/{}", &p["/files/".len()..]);
            match fs::read(&path) {
                Ok(data) => response("200 OK", "application/octet-stream", &data),
                Err(_) => response("404 Not Found", "text/plain", b""),
            }
        }
        ("POST", p) if p.starts_with("/files/") => {
            let path = format!("{dir}/{}", &p["/files/".len()..]);
            fs::write(&path, &req.body)?;
            response("201 Created", "text/plain", b"")
        }
        _ => response("404 Not Found", "text/plain", b""),
    };
    stream.write_all(&res)?;
    Ok(())
}

fn main() -> std::io::Result<()> {
    // myhttp --directory /tmp/files
    let dir = env::args().nth(2).unwrap_or_else(|| ".".to_string());
    let listener = TcpListener::bind("127.0.0.1:4221")?;
    println!("listening on 4221");

    for stream in listener.incoming() {
        let stream = stream?;
        let dir = dir.clone();
        // 接続ごとにスレッドを立てる
        thread::spawn(move || {
            if let Err(e) = handle(stream, &dir) {
                eprintln!("error: {e}");
            }
        });
    }
    Ok(())
}
