use std::env;
use std::io::{self, Read};
use std::process;

// パターンの部品（1文字ぶんの条件）
#[derive(Debug)]
enum Atom {
    Char(char),             // a
    Digit,                  // \d
    Word,                   // \w
    Any,                    // .
    Class(Vec<char>, bool), // [abc] / [^abc]（bool は否定）
}

// 何回くり返すか
#[derive(Debug)]
enum Quant {
    One,       // ちょうど1回
    OneOrMore, // +
    ZeroOrOne, // ?
}

#[derive(Debug)]
struct Token {
    atom: Atom,
    quant: Quant,
}

struct Pattern {
    start: bool, // ^ で始まる
    end: bool,   // $ で終わる
    tokens: Vec<Token>,
}

fn parse(p: &str) -> Pattern {
    let mut chars: Vec<char> = p.chars().collect();
    let start = chars.first() == Some(&'^');
    if start {
        chars.remove(0);
    }
    let end = chars.last() == Some(&'$');
    if end {
        chars.pop();
    }

    let mut tokens = Vec::new();
    let mut i = 0;
    while i < chars.len() {
        let atom = match chars[i] {
            '\\' => {
                i += 1;
                match chars.get(i) {
                    Some('d') => Atom::Digit,
                    Some('w') => Atom::Word,
                    Some(&c) => Atom::Char(c),
                    None => Atom::Char('\\'),
                }
            }
            '[' => {
                let close = chars[i..]
                    .iter()
                    .position(|&c| c == ']')
                    .map(|n| i + n)
                    .expect("] がありません");
                let mut set = chars[i + 1..close].to_vec();
                let neg = set.first() == Some(&'^');
                if neg {
                    set.remove(0);
                }
                i = close;
                Atom::Class(set, neg)
            }
            '.' => Atom::Any,
            c => Atom::Char(c),
        };
        i += 1;
        let quant = match chars.get(i) {
            Some('+') => {
                i += 1;
                Quant::OneOrMore
            }
            Some('?') => {
                i += 1;
                Quant::ZeroOrOne
            }
            _ => Quant::One,
        };
        tokens.push(Token { atom, quant });
    }
    Pattern { start, end, tokens }
}

fn matches_atom(atom: &Atom, c: char) -> bool {
    match atom {
        Atom::Char(x) => *x == c,
        Atom::Digit => c.is_ascii_digit(),
        Atom::Word => c.is_ascii_alphanumeric() || c == '_',
        Atom::Any => true,
        Atom::Class(set, neg) => set.contains(&c) != *neg,
    }
}

// tokens をテキストの「先頭から」当てはめる（再帰）
fn match_here(tokens: &[Token], text: &[char], end: bool) -> bool {
    let Some((tok, rest)) = tokens.split_first() else {
        // パターンを使い切った。$ があればテキストも終わっている必要がある
        return !end || text.is_empty();
    };
    let first_ok = matches!(text.first(), Some(&c) if matches_atom(&tok.atom, c));
    match tok.quant {
        Quant::One => first_ok && match_here(rest, &text[1..], end),
        Quant::ZeroOrOne => {
            (first_ok && match_here(rest, &text[1..], end)) || match_here(rest, text, end)
        }
        Quant::OneOrMore => {
            let mut n = 0;
            while n < text.len() && matches_atom(&tok.atom, text[n]) {
                n += 1;
            }
            // 取れるだけ取ってから、1文字ずつ戻して試す（バックトラック）
            (1..=n).rev().any(|k| match_here(rest, &text[k..], end))
        }
    }
}

fn is_match(pattern: &Pattern, input: &str) -> bool {
    let text: Vec<char> = input.chars().collect();
    if pattern.start {
        return match_here(&pattern.tokens, &text, pattern.end);
    }
    // ^ がなければ、どの位置から始めてもよい
    (0..=text.len()).any(|i| match_here(&pattern.tokens, &text[i..], pattern.end))
}

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.len() < 3 || args[1] != "-E" {
        eprintln!("使い方: mygrep -E <パターン>");
        process::exit(2);
    }
    let pattern = parse(&args[2]);

    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let input = input.trim_end_matches('\n');

    if is_match(&pattern, input) {
        process::exit(0); // 見つかった
    } else {
        process::exit(1); // 見つからない
    }
}
