// Rust 10分 — レッスンデータ
// 各レッスン: id, title, goal, points(解説), code(Playgroundで動く完全なプログラム), quiz(3問)
// quiz: { q, code?, choices[], answer(index), why }
const LESSONS = [
{
  id: 1, title: "Hello, Rust", goal: "プログラムの入口と println! を知る",
  points: [
    "実行は <code>fn main()</code> から始まる（Goの <code>func main()</code> と同じ）。",
    "<code>println!</code> の <code>!</code> は<b>マクロ</b>の印。関数ではない。",
    "<code>{}</code> に値を埋め込む。<code>{name}</code> のように変数名を直接書くこともできる。",
    "プロジェクトは <code>cargo new hello</code> で作り、<code>cargo run</code> で実行（npm / go mod に相当）。"
  ],
  code: `fn main() {
    let name = "Rust";
    println!("Hello, {}!", name);
    println!("{name} は {} 歳", 10);
}`,
  quiz: [
    { q: "<code>println!</code> の <code>!</code> は何を表す？",
      choices: ["マクロの呼び出し", "例外を投げる関数", "戻り値を無視する印", "unsafe な処理"],
      answer: 0, why: "<code>!</code> 付きはマクロ。<code>vec!</code> や <code>format!</code> も同じ仲間。" },
    { q: "出力は？", code: `let x = 5;\nprintln!("x = {x}");`,
      choices: ["x = 5", "x = {x}", "x = x", "コンパイルエラー"],
      answer: 0, why: "Rust 2021 では <code>{x}</code> で変数を直接埋め込める。" },
    { q: "新しいプロジェクトを作って実行するコマンドは？",
      choices: ["cargo new hello → cargo run", "rustc init → rustc run", "rust new → rust start", "cargo init → cargo start"],
      answer: 0, why: "Cargo がビルド・依存管理・実行をまとめて担当する。" }
  ]
},
{
  id: 2, title: "変数と mut", goal: "変数は基本「変更不可」だと知る",
  points: [
    "<code>let</code> の変数は<b>デフォルトで不変</b>（TSの <code>const</code> に近い）。",
    "変更したいときは <code>let mut</code>。",
    "同じ名前で <code>let</code> し直す<b>シャドーイング</b>ができる。型を変えてもOK。",
    "シャドーイングはブロック <code>{ }</code> を抜けると元に戻る。"
  ],
  code: `fn main() {
    let x = 5;
    // x = 6; // エラー: 不変の変数に再代入
    let mut y = 5;
    y += 1;
    let x = x * 2; // シャドーイング
    println!("x={x}, y={y}");
}`,
  quiz: [
    { q: "このコードは？", code: `let count = 0;\ncount += 1;`,
      choices: ["コンパイルエラー", "count は 1 になる", "実行時にpanic", "警告だけ出て動く"],
      answer: 0, why: "<code>let</code> は不変。<code>let mut count = 0;</code> にすれば通る。" },
    { q: "出力は（上から順に）？", code: `let x = 5;\nlet x = x + 1;\n{\n    let x = x * 2;\n    println!("{x}");\n}\nprintln!("{x}");`,
      choices: ["12 と 6", "12 と 12", "6 と 6", "10 と 5"],
      answer: 0, why: "ブロック内のシャドーイング（12）は外に出ると消え、外側の x=6 に戻る。" },
    { q: "コンパイルが通るのは？", code: `// A\nlet s = "abc";\nlet s = s.len();\n\n// B\nlet mut s = "abc";\ns = s.len();`,
      choices: ["A だけ", "B だけ", "両方", "どちらも通らない"],
      answer: 0, why: "シャドーイング(A)は新しい変数なので型を変えられる。mut(B)は型が &str のまま固定なので usize は入らない。" }
  ]
},
{
  id: 3, title: "基本の型", goal: "数値・bool・char と型変換のルール",
  points: [
    "整数は <code>i32</code>（デフォルト）, <code>i64</code>, <code>u8</code>, <code>usize</code> など。小数は <code>f64</code>（デフォルト）。",
    "<code>bool</code>、<code>char</code>（Unicode 1文字、シングルクォート <code>'あ'</code>）。",
    "<b>暗黙の型変換はない</b>。<code>i32</code> と <code>f64</code> はそのまま足せない。<code>as</code> で変換する。",
    "整数同士の割り算は切り捨て。"
  ],
  code: `fn main() {
    let a: i32 = 10;
    let b: f64 = 2.5;
    let c = a as f64 + b;
    let ch = 'あ';
    println!("{c} {ch} {}", 7 / 2);
}`,
  quiz: [
    { q: "このコードは？", code: `let a: i32 = 10;\nlet b: f64 = 2.5;\nlet c = a + b;`,
      choices: ["コンパイルエラー", "c = 12.5", "c = 12", "実行時にpanic"],
      answer: 0, why: "型が違うと足せない。<code>a as f64 + b</code> と明示的に変換する。" },
    { q: "出力は？", code: `println!("{}", 7 / 2);`,
      choices: ["3", "3.5", "4", "コンパイルエラー"],
      answer: 0, why: "整数同士の割り算は切り捨て。<code>7.0 / 2.0</code> なら 3.5。" },
    { q: "<code>let c = 'あ';</code> は？",
      choices: ["OK（char は Unicode 1文字）", "エラー（マルチバイト文字は不可）", "エラー（\"\" で囲む必要あり）", "u8 として扱われる"],
      answer: 0, why: "Rust の <code>char</code> は4バイトで、日本語1文字も入る。" }
  ]
},
{
  id: 4, title: "関数と「式」", goal: "最後の式が戻り値になる仕組み",
  points: [
    "<code>fn add(a: i32, b: i32) -> i32</code> — 引数と戻り値の型は<b>省略不可</b>。",
    "ブロックの<b>最後の式</b>（セミコロンなし）がそのまま戻り値になる。",
    "セミコロンを付けると「文」になり、値 <code>()</code> を返す扱いになる。",
    "<code>return</code> は途中で抜けるときに使う。"
  ],
  code: `fn add(a: i32, b: i32) -> i32 {
    a + b // セミコロンなし = 戻り値
}

fn main() {
    let y = {
        let x = 3;
        x + 1
    };
    println!("{} {}", add(2, 3), y);
}`,
  quiz: [
    { q: "このコードは？", code: `fn double(x: i32) -> i32 {\n    x * 2;\n}`,
      choices: ["コンパイルエラー", "x*2 を返す", "0 を返す", "警告だけ"],
      answer: 0, why: "<code>;</code> で文になり <code>()</code> を返すので、i32 と型が合わない。セミコロンを消せばOK。" },
    { q: "y の値は？", code: `let y = {\n    let x = 3;\n    x + 1\n};`,
      choices: ["4", "3", "()", "コンパイルエラー"],
      answer: 0, why: "ブロックも式。最後の <code>x + 1</code> が値になる。" },
    { q: "関数の引数の型注釈は？",
      choices: ["必ず書く", "推論されるので省略できる", "戻り値だけ必須", "pub 関数だけ必須"],
      answer: 0, why: "関数のシグネチャは常に明示。関数の中の変数は推論に任せられる。" }
  ]
},
{
  id: 5, title: "if と ループ", goal: "if も loop も「値を返す式」",
  points: [
    "<code>if</code> は式。<code>let n = if ok { 1 } else { 2 };</code> と書ける（三項演算子の代わり）。",
    "if の各分岐は<b>同じ型</b>を返す必要がある。条件は必ず <code>bool</code>。",
    "<code>loop</code> は無限ループ。<code>break 値</code> で値を返せる。",
    "<code>for i in 0..3</code> は 0,1,2。<code>0..=3</code> なら 3 を含む。"
  ],
  code: `fn main() {
    for i in 1..4 {
        print!("{i} ");
    }
    let mut c = 0;
    let r = loop {
        c += 1;
        if c == 3 { break c * 10; }
    };
    println!("\\nr = {r}");
}`,
  quiz: [
    { q: "出力は？", code: `for i in 1..4 {\n    print!("{i} ");\n}`,
      choices: ["1 2 3 ", "1 2 3 4 ", "0 1 2 3 ", "0 1 2 "],
      answer: 0, why: "<code>a..b</code> は b を含まない。含めるなら <code>1..=4</code>。" },
    { q: "このコードは？", code: `let n = if true { 1 } else { "two" };`,
      choices: ["コンパイルエラー", "n = 1", "n = \"two\"", "実行時にpanic"],
      answer: 0, why: "分岐の型が i32 と &str で違う。if が式である以上、型は1つに決まる必要がある。" },
    { q: "r の値は？", code: `let mut c = 0;\nlet r = loop {\n    c += 1;\n    if c == 3 { break c * 10; }\n};`,
      choices: ["30", "3", "10", "()"],
      answer: 0, why: "<code>break 値</code> でループから値を返せる。" }
  ]
},
{
  id: 6, title: "所有権① move", goal: "Rust最大の特徴「所有権」の基本",
  points: [
    "値には<b>所有者が1人だけ</b>いる。",
    "所有者がスコープを抜けると値は自動で解放（drop）される。GCは不要。",
    "<code>String</code> などを別の変数に代入・関数に渡すと、所有権が<b>移動（move）</b>する。",
    "move された元の変数はもう使えない（コンパイラが止めてくれる）。"
  ],
  code: `fn take(s: String) {
    println!("受け取った: {s}");
} // ここで s は解放される

fn main() {
    let s1 = String::from("hi");
    let s2 = s1; // s1 → s2 へ move
    // println!("{s1}"); // エラー
    take(s2);
    // println!("{s2}"); // これもエラー
}`,
  quiz: [
    { q: "このコードは？", code: `let a = String::from("x");\nlet b = a;\nprintln!("{a}");`,
      choices: ["コンパイルエラー", "x と表示", "空文字を表示", "実行時にpanic"],
      answer: 0, why: "a の所有権は b に移った（borrow of moved value）。" },
    { q: "このコードは？", code: `fn take(s: String) {}\n\nlet s = String::from("hi");\ntake(s);\nprintln!("{s}");`,
      choices: ["コンパイルエラー", "hi と表示", "空文字を表示", "実行時にpanic"],
      answer: 0, why: "関数に渡すのも move。使い続けたいなら参照 <code>&s</code> を渡す（レッスン8）。" },
    { q: "GCなしでメモリ安全にできる理由は？",
      choices: ["所有者が1人なので、解放するタイミングがコンパイル時に1つに決まる", "実行時に参照カウントしている", "メモリを解放しない", "OSが自動で回収する"],
      answer: 0, why: "二重解放も解放忘れも、所有権ルールでコンパイル時に防げる。" }
  ]
},
{
  id: 7, title: "所有権② Copy と clone", goal: "move されない型と、明示的なコピー",
  points: [
    "<code>i32</code>, <code>f64</code>, <code>bool</code>, <code>char</code> など小さい型は <b>Copy</b>。代入しても元が使える。",
    "Copy型だけでできたタプル <code>(i32, bool)</code> も Copy。",
    "<code>String</code>, <code>Vec</code> はヒープを持つので Copy ではない（move される）。",
    "中身ごと複製したいときは <code>.clone()</code>（コストがかかるので明示する）。"
  ],
  code: `fn main() {
    let x = 5;
    let y = x; // Copy
    println!("{x} {y}");

    let a = String::from("hi");
    let b = a.clone(); // 深いコピー
    println!("{a} {b}");
}`,
  quiz: [
    { q: "このコードは？", code: `let x = 5;\nlet y = x;\nprintln!("{x} {y}");`,
      choices: ["5 5 と表示", "コンパイルエラー", "5 0 と表示", "実行時にpanic"],
      answer: 0, why: "i32 は Copy なので x はそのまま使える。" },
    { q: "Copy な型は？",
      choices: ["(i32, bool)", "String", "Vec<i32>", "Box<i32>"],
      answer: 0, why: "中身が全部 Copy のタプルは Copy。他はヒープを所有するので move。" },
    { q: "出力は？", code: `let a = String::from("hi");\nlet b = a.clone();\nprintln!("{a} {b}");`,
      choices: ["hi hi", "コンパイルエラー", "hi と空文字", " hi"],
      answer: 0, why: "clone で別の String ができるので、a も b も有効。" }
  ]
},
{
  id: 8, title: "借用（参照 &）", goal: "所有権を渡さずに値を使う",
  points: [
    "<code>&s</code> で参照を作り、所有権を移さずに<b>貸す</b>（借用）。",
    "関数の引数を <code>&String</code> にすれば、呼び出し後も元の変数が使える。",
    "<code>&</code> の参照は<b>読み取り専用</b>。中身は変更できない。",
    "参照は元の値より長生きできない（ぶら下がり参照はコンパイルエラー）。"
  ],
  code: `fn len(s: &String) -> usize {
    s.len()
}

fn main() {
    let s = String::from("hello");
    let n = len(&s);
    println!("{s} {n}"); // s はまだ使える
}`,
  quiz: [
    { q: "出力は？", code: `fn len(s: &String) -> usize { s.len() }\n\nlet s = String::from("hello");\nlet n = len(&s);\nprintln!("{s} {n}");`,
      choices: ["hello 5", "コンパイルエラー", "5", "hello 6"],
      answer: 0, why: "参照を渡しただけなので s の所有権は残っている。" },
    { q: "このコードは？", code: `fn push(s: &String) {\n    s.push_str("!");\n}`,
      choices: ["コンパイルエラー", "s の末尾に ! が付く", "コピーに ! が付く", "実行時にpanic"],
      answer: 0, why: "<code>&</code> は読み取り専用。変更するには <code>&mut String</code>（次のレッスン）。" },
    { q: "参照を使う主な理由は？",
      choices: ["所有権を移さずに値を使えるから", "処理が必ず速くなるから", "メモリを自動解放するため", "スレッド間で共有するため"],
      answer: 0, why: "move すると元の変数が使えなくなる。貸すだけなら所有者はそのまま。" }
  ]
},
{
  id: 9, title: "可変参照 &mut", goal: "借用のルール「同時に1つだけ書き込み」",
  points: [
    "<code>&mut s</code> で書き換え可能な参照を作る（元の変数も <code>mut</code> が必要）。",
    "ルール：<b>&mut は同時に1つだけ</b>、または <b>& は何個でも</b>。両立はしない。",
    "これでデータ競合がコンパイル時に防がれる。",
    "参照の「同時」は最後に使われた場所まで。使い終われば次を作れる。"
  ],
  code: `fn add(s: &mut String) {
    s.push_str(" world");
}

fn main() {
    let mut s = String::from("hello");
    add(&mut s);
    println!("{s}");
}`,
  quiz: [
    { q: "このコードは？", code: `let mut s = String::from("hi");\nlet r1 = &mut s;\nlet r2 = &mut s;\nprintln!("{r1} {r2}");`,
      choices: ["コンパイルエラー", "hi hi と表示", "実行時にpanic", "警告だけ"],
      answer: 0, why: "r1 がまだ使われる間に2つ目の &mut は作れない。" },
    { q: "このコードは？", code: `let mut s = String::from("hi");\nlet r1 = &s;\nprintln!("{r1}");\nlet r2 = &mut s;\nr2.push('!');\nprintln!("{s}");`,
      choices: ["OK：hi と hi! を表示", "コンパイルエラー", "OK：hi! と hi! を表示", "実行時にpanic"],
      answer: 0, why: "r1 の最後の使用が r2 より前なので重ならない。コンパイラは「使用範囲」で判断する。" },
    { q: "出力は？", code: `fn add(s: &mut String) { s.push_str(" world"); }\n\nlet mut s = String::from("hello");\nadd(&mut s);\nprintln!("{s}");`,
      choices: ["hello world", "hello", "コンパイルエラー", " world"],
      answer: 0, why: "&mut を通して元の String が書き換わる。" }
  ]
},
{
  id: 10, title: "String と &str", goal: "2種類の文字列を使い分ける",
  points: [
    "<code>String</code> は所有する伸び縮みできる文字列。<code>&str</code> は文字列の一部を借りた<b>スライス</b>。",
    "文字列リテラル <code>\"abc\"</code> は <code>&str</code>。",
    "<code>&s[1..3]</code> でスライス。範囲は<b>バイト単位</b>。",
    "関数の引数は <code>&str</code> にすると String も &str も渡せて便利。"
  ],
  code: `fn first_word(s: &str) -> &str {
    s.split(' ').next().unwrap_or("")
}

fn main() {
    let s = String::from("hello world");
    println!("{}", &s[1..3]);
    println!("{}", first_word(&s));
    println!("{}", first_word("rust is fun"));
}`,
  quiz: [
    { q: "出力は？", code: `let s = String::from("hello");\nlet t = &s[1..3];\nprintln!("{t}");`,
      choices: ["el", "ell", "he", "hel"],
      answer: 0, why: "インデックス1から3の手前まで。" },
    { q: "文字列を受け取る関数の引数型としておすすめは？",
      choices: ["&str", "String", "&String", "char"],
      answer: 0, why: "&String は自動で &str に変換されるので、&str にすればどちらも受け取れる。" },
    { q: "このコードは？", code: `let s = String::from("こんにちは");\nlet t = &s[0..1];`,
      choices: ["コンパイルは通るが実行時にpanic", "\"こ\" が取れる", "コンパイルエラー", "空文字になる"],
      answer: 0, why: "日本語は1文字3バイト。文字の途中で切るとpanic。文字単位なら <code>s.chars()</code> を使う。" }
  ]
},
{
  id: 11, title: "struct", goal: "データをまとめる構造体",
  points: [
    "<code>struct User { name: String, age: u32 }</code> で定義。",
    "変更するには変数ごと <code>let mut</code>。フィールド単位の mut はない。",
    "変数名とフィールド名が同じなら <code>User { name, age }</code> と省略できる。",
    "<code>{:?}</code> で表示するには <code>#[derive(Debug)]</code> を付ける。"
  ],
  code: `#[derive(Debug)]
struct User {
    name: String,
    age: u32,
}

fn new_user(name: String, age: u32) -> User {
    User { name, age }
}

fn main() {
    let mut u = new_user(String::from("Yu"), 31);
    u.age += 1;
    println!("{}", u.name);
    println!("{:?}", u);
}`,
  quiz: [
    { q: "<code>println!(\"{:?}\", u)</code> で構造体を表示するのに必要なのは？",
      choices: ["#[derive(Debug)]", "impl Display", "#[derive(Clone)]", "何もいらない"],
      answer: 0, why: "<code>{:?}</code> は Debug トレイトを使う。derive で自動実装できる。" },
    { q: "このコードは？", code: `let u = User { name: String::from("A"), age: 1 };\nu.age = 2;`,
      choices: ["コンパイルエラー", "age が 2 になる", "実行時にpanic", "コピーが変更される"],
      answer: 0, why: "u が不変。<code>let mut u</code> にする。" },
    { q: "<code>fn new(name: String, age: u32) -> User { User { name, age } }</code> は？",
      choices: ["OK（フィールド初期化の省略記法）", "エラー（name: name と書く必要あり）", "エラー（age が足りない）", "警告が出る"],
      answer: 0, why: "JSのオブジェクト省略記法と同じ感覚。" }
  ]
},
{
  id: 12, title: "impl とメソッド", goal: "構造体に振る舞いを付ける",
  points: [
    "<code>impl Counter { ... }</code> の中にメソッドを書く。",
    "<code>&self</code> は読むだけ、<code>&mut self</code> は書き換え、<code>self</code> は所有権ごと受け取る。",
    "<code>self</code> を取らない関数は<b>関連関数</b>。<code>Counter::new()</code> のように呼ぶ。",
    "<code>Self</code> は自分の型の別名。"
  ],
  code: `struct Counter { n: u32 }

impl Counter {
    fn new() -> Self { Self { n: 0 } }
    fn inc(&mut self) { self.n += 1; }
    fn get(&self) -> u32 { self.n }
}

fn main() {
    let mut c = Counter::new();
    c.inc();
    c.inc();
    println!("{}", c.get());
}`,
  quiz: [
    { q: "<code>Counter::new()</code> のように self を取らない関数を何と呼ぶ？",
      choices: ["関連関数", "クロージャ", "トレイト", "マクロ"],
      answer: 0, why: "他言語の static メソッドに相当。コンストラクタは慣習的に <code>new</code>。" },
    { q: "このコードは？", code: `let c = Counter::new();\nc.inc(); // inc は &mut self`,
      choices: ["コンパイルエラー", "n が 1 になる", "実行時にpanic", "警告だけ"],
      answer: 0, why: "&mut self のメソッドを呼ぶには <code>let mut c</code> が必要。" },
    { q: "<code>fn finish(self) -> u32 { self.n }</code> を <code>c.finish()</code> で呼んだ後、c は？",
      choices: ["使えなくなる（move された）", "そのまま使える", "n が 0 に戻る", "コンパイルエラーで呼べない"],
      answer: 0, why: "self を値で受け取ると所有権がメソッドに移る。" }
  ]
},
{
  id: 13, title: "enum と match", goal: "Rustの強力なパターンマッチ",
  points: [
    "<code>enum</code> は「いずれか1つ」の型。各バリアントはデータを持てる。",
    "<code>match</code> で分岐。<b>全パターンを網羅しないとコンパイルエラー</b>。",
    "残りをまとめるときは <code>_</code>。",
    "1パターンだけ見たいなら <code>if let</code> が簡潔。"
  ],
  code: `enum Shape {
    Circle(f64),
    Square(f64),
}

fn area(s: &Shape) -> f64 {
    match s {
        Shape::Circle(r) => 3.14 * r * r,
        Shape::Square(a) => a * a,
    }
}

fn main() {
    let s = Shape::Square(3.0);
    println!("{}", area(&s));
    if let Shape::Square(a) = s {
        println!("一辺 {a}");
    }
}`,
  quiz: [
    { q: "このコードは？", code: `enum Dir { Up, Down, Left, Right }\n\nlet d = Dir::Up;\nlet dy = match d {\n    Dir::Up => -1,\n    Dir::Down => 1,\n};`,
      choices: ["コンパイルエラー", "dy = -1", "実行時にpanic", "警告だけ"],
      answer: 0, why: "Left と Right が漏れている。<code>_ => 0</code> を足すと通る。網羅性チェックが漏れを防ぐ。" },
    { q: "出力は？", code: `let s = Shape::Square(3.0);\nlet area = match s {\n    Shape::Circle(r) => 3.0 * r * r,\n    Shape::Square(a) => a * a,\n};\nprintln!("{area}");`,
      choices: ["9", "9.0", "27", "コンパイルエラー"],
      answer: 0, why: "f64 の 9.0 は <code>{}</code> で表示すると <code>9</code> になる（小数部が0のとき）。" },
    { q: "match で1つのパターンだけ扱いたいときの簡潔な書き方は？",
      choices: ["if let", "switch", "when", "try"],
      answer: 0, why: "<code>if let Some(x) = opt { ... }</code> のように書ける。" }
  ]
},
{
  id: 14, title: "Option（null がない世界）", goal: "値が「ないかもしれない」を型で表す",
  points: [
    "Rust に null はない。代わりに <code>Option&lt;T&gt;</code> = <code>Some(値)</code> か <code>None</code>。",
    "Option のままでは計算できない。中身を取り出す必要がある。",
    "取り出し方：<code>match</code> / <code>if let</code> / <code>unwrap_or(既定値)</code> など。",
    "<code>unwrap()</code> は None だと panic するので、学習・試作用。"
  ],
  code: `fn find(v: &[i32], x: i32) -> Option<usize> {
    for (i, &e) in v.iter().enumerate() {
        if e == x { return Some(i); }
    }
    None
}

fn main() {
    let v = [3, 7, 9];
    match find(&v, 7) {
        Some(i) => println!("位置 {i}"),
        None => println!("なし"),
    }
    println!("{}", find(&v, 1).unwrap_or(99));
}`,
  quiz: [
    { q: "このコードは？", code: `let x: Option<i32> = Some(5);\nlet y = x + 1;`,
      choices: ["コンパイルエラー", "y = 6", "y = Some(6)", "実行時にpanic"],
      answer: 0, why: "Option<i32> と i32 は別の型。「ないかもしれない」ことを無視できない設計。" },
    { q: "出力は？", code: `let v: Option<i32> = None;\nprintln!("{}", v.unwrap_or(0));`,
      choices: ["0", "None", "panic", "コンパイルエラー"],
      answer: 0, why: "None のときは引数の既定値が返る。" },
    { q: "出力は？", code: `let name: Option<&str> = Some("Yu");\nif let Some(n) = name {\n    println!("hi {n}");\n}`,
      choices: ["hi Yu", "hi Some(\"Yu\")", "何も出ない", "コンパイルエラー"],
      answer: 0, why: "if let で Some の中身を n に取り出している。" }
  ]
},
{
  id: 15, title: "Result と ? 演算子", goal: "例外を使わないエラー処理",
  points: [
    "失敗しうる処理は <code>Result&lt;T, E&gt;</code> = <code>Ok(値)</code> か <code>Err(エラー)</code> を返す。",
    "Rust に try/catch はない（Goの <code>val, err :=</code> に近い発想）。",
    "<code>?</code> を付けると、Err ならその場で関数から Err を返し、Ok なら中身を取り出す。",
    "<code>?</code> は Result を返す関数の中でだけ使える。"
  ],
  code: `use std::num::ParseIntError;

fn double(s: &str) -> Result<i32, ParseIntError> {
    let n: i32 = s.parse()?;
    Ok(n * 2)
}

fn main() {
    println!("{:?}", double("21"));
    println!("{:?}", double("abc").is_err());
}`,
  quiz: [
    { q: "<code>double(\"21\")</code> の戻り値は？",
      choices: ["Ok(42)", "42", "Some(42)", "Err"],
      answer: 0, why: "成功時は Ok で包んで返す。" },
    { q: "<code>?</code> の働きは？",
      choices: ["Err ならその関数から即 Err を返し、Ok なら中身を取り出す", "エラーを無視して続行する", "panic させる", "None に変換する"],
      answer: 0, why: "Goの <code>if err != nil { return err }</code> を1文字で書ける。" },
    { q: "戻り値のない <code>fn main()</code> の中で <code>?</code> を使うと？",
      choices: ["コンパイルエラー", "普通に動く", "警告だけ", "エラー時に自動で表示される"],
      answer: 0, why: "main を <code>-> Result&lt;(), Box&lt;dyn std::error::Error&gt;&gt;</code> にすれば使える。" }
  ]
},
{
  id: 16, title: "Vec", goal: "可変長配列と借用ルールの実例",
  points: [
    "<code>vec![1, 2, 3]</code> で作り、<code>push</code> で追加（変数は mut）。",
    "<code>v[i]</code> は範囲外だと panic。<code>v.get(i)</code> は Option を返す。",
    "<code>for x in &v</code> で借用しながらループ。",
    "要素の参照を持ったまま push はできない（再確保で参照が壊れうるため）。"
  ],
  code: `fn main() {
    let mut v = vec![1, 2, 3];
    v.push(4);
    for x in &v {
        print!("{x} ");
    }
    println!();
    println!("{:?}", v.get(10));
    let s: i32 = v.iter().sum();
    println!("合計 {s}");
}`,
  quiz: [
    { q: "このコードは？", code: `let v = vec![1, 2, 3];\nprintln!("{}", v[10]);`,
      choices: ["コンパイルは通るが実行時にpanic", "コンパイルエラー", "0 を表示", "None を表示"],
      answer: 0, why: "添字アクセスの範囲外は panic。安全に取るなら <code>v.get(10)</code>。" },
    { q: "このコードは？", code: `let mut v = vec![1, 2, 3];\nlet first = &v[0];\nv.push(4);\nprintln!("{first}");`,
      choices: ["コンパイルエラー", "1 を表示", "4 を表示", "実行時にpanic"],
      answer: 0, why: "first（&借用）が生きている間に push（&mut借用）はできない。" },
    { q: "出力は？", code: `let v = vec![1, 2, 3];\nlet s: i32 = v.iter().sum();\nprintln!("{s}");`,
      choices: ["6", "[1, 2, 3]", "3", "コンパイルエラー"],
      answer: 0, why: "iter().sum() で合計。型注釈で i32 を指定している。" }
  ]
},
{
  id: 17, title: "HashMap", goal: "キーと値のペアを扱う",
  points: [
    "<code>use std::collections::HashMap;</code> が必要。",
    "<code>insert</code> で追加、<code>get</code> は <code>Option&lt;&V&gt;</code> を返す。",
    "<code>entry(k).or_insert(初期値)</code> で「なければ作る」。",
    "<code>*</code> で参照の先を書き換える（カウントに便利）。"
  ],
  code: `use std::collections::HashMap;

fn main() {
    let mut m = HashMap::new();
    for w in "a b a c a".split_whitespace() {
        *m.entry(w).or_insert(0) += 1;
    }
    println!("{}", m["a"]);
    println!("{:?}", m.get("z"));
}`,
  quiz: [
    { q: "最後の m[\"apple\"] は？", code: `let mut m = HashMap::new();\nm.insert("apple", 3);\n*m.entry("apple").or_insert(0) += 1;`,
      choices: ["4", "1", "3", "0"],
      answer: 0, why: "既に 3 があるので or_insert は何もせず、その値に +1。" },
    { q: "<code>m.get(\"banana\")</code> の型は（値が i32 のとき）？",
      choices: ["Option<&i32>", "i32", "&i32", "Result<i32, Error>"],
      answer: 0, why: "キーがないかもしれないので Option。値は借用なので &i32。" },
    { q: "出力は？", code: `let mut m = HashMap::new();\nfor w in "a b a c a".split_whitespace() {\n    *m.entry(w).or_insert(0) += 1;\n}\nprintln!("{}", m["a"]);`,
      choices: ["3", "1", "5", "コンパイルエラー"],
      answer: 0, why: "単語カウントの定番パターン。a は3回。" }
  ]
},
{
  id: 18, title: "trait", goal: "共通の振る舞いを定義する",
  points: [
    "<code>trait</code> は TS / Go の <b>interface</b> に近い。",
    "<code>impl トレイト for 型 { ... }</code> で実装する。",
    "トレイトにデフォルト実装を書ける。実装側は必要なものだけ書けばよい。",
    "必須メソッドを実装し忘れるとコンパイルエラー。"
  ],
  code: `trait Greet {
    fn name(&self) -> String;
    fn hello(&self) -> String {
        format!("Hello, {}", self.name())
    }
}

struct Yu;

impl Greet for Yu {
    fn name(&self) -> String { "Yu".to_string() }
}

fn main() {
    println!("{}", Yu.hello());
}`,
  quiz: [
    { q: "trait に最も近い他言語の概念は？",
      choices: ["interface", "class", "enum", "package"],
      answer: 0, why: "ただし既存の型（i32 など）にも後から実装できるのが Rust の強み。" },
    { q: "出力は？", code: `trait Greet {\n    fn name(&self) -> String;\n    fn hello(&self) -> String {\n        format!("Hello, {}", self.name())\n    }\n}\nstruct Yu;\nimpl Greet for Yu {\n    fn name(&self) -> String { "Yu".into() }\n}\nprintln!("{}", Yu.hello());`,
      choices: ["Hello, Yu", "Yu", "コンパイルエラー（hello 未実装）", "Hello, "],
      answer: 0, why: "hello はデフォルト実装が使われる。" },
    { q: "このコードは？", code: `trait Speak { fn speak(&self) -> String; }\nstruct Dog;\nimpl Speak for Dog {}`,
      choices: ["コンパイルエラー", "OK（空の文字列を返す）", "実行時にpanic", "警告だけ"],
      answer: 0, why: "デフォルト実装のない speak を実装していない。" }
  ]
},
{
  id: 19, title: "ジェネリクス", goal: "型をパラメータにして使い回す",
  points: [
    "<code>fn f&lt;T&gt;(x: T)</code> で任意の型を受け取れる。",
    "T に何ができるかは<b>トレイト境界</b>で指定：<code>T: PartialOrd + Copy</code>。",
    "<code>fn f(x: impl Display)</code> は <code>fn f&lt;T: Display&gt;(x: T)</code> の省略形。",
    "コンパイル時に型ごとのコードが作られるので、実行時コストはない。"
  ],
  code: `use std::fmt::Display;

fn largest<T: PartialOrd + Copy>(v: &[T]) -> T {
    let mut m = v[0];
    for &x in v {
        if x > m { m = x; }
    }
    m
}

fn show(x: impl Display) {
    println!("[{x}]");
}

fn main() {
    println!("{}", largest(&[3, 7, 2]));
    println!("{}", largest(&[1.5, 0.2]));
    show("ok");
}`,
  quiz: [
    { q: "<code>largest(&[3, 7, 2])</code> の結果は？",
      choices: ["7", "3", "2", "コンパイルエラー"],
      answer: 0, why: "i32 は PartialOrd + Copy を満たす。" },
    { q: "このコードは？", code: `fn show<T>(x: T) {\n    println!("{}", x);\n}`,
      choices: ["コンパイルエラー", "OK", "実行時にpanic", "警告だけ"],
      answer: 0, why: "T が表示できる保証がない。<code>T: std::fmt::Display</code> を付ける。" },
    { q: "<code>fn f(x: impl Display)</code> と同じ意味なのは？",
      choices: ["fn f<T: Display>(x: T)", "fn f(x: Display)", "fn f(x: &dyn Any)", "fn f<T>(x: T)"],
      answer: 0, why: "引数位置の impl Trait はジェネリクスの省略記法。" }
  ]
},
{
  id: 20, title: "ライフタイム入門", goal: "参照の「有効期間」を読めるようになる",
  points: [
    "ライフタイム <code>'a</code> は「この参照がいつまで有効か」の印。",
    "<code>fn longest&lt;'a&gt;(a: &'a str, b: &'a str) -> &'a str</code>：戻り値は a と b の両方が生きている間だけ有効。",
    "多くの関数では<b>省略規則</b>により書かなくてよい。",
    "関数内のローカル変数への参照は返せない。所有する値（String）を返す。"
  ],
  code: `fn longest<'a>(a: &'a str, b: &'a str) -> &'a str {
    if a.len() > b.len() { a } else { b }
}

fn make() -> String {
    String::from("hi") // 参照ではなく所有権ごと返す
}

fn main() {
    println!("{}", longest("rust", "go"));
    println!("{}", make());
}`,
  quiz: [
    { q: "<code>longest&lt;'a&gt;</code> の <code>'a</code> が意味するのは？",
      choices: ["戻り値の参照は a と b の両方が有効な間だけ使える", "戻り値は永遠に有効", "a と b の長さが同じ", "a を所有する"],
      answer: 0, why: "ライフタイムは寿命を延ばすものではなく、関係をコンパイラに伝える注釈。" },
    { q: "このコードは？", code: `fn make() -> &String {\n    let s = String::from("hi");\n    &s\n}`,
      choices: ["コンパイルエラー", "hi への参照を返す", "実行時にpanic", "警告だけ"],
      answer: 0, why: "s は関数を抜けると解放されるので、その参照は返せない。<code>-> String</code> にする。" },
    { q: "多くの関数でライフタイムを書かなくていい理由は？",
      choices: ["ライフタイム省略規則があるから", "実行時にチェックされるから", "GCがあるから", "参照は全部 'static だから"],
      answer: 0, why: "引数の参照が1つなら、戻り値は自動でそれと同じライフタイムになる、など。" }
  ]
},
{
  id: 21, title: "クロージャとイテレータ", goal: "map / filter / collect で書く",
  points: [
    "クロージャは <code>|x| x * 2</code>（JSのアロー関数に相当）。外の変数も使える。",
    "<code>iter()</code> は参照、<code>into_iter()</code> は所有権ごと要素を取り出す。",
    "<code>map</code> や <code>filter</code> は<b>遅延評価</b>。<code>collect</code> や <code>for</code> で初めて動く。",
    "<code>collect</code> は結果の型を注釈で指定する（<code>Vec&lt;i32&gt;</code> など）。"
  ],
  code: `fn main() {
    let v = vec![1, 2, 3, 4];
    let r: Vec<i32> = v
        .into_iter()
        .filter(|x| x % 2 == 0)
        .map(|x| x * 10)
        .collect();
    println!("{:?}", r);

    let k = 3;
    let f = |x: i32| x * k;
    println!("{}", f(5));
}`,
  quiz: [
    { q: "出力は？", code: `let v = vec![1, 2, 3, 4];\nlet r: Vec<i32> = v.into_iter()\n    .filter(|x| x % 2 == 0)\n    .map(|x| x * 10)\n    .collect();\nprintln!("{:?}", r);`,
      choices: ["[20, 40]", "[10, 30]", "[2, 4]", "[10, 20, 30, 40]"],
      answer: 0, why: "偶数 2,4 を残して10倍。" },
    { q: "このコードを実行すると何が出力される？", code: `let v = vec![1, 2, 3];\nlet it = v.iter().map(|x| {\n    println!("{x}");\n    x * 2\n});`,
      choices: ["何も出力されない", "1 2 3", "2 4 6", "コンパイルエラー"],
      answer: 0, why: "イテレータは遅延評価。collect や for で消費するまで map の中身は動かない（未使用の警告は出る）。" },
    { q: "出力は？", code: `let k = 3;\nlet f = |x: i32| x * k;\nprintln!("{}", f(5));`,
      choices: ["15", "8", "5", "コンパイルエラー"],
      answer: 0, why: "クロージャは外側の k をキャプチャできる（普通の fn はできない）。" }
  ]
}
];
