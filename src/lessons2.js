// Rust 10分 — レッスン22〜36（CLI・Webサーバー編）
// play:false はPlaygroundで実行できない（引数・ファイル・サーバー・外部DBが要る）レッスン
LESSONS.push(
{
  id: 22, title: "モジュールとcrate", goal: "コードを分割し、外部ライブラリを使う",
  points: [
    "<b>crate</b> = パッケージ（npm パッケージ / gem / Go module に相当）。",
    "外部crateは <code>Cargo.toml</code> の <code>[dependencies]</code> に書く（<code>cargo add clap</code> で自動追記）。",
    "<code>mod</code> でモジュールを作る。中身は<b>デフォルト非公開</b>で、<code>pub</code> で公開。",
    "<code>use</code> で長いパスを短くする。別ファイル <code>src/utils.rs</code> は <code>mod utils;</code> で読み込む。"
  ],
  code: `mod math {
    pub fn add(a: i32, b: i32) -> i32 { a + b }
    fn secret() -> i32 { 42 } // 非公開

    pub mod geo {
        pub fn square(x: i32) -> i32 { x * x }
    }
}

use math::geo::square;

fn main() {
    println!("{}", math::add(1, 2));
    println!("{}", square(4));
}`,
  compare: [["TS", "<code>export</code> / <code>import</code>（ファイル＝モジュール）"],
            ["Ruby", "<code>module</code> と <code>require</code>。メソッドはデフォルト公開"],
            ["Go", "大文字始まりで公開、package 単位。Rustは <code>pub</code> で明示"]],
  quiz: [
    { q: "main から <code>math::secret()</code> を呼ぶと？",
      choices: ["コンパイルエラー（非公開）", "42 が返る", "実行時にpanic", "警告だけ"],
      answer: 0, why: "<code>pub</code> がないものはモジュールの外から見えない。" },
    { q: "外部crate（例：clap）を使うには？",
      choices: ["Cargo.toml の [dependencies] に追加する", "use clap; と書くだけで自動で入る", "npm install clap", "main.rs に URL を書く"],
      answer: 0, why: "<code>cargo add clap</code> で Cargo.toml に追記され、次のビルドでダウンロードされる。" },
    { q: "<code>src/utils.rs</code> を main.rs から使うには？",
      choices: ["mod utils;", "import \"./utils\"", "require \"utils\"", "include!(utils)"],
      answer: 0, why: "<code>mod utils;</code> でファイルがモジュールとして読み込まれる。その後 <code>utils::foo()</code> で呼ぶ。" }
  ]
},
{
  id: 23, title: "コマンドライン引数", goal: "std::env::args と clap で引数を受け取る",
  points: [
    "標準では <code>std::env::args()</code>。<code>[0]</code> はプログラム名。",
    "実用では <b>clap</b> crate。構造体に <code>#[derive(Parser)]</code> を付けるだけで解析される。",
    "<code>#[arg(short, long)]</code> で <code>-c</code> / <code>--count</code> のようなオプションになる。",
    "必須引数が足りないと、clap が自動で使い方（usage）を表示して終了する。<code>--help</code> も自動生成。"
  ],
  code: `use clap::Parser;

/// あいさつするCLI
#[derive(Parser)]
struct Args {
    /// 名前
    name: String,
    /// 回数
    #[arg(short, long, default_value_t = 1)]
    count: u32,
}

fn main() {
    let args = Args::parse();
    for _ in 0..args.count {
        println!("Hello, {}!", args.name);
    }
}`,
  play: false,
  compare: [["TS", "<code>process.argv</code>（[0] は node）、ライブラリは commander"],
            ["Ruby", "<code>ARGV</code>（プログラム名を含まない）、OptionParser / Thor"],
            ["Go", "<code>os.Args</code>、標準の flag、cobra"]],
  quiz: [
    { q: "<code>cargo run -- Yu</code> と実行。<code>env::args().collect::&lt;Vec&lt;String&gt;&gt;()</code> の <code>[1]</code> は？",
      choices: ["\"Yu\"", "プログラムのパス", "\"--\"", "\"run\""],
      answer: 0, why: "<code>--</code> 以降がプログラムへの引数。[0] はプログラム自身のパス。" },
    { q: "上のコードを <code>hello Yu -c 2</code> で実行すると？",
      choices: ["Hello, Yu! が2回", "Hello, Yu! が1回", "エラー（-c は未定義）", "Hello, 2! が1回"],
      answer: 0, why: "<code>#[arg(short, long)]</code> で <code>-c</code> と <code>--count</code> の両方が使える。" },
    { q: "引数なしで <code>hello</code> だけ実行すると？",
      choices: ["clap がエラーと使い方を表示して終了", "Hello, ! と表示", "panic してスタックトレース", "コンパイルエラー"],
      answer: 0, why: "name は必須（Option ではない）なので、clap が親切なメッセージを出して終了コード2で止まる。" }
  ]
},
{
  id: 24, title: "ファイルの読み書き", goal: "std::fs と BufReader",
  points: [
    "全部読む：<code>fs::read_to_string(path)</code>。戻り値は <code>io::Result&lt;String&gt;</code>。",
    "書く：<code>fs::write(path, 中身)</code>。",
    "大きいファイルは <code>BufReader::new(file).lines()</code> で1行ずつ。",
    "<code>main</code> を <code>-&gt; io::Result&lt;()&gt;</code> にすると <code>?</code> が使える。"
  ],
  code: `use std::fs;
use std::io::{self, BufRead, BufReader};

fn main() -> io::Result<()> {
    fs::write("memo.txt", "a\\nb\\nc\\n")?;

    let all = fs::read_to_string("memo.txt")?;
    println!("{} 行", all.lines().count());

    let f = fs::File::open("memo.txt")?;
    for (i, line) in BufReader::new(f).lines().enumerate() {
        println!("{}: {}", i + 1, line?);
    }
    Ok(())
}`,
  play: false,
  compare: [["TS", "<code>fs.readFileSync</code> / <code>readline</code>"],
            ["Ruby", "<code>File.read</code> / <code>File.foreach</code>"],
            ["Go", "<code>os.ReadFile</code> / <code>bufio.Scanner</code>"]],
  quiz: [
    { q: "<code>fs::read_to_string(\"a.txt\")</code> の戻り値の型は？",
      choices: ["io::Result<String>", "String", "Option<String>", "&str"],
      answer: 0, why: "ファイルがない・権限がないなど失敗しうるので Result。" },
    { q: "出力は？", code: `fs::write("m.txt", "x\\ny\\n")?;\nlet n = fs::read_to_string("m.txt")?.lines().count();\nprintln!("{n}");`,
      choices: ["2", "3", "4", "コンパイルエラー"],
      answer: 0, why: "<code>lines()</code> は末尾の改行で空行を作らない。" },
    { q: "数GBのログを1行ずつ処理するのに向いているのは？",
      choices: ["BufReader::new(file).lines()", "fs::read_to_string して split", "fs::read してバイト列で処理", "include_str!"],
      answer: 0, why: "全体をメモリに載せずにバッファ付きで少しずつ読む。" }
  ]
},
{
  id: 25, title: "serde で JSON", goal: "構造体 ⇔ JSON の変換",
  points: [
    "<b>serde</b> はRustの定番シリアライズcrate。<code>serde_json</code> と組み合わせる。",
    "<code>#[derive(Serialize, Deserialize)]</code> を付けるだけ。",
    "<code>to_string(&値)</code> で JSON 文字列、<code>from_str::&lt;型&gt;(&s)</code> で構造体に。",
    "足りないフィールドがあるとエラー。省略可にするなら <code>Option&lt;T&gt;</code> か <code>#[serde(default)]</code>。"
  ],
  code: `use serde::{Deserialize, Serialize};

#[derive(Serialize, Deserialize, Debug)]
struct Todo {
    id: u32,
    title: String,
    done: bool,
}

fn main() -> Result<(), serde_json::Error> {
    let t = Todo { id: 1, title: "Rust".into(), done: false };
    println!("{}", serde_json::to_string(&t)?);

    let s = r#"{"id":2,"title":"Go","done":true}"#;
    let back: Todo = serde_json::from_str(s)?;
    println!("{:?}", back);
    Ok(())
}`,
  compare: [["TS", "<code>JSON.parse</code> は型チェックなし（zod などで別途検証）"],
            ["Ruby", "<code>to_json</code> / <code>JSON.parse</code>（Hash になる）"],
            ["Go", "<code>json.Marshal</code> + <code>`json:\"id\"`</code> タグ。Rustは型が合わなければ<b>読み込み時にエラー</b>"]],
  quiz: [
    { q: "<code>serde_json::to_string(&t)</code> の結果は？（id:1, title:\"Rust\", done:false）",
      choices: ["{\"id\":1,\"title\":\"Rust\",\"done\":false}", "Todo { id: 1, title: \"Rust\", done: false }", "{id:1,title:Rust,done:false}", "[1,\"Rust\",false]"],
      answer: 0, why: "フィールド名がそのままキーになる。<code>{:?}</code> の Debug 表示とは別物。" },
    { q: "<code>{\"id\":2,\"title\":\"Go\"}</code> を Todo に from_str すると？",
      choices: ["Err（missing field `done`）", "done が false で埋まる", "panic", "done が None になる"],
      answer: 0, why: "bool は省略不可。<code>#[serde(default)]</code> を付ければ false で埋まる。" },
    { q: "Rustの <code>user_name</code> を JSON では <code>userName</code> にしたい。構造体に付けるのは？",
      choices: ["#[serde(rename_all = \"camelCase\")]", "#[derive(CamelCase)]", "#[json(camel)]", "フィールド名を userName に変える以外ない"],
      answer: 0, why: "Rustはスネークケースのまま、JSONだけ camelCase にできる。" }
  ]
},
{
  id: 26, title: "エラー設計", goal: "anyhow と thiserror の使い分け",
  points: [
    "<b>アプリ（CLI・サーバー）</b>は <code>anyhow</code>：<code>anyhow::Result&lt;T&gt;</code> にすれば、どんなエラーも <code>?</code> で返せる。",
    "<code>.context(\"説明\")</code> でエラーに文脈を足せる。<code>{e:#}</code> で原因まで連結して表示。",
    "<b>ライブラリ</b>は <code>thiserror</code> で独自のエラー enum を作る（呼び出し側が match できるように）。",
    "<code>#[from]</code> を付けると、元のエラーから <code>?</code> で自動変換される。"
  ],
  code: `use anyhow::{Context, Result};
use std::fs;

fn load(path: &str) -> Result<u32> {
    let s = fs::read_to_string(path)
        .with_context(|| format!("{path} を読めません"))?;
    let n: u32 = s.trim().parse().context("数値ではありません")?;
    Ok(n)
}

fn main() {
    match load("count.txt") {
        Ok(n) => println!("{n}"),
        Err(e) => println!("エラー: {e:#}"),
    }
}`,
  compare: [["TS", "<code>class NotFound extends Error</code>"],
            ["Ruby", "<code>class NotFound &lt; StandardError</code>"],
            ["Go", "<code>fmt.Errorf(\"読めません: %w\", err)</code> ≒ <code>.context()</code>、<code>errors.Is</code> ≒ match"]],
  quiz: [
    { q: "anyhow と thiserror の使い分けは？",
      choices: ["アプリは anyhow、ライブラリは thiserror", "アプリは thiserror、ライブラリは anyhow", "どちらか片方だけ使う決まり", "非同期なら anyhow"],
      answer: 0, why: "アプリは「表示して終わり」が多いので楽な anyhow。ライブラリは利用者が種類で分岐できる型が必要。" },
    { q: "<code>AppError::NotFound(\"a.txt\".into()).to_string()</code> は？", code: `#[derive(thiserror::Error, Debug)]\nenum AppError {\n    #[error("見つかりません: {0}")]\n    NotFound(String),\n    #[error("IOエラー")]\n    Io(#[from] std::io::Error),\n}`,
      choices: ["見つかりません: a.txt", "NotFound(\"a.txt\")", "IOエラー", "AppError"],
      answer: 0, why: "<code>#[error(...)]</code> が Display の実装になる。<code>{0}</code> は1番目のフィールド。" },
    { q: "上の <code>#[from]</code> の効果は？",
      choices: ["io::Error を ? で自動的に AppError::Io に変換できる", "エラーを無視する", "エラーをログに出す", "panic に変える"],
      answer: 0, why: "From トレイトが実装され、Result<_, AppError> を返す関数で io の <code>?</code> がそのまま使える。" }
  ]
},
{
  id: 27, title: "テスト", goal: "cargo test でテストを書く",
  points: [
    "<code>#[test]</code> を付けた関数がテスト。<code>cargo test</code> で全部実行。",
    "テストは同じファイルの <code>#[cfg(test)] mod tests</code> に書くのが慣習。",
    "<code>use super::*;</code> で親モジュール（非公開関数も）を使える。",
    "<code>assert_eq!(左, 右)</code>、panic を期待するなら <code>#[should_panic]</code>。"
  ],
  code: `pub fn add(a: i32, b: i32) -> i32 {
    a + b
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn adds() {
        assert_eq!(add(2, 3), 5);
    }

    #[test]
    #[should_panic]
    fn out_of_range() {
        let v: Vec<i32> = vec![];
        let _ = v[0];
    }
}

fn main() {}`,
  play: false,
  compare: [["TS", "Jest / Vitest：<code>expect(add(2, 3)).toBe(5)</code>"],
            ["Ruby", "RSpec / minitest（別ファイル）"],
            ["Go", "<code>func TestAdd(t *testing.T)</code> を <code>_test.go</code> に。Rustは<b>同じファイル</b>に書くのが普通"]],
  quiz: [
    { q: "<code>cargo test</code> で実行されるのは？",
      choices: ["#[test] が付いた関数", "test で始まる名前の関数すべて", "tests フォルダの main 関数", "pub な関数すべて"],
      answer: 0, why: "名前ではなく属性で判定する（Goは名前で判定）。" },
    { q: "<code>#[cfg(test)]</code> の意味は？",
      choices: ["テストのときだけコンパイルされる", "テストをスキップする", "テストを並列実行する", "本番でもテストを実行する"],
      answer: 0, why: "通常のビルドにはテストコードが含まれない。" },
    { q: "<code>assert_eq!(add(2, 2), 5);</code> を実行すると？",
      choices: ["テスト失敗。left: 4, right: 5 と表示", "テスト成功", "コンパイルエラー", "警告だけ"],
      answer: 0, why: "失敗時は左右の値が表示されるので原因がわかりやすい。" }
  ]
},
{
  id: 28, title: "総まとめ：TODO CLI", goal: "clap + serde + anyhow を1本で読む",
  points: [
    "サブコマンドは <code>#[derive(Subcommand)]</code> の enum で表す（<code>todo add</code> / <code>done</code> / <code>list</code>）。",
    "データは <code>todos.json</code> に serde で保存。ファイルがなければ空から始める。",
    "Option にも <code>.context()</code> が使え、None をエラーに変えられる（anyhow）。",
    "<code>iter_mut()</code> で見つけた要素を直接書き換える。"
  ],
  code: `use anyhow::{Context, Result};
use clap::{Parser, Subcommand};
use serde::{Deserialize, Serialize};
use std::fs;

#[derive(Serialize, Deserialize)]
struct Todo { id: u32, title: String, done: bool }

#[derive(Parser)]
struct Cli {
    #[command(subcommand)]
    cmd: Cmd,
}

#[derive(Subcommand)]
enum Cmd {
    Add { title: String },
    Done { id: u32 },
    List,
}

const PATH: &str = "todos.json";

fn load() -> Result<Vec<Todo>> {
    match fs::read_to_string(PATH) {
        Ok(s) => Ok(serde_json::from_str(&s)?),
        Err(_) => Ok(Vec::new()),
    }
}

fn save(todos: &[Todo]) -> Result<()> {
    let s = serde_json::to_string_pretty(todos)?;
    fs::write(PATH, s).context("保存に失敗")
}

fn main() -> Result<()> {
    let cli = Cli::parse();
    let mut todos = load()?;
    match cli.cmd {
        Cmd::Add { title } => {
            let id = todos.iter().map(|t| t.id).max().unwrap_or(0) + 1;
            todos.push(Todo { id, title, done: false });
        }
        Cmd::Done { id } => {
            let t = todos.iter_mut().find(|t| t.id == id)
                .context("そのIDはありません")?;
            t.done = true;
        }
        Cmd::List => {
            for t in &todos {
                let mark = if t.done { "x" } else { " " };
                println!("[{mark}] {} {}", t.id, t.title);
            }
        }
    }
    save(&todos)
}`,
  play: false,
  quiz: [
    { q: "todos.json がない状態で <code>todo add 牛乳</code> を実行。付く id は？",
      choices: ["1", "0", "エラーになる", "None"],
      answer: 0, why: "空なので max() は None → unwrap_or(0) で 0 → +1 で 1。" },
    { q: "<code>todo done 99</code>（存在しないID）を実行すると？",
      choices: ["「そのIDはありません」エラーで終了", "何も起きず正常終了", "panic", "id 99 が作られる"],
      answer: 0, why: "find が None → context で Err に変わり、<code>?</code> で main から返る。main が Err を返すとメッセージ表示＋終了コード1。" },
    { q: "Done の処理で <code>iter()</code> ではなく <code>iter_mut()</code> を使う理由は？",
      choices: ["見つけた要素の done を書き換えるため", "速いから", "所有権を取り出すため", "並列に処理するため"],
      answer: 0, why: "<code>iter()</code> は &Todo（読み取り専用）、<code>iter_mut()</code> は &mut Todo を返す。" }
  ]
},
{
  id: 29, title: "Box / Rc / Arc", goal: "スマートポインタで所有の形を変える",
  points: [
    "<code>Box&lt;T&gt;</code>：値をヒープに置く。所有者は1人。再帰的な型や <code>Box&lt;dyn Trait&gt;</code> に使う。",
    "<code>Rc&lt;T&gt;</code>：参照カウントで<b>複数の所有者</b>。<code>Rc::clone</code> はカウント+1だけで軽い。",
    "<code>Arc&lt;T&gt;</code>：Rc のスレッド安全版（Atomic）。Webサーバーで多用。",
    "Rc / Arc の中身はデフォルト不変。変えたいなら Mutex などと組み合わせる（次回）。"
  ],
  code: `use std::rc::Rc;

#[derive(Debug)]
enum List {
    Node(i32, Box<List>),
    Nil,
}

fn main() {
    let l = List::Node(1, Box::new(List::Node(2, Box::new(List::Nil))));
    println!("{:?}", l);

    let a = Rc::new(String::from("shared"));
    let b = Rc::clone(&a);
    println!("{} {}", b, Rc::strong_count(&a));
}`,
  compare: [["TS / Ruby / Go", "GCがあるので、すべてのオブジェクトが最初から「Rc / Arc」のようなもの"],
            ["Go", "ポインタ <code>*T</code> は Box に近いが、複数で共有してもGCが面倒を見る"]],
  quiz: [
    { q: "最後の strong_count は？", code: `let a = Rc::new(5);\nlet b = Rc::clone(&a);\n{\n    let c = Rc::clone(&a);\n}\nprintln!("{}", Rc::strong_count(&a));`,
      choices: ["2", "3", "1", "0"],
      answer: 0, why: "c はブロックを抜けて drop され、カウントが減る。a と b の2つが残る。" },
    { q: "このコードは？", code: `enum List {\n    Node(i32, List),\n    Nil,\n}`,
      choices: ["コンパイルエラー（サイズが無限になる）", "OK", "実行時にスタックオーバーフロー", "警告だけ"],
      answer: 0, why: "List の中に List がそのまま入るとサイズが決まらない。<code>Box&lt;List&gt;</code> にすればポインタ1つ分のサイズになる。" },
    { q: "複数のスレッドで値を共有したい。使うのは？",
      choices: ["Arc", "Rc", "Box", "&mut"],
      answer: 0, why: "Rc はスレッドをまたいで送れない（Send でない）ので、使うとコンパイルエラーになる。" }
  ]
},
{
  id: 30, title: "スレッドと Mutex", goal: "安全に並行処理する",
  points: [
    "<code>thread::spawn(move || { ... })</code> でスレッドを起動。<code>join()</code> で終了を待つ。",
    "<code>move</code> でクロージャが変数の所有権をスレッドに持っていく。",
    "共有して書き換えるなら <code>Arc&lt;Mutex&lt;T&gt;&gt;</code>。<code>lock()</code> しないと中身に触れない。",
    "ロックはガードがスコープを抜けると自動で解除される。"
  ],
  code: `use std::sync::{Arc, Mutex};
use std::thread;

fn main() {
    let counter = Arc::new(Mutex::new(0));
    let mut handles = vec![];

    for _ in 0..10 {
        let c = Arc::clone(&counter);
        handles.push(thread::spawn(move || {
            *c.lock().unwrap() += 1;
        }));
    }
    for h in handles {
        h.join().unwrap();
    }
    println!("{}", *counter.lock().unwrap());
}`,
  compare: [["Go", "goroutine + <code>sync.Mutex</code>。ロックし忘れてもコンパイルは通る → Rustは<b>ロックしないと値に触れない</b>"],
            ["Ruby", "Thread + Mutex（GVLがあるのでCPU並列は限定的）"],
            ["TS", "基本シングルスレッド。並列は Worker"]],
  quiz: [
    { q: "上のコードの出力は？",
      choices: ["10", "0", "1〜10 のどれか（毎回変わる）", "コンパイルエラー"],
      answer: 0, why: "Mutex で守られているので取りこぼしがない。" },
    { q: "<code>thread::spawn(move || ...)</code> の <code>move</code> の意味は？",
      choices: ["使う変数の所有権をクロージャ（スレッド）に移す", "スレッドを別のCPUに移す", "処理を非同期にする", "値をコピーする"],
      answer: 0, why: "スレッドは呼び出し元より長生きするかもしれないので、借用ではなく所有権ごと渡す。" },
    { q: "このコードは？", code: `let v = vec![1, 2, 3];\nthread::spawn(|| {\n    println!("{:?}", v);\n});`,
      choices: ["コンパイルエラー（move が必要）", "OK", "実行時にpanic", "何も出力されない"],
      answer: 0, why: "v はスレッドより先に消えるかもしれないので、借用ではダメ。<code>move ||</code> にする。" }
  ]
},
{
  id: 31, title: "async/await と tokio", goal: "非同期処理の基本",
  points: [
    "<code>async fn</code> は <b>Future</b> を返すだけで、<code>.await</code> するまで<b>何も実行されない</b>。",
    "標準ライブラリには非同期ランタイムがない。定番は <b>tokio</b>。",
    "<code>#[tokio::main]</code> を付けると main を async にできる。",
    "並行に待つなら <code>tokio::join!</code>、バックグラウンドで走らせるなら <code>tokio::spawn</code>。"
  ],
  code: `use std::time::Duration;
use tokio::time::sleep;

async fn fetch(id: u32) -> String {
    sleep(Duration::from_millis(100 * id as u64)).await;
    format!("data{id}")
}

#[tokio::main]
async fn main() {
    let a = fetch(1).await;
    println!("{a}");

    let (b, c) = tokio::join!(fetch(2), fetch(3));
    println!("{b} {c}");
}`,
  compare: [["TS", "Promise は<b>作った瞬間に走り出す</b>。Rust の Future は await されるまで動かない。<code>Promise.all</code> ≒ <code>join!</code>"],
            ["Ruby", "Thread / Fiber、async gem"],
            ["Go", "goroutine と channel。async/await はない"]],
  quiz: [
    { q: "main の中で <code>fetch(1);</code>（await なし）と書くと？",
      choices: ["何も実行されない（未使用の Future の警告）", "裏で実行される", "コンパイルエラー", "同期的に実行される"],
      answer: 0, why: "Future は await（またはspawn）されて初めて動く。TS の Promise との大きな違い。" },
    { q: "<code>tokio::join!(fetch(2), fetch(3))</code> にかかる時間は？（fetch(n) は n×100ms 待つ）",
      choices: ["約300ms", "約500ms", "約200ms", "0ms"],
      answer: 0, why: "2つを並行に待つので、長い方（300ms）で終わる。順番に await すると500ms。" },
    { q: "Rustの非同期に tokio が必要な理由は？",
      choices: ["標準ライブラリに非同期ランタイムがないから", "async 構文が tokio の機能だから", "スレッドが使えないから", "Web専用だから"],
      answer: 0, why: "言語は async/await 構文だけを提供し、実行する仕組み（ランタイム）は選べる設計。" }
  ]
},
{
  id: 32, title: "axum で Hello World", goal: "Webサーバーとルーティング",
  points: [
    "<b>axum</b> は tokio 製の定番Webフレームワーク。",
    "ハンドラはただの <code>async fn</code>。戻り値（String や &str）がそのままレスポンスになる。",
    "<code>Router::new().route(\"/パス\", get(ハンドラ))</code> で登録。パス変数は <code>{id}</code>。",
    "引数に <code>Path(id): Path&lt;u32&gt;</code> と書くと、URLから取り出して型変換してくれる（<b>エクストラクタ</b>）。"
  ],
  code: `use axum::{extract::Path, routing::get, Router};

async fn hello() -> &'static str {
    "Hello, axum!"
}

async fn user(Path(id): Path<u32>) -> String {
    format!("user {id}")
}

#[tokio::main]
async fn main() {
    let app = Router::new()
        .route("/", get(hello))
        .route("/users/{id}", get(user));

    let listener = tokio::net::TcpListener::bind("0.0.0.0:3000")
        .await
        .unwrap();
    axum::serve(listener, app).await.unwrap();
}`,
  play: false,
  compare: [["TS", "Express：<code>app.get(\"/users/:id\", (req, res) =&gt; ...)</code>"],
            ["Ruby", "Sinatra：<code>get \"/users/:id\" do ... end</code>"],
            ["Go", "net/http：<code>mux.HandleFunc(\"GET /users/{id}\", ...)</code> — パスの書き方はGoと同じ"]],
  quiz: [
    { q: "<code>GET /users/42</code> のレスポンスは？",
      choices: ["user 42", "Hello, axum!", "404", "{\"id\":42}"],
      answer: 0, why: "Path エクストラクタが 42 を u32 として取り出す。" },
    { q: "<code>GET /users/abc</code> のレスポンスは？",
      choices: ["400 Bad Request（u32 に変換できない）", "user abc", "500", "サーバーが落ちる"],
      answer: 0, why: "変換失敗は axum が自動で 400 を返す。ハンドラは呼ばれない。" },
    { q: "<code>Path(id): Path&lt;u32&gt;</code> の書き方は何？",
      choices: ["引数の位置でパターン分解している", "型キャスト", "マクロ", "デフォルト引数"],
      answer: 0, why: "<code>let Path(id) = path;</code> と同じ分解を引数でやっている。" }
  ]
},
{
  id: 33, title: "JSON API", goal: "リクエストとレスポンスを JSON で",
  points: [
    "引数に <code>Json(body): Json&lt;型&gt;</code> でリクエストボディを受け取る（serde の Deserialize が必要）。",
    "<code>Json(値)</code> を返すと JSON レスポンス（Serialize が必要）。",
    "型が合わないボディは axum が自動で拒否する（ハンドラは呼ばれない）。",
    "<code>(StatusCode::CREATED, Json(値))</code> のようにタプルでステータスも返せる。"
  ],
  code: `use axum::{http::StatusCode, routing::post, Json, Router};
use serde::{Deserialize, Serialize};

#[derive(Deserialize)]
struct NewTodo { title: String }

#[derive(Serialize)]
struct Todo { id: u32, title: String, done: bool }

async fn create(Json(body): Json<NewTodo>) -> (StatusCode, Json<Todo>) {
    let todo = Todo { id: 1, title: body.title, done: false };
    (StatusCode::CREATED, Json(todo))
}

#[tokio::main]
async fn main() {
    let app = Router::new().route("/todos", post(create));
    let listener = tokio::net::TcpListener::bind("0.0.0.0:3000")
        .await
        .unwrap();
    axum::serve(listener, app).await.unwrap();
}`,
  play: false,
  compare: [["TS", "<code>res.status(201).json(todo)</code>。入力の検証は zod などで別途"],
            ["Ruby", "<code>render json: todo, status: :created</code>"],
            ["Go", "<code>json.NewDecoder(r.Body).Decode(&amp;t)</code> とエラー処理を手で書く"]],
  quiz: [
    { q: "<code>POST /todos</code> に <code>{\"title\":\"Rust\"}</code> を送ると？",
      choices: ["201 と {\"id\":1,\"title\":\"Rust\",\"done\":false}", "200 と {\"title\":\"Rust\"}", "201 と空のボディ", "400"],
      answer: 0, why: "タプルの StatusCode::CREATED が 201、Json(todo) がボディになる。" },
    { q: "<code>{\"name\":\"Rust\"}</code>（title がない）を送ると？",
      choices: ["422 Unprocessable Entity（自動で拒否）", "title が空文字で作られる", "500", "サーバーが panic"],
      answer: 0, why: "JSONとしては正しいが型に合わない → 422。JSONの文法エラーなら 400。" },
    { q: "ハンドラの戻り値に <code>(StatusCode, Json&lt;Todo&gt;)</code> が使える理由は？",
      choices: ["タプルも IntoResponse を実装しているから", "axum のマクロが書き換えるから", "Json が StatusCode を含むから", "async fn だから"],
      answer: 0, why: "IntoResponse を実装した型なら何でも返せる。String も Json もタプルも同じ仕組み。" }
  ]
},
{
  id: 34, title: "状態の共有（State）", goal: "ハンドラ間でデータを共有する",
  points: [
    "<code>.with_state(状態)</code> で Router に登録し、ハンドラで <code>State(st): State&lt;型&gt;</code> として受け取る。",
    "状態はリクエストごとに <b>clone</b> されて渡されるので <code>#[derive(Clone)]</code> が必要。",
    "書き換える値は <code>Arc&lt;Mutex&lt;T&gt;&gt;</code> に入れる（clone しても中身は共有）。",
    "DB の接続プールも同じ仕組みで渡す（次回）。"
  ],
  code: `use axum::{extract::State, routing::get, Router};
use std::sync::{Arc, Mutex};

#[derive(Clone)]
struct AppState {
    hits: Arc<Mutex<u32>>,
}

async fn count(State(st): State<AppState>) -> String {
    let mut n = st.hits.lock().unwrap();
    *n += 1;
    format!("{} 回目", *n)
}

#[tokio::main]
async fn main() {
    let state = AppState { hits: Arc::new(Mutex::new(0)) };
    let app = Router::new()
        .route("/", get(count))
        .with_state(state);
    let listener = tokio::net::TcpListener::bind("0.0.0.0:3000")
        .await
        .unwrap();
    axum::serve(listener, app).await.unwrap();
}`,
  play: false,
  compare: [["TS", "Express はシングルスレッドなのでグローバル変数で済む"],
            ["Ruby", "Rails はプロセスが複数なので DB や Redis に置く"],
            ["Go", "構造体 + <code>sync.Mutex</code> をハンドラのレシーバに持たせる"]],
  quiz: [
    { q: "サーバー起動後、3回目のアクセスのレスポンスは？",
      choices: ["3 回目", "1 回目", "0 回目", "毎回 1 回目"],
      answer: 0, why: "Arc で同じ Mutex を共有しているので、カウントは積み上がる。" },
    { q: "AppState に <code>#[derive(Clone)]</code> が必要な理由は？",
      choices: ["リクエストごとに State が clone されて渡されるから", "JSON にするため", "Mutex が要求するから", "デバッグ表示のため"],
      answer: 0, why: "clone されるのは Arc（ポインタ）だけなので軽く、中身は共有される。" },
    { q: "<code>hits: Arc&lt;Mutex&lt;u32&gt;&gt;</code> を <code>hits: u32</code> に変えたら？",
      choices: ["各リクエストが自分のコピーを受け取るので、カウントが共有されない", "そのまま動く", "スレッドが止まる", "必ず 0 回目になる"],
      answer: 0, why: "clone された別々の u32 になる。共有して書き換えるには Arc + Mutex（または Atomic）が要る。" }
  ]
},
{
  id: 35, title: "DB 接続（sqlx）", goal: "SQLite に読み書きする",
  points: [
    "<b>sqlx</b> は async 対応のDBライブラリ。ORM ではなく SQL を直接書く。",
    "<code>SqlitePool</code>（接続プール）を作って使い回す。プールは clone が軽い。",
    "<code>?</code> プレースホルダに <code>.bind(値)</code> で安全に値を入れる。",
    "<code>query_as</code> + <code>#[derive(FromRow)]</code> で行を構造体に。取得は <code>fetch_all</code> / <code>fetch_one</code> / <code>fetch_optional</code>。"
  ],
  code: `use sqlx::{sqlite::SqlitePoolOptions, FromRow};

#[derive(FromRow, Debug)]
struct Todo { id: i64, title: String, done: bool }

#[tokio::main]
async fn main() -> Result<(), sqlx::Error> {
    let pool = SqlitePoolOptions::new()
        .max_connections(1)
        .connect("sqlite::memory:")
        .await?;

    sqlx::query("CREATE TABLE todos (
        id INTEGER PRIMARY KEY,
        title TEXT NOT NULL,
        done BOOLEAN NOT NULL DEFAULT 0)")
        .execute(&pool).await?;

    sqlx::query("INSERT INTO todos (title) VALUES (?)")
        .bind("Rust")
        .execute(&pool).await?;

    let todos: Vec<Todo> = sqlx::query_as("SELECT id, title, done FROM todos")
        .fetch_all(&pool).await?;
    println!("{:?}", todos);
    Ok(())
}`,
  play: false,
  compare: [["TS", "Prisma / Drizzle / knex"],
            ["Ruby", "ActiveRecord（ORM。SQLはほぼ書かない）"],
            ["Go", "database/sql や sqlx — Rustの sqlx は<b>Goの sqlx に近い</b>「SQLを書く」派"]],
  quiz: [
    { q: "<code>.bind(\"Rust\")</code> の役割は？",
      choices: ["? の位置に値を安全に埋め込む（SQLインジェクション対策）", "結果を変数に結びつける", "テーブルを作る", "トランザクションを開始する"],
      answer: 0, why: "文字列連結で SQL を作らない。値はDBに別送りされる。" },
    { q: "ID で1件取得。見つからないこともある。使うのは？",
      choices: ["fetch_optional（Option<T> が返る）", "fetch_one", "fetch_all", "execute"],
      answer: 0, why: "fetch_one は0件だとエラー。fetch_optional なら None で受け取れる。" },
    { q: "<code>sqlx::query_as!</code>（! 付きマクロ版）の特徴は？",
      choices: ["コンパイル時に実際のDBに問い合わせ、SQLと型をチェックする", "実行が速くなる", "SQLを自動生成する", "非同期でなくなる"],
      answer: 0, why: "カラム名のタイポや型の不一致がビルド時に見つかる（ビルドにDB接続かキャッシュが必要）。" }
  ]
},
{
  id: 36, title: "総まとめ：TODO API", goal: "axum + sqlx で CRUD を読む",
  points: [
    "<code>State&lt;SqlitePool&gt;</code> でプールを全ハンドラに渡す。",
    "<code>get(list).post(create)</code> で同じパスに GET と POST を登録。",
    "DBエラーは <code>map_err</code> で <code>StatusCode</code> に変換し、<code>?</code> で早期 return。",
    "<code>fetch_optional</code> → <code>ok_or(NOT_FOUND)</code> で「なければ404」を1行で。"
  ],
  code: `use axum::{
    extract::{Path, State},
    http::StatusCode,
    routing::get,
    Json, Router,
};
use serde::{Deserialize, Serialize};
use sqlx::{sqlite::SqlitePoolOptions, FromRow, SqlitePool};

#[derive(Serialize, FromRow)]
struct Todo { id: i64, title: String, done: bool }

#[derive(Deserialize)]
struct NewTodo { title: String }

const ERR: StatusCode = StatusCode::INTERNAL_SERVER_ERROR;

async fn list(State(db): State<SqlitePool>)
    -> Result<Json<Vec<Todo>>, StatusCode> {
    let todos = sqlx::query_as("SELECT id, title, done FROM todos")
        .fetch_all(&db).await
        .map_err(|_| ERR)?;
    Ok(Json(todos))
}

async fn create(
    State(db): State<SqlitePool>,
    Json(body): Json<NewTodo>,
) -> Result<(StatusCode, Json<Todo>), StatusCode> {
    let todo = sqlx::query_as(
        "INSERT INTO todos (title) VALUES (?) RETURNING id, title, done")
        .bind(&body.title)
        .fetch_one(&db).await
        .map_err(|_| ERR)?;
    Ok((StatusCode::CREATED, Json(todo)))
}

async fn get_one(
    State(db): State<SqlitePool>,
    Path(id): Path<i64>,
) -> Result<Json<Todo>, StatusCode> {
    sqlx::query_as("SELECT id, title, done FROM todos WHERE id = ?")
        .bind(id)
        .fetch_optional(&db).await
        .map_err(|_| ERR)?
        .map(Json)
        .ok_or(StatusCode::NOT_FOUND)
}

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    let db = SqlitePoolOptions::new()
        .max_connections(1)
        .connect("sqlite::memory:").await?;
    sqlx::query("CREATE TABLE todos (
        id INTEGER PRIMARY KEY,
        title TEXT NOT NULL,
        done BOOLEAN NOT NULL DEFAULT 0)")
        .execute(&db).await?;

    let app = Router::new()
        .route("/todos", get(list).post(create))
        .route("/todos/{id}", get(get_one))
        .with_state(db);

    let listener = tokio::net::TcpListener::bind("0.0.0.0:3000").await?;
    axum::serve(listener, app).await?;
    Ok(())
}`,
  play: false,
  quiz: [
    { q: "<code>GET /todos/99</code>（存在しない）のレスポンスは？",
      choices: ["404 Not Found", "200 と null", "500", "400"],
      answer: 0, why: "fetch_optional が None → ok_or で Err(NOT_FOUND) になる。" },
    { q: "<code>.route(\"/todos\", get(list).post(create))</code> の意味は？",
      choices: ["同じパスで GET は list、POST は create を呼ぶ", "list のあとに create を順に呼ぶ", "create の結果を list に渡す", "GET と POST どちらでも両方呼ぶ"],
      answer: 0, why: "メソッドごとにハンドラを振り分けるメソッドルーター。" },
    { q: "<code>.map_err(|_| ERR)?</code> がしていることは？",
      choices: ["DBエラーを500に変換し、その場で return する", "エラーを無視して続行する", "エラーをログに出す", "リトライする"],
      answer: 0, why: "ハンドラの戻り値が Result<_, StatusCode> なので、エラー型を StatusCode に揃えてから ? で返す。" }
  ]
}
);
