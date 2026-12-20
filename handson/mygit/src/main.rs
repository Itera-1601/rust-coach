use flate2::read::ZlibDecoder;
use flate2::write::ZlibEncoder;
use flate2::Compression;
use sha1::{Digest, Sha1};
use std::fs;
use std::io::{Read, Write};
use std::path::Path;

// ハッシュの先頭2文字がディレクトリ、残りがファイル名
fn object_path(hash: &str) -> String {
    format!(".git/objects/{}/{}", &hash[..2], &hash[2..])
}

// オブジェクトを読む: zlib を展開 → "種類 サイズ\0中身"
fn read_object(hash: &str) -> std::io::Result<(String, Vec<u8>)> {
    let compressed = fs::read(object_path(hash))?;
    let mut data = Vec::new();
    ZlibDecoder::new(&compressed[..]).read_to_end(&mut data)?;
    let nul = data.iter().position(|&b| b == 0).unwrap();
    let header = String::from_utf8_lossy(&data[..nul]).to_string();
    let kind = header.split(' ').next().unwrap().to_string();
    Ok((kind, data[nul + 1..].to_vec()))
}

// オブジェクトを書く: ヘッダを付けて SHA-1 → zlib で圧縮して保存
fn write_object(kind: &str, content: &[u8]) -> std::io::Result<String> {
    let mut data = format!("{kind} {}\0", content.len()).into_bytes();
    data.extend_from_slice(content);
    let hash = to_hex(&Sha1::digest(&data));

    let path = object_path(&hash);
    fs::create_dir_all(Path::new(&path).parent().unwrap())?;
    let mut enc = ZlibEncoder::new(Vec::new(), Compression::default());
    enc.write_all(&data)?;
    fs::write(&path, enc.finish()?)?;
    Ok(hash)
}

// tree の中身: "モード 名前\0" + 20バイトのハッシュ、のくり返し
fn parse_tree(content: &[u8]) -> Vec<(String, String, String)> {
    let mut entries = Vec::new();
    let mut rest = content;
    while !rest.is_empty() {
        let nul = rest.iter().position(|&b| b == 0).unwrap();
        let head = String::from_utf8_lossy(&rest[..nul]).to_string();
        let (mode, name) = head.split_once(' ').unwrap();
        let hash = to_hex(&rest[nul + 1..nul + 21]);
        entries.push((mode.to_string(), name.to_string(), hash));
        rest = &rest[nul + 21..];
    }
    entries
}

// バイト列 → "a1b2..." の16進文字列
fn to_hex(bytes: &[u8]) -> String {
    bytes.iter().map(|b| format!("{b:02x}")).collect()
}

fn hex_to_bytes(hex: &str) -> Vec<u8> {
    (0..hex.len())
        .step_by(2)
        .map(|i| u8::from_str_radix(&hex[i..i + 2], 16).unwrap())
        .collect()
}

// ディレクトリを再帰的に tree オブジェクトにする
fn write_tree(dir: &Path) -> std::io::Result<String> {
    let mut entries: Vec<_> = fs::read_dir(dir)?.collect::<Result<_, _>>()?;
    entries.sort_by_key(|e| e.file_name());

    let mut content = Vec::new();
    for e in entries {
        let name = e.file_name().to_string_lossy().to_string();
        if name == ".git" {
            continue;
        }
        let path = e.path();
        let (mode, hash) = if path.is_dir() {
            ("40000", write_tree(&path)?)
        } else {
            ("100644", write_object("blob", &fs::read(&path)?)?)
        };
        content.extend_from_slice(format!("{mode} {name}\0").as_bytes());
        content.extend_from_slice(&hex_to_bytes(&hash));
    }
    write_object("tree", &content)
}

fn main() -> std::io::Result<()> {
    let args: Vec<String> = std::env::args().collect();
    match args.get(1).map(String::as_str) {
        Some("init") => {
            fs::create_dir_all(".git/objects")?;
            fs::create_dir_all(".git/refs")?;
            fs::write(".git/HEAD", "ref: refs/heads/main\n")?;
            println!("Initialized git directory");
        }
        // mygit cat-file -p <hash>
        Some("cat-file") => {
            let (_, content) = read_object(&args[3])?;
            std::io::stdout().write_all(&content)?;
        }
        // mygit hash-object -w <file>
        Some("hash-object") => {
            let hash = write_object("blob", &fs::read(&args[3])?)?;
            println!("{hash}");
        }
        // mygit ls-tree --name-only <hash>
        Some("ls-tree") => {
            let (_, content) = read_object(&args[3])?;
            for (_, name, _) in parse_tree(&content) {
                println!("{name}");
            }
        }
        Some("write-tree") => println!("{}", write_tree(Path::new("."))?),
        _ => eprintln!("unknown command"),
    }
    Ok(())
}
