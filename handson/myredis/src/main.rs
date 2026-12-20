use std::collections::HashMap;
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::net::{TcpListener, TcpStream};

struct Entry {
    value: String,
    expires: Option<Instant>,
}

type Db = Arc<Mutex<HashMap<String, Entry>>>;

// RESP の配列を読む
// "*2\r\n$4\r\nECHO\r\n$3\r\nhey\r\n" → ["ECHO", "hey"]
fn parse_resp(buf: &[u8]) -> Option<Vec<String>> {
    let text = std::str::from_utf8(buf).ok()?;
    let mut lines = text.split("\r\n");
    let count: usize = lines.next()?.strip_prefix('*')?.parse().ok()?;
    let mut parts = Vec::with_capacity(count);
    for _ in 0..count {
        let _len = lines.next()?; // "$4" のような長さの行
        parts.push(lines.next()?.to_string());
    }
    Some(parts)
}

fn simple(s: &str) -> String {
    format!("+{s}\r\n")
}

fn bulk(s: &str) -> String {
    format!("${}\r\n{s}\r\n", s.len())
}

const NULL: &str = "$-1\r\n";

fn execute(cmd: &[String], db: &Db) -> String {
    let name = cmd.first().map(|s| s.to_uppercase()).unwrap_or_default();
    match name.as_str() {
        "PING" => simple("PONG"),
        "ECHO" => bulk(cmd.get(1).map(String::as_str).unwrap_or("")),
        "SET" => {
            let (Some(key), Some(value)) = (cmd.get(1), cmd.get(2)) else {
                return "-ERR wrong number of arguments\r\n".to_string();
            };
            // SET key value PX 100 → 100ミリ秒後に期限切れ
            let expires = match (cmd.get(3).map(|s| s.to_uppercase()), cmd.get(4)) {
                (Some(opt), Some(ms)) if opt == "PX" => ms
                    .parse()
                    .ok()
                    .map(|ms| Instant::now() + Duration::from_millis(ms)),
                _ => None,
            };
            let entry = Entry { value: value.clone(), expires };
            db.lock().unwrap().insert(key.clone(), entry);
            simple("OK")
        }
        "GET" => {
            let Some(key) = cmd.get(1) else {
                return NULL.to_string();
            };
            let mut map = db.lock().unwrap();
            match map.get(key) {
                Some(e) if e.expires.is_some_and(|t| Instant::now() >= t) => {
                    map.remove(key); // 期限切れは消して「ない」と返す
                    NULL.to_string()
                }
                Some(e) => bulk(&e.value),
                None => NULL.to_string(),
            }
        }
        _ => format!("-ERR unknown command '{name}'\r\n"),
    }
}

async fn handle(mut socket: TcpStream, db: Db) {
    let mut buf = [0u8; 1024];
    loop {
        let n = match socket.read(&mut buf).await {
            Ok(0) | Err(_) => return, // 切断された
            Ok(n) => n,
        };
        let reply = match parse_resp(&buf[..n]) {
            Some(cmd) => execute(&cmd, &db),
            None => "-ERR protocol error\r\n".to_string(),
        };
        if socket.write_all(reply.as_bytes()).await.is_err() {
            return;
        }
    }
}

#[tokio::main]
async fn main() -> std::io::Result<()> {
    let listener = TcpListener::bind("127.0.0.1:6379").await?;
    let db: Db = Arc::new(Mutex::new(HashMap::new()));
    loop {
        let (socket, _) = listener.accept().await?;
        let db = db.clone();
        // クライアントごとにタスクを起動
        tokio::spawn(handle(socket, db));
    }
}
