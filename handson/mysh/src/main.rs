use std::env;
use std::io::{self, Write};
use std::path::{Path, PathBuf};
use std::process::Command;

const BUILTINS: [&str; 5] = ["exit", "echo", "type", "pwd", "cd"];

// PATH の各ディレクトリから、name という実行ファイルを探す
fn find_in_path(name: &str) -> Option<PathBuf> {
    let path = env::var("PATH").ok()?;
    env::split_paths(&path)
        .map(|dir| dir.join(name))
        .find(|p| p.is_file())
}

fn main() {
    loop {
        print!("$ ");
        io::stdout().flush().unwrap();

        let mut line = String::new();
        if io::stdin().read_line(&mut line).unwrap() == 0 {
            break; // Ctrl-D（入力の終わり）
        }
        let parts: Vec<&str> = line.split_whitespace().collect();
        let Some((&cmd, args)) = parts.split_first() else {
            continue; // 空行
        };

        match cmd {
            "exit" => {
                let code = args.first().and_then(|s| s.parse().ok()).unwrap_or(0);
                std::process::exit(code);
            }
            "echo" => println!("{}", args.join(" ")),
            "type" => {
                for &name in args {
                    if BUILTINS.contains(&name) {
                        println!("{name} is a shell builtin");
                    } else if let Some(p) = find_in_path(name) {
                        println!("{name} is {}", p.display());
                    } else {
                        println!("{name}: not found");
                    }
                }
            }
            "pwd" => println!("{}", env::current_dir().unwrap().display()),
            "cd" => {
                let home = env::var("HOME").unwrap_or_default();
                let target = match args.first() {
                    None => home,
                    Some(dir) => match dir.strip_prefix('~') {
                        Some(rest) => format!("{home}{rest}"),
                        None => dir.to_string(),
                    },
                };
                if env::set_current_dir(Path::new(&target)).is_err() {
                    println!("cd: {target}: No such file or directory");
                }
            }
            _ => match find_in_path(cmd) {
                Some(_) => {
                    // 子プロセスを起動して、終わるまで待つ
                    if let Err(e) = Command::new(cmd).args(args).status() {
                        println!("{cmd}: {e}");
                    }
                }
                None => println!("{cmd}: command not found"),
            },
        }
    }
}
