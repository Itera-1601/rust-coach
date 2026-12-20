// 自動生成（tools/gen_handson.py）。編集は tools/handson_data.py で
const HANDSON_FULL = {"mygrep": "use std::env;\nuse std::io::{self, Read};\nuse std::process;\n\n// パターンの部品（1文字ぶんの条件）\n#[derive(Debug)]\nenum Atom {\n    Char(char),             // a\n    Digit,                  // \\d\n    Word,                   // \\w\n    Any,                    // .\n    Class(Vec<char>, bool), // [abc] / [^abc]（bool は否定）\n}\n\n// 何回くり返すか\n#[derive(Debug)]\nenum Quant {\n    One,       // ちょうど1回\n    OneOrMore, // +\n    ZeroOrOne, // ?\n}\n\n#[derive(Debug)]\nstruct Token {\n    atom: Atom,\n    quant: Quant,\n}\n\nstruct Pattern {\n    start: bool, // ^ で始まる\n    end: bool,   // $ で終わる\n    tokens: Vec<Token>,\n}\n\nfn parse(p: &str) -> Pattern {\n    let mut chars: Vec<char> = p.chars().collect();\n    let start = chars.first() == Some(&'^');\n    if start {\n        chars.remove(0);\n    }\n    let end = chars.last() == Some(&'$');\n    if end {\n        chars.pop();\n    }\n\n    let mut tokens = Vec::new();\n    let mut i = 0;\n    while i < chars.len() {\n        let atom = match chars[i] {\n            '\\\\' => {\n                i += 1;\n                match chars.get(i) {\n                    Some('d') => Atom::Digit,\n                    Some('w') => Atom::Word,\n                    Some(&c) => Atom::Char(c),\n                    None => Atom::Char('\\\\'),\n                }\n            }\n            '[' => {\n                let close = chars[i..]\n                    .iter()\n                    .position(|&c| c == ']')\n                    .map(|n| i + n)\n                    .expect(\"] がありません\");\n                let mut set = chars[i + 1..close].to_vec();\n                let neg = set.first() == Some(&'^');\n                if neg {\n                    set.remove(0);\n                }\n                i = close;\n                Atom::Class(set, neg)\n            }\n            '.' => Atom::Any,\n            c => Atom::Char(c),\n        };\n        i += 1;\n        let quant = match chars.get(i) {\n            Some('+') => {\n                i += 1;\n                Quant::OneOrMore\n            }\n            Some('?') => {\n                i += 1;\n                Quant::ZeroOrOne\n            }\n            _ => Quant::One,\n        };\n        tokens.push(Token { atom, quant });\n    }\n    Pattern { start, end, tokens }\n}\n\nfn matches_atom(atom: &Atom, c: char) -> bool {\n    match atom {\n        Atom::Char(x) => *x == c,\n        Atom::Digit => c.is_ascii_digit(),\n        Atom::Word => c.is_ascii_alphanumeric() || c == '_',\n        Atom::Any => true,\n        Atom::Class(set, neg) => set.contains(&c) != *neg,\n    }\n}\n\n// tokens をテキストの「先頭から」当てはめる（再帰）\nfn match_here(tokens: &[Token], text: &[char], end: bool) -> bool {\n    let Some((tok, rest)) = tokens.split_first() else {\n        // パターンを使い切った。$ があればテキストも終わっている必要がある\n        return !end || text.is_empty();\n    };\n    let first_ok = matches!(text.first(), Some(&c) if matches_atom(&tok.atom, c));\n    match tok.quant {\n        Quant::One => first_ok && match_here(rest, &text[1..], end),\n        Quant::ZeroOrOne => {\n            (first_ok && match_here(rest, &text[1..], end)) || match_here(rest, text, end)\n        }\n        Quant::OneOrMore => {\n            let mut n = 0;\n            while n < text.len() && matches_atom(&tok.atom, text[n]) {\n                n += 1;\n            }\n            // 取れるだけ取ってから、1文字ずつ戻して試す（バックトラック）\n            (1..=n).rev().any(|k| match_here(rest, &text[k..], end))\n        }\n    }\n}\n\nfn is_match(pattern: &Pattern, input: &str) -> bool {\n    let text: Vec<char> = input.chars().collect();\n    if pattern.start {\n        return match_here(&pattern.tokens, &text, pattern.end);\n    }\n    // ^ がなければ、どの位置から始めてもよい\n    (0..=text.len()).any(|i| match_here(&pattern.tokens, &text[i..], pattern.end))\n}\n\nfn main() {\n    let args: Vec<String> = env::args().collect();\n    if args.len() < 3 || args[1] != \"-E\" {\n        eprintln!(\"使い方: mygrep -E <パターン>\");\n        process::exit(2);\n    }\n    let pattern = parse(&args[2]);\n\n    let mut input = String::new();\n    io::stdin().read_to_string(&mut input).unwrap();\n    let input = input.trim_end_matches('\\n');\n\n    if is_match(&pattern, input) {\n        process::exit(0); // 見つかった\n    } else {\n        process::exit(1); // 見つからない\n    }\n}\n", "mysh": "use std::env;\nuse std::io::{self, Write};\nuse std::path::{Path, PathBuf};\nuse std::process::Command;\n\nconst BUILTINS: [&str; 5] = [\"exit\", \"echo\", \"type\", \"pwd\", \"cd\"];\n\n// PATH の各ディレクトリから、name という実行ファイルを探す\nfn find_in_path(name: &str) -> Option<PathBuf> {\n    let path = env::var(\"PATH\").ok()?;\n    env::split_paths(&path)\n        .map(|dir| dir.join(name))\n        .find(|p| p.is_file())\n}\n\nfn main() {\n    loop {\n        print!(\"$ \");\n        io::stdout().flush().unwrap();\n\n        let mut line = String::new();\n        if io::stdin().read_line(&mut line).unwrap() == 0 {\n            break; // Ctrl-D（入力の終わり）\n        }\n        let parts: Vec<&str> = line.split_whitespace().collect();\n        let Some((&cmd, args)) = parts.split_first() else {\n            continue; // 空行\n        };\n\n        match cmd {\n            \"exit\" => {\n                let code = args.first().and_then(|s| s.parse().ok()).unwrap_or(0);\n                std::process::exit(code);\n            }\n            \"echo\" => println!(\"{}\", args.join(\" \")),\n            \"type\" => {\n                for &name in args {\n                    if BUILTINS.contains(&name) {\n                        println!(\"{name} is a shell builtin\");\n                    } else if let Some(p) = find_in_path(name) {\n                        println!(\"{name} is {}\", p.display());\n                    } else {\n                        println!(\"{name}: not found\");\n                    }\n                }\n            }\n            \"pwd\" => println!(\"{}\", env::current_dir().unwrap().display()),\n            \"cd\" => {\n                let home = env::var(\"HOME\").unwrap_or_default();\n                let target = match args.first() {\n                    None => home,\n                    Some(dir) => match dir.strip_prefix('~') {\n                        Some(rest) => format!(\"{home}{rest}\"),\n                        None => dir.to_string(),\n                    },\n                };\n                if env::set_current_dir(Path::new(&target)).is_err() {\n                    println!(\"cd: {target}: No such file or directory\");\n                }\n            }\n            _ => match find_in_path(cmd) {\n                Some(_) => {\n                    // 子プロセスを起動して、終わるまで待つ\n                    if let Err(e) = Command::new(cmd).args(args).status() {\n                        println!(\"{cmd}: {e}\");\n                    }\n                }\n                None => println!(\"{cmd}: command not found\"),\n            },\n        }\n    }\n}\n", "myhttp": "use std::collections::HashMap;\nuse std::env;\nuse std::fs;\nuse std::io::{BufRead, BufReader, Read, Write};\nuse std::net::{TcpListener, TcpStream};\nuse std::thread;\n\nstruct Request {\n    method: String,\n    path: String,\n    headers: HashMap<String, String>,\n    body: Vec<u8>,\n}\n\nfn read_request(stream: &TcpStream) -> std::io::Result<Request> {\n    let mut reader = BufReader::new(stream);\n\n    // 1行目（リクエスト行）: \"GET /echo/abc HTTP/1.1\"\n    let mut line = String::new();\n    reader.read_line(&mut line)?;\n    let mut it = line.split_whitespace();\n    let method = it.next().unwrap_or(\"\").to_string();\n    let path = it.next().unwrap_or(\"/\").to_string();\n\n    // ヘッダ: 空行が来るまで \"Name: value\"\n    let mut headers = HashMap::new();\n    loop {\n        let mut h = String::new();\n        reader.read_line(&mut h)?;\n        let h = h.trim_end();\n        if h.is_empty() {\n            break;\n        }\n        if let Some((k, v)) = h.split_once(':') {\n            headers.insert(k.trim().to_lowercase(), v.trim().to_string());\n        }\n    }\n\n    // ボディ: Content-Length バイトだけ読む\n    let len: usize = headers\n        .get(\"content-length\")\n        .and_then(|v| v.parse().ok())\n        .unwrap_or(0);\n    let mut body = vec![0; len];\n    reader.read_exact(&mut body)?;\n\n    Ok(Request { method, path, headers, body })\n}\n\nfn response(status: &str, content_type: &str, body: &[u8]) -> Vec<u8> {\n    let mut res = format!(\n        \"HTTP/1.1 {status}\\r\\nContent-Type: {content_type}\\r\\nContent-Length: {}\\r\\n\\r\\n\",\n        body.len()\n    )\n    .into_bytes();\n    res.extend_from_slice(body);\n    res\n}\n\nfn handle(mut stream: TcpStream, dir: &str) -> std::io::Result<()> {\n    let req = read_request(&stream)?;\n    let res = match (req.method.as_str(), req.path.as_str()) {\n        (\"GET\", \"/\") => response(\"200 OK\", \"text/plain\", b\"\"),\n        (\"GET\", p) if p.starts_with(\"/echo/\") => {\n            response(\"200 OK\", \"text/plain\", p[\"/echo/\".len()..].as_bytes())\n        }\n        (\"GET\", \"/user-agent\") => {\n            let ua = req.headers.get(\"user-agent\").cloned().unwrap_or_default();\n            response(\"200 OK\", \"text/plain\", ua.as_bytes())\n        }\n        (\"GET\", p) if p.starts_with(\"/files/\") => {\n            let path = format!(\"{dir}/{}\", &p[\"/files/\".len()..]);\n            match fs::read(&path) {\n                Ok(data) => response(\"200 OK\", \"application/octet-stream\", &data),\n                Err(_) => response(\"404 Not Found\", \"text/plain\", b\"\"),\n            }\n        }\n        (\"POST\", p) if p.starts_with(\"/files/\") => {\n            let path = format!(\"{dir}/{}\", &p[\"/files/\".len()..]);\n            fs::write(&path, &req.body)?;\n            response(\"201 Created\", \"text/plain\", b\"\")\n        }\n        _ => response(\"404 Not Found\", \"text/plain\", b\"\"),\n    };\n    stream.write_all(&res)?;\n    Ok(())\n}\n\nfn main() -> std::io::Result<()> {\n    // myhttp --directory /tmp/files\n    let dir = env::args().nth(2).unwrap_or_else(|| \".\".to_string());\n    let listener = TcpListener::bind(\"127.0.0.1:4221\")?;\n    println!(\"listening on 4221\");\n\n    for stream in listener.incoming() {\n        let stream = stream?;\n        let dir = dir.clone();\n        // 接続ごとにスレッドを立てる\n        thread::spawn(move || {\n            if let Err(e) = handle(stream, &dir) {\n                eprintln!(\"error: {e}\");\n            }\n        });\n    }\n    Ok(())\n}\n", "myredis": "use std::collections::HashMap;\nuse std::sync::{Arc, Mutex};\nuse std::time::{Duration, Instant};\nuse tokio::io::{AsyncReadExt, AsyncWriteExt};\nuse tokio::net::{TcpListener, TcpStream};\n\nstruct Entry {\n    value: String,\n    expires: Option<Instant>,\n}\n\ntype Db = Arc<Mutex<HashMap<String, Entry>>>;\n\n// RESP の配列を読む\n// \"*2\\r\\n$4\\r\\nECHO\\r\\n$3\\r\\nhey\\r\\n\" → [\"ECHO\", \"hey\"]\nfn parse_resp(buf: &[u8]) -> Option<Vec<String>> {\n    let text = std::str::from_utf8(buf).ok()?;\n    let mut lines = text.split(\"\\r\\n\");\n    let count: usize = lines.next()?.strip_prefix('*')?.parse().ok()?;\n    let mut parts = Vec::with_capacity(count);\n    for _ in 0..count {\n        let _len = lines.next()?; // \"$4\" のような長さの行\n        parts.push(lines.next()?.to_string());\n    }\n    Some(parts)\n}\n\nfn simple(s: &str) -> String {\n    format!(\"+{s}\\r\\n\")\n}\n\nfn bulk(s: &str) -> String {\n    format!(\"${}\\r\\n{s}\\r\\n\", s.len())\n}\n\nconst NULL: &str = \"$-1\\r\\n\";\n\nfn execute(cmd: &[String], db: &Db) -> String {\n    let name = cmd.first().map(|s| s.to_uppercase()).unwrap_or_default();\n    match name.as_str() {\n        \"PING\" => simple(\"PONG\"),\n        \"ECHO\" => bulk(cmd.get(1).map(String::as_str).unwrap_or(\"\")),\n        \"SET\" => {\n            let (Some(key), Some(value)) = (cmd.get(1), cmd.get(2)) else {\n                return \"-ERR wrong number of arguments\\r\\n\".to_string();\n            };\n            // SET key value PX 100 → 100ミリ秒後に期限切れ\n            let expires = match (cmd.get(3).map(|s| s.to_uppercase()), cmd.get(4)) {\n                (Some(opt), Some(ms)) if opt == \"PX\" => ms\n                    .parse()\n                    .ok()\n                    .map(|ms| Instant::now() + Duration::from_millis(ms)),\n                _ => None,\n            };\n            let entry = Entry { value: value.clone(), expires };\n            db.lock().unwrap().insert(key.clone(), entry);\n            simple(\"OK\")\n        }\n        \"GET\" => {\n            let Some(key) = cmd.get(1) else {\n                return NULL.to_string();\n            };\n            let mut map = db.lock().unwrap();\n            match map.get(key) {\n                Some(e) if e.expires.is_some_and(|t| Instant::now() >= t) => {\n                    map.remove(key); // 期限切れは消して「ない」と返す\n                    NULL.to_string()\n                }\n                Some(e) => bulk(&e.value),\n                None => NULL.to_string(),\n            }\n        }\n        _ => format!(\"-ERR unknown command '{name}'\\r\\n\"),\n    }\n}\n\nasync fn handle(mut socket: TcpStream, db: Db) {\n    let mut buf = [0u8; 1024];\n    loop {\n        let n = match socket.read(&mut buf).await {\n            Ok(0) | Err(_) => return, // 切断された\n            Ok(n) => n,\n        };\n        let reply = match parse_resp(&buf[..n]) {\n            Some(cmd) => execute(&cmd, &db),\n            None => \"-ERR protocol error\\r\\n\".to_string(),\n        };\n        if socket.write_all(reply.as_bytes()).await.is_err() {\n            return;\n        }\n    }\n}\n\n#[tokio::main]\nasync fn main() -> std::io::Result<()> {\n    let listener = TcpListener::bind(\"127.0.0.1:6379\").await?;\n    let db: Db = Arc::new(Mutex::new(HashMap::new()));\n    loop {\n        let (socket, _) = listener.accept().await?;\n        let db = db.clone();\n        // クライアントごとにタスクを起動\n        tokio::spawn(handle(socket, db));\n    }\n}\n", "mygit": "use flate2::read::ZlibDecoder;\nuse flate2::write::ZlibEncoder;\nuse flate2::Compression;\nuse sha1::{Digest, Sha1};\nuse std::fs;\nuse std::io::{Read, Write};\nuse std::path::Path;\n\n// ハッシュの先頭2文字がディレクトリ、残りがファイル名\nfn object_path(hash: &str) -> String {\n    format!(\".git/objects/{}/{}\", &hash[..2], &hash[2..])\n}\n\n// オブジェクトを読む: zlib を展開 → \"種類 サイズ\\0中身\"\nfn read_object(hash: &str) -> std::io::Result<(String, Vec<u8>)> {\n    let compressed = fs::read(object_path(hash))?;\n    let mut data = Vec::new();\n    ZlibDecoder::new(&compressed[..]).read_to_end(&mut data)?;\n    let nul = data.iter().position(|&b| b == 0).unwrap();\n    let header = String::from_utf8_lossy(&data[..nul]).to_string();\n    let kind = header.split(' ').next().unwrap().to_string();\n    Ok((kind, data[nul + 1..].to_vec()))\n}\n\n// オブジェクトを書く: ヘッダを付けて SHA-1 → zlib で圧縮して保存\nfn write_object(kind: &str, content: &[u8]) -> std::io::Result<String> {\n    let mut data = format!(\"{kind} {}\\0\", content.len()).into_bytes();\n    data.extend_from_slice(content);\n    let hash = to_hex(&Sha1::digest(&data));\n\n    let path = object_path(&hash);\n    fs::create_dir_all(Path::new(&path).parent().unwrap())?;\n    let mut enc = ZlibEncoder::new(Vec::new(), Compression::default());\n    enc.write_all(&data)?;\n    fs::write(&path, enc.finish()?)?;\n    Ok(hash)\n}\n\n// tree の中身: \"モード 名前\\0\" + 20バイトのハッシュ、のくり返し\nfn parse_tree(content: &[u8]) -> Vec<(String, String, String)> {\n    let mut entries = Vec::new();\n    let mut rest = content;\n    while !rest.is_empty() {\n        let nul = rest.iter().position(|&b| b == 0).unwrap();\n        let head = String::from_utf8_lossy(&rest[..nul]).to_string();\n        let (mode, name) = head.split_once(' ').unwrap();\n        let hash = to_hex(&rest[nul + 1..nul + 21]);\n        entries.push((mode.to_string(), name.to_string(), hash));\n        rest = &rest[nul + 21..];\n    }\n    entries\n}\n\n// バイト列 → \"a1b2...\" の16進文字列\nfn to_hex(bytes: &[u8]) -> String {\n    bytes.iter().map(|b| format!(\"{b:02x}\")).collect()\n}\n\nfn hex_to_bytes(hex: &str) -> Vec<u8> {\n    (0..hex.len())\n        .step_by(2)\n        .map(|i| u8::from_str_radix(&hex[i..i + 2], 16).unwrap())\n        .collect()\n}\n\n// ディレクトリを再帰的に tree オブジェクトにする\nfn write_tree(dir: &Path) -> std::io::Result<String> {\n    let mut entries: Vec<_> = fs::read_dir(dir)?.collect::<Result<_, _>>()?;\n    entries.sort_by_key(|e| e.file_name());\n\n    let mut content = Vec::new();\n    for e in entries {\n        let name = e.file_name().to_string_lossy().to_string();\n        if name == \".git\" {\n            continue;\n        }\n        let path = e.path();\n        let (mode, hash) = if path.is_dir() {\n            (\"40000\", write_tree(&path)?)\n        } else {\n            (\"100644\", write_object(\"blob\", &fs::read(&path)?)?)\n        };\n        content.extend_from_slice(format!(\"{mode} {name}\\0\").as_bytes());\n        content.extend_from_slice(&hex_to_bytes(&hash));\n    }\n    write_object(\"tree\", &content)\n}\n\nfn main() -> std::io::Result<()> {\n    let args: Vec<String> = std::env::args().collect();\n    match args.get(1).map(String::as_str) {\n        Some(\"init\") => {\n            fs::create_dir_all(\".git/objects\")?;\n            fs::create_dir_all(\".git/refs\")?;\n            fs::write(\".git/HEAD\", \"ref: refs/heads/main\\n\")?;\n            println!(\"Initialized git directory\");\n        }\n        // mygit cat-file -p <hash>\n        Some(\"cat-file\") => {\n            let (_, content) = read_object(&args[3])?;\n            std::io::stdout().write_all(&content)?;\n        }\n        // mygit hash-object -w <file>\n        Some(\"hash-object\") => {\n            let hash = write_object(\"blob\", &fs::read(&args[3])?)?;\n            println!(\"{hash}\");\n        }\n        // mygit ls-tree --name-only <hash>\n        Some(\"ls-tree\") => {\n            let (_, content) = read_object(&args[3])?;\n            for (_, name, _) in parse_tree(&content) {\n                println!(\"{name}\");\n            }\n        }\n        Some(\"write-tree\") => println!(\"{}\", write_tree(Path::new(\".\"))?),\n        _ => eprintln!(\"unknown command\"),\n    }\n    Ok(())\n}\n"};
const HANDSON_PROJECTS = [["grep", "grep を作る"], ["shell", "Shell を作る"], ["http", "HTTPサーバーを作る"], ["redis", "Redis を作る"], ["git", "Git を作る"]];
LESSONS.push(...([
 {
  "id": 201,
  "handson": true,
  "project": "grep",
  "projectName": "grep を作る",
  "stage": 1,
  "stages": 6,
  "title": "入力とパターンを受け取る",
  "goal": "標準入力・コマンドライン引数・終了コード",
  "points": [
   "これから6日で、正規表現の一部を自作した <code>grep</code> を作る。使い方は <code>echo \"apple123\" | mygrep -E \"\\d\"</code>。",
   "一致したら<b>終了コード 0</b>、しなければ <b>1</b> を返す。シェルの <code>if</code> や <code>&amp;&amp;</code> はこの終了コードで成功・失敗を判定する。",
   "引数は <code>env::args()</code>、標準入力は <code>io::stdin().read_to_string()</code> で読む。",
   "最初のステージは「パターンがただの文字列で、入力に含まれるか」だけ。<code>contains</code> で済む。"
  ],
  "code": "use std::env;\nuse std::io::{self, Read};\nuse std::process;\n\nfn main() {\n    let args: Vec<String> = env::args().collect();\n    if args.len() < 3 || args[1] != \"-E\" {\n        eprintln!(\"使い方: mygrep -E <パターン>\");\n        process::exit(2);\n    }\n    let pattern = &args[2];\n\n    let mut input = String::new();\n    io::stdin().read_to_string(&mut input).unwrap();\n\n    if input.contains(pattern.as_str()) {\n        process::exit(0); // 見つかった\n    } else {\n        process::exit(1); // 見つからない\n    }\n}",
  "play": false,
  "quiz": [
   {
    "q": "<code>echo \"apple\" | mygrep -E \"z\"</code> の終了コードは？",
    "choices": [
     "1",
     "0",
     "2",
     "何も返らない"
    ],
    "answer": 0,
    "why": "見つからないときは 1。使い方を間違えたときは 2 にしている。"
   },
   {
    "q": "一致したら終了コード 0 を返すと、何がうれしい？",
    "choices": [
     "mygrep -E x && echo found のように、シェルで成功・失敗を判定できる",
     "処理が速くなる",
     "結果が画面に表示される",
     "メモリが解放される"
    ],
    "answer": 0,
    "why": "Unix のコマンドは「0 = 成功」が約束事。grep も一致したかどうかを終了コードで伝える。"
   },
   {
    "q": "使い方のメッセージを <code>println!</code> ではなく <code>eprintln!</code> で出す理由は？",
    "choices": [
     "標準エラー出力に出して、パイプで次のコマンドに流れる出力と混ざらないようにするため",
     "赤い文字で表示されるから",
     "速いから",
     "改行が入らないから"
    ],
    "answer": 0,
    "why": "<code>mygrep ... | wc -l</code> のようにつないでも、エラーメッセージは画面にだけ出る。"
   }
  ],
  "compare": [
   [
    "TS",
    "<code>process.stdin</code> を読み、<code>process.exit(0)</code> / <code>process.exit(1)</code>"
   ],
   [
    "Ruby",
    "<code>$stdin.read</code> と <code>exit(0)</code> / <code>exit(1)</code>"
   ]
  ]
 },
 {
  "id": 202,
  "handson": true,
  "project": "grep",
  "projectName": "grep を作る",
  "stage": 2,
  "stages": 6,
  "title": "\\d と \\w",
  "goal": "パターンを部品に分けて、再帰で照合する",
  "points": [
   "<code>\\d</code>（数字）や <code>\\w</code>（英数字と <code>_</code>）が入ると <code>contains</code> では無理。パターンを「1文字ぶんの条件」の列に<b>パース</b>してから照合する。",
   "1文字ぶんの条件を enum <code>Atom</code> で表す。新しい種類を足すときはバリアントを増やすだけ。",
   "<code>match_here</code> は「先頭の1文字を判定して、残りは自分自身に任せる」<b>再帰</b>関数。",
   "パターンはテキストのどの位置から一致してもよいので、開始位置を1つずつずらして試す。"
  ],
  "code": "enum Atom {\n    Char(char), // a\n    Digit,      // \\d\n    Word,       // \\w\n}\n\nfn matches_atom(atom: &Atom, c: char) -> bool {\n    match atom {\n        Atom::Char(x) => *x == c,\n        Atom::Digit => c.is_ascii_digit(),\n        Atom::Word => c.is_ascii_alphanumeric() || c == '_',\n    }\n}\n\n// パターンをテキストの「先頭から」当てはめる\nfn match_here(atoms: &[Atom], text: &[char]) -> bool {\n    let Some((atom, rest)) = atoms.split_first() else {\n        return true; // パターンを使い切った = 一致\n    };\n    match text.first() {\n        Some(&c) if matches_atom(atom, c) => match_here(rest, &text[1..]),\n        _ => false,\n    }\n}\n\nfn is_match(atoms: &[Atom], input: &str) -> bool {\n    let text: Vec<char> = input.chars().collect();\n    // 開始位置を 0, 1, 2, ... とずらして試す\n    (0..=text.len()).any(|i| match_here(atoms, &text[i..]))\n}",
  "play": false,
  "quiz": [
   {
    "q": "<code>\"abc123\"</code> に <code>\\d</code> で照合すると？",
    "choices": [
     "一致する（終了コード 0）",
     "一致しない",
     "パニック",
     "\\d は文字の d として扱われる"
    ],
    "answer": 0,
    "why": "開始位置を4文字目（1）までずらしたところで一致する。"
   },
   {
    "q": "<code>let Some((atom, rest)) = atoms.split_first() else { return true; };</code> は何をしている？",
    "choices": [
     "空でなければ先頭と残りに分け、空なら true を返して関数を抜ける",
     "最初の要素を削除する",
     "すべての要素をループする",
     "空ならパニックする"
    ],
    "answer": 0,
    "why": "let-else。パターンに合わなかったときだけ else に入り、そこでは必ず return などで抜ける必要がある。"
   },
   {
    "q": "<code>match_here</code> を再帰で書く利点は？",
    "choices": [
     "「先頭1文字を判定して、残りは同じ関数に任せる」と仕様どおり素直に書ける",
     "必ず速くなる",
     "メモリを使わない",
     "コンパイルが速い"
    ],
    "answer": 0,
    "why": "この後 + や ? が入ると「残りを別の位置から試す」が必要になり、再帰の形がさらに効いてくる。"
   }
  ],
  "compare": [
   [
    "TS",
    "<code>/\\d/.test(s)</code> — 普段は組み込みの正規表現を使う。今回はその中身を作る"
   ],
   [
    "Ruby",
    "<code>s.match?(/\\d/)</code>。Ruby の正規表現エンジン（Onigmo）も同じくバックトラック型"
   ]
  ]
 },
 {
  "id": 203,
  "handson": true,
  "project": "grep",
  "projectName": "grep を作る",
  "stage": 3,
  "stages": 6,
  "title": "文字クラス [abc]",
  "goal": "[...] と [^...] をパースする",
  "points": [
   "<code>[abc]</code> は「a・b・c のどれか1文字」、<code>[^abc]</code> は「それ以外の1文字」。",
   "<code>Atom</code> に <code>Class(Vec&lt;char&gt;, bool)</code> を追加する（bool は否定かどうか）。",
   "パースでは <code>[</code> を見つけたら、<code>position</code> で <code>]</code> の位置を探し、間の文字を集める。",
   "判定は <code>set.contains(&amp;c) != neg</code> の1行。「含まれる」と「否定」が食い違ったときに true になる。"
  ],
  "code": "enum Atom {\n    Char(char),\n    Digit,\n    Word,\n+    Class(Vec<char>, bool), // [abc] / [^abc]（bool は否定）\n}\n\n// parse の中: '[' を見つけたら ']' までを集める\n+'[' => {\n+    let close = chars[i..]\n+        .iter()\n+        .position(|&c| c == ']')\n+        .map(|n| i + n)\n+        .expect(\"] がありません\");\n+    let mut set = chars[i + 1..close].to_vec();\n+    let neg = set.first() == Some(&'^');\n+    if neg {\n+        set.remove(0);\n+    }\n+    i = close;\n+    Atom::Class(set, neg)\n+}\n\nfn matches_atom(atom: &Atom, c: char) -> bool {\n    match atom {\n        // ...（Char / Digit / Word は前回と同じ）\n+        Atom::Class(set, neg) => set.contains(&c) != *neg,\n    }\n}",
  "play": false,
  "quiz": [
   {
    "q": "<code>\"aaa\"</code> に <code>[^a]</code> で照合すると？",
    "choices": [
     "一致しない（終了コード 1）",
     "一致する",
     "パニック",
     "空文字に一致する"
    ],
    "answer": 0,
    "why": "どの位置の文字も a なので、「a 以外の1文字」は見つからない。"
   },
   {
    "q": "<code>chars[i..].iter().position(|&amp;c| c == ']')</code> の戻り値の型は？",
    "choices": [
     "Option<usize>",
     "usize",
     "Result<usize, Error>",
     "char"
    ],
    "answer": 0,
    "why": "見つからないこともあるので Option。ここでは <code>expect</code> で「なければ止める」にしている。"
   },
   {
    "q": "<code>set.contains(&amp;c) != *neg</code> が true になるのは？（neg = 否定かどうか）",
    "choices": [
     "否定なしで含まれるとき、または否定ありで含まれないとき",
     "含まれるときだけ",
     "否定ありのときだけ",
     "いつも true"
    ],
    "answer": 0,
    "why": "bool 同士の <code>!=</code> は XOR（排他的論理和）として使える。"
   }
  ],
  "compare": [
   [
    "TS / Ruby",
    "文字クラスの書き方は同じ。<code>/[^aeiou]/</code>"
   ]
  ]
 },
 {
  "id": 204,
  "handson": true,
  "project": "grep",
  "projectName": "grep を作る",
  "stage": 4,
  "stages": 6,
  "title": "アンカー ^ と $",
  "goal": "「先頭から」「末尾まで」を表す",
  "points": [
   "<code>^log</code> は行の先頭が log、<code>dog$</code> は行の末尾が dog のときだけ一致。",
   "パースの最初に <code>^</code> と <code>$</code> を取り除き、<code>Pattern</code> 構造体の <code>start</code> / <code>end</code> に記録する。",
   "<code>start</code> なら開始位置 0 からだけ試す。",
   "<code>end</code> なら、パターンを使い切った時点でテキストも残っていない必要がある。"
  ],
  "code": "+struct Pattern {\n+    start: bool, // ^ で始まる\n+    end: bool,   // $ で終わる\n+    tokens: Vec<Token>,\n+}\n\n// parse の最初\n+let start = chars.first() == Some(&'^');\n+if start {\n+    chars.remove(0);\n+}\n+let end = chars.last() == Some(&'$');\n+if end {\n+    chars.pop();\n+}\n\nfn match_here(tokens: &[Token], text: &[char], end: bool) -> bool {\n    let Some((tok, rest)) = tokens.split_first() else {\n+        // $ があればテキストも終わっている必要がある\n+        return !end || text.is_empty();\n    };\n    // ...\n}\n\nfn is_match(pattern: &Pattern, input: &str) -> bool {\n    let text: Vec<char> = input.chars().collect();\n+    if pattern.start {\n+        return match_here(&pattern.tokens, &text, pattern.end);\n+    }\n    (0..=text.len()).any(|i| match_here(&pattern.tokens, &text[i..], pattern.end))\n}",
  "play": false,
  "quiz": [
   {
    "q": "<code>\"slog\"</code> に <code>^log</code> で照合すると？",
    "choices": [
     "一致しない",
     "一致する",
     "パニック",
     "\"log\" の部分だけ返す"
    ],
    "answer": 0,
    "why": "start が true なので位置 0 からしか試さない。s と l が合わない。"
   },
   {
    "q": "<code>\"dogs\"</code> に <code>dog$</code> で照合すると？",
    "choices": [
     "一致しない",
     "一致する",
     "\"dog\" で止まって一致",
     "パニック"
    ],
    "answer": 0,
    "why": "パターンを使い切った時点で s が残っているので、<code>!end || text.is_empty()</code> が false。"
   },
   {
    "q": "<code>chars.first() == Some(&amp;'^')</code> で <code>&amp;'^'</code> と書く理由は？",
    "choices": [
     "first() は Option<&char>（参照）を返すので、比べる側も参照にする",
     "'^' が特殊文字だから",
     "コピーを避けるため",
     "パターンマッチのため"
    ],
    "answer": 0,
    "why": "Vec の first() は要素を借りて返す。型を揃えないと比較できない。"
   }
  ]
 },
 {
  "id": 205,
  "handson": true,
  "project": "grep",
  "projectName": "grep を作る",
  "stage": 5,
  "stages": 6,
  "title": "+ と ?（バックトラック）",
  "goal": "くり返しを表す量指定子",
  "points": [
   "<code>a+</code> は a が1回以上、<code>a?</code> は0回か1回。<code>Token { atom, quant }</code> に「何回くり返すか」を持たせる。",
   "<code>?</code> は「使う場合」と「使わない場合」の<b>両方を試し</b>、どちらかが成功すれば OK（<code>||</code>）。",
   "<code>+</code> は取れるだけ取ってから、1文字ずつ戻して残りを試す。これが<b>バックトラック</b>。",
   "例：<code>^a+ab$</code> と <code>aaab</code>。a+ が aaa まで取ると残りの ab が合わないので、aa まで戻すと成功する。"
  ],
  "code": "+enum Quant {\n+    One,       // ちょうど1回\n+    OneOrMore, // +\n+    ZeroOrOne, // ?\n+}\n\n+struct Token {\n+    atom: Atom,\n+    quant: Quant,\n+}\n\nfn match_here(tokens: &[Token], text: &[char], end: bool) -> bool {\n    let Some((tok, rest)) = tokens.split_first() else {\n        return !end || text.is_empty();\n    };\n    let first_ok = matches!(text.first(), Some(&c) if matches_atom(&tok.atom, c));\n+    match tok.quant {\n+        Quant::One => first_ok && match_here(rest, &text[1..], end),\n+        Quant::ZeroOrOne => {\n+            (first_ok && match_here(rest, &text[1..], end)) || match_here(rest, text, end)\n+        }\n+        Quant::OneOrMore => {\n+            let mut n = 0;\n+            while n < text.len() && matches_atom(&tok.atom, text[n]) {\n+                n += 1;\n+            }\n+            // 取れるだけ取ってから、1文字ずつ戻して試す\n+            (1..=n).rev().any(|k| match_here(rest, &text[k..], end))\n+        }\n+    }\n}",
  "play": false,
  "quiz": [
   {
    "q": "<code>\"caat\"</code> に <code>ca?t</code> で照合すると？",
    "choices": [
     "一致しない",
     "一致する",
     "パニック",
     "\"cat\" に直して一致"
    ],
    "answer": 0,
    "why": "a は0回か1回まで。c・a・a・t では a が2回ある。"
   },
   {
    "q": "<code>(1..=n).rev().any(|k| ...)</code> の動きは？",
    "choices": [
     "k を n から 1 まで減らしながら試し、どれか1つ成功した時点で true",
     "1 から n まで全部試して、全部成功なら true",
     "n 回だけ試す",
     "ランダムな順で試す"
    ],
    "answer": 0,
    "why": "any は成功した時点で止まる（短絡評価）。rev で「長い方から」試すのが貪欲マッチ。"
   },
   {
    "q": "<code>matches!(text.first(), Some(&amp;c) if matches_atom(&amp;tok.atom, c))</code> は何を返す？",
    "choices": [
     "パターンに合えば true、合わなければ false",
     "一致した文字",
     "Option<char>",
     "マッチした位置"
    ],
    "answer": 0,
    "why": "<code>matches!</code> は「match してパターンに合うか」を bool で返すマクロ。ガード（if）も書ける。"
   }
  ]
 },
 {
  "id": 206,
  "handson": true,
  "project": "grep",
  "projectName": "grep を作る",
  "stage": 6,
  "stages": 6,
  "title": "ワイルドカード . と全体",
  "goal": "完成コードを通して読む",
  "points": [
   "<code>.</code> は「任意の1文字」。<code>Atom::Any</code> を足し、判定は常に true。",
   "全体の流れ：引数を読む → パターンを <code>parse</code> → <code>is_match</code> → 終了コード。",
   "実用には <b>regex crate</b> を使う。有限オートマトン方式で、どんな入力でも時間が爆発しない（この実装のバックトラックは、パターンによっては指数的に遅くなる）。",
   "発展：<code>|</code>（選択）、<code>( )</code> グループ、後方参照 <code>\\1</code> など。CodeCrafters の grep チャレンジもこの方向に進む。"
  ],
  "code": "enum Atom {\n    Char(char),\n    Digit,\n    Word,\n+    Any, // .\n    Class(Vec<char>, bool),\n}\n\n// parse の中\n+'.' => Atom::Any,\n\nfn matches_atom(atom: &Atom, c: char) -> bool {\n    match atom {\n        // ...\n+        Atom::Any => true,\n        Atom::Class(set, neg) => set.contains(&c) != *neg,\n    }\n}",
  "play": false,
  "quiz": [
   {
    "q": "<code>\"dog\"</code> に <code>d.g</code> で照合すると？",
    "choices": [
     "一致する",
     "一致しない",
     ". という文字を探す",
     "パニック"
    ],
    "answer": 0,
    "why": ". は任意の1文字なので o に合う。"
   },
   {
    "q": "本番のコードで正規表現を使うなら？",
    "choices": [
     "regex crate を使う",
     "この自作エンジンを使う",
     "Rust には正規表現がない",
     "必ず手書きのループにする"
    ],
    "answer": 0,
    "why": "regex crate は安全で速い。自作は「中で何が起きているか」を理解するため。"
   },
   {
    "q": "この実装（バックトラック型）の弱点は？",
    "choices": [
     "パターンと入力によっては、試す組み合わせが爆発的に増えて遅くなる",
     "日本語を扱えない",
     "メモリリークする",
     "1文字のパターンしか扱えない"
    ],
    "answer": 0,
    "why": "いわゆる ReDoS。Ruby や JS の正規表現エンジンにも同じ弱点がある。"
   }
  ],
  "full": "mygrep"
 },
 {
  "id": 211,
  "handson": true,
  "project": "shell",
  "projectName": "Shell を作る",
  "stage": 1,
  "stages": 6,
  "title": "REPL を作る",
  "goal": "プロンプトを出して1行ずつ読む",
  "points": [
   "これから6日で、bash のような<b>シェル</b>を作る。入力されたコマンドを読み、実行し、結果を出す。",
   "この「読む→実行→表示→くり返し」を <b>REPL</b>（Read-Eval-Print Loop）と呼ぶ。<code>loop</code> で書く。",
   "<code>print!</code> は改行しないので出力がバッファに溜まったままになる。<code>flush()</code> で強制的に画面に出す。",
   "<code>read_line</code> が <code>0</code>（1バイトも読めなかった）を返したら入力の終わり（Ctrl-D）。<code>break</code> で抜けないと無限ループになる。まだコマンドは何も知らないので、それ以外は <code>xxx: command not found</code>。"
  ],
  "code": "use std::io::{self, Write};\n\nfn main() {\n    loop {\n        print!(\"$ \");\n        io::stdout().flush().unwrap();\n\n        let mut line = String::new();\n        if io::stdin().read_line(&mut line).unwrap() == 0 {\n            break; // Ctrl-D（入力の終わり）\n        }\n        let cmd = line.trim();\n        println!(\"{cmd}: command not found\");\n    }\n}",
  "play": false,
  "quiz": [
   {
    "q": "<code>flush()</code> を忘れると？",
    "choices": [
     "\"$ \" が表示されないまま入力待ちになることがある",
     "コンパイルエラー",
     "入力が読めない",
     "プログラムが終了する"
    ],
    "answer": 0,
    "why": "標準出力は改行が来るまで溜めることがある。プロンプトのように改行しない出力では flush が必要。"
   },
   {
    "q": "<code>read_line</code> で読んだ文字列の末尾には？",
    "choices": [
     "改行 \\n が付いている",
     "何も付いていない",
     "NUL 文字",
     "$ が付いている"
    ],
    "answer": 0,
    "why": "だから <code>trim()</code> で取り除いている。"
   },
   {
    "q": "REPL の E は？",
    "choices": [
     "Eval（評価・実行）",
     "Exit",
     "Echo",
     "Error"
    ],
    "answer": 0,
    "why": "Read（読む）→ Eval（実行）→ Print（表示）→ Loop（くり返す）。"
   }
  ],
  "compare": [
   [
    "TS",
    "<code>readline</code> の <code>rl.prompt()</code> と <code>rl.on(\"line\", ...)</code>"
   ],
   [
    "Ruby",
    "<code>loop { print \"$ \"; line = gets ... }</code>（Ruby も出力のバッファリングは同じ）"
   ]
  ]
 },
 {
  "id": 212,
  "handson": true,
  "project": "shell",
  "projectName": "Shell を作る",
  "stage": 2,
  "stages": 6,
  "title": "exit と echo",
  "goal": "コマンドと引数に分けて分岐する",
  "points": [
   "<code>split_whitespace</code> で入力を単語に分け、<code>split_first</code> で「コマンド名」と「引数」に分ける。",
   "空行は <code>let-else</code> で <code>continue</code>（何もせず次のループへ）。",
   "<code>match cmd</code> で組み込みコマンドを分岐。<code>echo</code> は引数をスペースでつないで表示。",
   "<code>exit 3</code> は終了コード 3 で終わる。数値でなければ 0。"
  ],
  "code": "+let parts: Vec<&str> = line.split_whitespace().collect();\n+let Some((&cmd, args)) = parts.split_first() else {\n+    continue; // 空行\n+};\n\n+match cmd {\n+    \"exit\" => {\n+        let code = args.first().and_then(|s| s.parse().ok()).unwrap_or(0);\n+        std::process::exit(code);\n+    }\n+    \"echo\" => println!(\"{}\", args.join(\" \")),\n+    _ => println!(\"{cmd}: command not found\"),\n+}",
  "play": false,
  "quiz": [
   {
    "q": "<code>echo hello   world</code>（スペース3つ）の出力は？",
    "choices": [
     "hello world",
     "hello   world",
     "helloworld",
     "[\"hello\", \"world\"]"
    ],
    "answer": 0,
    "why": "split_whitespace は連続する空白をまとめて区切るので、単語は2つ。join(\" \") でスペース1つでつなぐ。"
   },
   {
    "q": "<code>exit abc</code> と入力すると、終了コードは？",
    "choices": [
     "0",
     "1",
     "パニックする",
     "abc"
    ],
    "answer": 0,
    "why": "parse が失敗 → ok() で None → and_then も None → unwrap_or(0)。"
   },
   {
    "q": "<code>parts.split_first()</code> が返すのは？",
    "choices": [
     "Option<(&T, &[T])>：先頭の要素と残りのスライス",
     "最初の要素だけ",
     "2つの Vec",
     "Result"
    ],
    "answer": 0,
    "why": "空なら None。中身があれば「先頭」と「残り全部」に分けて借用で返す（コピーしない）。"
   }
  ]
 },
 {
  "id": 213,
  "handson": true,
  "project": "shell",
  "projectName": "Shell を作る",
  "stage": 3,
  "stages": 6,
  "title": "type と PATH",
  "goal": "環境変数 PATH から実行ファイルを探す",
  "points": [
   "<code>type ls</code> は「ls が組み込みか、どこにある実行ファイルか」を教えるコマンド。",
   "コマンドの場所は環境変数 <b>PATH</b>（<code>/usr/local/bin:/usr/bin:...</code>）のディレクトリを順に探す。",
   "<code>env::split_paths</code> で <code>:</code> 区切りを分け、<code>find</code> で最初に見つかったものを返す。",
   "Option を返す関数の中では <code>?</code> が使える。PATH がなければその場で None。"
  ],
  "code": "+const BUILTINS: [&str; 5] = [\"exit\", \"echo\", \"type\", \"pwd\", \"cd\"];\n\n+// PATH の各ディレクトリから、name という実行ファイルを探す\n+fn find_in_path(name: &str) -> Option<PathBuf> {\n+    let path = env::var(\"PATH\").ok()?;\n+    env::split_paths(&path)\n+        .map(|dir| dir.join(name))\n+        .find(|p| p.is_file())\n+}\n\n// match cmd の中\n+\"type\" => {\n+    for &name in args {\n+        if BUILTINS.contains(&name) {\n+            println!(\"{name} is a shell builtin\");\n+        } else if let Some(p) = find_in_path(name) {\n+            println!(\"{name} is {}\", p.display());\n+        } else {\n+            println!(\"{name}: not found\");\n+        }\n+    }\n+}",
  "play": false,
  "quiz": [
   {
    "q": "<code>env::var(\"PATH\").ok()?</code> の動きは？",
    "choices": [
     "PATH がなければ None を返して関数を抜け、あれば中身の String を取り出す",
     "PATH がなければパニック",
     "PATH がなければ空文字",
     "常に Result を返す"
    ],
    "answer": 0,
    "why": "<code>ok()</code> で Result を Option に変換し、<code>?</code> で None なら早期 return。"
   },
   {
    "q": "PATH が <code>/usr/local/bin:/usr/bin</code> で、両方に ls がある。<code>type ls</code> は？",
    "choices": [
     "ls is /usr/local/bin/ls",
     "ls is /usr/bin/ls",
     "両方表示される",
     "ls is a shell builtin"
    ],
    "answer": 0,
    "why": "find は最初に見つかったものを返す。PATH は前に書いたものが優先。"
   },
   {
    "q": "<code>type nosuch</code>（存在しない）の出力は？",
    "choices": [
     "nosuch: not found",
     "nosuch: command not found",
     "何も出ない",
     "パニック"
    ],
    "answer": 0,
    "why": "組み込みでもなく、PATH にも見つからない場合の分岐。"
   }
  ],
  "compare": [
   [
    "TS",
    "<code>process.env.PATH.split(\":\")</code>"
   ],
   [
    "Ruby",
    "<code>ENV[\"PATH\"].split(File::PATH_SEPARATOR)</code>"
   ]
  ]
 },
 {
  "id": 214,
  "handson": true,
  "project": "shell",
  "projectName": "Shell を作る",
  "stage": 4,
  "stages": 6,
  "title": "外部コマンドを実行する",
  "goal": "子プロセスを起動して待つ",
  "points": [
   "組み込みでないコマンドは、PATH で見つかった実行ファイルを<b>子プロセス</b>として起動する。",
   "<code>Command::new(cmd).args(args).status()</code> で実行し、終わるまで待つ。",
   "子プロセスは親（シェル）の標準入出力を引き継ぐので、<code>ls</code> の出力はそのまま画面に出る。",
   "結果を文字列として受け取りたいときは <code>.output()</code>。"
  ],
  "code": "_ => match find_in_path(cmd) {\n+    Some(_) => {\n+        // 子プロセスを起動して、終わるまで待つ\n+        if let Err(e) = Command::new(cmd).args(args).status() {\n+            println!(\"{cmd}: {e}\");\n+        }\n+    }\n    None => println!(\"{cmd}: command not found\"),\n},",
  "play": false,
  "quiz": [
   {
    "q": "<code>.status()</code> は何をする？",
    "choices": [
     "子プロセスを起動し、終わるまで待って終了ステータスを返す",
     "起動だけして待たない",
     "出力を文字列で返す",
     "プロセスの一覧を返す"
    ],
    "answer": 0,
    "why": "待たずに進めたいなら <code>.spawn()</code>。"
   },
   {
    "q": "<code>.output()</code> と <code>.status()</code> の違いは？",
    "choices": [
     "output は子の出力を受け取って返す（画面には出ない）",
     "違いはない",
     "output は非同期",
     "output は終了を待たない"
    ],
    "answer": 0,
    "why": "Ruby の <code>`ls`</code>（バッククォート）≒ output、<code>system</code> ≒ status。"
   },
   {
    "q": "<code>ls -d /tmp</code> の出力が画面に出るのはなぜ？",
    "choices": [
     "子プロセスが親の標準出力を引き継ぐから",
     "シェルが出力をコピーしているから",
     "println! しているから",
     "ls が特別だから"
    ],
    "answer": 0,
    "why": "Command はデフォルトで標準入出力を親から引き継ぐ（status の場合）。"
   }
  ],
  "compare": [
   [
    "TS",
    "<code>spawnSync(cmd, args, { stdio: \"inherit\" })</code>"
   ],
   [
    "Ruby",
    "<code>system(cmd, *args)</code>"
   ]
  ]
 },
 {
  "id": 215,
  "handson": true,
  "project": "shell",
  "projectName": "Shell を作る",
  "stage": 5,
  "stages": 6,
  "title": "pwd と cd",
  "goal": "作業ディレクトリと、組み込みが必要な理由",
  "points": [
   "<code>pwd</code> は <code>env::current_dir()</code>、<code>cd</code> は <code>env::set_current_dir()</code>。",
   "<code>cd</code> は外部コマンドにできない。子プロセスがディレクトリを変えても、親（シェル）には影響しないから。",
   "<code>~</code> は環境変数 HOME に置き換える。<code>strip_prefix('~')</code> で「~ で始まるなら残りを取り出す」。",
   "失敗したら <code>cd: /nope: No such file or directory</code>。"
  ],
  "code": "+\"pwd\" => println!(\"{}\", env::current_dir().unwrap().display()),\n+\"cd\" => {\n+    let home = env::var(\"HOME\").unwrap_or_default();\n+    let target = match args.first() {\n+        None => home,\n+        Some(dir) => match dir.strip_prefix('~') {\n+            Some(rest) => format!(\"{home}{rest}\"),\n+            None => dir.to_string(),\n+        },\n+    };\n+    if env::set_current_dir(Path::new(&target)).is_err() {\n+        println!(\"cd: {target}: No such file or directory\");\n+    }\n+}",
  "play": false,
  "quiz": [
   {
    "q": "<code>cd</code> をシェルの組み込みにする理由は？",
    "choices": [
     "子プロセスで作業ディレクトリを変えても、親のシェルには反映されないから",
     "速いから",
     "PATH にないから",
     "権限が必要だから"
    ],
    "answer": 0,
    "why": "プロセスごとに作業ディレクトリを持っている。変えたいのはシェル自身のもの。"
   },
   {
    "q": "HOME が /root のとき、<code>cd ~/work</code> の移動先は？",
    "choices": [
     "/root/work",
     "~/work というフォルダ",
     "/work",
     "/root"
    ],
    "answer": 0,
    "why": "strip_prefix('~') で \"/work\" が残り、HOME とつなげる。"
   },
   {
    "q": "<code>dir.strip_prefix('~')</code> の戻り値は？",
    "choices": [
     "Option<&str>",
     "String",
     "bool",
     "Result<&str, Error>"
    ],
    "answer": 0,
    "why": "~ で始まらなければ None。Ruby の <code>delete_prefix</code> と違い「付いていたか」も分かる。"
   }
  ]
 },
 {
  "id": 216,
  "handson": true,
  "project": "shell",
  "projectName": "Shell を作る",
  "stage": 6,
  "stages": 6,
  "title": "仕上げと次の一歩",
  "goal": "完成コードを通して読む",
  "points": [
   "全体の流れ：プロンプト → 1行読む（終わりなら break）→ 単語に分ける → 組み込みか外部コマンドかで分岐。",
   "組み込み（exit / echo / type / pwd / cd）はシェル自身が処理し、それ以外は PATH から探して子プロセスで実行する。",
   "本物のシェルにあって、まだないもの：クォート（<code>'a b'</code>）、パイプ <code>|</code>、リダイレクト <code>&gt;</code>、変数展開 <code>$HOME</code>。",
   "パイプは <code>Stdio::piped()</code> で前のコマンドの出力を次のコマンドの入力につなげば作れる。"
  ],
  "code": "match cmd {\n    \"exit\" => { /* 終了コードを付けて終わる */ }\n    \"echo\" => println!(\"{}\", args.join(\" \")),\n    \"type\" => { /* 組み込みか、PATH のどこにあるか */ }\n    \"pwd\" => println!(\"{}\", env::current_dir().unwrap().display()),\n    \"cd\" => { /* シェル自身の作業ディレクトリを変える */ }\n    _ => { /* PATH から探して子プロセスで実行 */ }\n}",
  "play": false,
  "quiz": [
   {
    "q": "<code>read_line</code> が <code>Ok(0)</code> を返すのは？",
    "choices": [
     "入力が終わったとき（EOF）",
     "空行を入力したとき",
     "エラーのとき",
     "1文字だけ入力したとき"
    ],
    "answer": 0,
    "why": "空行でも改行 1 バイトは読むので 0 にはならない。"
   },
   {
    "q": "このシェルで <code>echo 'a   b'</code> と入力すると？",
    "choices": [
     "'a b'",
     "a   b",
     "a b",
     "エラー"
    ],
    "answer": 0,
    "why": "クォートを解釈していないので、\"'a\" と \"b'\" の2単語になる。本物のシェルは a   b と表示する。"
   },
   {
    "q": "パイプ（<code>ls | grep x</code>）を作るのに使うのは？",
    "choices": [
     "Stdio::piped()",
     "thread::spawn",
     "Mutex",
     "BufReader だけ"
    ],
    "answer": 0,
    "why": "1つ目の子プロセスの stdout を、2つ目の stdin に渡す。"
   }
  ],
  "full": "mysh"
 },
 {
  "id": 221,
  "handson": true,
  "project": "http",
  "projectName": "HTTPサーバーを作る",
  "stage": 1,
  "stages": 7,
  "title": "TCP で接続を受ける",
  "goal": "HTTP の土台は TCP 上のテキスト",
  "points": [
   "これから7日で、フレームワークを使わずに HTTP サーバーを作る。axum が裏でやっていることが見えてくる。",
   "HTTP は <b>TCP</b> の上でやりとりする<b>テキストのプロトコル</b>。改行は <code>\\r\\n</code>（CRLF）。",
   "<code>TcpListener::bind</code> でポートを開き、<code>incoming()</code> で接続を1つずつ受け取る。",
   "最小のレスポンスは <code>HTTP/1.1 200 OK\\r\\n\\r\\n</code>（ステータス行＋空行）。"
  ],
  "code": "use std::io::Write;\nuse std::net::TcpListener;\n\nfn main() -> std::io::Result<()> {\n    let listener = TcpListener::bind(\"127.0.0.1:4221\")?;\n    for stream in listener.incoming() {\n        let mut stream = stream?;\n        stream.write_all(b\"HTTP/1.1 200 OK\\r\\n\\r\\n\")?;\n    }\n    Ok(())\n}",
  "play": false,
  "quiz": [
   {
    "q": "<code>b\"HTTP/1.1 200 OK\\r\\n\\r\\n\"</code> の <code>b</code> は？",
    "choices": [
     "バイト列リテラル（&[u8; N]）",
     "太字",
     "バイナリファイル",
     "ブロック"
    ],
    "answer": 0,
    "why": "ソケットに書くのはバイト列。文字列なら <code>.as_bytes()</code> でも同じ。"
   },
   {
    "q": "HTTP の改行コードは？",
    "choices": [
     "\\r\\n（CRLF）",
     "\\n だけ",
     "\\r だけ",
     "決まっていない"
    ],
    "answer": 0,
    "why": "ヘッダの終わりは空行、つまり <code>\\r\\n\\r\\n</code>。"
   },
   {
    "q": "このサーバーに <code>curl localhost:4221/abc</code> すると？",
    "choices": [
     "200 が返る（リクエストを読んでいないので何でも 200）",
     "404 が返る",
     "接続できない",
     "パニック"
    ],
    "answer": 0,
    "why": "次のステージでリクエストを読んで、パスで分岐する。"
   }
  ],
  "compare": [
   [
    "TS",
    "<code>net.createServer(socket =&gt; socket.write(...))</code>"
   ],
   [
    "Ruby",
    "<code>server = TCPServer.new(4221); client = server.accept</code>"
   ]
  ]
 },
 {
  "id": 222,
  "handson": true,
  "project": "http",
  "projectName": "HTTPサーバーを作る",
  "stage": 2,
  "stages": 7,
  "title": "リクエスト行とパス",
  "goal": "1行目を読んで分岐する",
  "points": [
   "リクエストの1行目は <code>GET /echo/abc HTTP/1.1</code>。メソッド・パス・バージョンをスペースで分ける。",
   "<code>BufReader::new(stream)</code> で包むと <code>read_line</code> で1行ずつ読める。",
   "<code>match (メソッド, パス)</code> のようにタプルで分岐すると、ルーティング表のように書ける。",
   "どれにも当てはまらなければ <code>404 Not Found</code>。"
  ],
  "code": "+fn read_request(stream: &TcpStream) -> std::io::Result<Request> {\n+    let mut reader = BufReader::new(stream);\n+\n+    // 1行目（リクエスト行）: \"GET /echo/abc HTTP/1.1\"\n+    let mut line = String::new();\n+    reader.read_line(&mut line)?;\n+    let mut it = line.split_whitespace();\n+    let method = it.next().unwrap_or(\"\").to_string();\n+    let path = it.next().unwrap_or(\"/\").to_string();\n+    // ...\n+}\n\nfn handle(mut stream: TcpStream, dir: &str) -> std::io::Result<()> {\n    let req = read_request(&stream)?;\n+    let res = match (req.method.as_str(), req.path.as_str()) {\n+        (\"GET\", \"/\") => response(\"200 OK\", \"text/plain\", b\"\"),\n+        _ => response(\"404 Not Found\", \"text/plain\", b\"\"),\n+    };\n    stream.write_all(&res)?;\n    Ok(())\n}",
  "play": false,
  "quiz": [
   {
    "q": "<code>\"GET /abc HTTP/1.1\".split_whitespace()</code> の2つ目は？",
    "choices": [
     "\"/abc\"",
     "\"GET\"",
     "\"HTTP/1.1\"",
     "\"abc\""
    ],
    "answer": 0,
    "why": "メソッド → パス → バージョンの順。"
   },
   {
    "q": "<code>req.method.as_str()</code> と書く理由は？",
    "choices": [
     "String のままでは \"GET\" のような文字列リテラルのパターンと照合できないから",
     "速くするため",
     "所有権を移すため",
     "小文字にするため"
    ],
    "answer": 0,
    "why": "match のパターンの \"GET\" は &str。String を &str にしてから比べる。"
   },
   {
    "q": "<code>GET /nope</code> のレスポンスは？",
    "choices": [
     "404 Not Found",
     "200 OK",
     "500",
     "接続が切れる"
    ],
    "answer": 0,
    "why": "<code>_ =&gt;</code> の分岐に入る。"
   }
  ]
 },
 {
  "id": 223,
  "handson": true,
  "project": "http",
  "projectName": "HTTPサーバーを作る",
  "stage": 3,
  "stages": 7,
  "title": "/echo とレスポンスの組み立て",
  "goal": "ヘッダとボディを返す",
  "points": [
   "ボディを返すには <code>Content-Type</code> と <code>Content-Length</code> ヘッダが要る。",
   "<code>Content-Length</code> は<b>バイト数</b>（文字数ではない）。日本語は1文字3バイト。",
   "レスポンスを作る処理は <code>response</code> 関数にまとめる。",
   "<code>(\"GET\", p) if p.starts_with(\"/echo/\")</code> の <code>if</code> は<b>マッチガード</b>。パターンに条件を足せる。"
  ],
  "code": "+fn response(status: &str, content_type: &str, body: &[u8]) -> Vec<u8> {\n+    let mut res = format!(\n+        \"HTTP/1.1 {status}\\r\\nContent-Type: {content_type}\\r\\nContent-Length: {}\\r\\n\\r\\n\",\n+        body.len()\n+    )\n+    .into_bytes();\n+    res.extend_from_slice(body);\n+    res\n+}\n\n// handle の match の中\n+(\"GET\", p) if p.starts_with(\"/echo/\") => {\n+    response(\"200 OK\", \"text/plain\", p[\"/echo/\".len()..].as_bytes())\n+}",
  "play": false,
  "quiz": [
   {
    "q": "ボディが「こんにちは」のとき、Content-Length は？",
    "choices": [
     "15",
     "5",
     "10",
     "Content-Length は不要"
    ],
    "answer": 0,
    "why": "UTF-8 で1文字3バイト × 5文字。<code>body.len()</code> はバイト数を返すので正しく計算できる。"
   },
   {
    "q": "<code>(\"GET\", p) if p.starts_with(\"/echo/\") =&gt;</code> の <code>if</code> は何？",
    "choices": [
     "マッチガード（パターンに合ったうえで、条件も満たすときだけこの分岐）",
     "else のない if 文",
     "ループ",
     "型チェック"
    ],
    "answer": 0,
    "why": "パターンだけでは書けない条件を足せる。"
   },
   {
    "q": "<code>format!(...).into_bytes()</code> は何をする？",
    "choices": [
     "String を Vec<u8> に変換する（中身のコピーなし）",
     "文字列を暗号化する",
     "バイト数を数える",
     "文字列を複製する"
    ],
    "answer": 0,
    "why": "into_ が付くメソッドは「所有権ごと別の型に変える」ことが多い。"
   }
  ]
 },
 {
  "id": 224,
  "handson": true,
  "project": "http",
  "projectName": "HTTPサーバーを作る",
  "stage": 4,
  "stages": 7,
  "title": "ヘッダを読む",
  "goal": "User-Agent を返す",
  "points": [
   "ヘッダは <code>Name: value</code> の行が<b>空行まで</b>続く。",
   "<code>split_once(':')</code> で最初のコロンだけで分ける（値の中のコロンは残す）。",
   "ヘッダ名は大文字小文字を区別しないので、小文字にそろえて <code>HashMap</code> に入れる。",
   "<code>GET /user-agent</code> で、送られてきた User-Agent をそのまま返す。"
  ],
  "code": "// read_request の中: 空行が来るまで \"Name: value\"\n+let mut headers = HashMap::new();\n+loop {\n+    let mut h = String::new();\n+    reader.read_line(&mut h)?;\n+    let h = h.trim_end();\n+    if h.is_empty() {\n+        break;\n+    }\n+    if let Some((k, v)) = h.split_once(':') {\n+        headers.insert(k.trim().to_lowercase(), v.trim().to_string());\n+    }\n+}\n\n// handle の match の中\n+(\"GET\", \"/user-agent\") => {\n+    let ua = req.headers.get(\"user-agent\").cloned().unwrap_or_default();\n+    response(\"200 OK\", \"text/plain\", ua.as_bytes())\n+}",
  "play": false,
  "quiz": [
   {
    "q": "<code>\"Host: localhost:4221\".split_once(':')</code> は？",
    "choices": [
     "Some((\"Host\", \" localhost:4221\"))",
     "Some((\"Host\", \" localhost\"))",
     "[\"Host\", \" localhost\", \"4221\"]",
     "None"
    ],
    "answer": 0,
    "why": "最初のコロンで2つに分けるだけ。値の前のスペースは trim で取る。"
   },
   {
    "q": "ヘッダ名を小文字にそろえる理由は？",
    "choices": [
     "HTTP のヘッダ名は大文字小文字を区別しないので、User-Agent も user-agent も同じに扱うため",
     "HashMap は大文字を入れられないから",
     "見た目のため",
     "速くするため"
    ],
    "answer": 0,
    "why": "curl は User-Agent、別のクライアントは user-agent と送ることがある。"
   },
   {
    "q": "<code>.get(\"user-agent\").cloned().unwrap_or_default()</code> でヘッダがないときは？",
    "choices": [
     "空文字になる",
     "パニック",
     "None が返る",
     "\"user-agent\" が返る"
    ],
    "answer": 0,
    "why": "get → Option<&String>、cloned → Option<String>、unwrap_or_default → なければ String::default()（空）。"
   }
  ],
  "compare": [
   [
    "TS",
    "Express の <code>req.get(\"user-agent\")</code>（大文字小文字を区別しない）"
   ],
   [
    "Ruby",
    "Rack の <code>env[\"HTTP_USER_AGENT\"]</code>"
   ]
  ]
 },
 {
  "id": 225,
  "handson": true,
  "project": "http",
  "projectName": "HTTPサーバーを作る",
  "stage": 5,
  "stages": 7,
  "title": "複数の接続を同時にさばく",
  "goal": "接続ごとにスレッドを立てる",
  "points": [
   "今までは1接続ずつ順番に処理していた。遅いクライアントが1人いると、後ろが全員待たされる。",
   "接続ごとに <code>thread::spawn</code> で別スレッドに任せる。",
   "<code>move</code> で <code>stream</code> と <code>dir</code> の所有権をスレッドに渡す。<code>dir</code> はループのたびに <code>clone</code> する。",
   "本番ではスレッド数を抑える（スレッドプール）か、tokio の非同期にする。axum は後者。"
  ],
  "code": "for stream in listener.incoming() {\n    let stream = stream?;\n+    let dir = dir.clone();\n+    // 接続ごとにスレッドを立てる\n+    thread::spawn(move || {\n+        if let Err(e) = handle(stream, &dir) {\n+            eprintln!(\"error: {e}\");\n+        }\n+    });\n}",
  "play": false,
  "quiz": [
   {
    "q": "<code>thread::spawn(move || ...)</code> に <code>move</code> が必要な理由は？",
    "choices": [
     "stream と dir の所有権をスレッドに渡すため",
     "スレッドを速くするため",
     "非同期にするため",
     "コピーを作るため"
    ],
    "answer": 0,
    "why": "スレッドはループの外まで生き続けるかもしれないので、借用ではなく所有権ごと渡す。"
   },
   {
    "q": "<code>let dir = dir.clone();</code> を消すと？",
    "choices": [
     "コンパイルエラー（1回目のループで dir が move され、2回目に使えない）",
     "動くが遅くなる",
     "全スレッドで同じ dir を共有する",
     "実行時にパニック"
    ],
    "answer": 0,
    "why": "「value moved here, in previous iteration of loop」というエラーになる。"
   },
   {
    "q": "接続ごとにスレッドを作る方式の弱点は？",
    "choices": [
     "接続が大量に来るとスレッドが増えすぎてメモリを食う",
     "1接続しか処理できない",
     "データ競合が起きる",
     "コンパイルできない"
    ],
    "answer": 0,
    "why": "だからスレッドプールや、少ないスレッドで多数のタスクを回す tokio が使われる。"
   }
  ],
  "compare": [
   [
    "TS",
    "Node.js はスレッドを増やさず、イベントループで多数の接続を待つ"
   ],
   [
    "Ruby",
    "Puma などのアプリサーバーがスレッドプールで同時にさばく"
   ]
  ]
 },
 {
  "id": 226,
  "handson": true,
  "project": "http",
  "projectName": "HTTPサーバーを作る",
  "stage": 6,
  "stages": 7,
  "title": "ファイルを返す",
  "goal": "ディレクトリのファイルを配信する",
  "points": [
   "<code>myhttp --directory /tmp/files</code> で起動し、<code>GET /files/a.txt</code> でそのファイルを返す。",
   "<code>fs::read</code> はバイト列で読むので、画像なども返せる。種類は <code>application/octet-stream</code>。",
   "ファイルがなければ <code>404</code>。",
   "注意：パスに <code>../</code> が入ると、指定したフォルダの外のファイルまで読めてしまう（<b>パストラバーサル</b>）。本番では必ず確認する。"
  ],
  "code": "+(\"GET\", p) if p.starts_with(\"/files/\") => {\n+    let path = format!(\"{dir}/{}\", &p[\"/files/\".len()..]);\n+    match fs::read(&path) {\n+        Ok(data) => response(\"200 OK\", \"application/octet-stream\", &data),\n+        Err(_) => response(\"404 Not Found\", \"text/plain\", b\"\"),\n+    }\n+}",
  "play": false,
  "quiz": [
   {
    "q": "<code>GET /files/none</code>（存在しない）のレスポンスは？",
    "choices": [
     "404 Not Found",
     "200 と空のボディ",
     "500",
     "パニックしてサーバーが落ちる"
    ],
    "answer": 0,
    "why": "fs::read が Err を返すので 404 の分岐に入る。"
   },
   {
    "q": "生のリクエストで <code>GET /files/../../etc/passwd</code> が来ると、この実装では？",
    "choices": [
     "フォルダの外のファイルが読めてしまう",
     "自動で 403 になる",
     "Rust が防いでくれる",
     "404 になる"
    ],
    "answer": 0,
    "why": "Rust はメモリ安全だが、ロジックの穴は防げない。パスを正規化して、指定フォルダの中か確認する必要がある。"
   },
   {
    "q": "<code>fs::read_to_string</code> ではなく <code>fs::read</code> を使う理由は？",
    "choices": [
     "画像などテキストでないファイルも扱えるから",
     "速いから",
     "エラーにならないから",
     "非同期だから"
    ],
    "answer": 0,
    "why": "read_to_string は UTF-8 として読めないとエラーになる。"
   }
  ]
 },
 {
  "id": 227,
  "handson": true,
  "project": "http",
  "projectName": "HTTPサーバーを作る",
  "stage": 7,
  "stages": 7,
  "title": "POST とボディ",
  "goal": "完成コードを通して読む",
  "points": [
   "<code>POST /files/b.txt</code> で送られてきたボディをファイルに保存し、<code>201 Created</code> を返す。",
   "ボディの長さは <code>Content-Length</code> ヘッダで知る。<code>read_exact</code> でちょうどその長さだけ読む。",
   "本物の HTTP サーバーには、keep-alive（接続の再利用）、chunked 転送、gzip 圧縮、タイムアウト…と、まだまだ仕事がある。",
   "axum（その下の hyper）はこれらを全部やってくれる。自作すると、そのありがたみと仕組みが分かる。"
  ],
  "code": "// read_request の最後: Content-Length バイトだけ読む\n+let len: usize = headers\n+    .get(\"content-length\")\n+    .and_then(|v| v.parse().ok())\n+    .unwrap_or(0);\n+let mut body = vec![0; len];\n+reader.read_exact(&mut body)?;\n\n// handle の match の中\n+(\"POST\", p) if p.starts_with(\"/files/\") => {\n+    let path = format!(\"{dir}/{}\", &p[\"/files/\".len()..]);\n+    fs::write(&path, &req.body)?;\n+    response(\"201 Created\", \"text/plain\", b\"\")\n+}",
  "play": false,
  "quiz": [
   {
    "q": "Content-Length なしで POST されると？",
    "choices": [
     "長さ 0 として空のファイルが保存される",
     "パニック",
     "404",
     "ボディを最後まで読む"
    ],
    "answer": 0,
    "why": "unwrap_or(0) で 0 になり、空の Vec を読む。"
   },
   {
    "q": "<code>read_exact(&amp;mut body)</code> の動きは？",
    "choices": [
     "body がちょうど埋まるまで読む。足りずに接続が切れたらエラー",
     "読めた分だけ読む",
     "全部読むまで待つ",
     "1行だけ読む"
    ],
    "answer": 0,
    "why": "TCP は1回の read で全部届くとは限らない。read_exact は届くまでくり返し読んでくれる。"
   },
   {
    "q": "POST で保存に成功したときのステータスは？",
    "choices": [
     "201 Created",
     "200 OK",
     "204 No Content",
     "302 Found"
    ],
    "answer": 0,
    "why": "「新しく作った」ことを表すのが 201。"
   }
  ],
  "full": "myhttp"
 },
 {
  "id": 231,
  "handson": true,
  "project": "redis",
  "projectName": "Redis を作る",
  "stage": 1,
  "stages": 6,
  "title": "PING に PONG を返す",
  "goal": "tokio で TCP サーバーを立てる",
  "points": [
   "これから6日で、インメモリのキーバリューストア <b>Redis</b> を作る。tokio を使った非同期サーバー。",
   "クライアント（redis-cli）とは TCP のポート 6379 で、<b>RESP</b> という形式でやりとりする。",
   "最初は何が来ても <code>+PONG\\r\\n</code> を返すだけ。<code>+</code> は「シンプル文字列」の印。",
   "<code>write_all</code> は <code>AsyncWriteExt</code> トレイトのメソッド。<code>use</code> しないと使えない。"
  ],
  "code": "use tokio::io::AsyncWriteExt;\nuse tokio::net::TcpListener;\n\n#[tokio::main]\nasync fn main() -> std::io::Result<()> {\n    let listener = TcpListener::bind(\"127.0.0.1:6379\").await?;\n    loop {\n        let (mut socket, _) = listener.accept().await?;\n        socket.write_all(b\"+PONG\\r\\n\").await?;\n    }\n}",
  "play": false,
  "quiz": [
   {
    "q": "<code>+PONG\\r\\n</code> の <code>+</code> は？",
    "choices": [
     "RESP のシンプル文字列の印",
     "足し算",
     "成功を表すステータスコード",
     "改行"
    ],
    "answer": 0,
    "why": "RESP は先頭の1文字で種類を表す：+ 文字列、- エラー、$ バルク文字列、* 配列、: 整数。"
   },
   {
    "q": "<code>socket.write_all(...).await</code> の <code>.await</code> の意味は？",
    "choices": [
     "書き込みが終わるまで、このタスクを一時停止して待つ（その間スレッドは他のタスクを動かせる）",
     "スレッドを止める",
     "書き込みを後回しにする",
     "エラーを無視する"
    ],
    "answer": 0,
    "why": "Day の async/await の回と同じ。I/O 待ちの間に他の接続を処理できる。"
   },
   {
    "q": "<code>use tokio::io::AsyncWriteExt;</code> を消すと？",
    "choices": [
     "write_all が見つからずコンパイルエラー",
     "同期版が使われる",
     "動くが遅い",
     "警告だけ"
    ],
    "answer": 0,
    "why": "トレイトのメソッドは、そのトレイトがスコープに入っていないと呼べない。"
   }
  ],
  "compare": [
   [
    "TS",
    "ioredis などのクライアントが話しているのがこの RESP"
   ],
   [
    "Ruby",
    "redis gem も同じ RESP でサーバーと話している"
   ]
  ]
 },
 {
  "id": 232,
  "handson": true,
  "project": "redis",
  "projectName": "Redis を作る",
  "stage": 2,
  "stages": 6,
  "title": "複数のクライアントと連続コマンド",
  "goal": "接続ごとにタスクを起動する",
  "points": [
   "1つの接続から何度もコマンドが来る。<code>loop</code> で読み続ける。",
   "<code>read</code> が <code>0</code> を返したら、相手が接続を閉じた合図。",
   "クライアントごとに <code>tokio::spawn</code> でタスクを起動する。OS スレッドより<b>ずっと軽い</b>ので、数万接続でも平気。",
   "<code>Ok(0) | Err(_) =&gt;</code> の <code>|</code> は「どちらかのパターンに合えば」。"
  ],
  "code": "+async fn handle(mut socket: TcpStream) {\n+    let mut buf = [0u8; 1024];\n+    loop {\n+        let n = match socket.read(&mut buf).await {\n+            Ok(0) | Err(_) => return, // 切断された\n+            Ok(n) => n,\n+        };\n+        println!(\"{} バイト受信\", n);\n+        if socket.write_all(b\"+PONG\\r\\n\").await.is_err() {\n+            return;\n+        }\n+    }\n+}\n\n// main の loop の中\nlet (socket, _) = listener.accept().await?;\n+tokio::spawn(handle(socket));",
  "play": false,
  "quiz": [
   {
    "q": "<code>socket.read(...)</code> が <code>Ok(0)</code> を返すのは？",
    "choices": [
     "相手が接続を閉じたとき",
     "空のコマンドが来たとき",
     "エラーのとき",
     "まだ何も届いていないとき"
    ],
    "answer": 0,
    "why": "まだ届いていないときは await で待つ。0 は「もう何も来ない」の意味。"
   },
   {
    "q": "<code>tokio::spawn</code> と <code>thread::spawn</code> の違いは？",
    "choices": [
     "tokio::spawn は OS スレッドを作らず、少数のスレッドで多数のタスクを切り替えて動かす",
     "違いはない",
     "tokio::spawn は1つしか起動できない",
     "thread::spawn の方が軽い"
    ],
    "answer": 0,
    "why": "I/O 待ちが多いサーバーで、接続数ぶんのスレッドを作らずに済む。"
   },
   {
    "q": "<code>Ok(0) | Err(_) =&gt; return</code> の <code>|</code> は？",
    "choices": [
     "どちらかのパターンに合えばこの分岐",
     "ビット演算の OR",
     "パイプ",
     "クロージャの引数"
    ],
    "answer": 0,
    "why": "match のパターンは <code>|</code> で並べられる。"
   }
  ]
 },
 {
  "id": 233,
  "handson": true,
  "project": "redis",
  "projectName": "Redis を作る",
  "stage": 3,
  "stages": 6,
  "title": "RESP を解析して ECHO",
  "goal": "配列形式のコマンドを読む",
  "points": [
   "コマンドは配列で届く：<code>*2\\r\\n$4\\r\\nECHO\\r\\n$3\\r\\nhey\\r\\n</code> → [\"ECHO\", \"hey\"]。",
   "<code>*2</code> が要素数、<code>$4</code> がその次の文字列の長さ。",
   "失敗しうる手順が続くパースは、<code>Option</code> を返す関数にして <code>?</code> を並べるとすっきり書ける。",
   "ECHO の返事は<b>バルク文字列</b>：<code>$3\\r\\nhey\\r\\n</code>。"
  ],
  "code": "+// \"*2\\r\\n$4\\r\\nECHO\\r\\n$3\\r\\nhey\\r\\n\" → [\"ECHO\", \"hey\"]\n+fn parse_resp(buf: &[u8]) -> Option<Vec<String>> {\n+    let text = std::str::from_utf8(buf).ok()?;\n+    let mut lines = text.split(\"\\r\\n\");\n+    let count: usize = lines.next()?.strip_prefix('*')?.parse().ok()?;\n+    let mut parts = Vec::with_capacity(count);\n+    for _ in 0..count {\n+        let _len = lines.next()?; // \"$4\" のような長さの行\n+        parts.push(lines.next()?.to_string());\n+    }\n+    Some(parts)\n+}\n\n+fn bulk(s: &str) -> String {\n+    format!(\"${}\\r\\n{s}\\r\\n\", s.len())\n+}",
  "play": false,
  "quiz": [
   {
    "q": "<code>parse_resp(b\"*1\\r\\n$4\\r\\nPING\\r\\n\")</code> は？",
    "choices": [
     "Some([\"PING\"])",
     "Some([\"*1\", \"$4\", \"PING\"])",
     "None",
     "Some([\"4\", \"PING\"])"
    ],
    "answer": 0,
    "why": "要素数1、長さ行を読み飛ばして PING を取る。"
   },
   {
    "q": "<code>bulk(\"hey\")</code> の結果は？",
    "choices": [
     "\"$3\\r\\nhey\\r\\n\"",
     "\"+hey\\r\\n\"",
     "\"hey\"",
     "\"*1\\r\\nhey\\r\\n\""
    ],
    "answer": 0,
    "why": "$ のあとにバイト数、改行、中身、改行。"
   },
   {
    "q": "<code>.strip_prefix('*')?</code> の動きは？",
    "choices": [
     "先頭が * でなければ None を返して関数を抜ける",
     "* を全部消す",
     "* がなければパニック",
     "* を追加する"
    ],
    "answer": 0,
    "why": "TS で if (!x) return null; を何度も書くところを、? 1文字ずつで書ける。"
   }
  ]
 },
 {
  "id": 234,
  "handson": true,
  "project": "redis",
  "projectName": "Redis を作る",
  "stage": 4,
  "stages": 6,
  "title": "SET と GET",
  "goal": "全クライアントでデータを共有する",
  "points": [
   "データは全クライアントで共有する → <code>Arc&lt;Mutex&lt;HashMap&gt;&gt;</code>（スレッドと Mutex の回と同じ形）。",
   "<code>type Db = ...</code> で長い型に別名を付ける。",
   "接続ごとに <code>db.clone()</code> して渡す。複製されるのは Arc（ポインタ）だけで、中身は1つ。",
   "ないキーの GET は「null バルク文字列」<code>$-1\\r\\n</code> を返す。"
  ],
  "code": "+type Db = Arc<Mutex<HashMap<String, Entry>>>;\n\n// execute の match の中\n+\"SET\" => {\n+    let (Some(key), Some(value)) = (cmd.get(1), cmd.get(2)) else {\n+        return \"-ERR wrong number of arguments\\r\\n\".to_string();\n+    };\n+    // ...（有効期限は次のステージ）\n+    db.lock().unwrap().insert(key.clone(), entry);\n+    simple(\"OK\")\n+}\n+\"GET\" => {\n+    let Some(key) = cmd.get(1) else {\n+        return NULL.to_string();\n+    };\n+    let mut map = db.lock().unwrap();\n+    match map.get(key) {\n+        // ...（期限切れのチェックは次のステージ）\n+        Some(e) => bulk(&e.value),\n+        None => NULL.to_string(),\n+    }\n+}\n\n// main\n+let db: Db = Arc::new(Mutex::new(HashMap::new()));\nloop {\n    let (socket, _) = listener.accept().await?;\n+    let db = db.clone();\n+    tokio::spawn(handle(socket, db));\n}",
  "play": false,
  "quiz": [
   {
    "q": "存在しないキーに <code>GET nokey</code> すると？",
    "choices": [
     "$-1\\r\\n（null）",
     "+OK\\r\\n",
     "-ERR\\r\\n",
     "空のバルク文字列 $0\\r\\n\\r\\n"
    ],
    "answer": 0,
    "why": "「空文字」と「存在しない」を区別するため、長さ -1 で null を表す。"
   },
   {
    "q": "<code>type Db = Arc&lt;Mutex&lt;...&gt;&gt;;</code> は何をしている？",
    "choices": [
     "長い型に別名を付けるだけ（新しい型は作らない）",
     "新しい構造体を定義する",
     "トレイトを実装する",
     "グローバル変数を作る"
    ],
    "answer": 0,
    "why": "TS の <code>type Db = ...</code> と同じ感覚。"
   },
   {
    "q": "async の中なのに std の <code>Mutex</code> で問題ない理由は？",
    "choices": [
     "ロックを持ったまま .await しないから",
     "tokio が自動で変換するから",
     "Mutex は async に対応しているから",
     "実は問題がある"
    ],
    "answer": 0,
    "why": "execute は普通の関数で、ロック中に待ちが入らない。ロック中に await するなら tokio::sync::Mutex を使う。"
   }
  ]
 },
 {
  "id": 235,
  "handson": true,
  "project": "redis",
  "projectName": "Redis を作る",
  "stage": 5,
  "stages": 6,
  "title": "有効期限 PX",
  "goal": "時間で消えるキー",
  "points": [
   "<code>SET key value PX 100</code> は 100 ミリ秒後に期限切れになる。",
   "期限は <code>Instant::now() + Duration::from_millis(ms)</code>。期限なしもあるので <code>Option&lt;Instant&gt;</code>。",
   "GET のときに期限切れなら削除して null を返す（<b>遅延削除</b>。本物の Redis はこれに加えて定期的にも掃除する）。",
   "<code>is_some_and(|t| ...)</code> は「Some で、かつ条件を満たす」。"
  ],
  "code": "+struct Entry {\n+    value: String,\n+    expires: Option<Instant>,\n+}\n\n// SET の中: SET key value PX 100\n+let expires = match (cmd.get(3).map(|s| s.to_uppercase()), cmd.get(4)) {\n+    (Some(opt), Some(ms)) if opt == \"PX\" => ms\n+        .parse()\n+        .ok()\n+        .map(|ms| Instant::now() + Duration::from_millis(ms)),\n+    _ => None,\n+};\n\n// GET の match の中\n+Some(e) if e.expires.is_some_and(|t| Instant::now() >= t) => {\n+    map.remove(key); // 期限切れは消して「ない」と返す\n+    NULL.to_string()\n+}",
  "play": false,
  "quiz": [
   {
    "q": "<code>SET t v PX 100</code> の 200 ミリ秒後に <code>GET t</code> すると？",
    "choices": [
     "$-1\\r\\n（null）",
     "$1\\r\\nv\\r\\n",
     "-ERR expired",
     "+OK"
    ],
    "answer": 0,
    "why": "期限を過ぎているので削除して null を返す。"
   },
   {
    "q": "<code>e.expires.is_some_and(|t| Instant::now() &gt;= t)</code> が true になるのは？",
    "choices": [
     "期限が設定されていて、すでに過ぎているとき",
     "期限が設定されているとき",
     "期限が設定されていないとき",
     "まだ期限前のとき"
    ],
    "answer": 0,
    "why": "None（期限なし）なら false。"
   },
   {
    "q": "時刻に <code>SystemTime</code> ではなく <code>Instant</code> を使う理由は？",
    "choices": [
     "Instant は単調に増えるので、システム時刻を変更されても経過時間がずれない",
     "Instant の方が精度が低いから",
     "SystemTime は使えないから",
     "Instant は日付も扱えるから"
    ],
    "answer": 0,
    "why": "経過時間を測るなら Instant、日時を表示するなら SystemTime。"
   }
  ]
 },
 {
  "id": 236,
  "handson": true,
  "project": "redis",
  "projectName": "Redis を作る",
  "stage": 6,
  "stages": 6,
  "title": "エラー応答と全体",
  "goal": "完成コードを通して読む",
  "points": [
   "コマンド名は <code>to_uppercase</code> してから比べる（<code>ping</code> も <code>PING</code> も同じ）。",
   "知らないコマンドは <code>-ERR ...</code>（<code>-</code> はエラーの印）。",
   "この実装の限界：1回の read に1コマンドが入る前提（複数まとめて送る<b>パイプライン</b>に未対応）、1024 バイトを超えるコマンド、値の中の <code>\\r\\n</code>。",
   "発展：ファイルへの保存（RDB）、レプリケーション、Pub/Sub。CodeCrafters の Redis チャレンジはここまで進む。"
  ],
  "code": "fn execute(cmd: &[String], db: &Db) -> String {\n+    let name = cmd.first().map(|s| s.to_uppercase()).unwrap_or_default();\n    match name.as_str() {\n        \"PING\" => simple(\"PONG\"),\n        \"ECHO\" => bulk(cmd.get(1).map(String::as_str).unwrap_or(\"\")),\n        // ...SET / GET\n+        _ => format!(\"-ERR unknown command '{name}'\\r\\n\"),\n    }\n}",
  "play": false,
  "quiz": [
   {
    "q": "<code>HELLO</code>（未対応のコマンド）を送ると？",
    "choices": [
     "-ERR unknown command 'HELLO'\\r\\n",
     "+OK\\r\\n",
     "接続が切れる",
     "パニック"
    ],
    "answer": 0,
    "why": "<code>_ =&gt;</code> の分岐でエラー応答を作る。"
   },
   {
    "q": "小文字の <code>ping</code> を送ると？",
    "choices": [
     "+PONG\\r\\n",
     "-ERR unknown command",
     "$4\\r\\nping\\r\\n",
     "何も返らない"
    ],
    "answer": 0,
    "why": "比べる前に大文字にそろえている。"
   },
   {
    "q": "この実装で、2つのコマンドを1回でまとめて送られると？",
    "choices": [
     "最初の1つだけ処理され、2つ目は無視される",
     "両方処理される",
     "パニック",
     "接続が切れる"
    ],
    "answer": 0,
    "why": "parse_resp は先頭の配列しか読んでいない。直すには、読んだ分を覚えておいて続きを解析する。"
   }
  ],
  "full": "myredis"
 },
 {
  "id": 241,
  "handson": true,
  "project": "git",
  "projectName": "Git を作る",
  "stage": 1,
  "stages": 5,
  "title": "init と .git の中身",
  "goal": "Git の正体はフォルダとファイル",
  "points": [
   "これから5日で、Git の中身（オブジェクト）を読み書きするコマンドを作る。",
   "Git の正体は <code>.git</code> フォルダ。<code>objects/</code> に全データ、<code>refs/</code> にブランチ、<code>HEAD</code> に今のブランチ。",
   "保存されるデータ（<b>オブジェクト</b>）は主に3種類：ファイルの中身 <b>blob</b>、ディレクトリ <b>tree</b>、<b>commit</b>。",
   "<code>fs::create_dir_all</code> は途中のフォルダもまとめて作る（<code>mkdir -p</code>）。"
  ],
  "code": "Some(\"init\") => {\n    fs::create_dir_all(\".git/objects\")?;\n    fs::create_dir_all(\".git/refs\")?;\n    fs::write(\".git/HEAD\", \"ref: refs/heads/main\\n\")?;\n    println!(\"Initialized git directory\");\n}",
  "play": false,
  "quiz": [
   {
    "q": "<code>.git/HEAD</code> の中身は？",
    "choices": [
     "ref: refs/heads/main（今いるブランチへの参照）",
     "最新コミットの内容",
     "ファイル一覧",
     "リモートの URL"
    ],
    "answer": 0,
    "why": "HEAD は「今どこにいるか」を指すだけの小さなファイル。"
   },
   {
    "q": "<code>fs::create_dir_all</code> に当たるコマンドは？",
    "choices": [
     "mkdir -p",
     "mkdir",
     "touch",
     "rm -rf"
    ],
    "answer": 0,
    "why": "すでにあってもエラーにならない点も同じ。"
   },
   {
    "q": "Git の主なオブジェクト3種類は？",
    "choices": [
     "blob・tree・commit",
     "file・folder・branch",
     "add・commit・push",
     "HEAD・index・remote"
    ],
    "answer": 0,
    "why": "ブランチやタグは、オブジェクトを指す「名札」（refs）にすぎない。"
   }
  ]
 },
 {
  "id": 242,
  "handson": true,
  "project": "git",
  "projectName": "Git を作る",
  "stage": 2,
  "stages": 5,
  "title": "cat-file でオブジェクトを読む",
  "goal": "zlib の展開とヘッダ",
  "points": [
   "オブジェクトは zlib で圧縮されて <code>.git/objects/3b/18e5...</code> に保存される（ハッシュの先頭2文字がフォルダ名）。",
   "展開すると <code>blob 12\\0hello world\\n</code>。「種類 サイズ」のあとに NUL（<code>\\0</code>）、その後ろが中身。",
   "<code>flate2</code> crate の <code>ZlibDecoder</code> は <code>Read</code> トレイトを実装しているので、ファイルと同じように読める。",
   "NUL の位置は <code>position(|&amp;b| b == 0)</code> で探す。"
  ],
  "code": "+// ハッシュの先頭2文字がディレクトリ、残りがファイル名\n+fn object_path(hash: &str) -> String {\n+    format!(\".git/objects/{}/{}\", &hash[..2], &hash[2..])\n+}\n\n+// オブジェクトを読む: zlib を展開 → \"種類 サイズ\\0中身\"\n+fn read_object(hash: &str) -> std::io::Result<(String, Vec<u8>)> {\n+    let compressed = fs::read(object_path(hash))?;\n+    let mut data = Vec::new();\n+    ZlibDecoder::new(&compressed[..]).read_to_end(&mut data)?;\n+    let nul = data.iter().position(|&b| b == 0).unwrap();\n+    let header = String::from_utf8_lossy(&data[..nul]).to_string();\n+    let kind = header.split(' ').next().unwrap().to_string();\n+    Ok((kind, data[nul + 1..].to_vec()))\n+}",
  "play": false,
  "quiz": [
   {
    "q": "ハッシュが <code>3b18e512...</code> のオブジェクトの保存先は？",
    "choices": [
     ".git/objects/3b/18e512...",
     ".git/objects/3b18e512...",
     ".git/3b/18e512...",
     ".git/refs/3b18e512..."
    ],
    "answer": 0,
    "why": "1つのフォルダにファイルが集中しないよう、先頭2文字で振り分けている。"
   },
   {
    "q": "展開後の <code>blob 12\\0hello world\\n</code> の 12 は？",
    "choices": [
     "中身のバイト数",
     "ファイル名の長さ",
     "行数",
     "ハッシュの長さ"
    ],
    "answer": 0,
    "why": "hello world と改行で 12 バイト。"
   },
   {
    "q": "<code>ZlibDecoder::new(...).read_to_end(...)</code> と書ける理由は？",
    "choices": [
     "ZlibDecoder が Read トレイトを実装しているから",
     "flate2 の特別な構文だから",
     "read_to_end が全部の型にあるから",
     "Vec だから"
    ],
    "answer": 0,
    "why": "File も TcpStream も ZlibDecoder も Read。トレイトのおかげで同じ書き方で読める。"
   }
  ]
 },
 {
  "id": 243,
  "handson": true,
  "project": "git",
  "projectName": "Git を作る",
  "stage": 3,
  "stages": 5,
  "title": "hash-object でオブジェクトを書く",
  "goal": "SHA-1 と内容アドレス",
  "points": [
   "ヘッダ <code>blob &lt;サイズ&gt;\\0</code> と中身をつなげたものの <b>SHA-1</b> がハッシュ（オブジェクトの名前）になる。",
   "中身が同じなら必ず同じハッシュ → 同じファイルは1回しか保存されない（<b>内容アドレス</b>）。",
   "ハッシュは 20 バイト。表示や保存先には 16 進の 40 文字に変換する。",
   "zlib で圧縮して保存する。ここで作ったハッシュは本物の <code>git hash-object</code> と一致する。"
  ],
  "code": "+// オブジェクトを書く: ヘッダを付けて SHA-1 → zlib で圧縮して保存\n+fn write_object(kind: &str, content: &[u8]) -> std::io::Result<String> {\n+    let mut data = format!(\"{kind} {}\\0\", content.len()).into_bytes();\n+    data.extend_from_slice(content);\n+    let hash = to_hex(&Sha1::digest(&data));\n+\n+    let path = object_path(&hash);\n+    fs::create_dir_all(Path::new(&path).parent().unwrap())?;\n+    let mut enc = ZlibEncoder::new(Vec::new(), Compression::default());\n+    enc.write_all(&data)?;\n+    fs::write(&path, enc.finish()?)?;\n+    Ok(hash)\n+}\n\n+// バイト列 → \"a1b2...\" の16進文字列\n+fn to_hex(bytes: &[u8]) -> String {\n+    bytes.iter().map(|b| format!(\"{b:02x}\")).collect()\n+}",
  "play": false,
  "quiz": [
   {
    "q": "中身がまったく同じファイルを2つ hash-object すると？",
    "choices": [
     "同じハッシュになり、保存されるオブジェクトは1つ",
     "別々のハッシュになる",
     "2つ目はエラー",
     "ファイル名でハッシュが変わる"
    ],
    "answer": 0,
    "why": "ハッシュは中身（とヘッダ）だけから計算される。ファイル名は tree の側に入る。"
   },
   {
    "q": "SHA-1 を計算する対象は？",
    "choices": [
     "\"blob 12\\0\" というヘッダを含めた全体",
     "中身だけ",
     "ファイル名と中身",
     "圧縮後のデータ"
    ],
    "answer": 0,
    "why": "だから <code>sha1sum a.txt</code> とは違う値になる。"
   },
   {
    "q": "<code>format!(\"{b:02x}\")</code> は？",
    "choices": [
     "2桁の16進数（足りなければ0で埋める）",
     "2進数",
     "小数点以下2桁",
     "2文字の文字列"
    ],
    "answer": 0,
    "why": "5 は \"05\"、255 は \"ff\"。"
   }
  ]
 },
 {
  "id": 244,
  "handson": true,
  "project": "git",
  "projectName": "Git を作る",
  "stage": 4,
  "stages": 5,
  "title": "ls-tree でディレクトリを読む",
  "goal": "バイナリ形式をスライスで解析する",
  "points": [
   "<b>tree</b> はディレクトリを表すオブジェクト。中身は <code>モード 名前\\0</code> + <b>20バイトの生のハッシュ</b> のくり返し。",
   "モード <code>100644</code> は普通のファイル、<code>40000</code> はディレクトリ（中身は別の tree）。",
   "<code>rest = &amp;rest[nul + 21..]</code> のように、スライスを前に進めながら読む。コピーは起きない。",
   "このハッシュはテキストではなく生のバイト列なので、表示するときに16進に変換する。"
  ],
  "code": "+// tree の中身: \"モード 名前\\0\" + 20バイトのハッシュ、のくり返し\n+fn parse_tree(content: &[u8]) -> Vec<(String, String, String)> {\n+    let mut entries = Vec::new();\n+    let mut rest = content;\n+    while !rest.is_empty() {\n+        let nul = rest.iter().position(|&b| b == 0).unwrap();\n+        let head = String::from_utf8_lossy(&rest[..nul]).to_string();\n+        let (mode, name) = head.split_once(' ').unwrap();\n+        let hash = to_hex(&rest[nul + 1..nul + 21]);\n+        entries.push((mode.to_string(), name.to_string(), hash));\n+        rest = &rest[nul + 21..];\n+    }\n+    entries\n+}",
  "play": false,
  "quiz": [
   {
    "q": "tree の中のハッシュは何バイト？",
    "choices": [
     "20 バイト（16進にすると40文字）",
     "40 バイト",
     "32 バイト",
     "可変長"
    ],
    "answer": 0,
    "why": "SHA-1 は 160 ビット = 20 バイト。"
   },
   {
    "q": "モード <code>40000</code> のエントリは？",
    "choices": [
     "ディレクトリ（そのハッシュは別の tree を指す）",
     "実行ファイル",
     "シンボリックリンク",
     "削除されたファイル"
    ],
    "answer": 0,
    "why": "100755 は実行可能ファイル、120000 はシンボリックリンク。"
   },
   {
    "q": "<code>rest = &amp;rest[nul + 21..];</code> は何をしている？",
    "choices": [
     "コピーせずに、残りの部分を指すようにスライスを進める",
     "配列を切り詰めて削除する",
     "21 バイトをコピーする",
     "新しい Vec を作る"
    ],
    "answer": 0,
    "why": "スライスは「元のデータのどこからどこまで」を指すだけ。"
   }
  ]
 },
 {
  "id": 245,
  "handson": true,
  "project": "git",
  "projectName": "Git を作る",
  "stage": 5,
  "stages": 5,
  "title": "write-tree と全体",
  "goal": "再帰でディレクトリを保存する",
  "points": [
   "作業フォルダを再帰的にたどり、ファイルは blob、フォルダは <code>write_tree</code> 自身を呼んで tree にする。",
   "エントリを名前順に並べるので、同じ中身なら必ず同じハッシュになる（このアプリの検証で、本物の <code>git write-tree</code> と同じハッシュになることを確認済み。ただし Git はフォルダ名を「名前 + /」として並べるので、まれに順序が変わる）。",
   "ファイルを1つ変えると、その blob → 親の tree → … → ルートの tree までハッシュが全部変わる。変更検出が一瞬でできる理由。",
   "発展：commit-tree（tree + 親コミット + 作者 + メッセージ）、clone（smart HTTP と packfile）。CodeCrafters の Git チャレンジは clone まで作る。"
  ],
  "code": "+// ディレクトリを再帰的に tree オブジェクトにする\n+fn write_tree(dir: &Path) -> std::io::Result<String> {\n+    let mut entries: Vec<_> = fs::read_dir(dir)?.collect::<Result<_, _>>()?;\n+    entries.sort_by_key(|e| e.file_name());\n+\n+    let mut content = Vec::new();\n+    for e in entries {\n+        let name = e.file_name().to_string_lossy().to_string();\n+        if name == \".git\" {\n+            continue;\n+        }\n+        let path = e.path();\n+        let (mode, hash) = if path.is_dir() {\n+            (\"40000\", write_tree(&path)?)\n+        } else {\n+            (\"100644\", write_object(\"blob\", &fs::read(&path)?)?)\n+        };\n+        content.extend_from_slice(format!(\"{mode} {name}\\0\").as_bytes());\n+        content.extend_from_slice(&hex_to_bytes(&hash));\n+    }\n+    write_object(\"tree\", &content)\n+}",
  "play": false,
  "quiz": [
   {
    "q": "サブフォルダの中のファイルを1つ書き換えると、ハッシュが変わるのは？",
    "choices": [
     "そのファイルの blob と、それを含む tree からルートの tree まで全部",
     "そのファイルの blob だけ",
     "ルートの tree だけ",
     "何も変わらない"
    ],
    "answer": 0,
    "why": "親の tree は子のハッシュを中身に含むので、変更が上へ伝わる（マークルツリー）。"
   },
   {
    "q": "エントリを名前順に並べる理由は？",
    "choices": [
     "同じ中身なら、読み込んだ順番に関係なく同じ tree ハッシュにするため",
     "見やすくするため",
     "速くするため",
     "Git の画面表示のため"
    ],
    "answer": 0,
    "why": "read_dir の順番は OS 次第。並べないと同じフォルダでもハッシュが変わってしまう。"
   },
   {
    "q": "<code>.collect::&lt;Result&lt;_, _&gt;&gt;()?</code> は何をしている？",
    "choices": [
     "Result のイテレータを、全部 Ok なら Vec に、1つでも Err ならそのエラーにまとめる",
     "エラーを無視して集める",
     "最初の要素だけ取る",
     "Result を Option に変換する"
    ],
    "answer": 0,
    "why": "collect は「Result の集まり」を「集まりの Result」に裏返せる。"
   }
  ],
  "full": "mygit"
 }
]));
