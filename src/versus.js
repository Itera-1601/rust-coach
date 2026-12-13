// 「比較で見るRust」— 各パートの最後に入る振り返り回（id 101〜106）
LESSONS.push(
{
  id: 101, versus: true, title: "型システムを比べる", goal: "TS・Rubyの型とRustの型は何が違うか",
  points: [
    "<b>TS</b>：静的型だが、コンパイル後は消えてただのJSになる。<code>any</code> や <code>as</code> で簡単に抜けられる。",
    "<b>Ruby</b>：動的型。型の間違いは<b>そのコードを実行したとき</b>に初めてわかる（RBS / Sorbet は任意）。",
    "<b>Rust</b>：静的で厳格。暗黙の変換も抜け道もほぼなく、型がメモリ上の形まで決める。",
    "強み：リファクタリングで直すべき場所をコンパイラが全部教えてくれる。代償：型変換などを自分で書く手間と、コンパイルを通すまでの時間。"
  ],
  code: `fn average(nums: &[i32]) -> f64 {
    let sum: i32 = nums.iter().sum();
    sum as f64 / nums.len() as f64 // 変換はすべて明示
}

fn main() {
    println!("{}", average(&[1, 2, 4]));
}`,
  compare: [["TS", "<code>const n = JSON.parse('\"5\"') as number;<br>n.toFixed(2); // 実行時 TypeError</code><br>型は「信じて」と言えば通ってしまう"],
            ["Ruby", "<code>def add(a, b) = a + b<br>add(1, \"2\") # 実行時 TypeError</code><br>呼ばれるまで気づけない"]],
  quiz: [
    { q: "TSの型情報は、実行時にどうなる？",
      choices: ["消える（ただのJSとして動く）", "実行時にもチェックされる", "Rustと同じくメモリ配置を決める", "エラー時だけ使われる"],
      answer: 0, why: "だから外から来たデータ（JSONなど）は zod などで別途検証が必要になる。" },
    { q: "Rubyで <code>add(1, \"2\")</code> の型の間違いが見つかるのはいつ？",
      choices: ["その行が実行されたとき", "ファイルを読み込んだとき", "bundle install のとき", "見つからない"],
      answer: 0, why: "テストで通らない分岐は、本番で初めて落ちることもある。" },
    { q: "Rustの厳格な型の「代償」として正しいのは？",
      choices: ["i32 → f64 などの変換を自分で書く手間が増える", "実行速度が遅くなる", "実行時に型チェックのコストがかかる", "ジェネリクスが使えない"],
      answer: 0, why: "型チェックはコンパイル時に終わるので、実行時のコストはない。払うのは書く手間とコンパイル時間。" }
  ]
},
{
  id: 102, versus: true, title: "GCなしのメモリ管理", goal: "所有権で何が得られて、何を払っているか",
  points: [
    "<b>TS / Ruby</b>：GC（ガベージコレクタ）が、使われなくなったオブジェクトをいつか回収する。楽だが、解放のタイミングは選べず、GCの一時停止やメモリ使用量の増加がある。",
    "<b>Rust</b>：所有者がスコープを抜けた<b>瞬間</b>に解放される。タイミングがコードを読めばわかる。",
    "同じ仕組みでファイル・ロック・接続も自動で閉じる（RAII）。Rubyの <code>File.open { |f| ... }</code> ブロックを、すべての値でやっているイメージ。",
    "「別の変数が同じオブジェクトを書き換えていた」バグも、借用ルールで防がれる。代償は、所有権と借用を考える学習コスト（Rust最大の山）。"
  ],
  code: `struct Guard(&'static str);

impl Drop for Guard {
    fn drop(&mut self) {
        println!("{} を片付け", self.0);
    }
}

fn main() {
    let _a = Guard("A");
    {
        let _b = Guard("B");
        println!("ブロックの中");
    }
    println!("main の終わり");
}`,
  compare: [["TS", "<code>const b = a</code> は同じオブジェクトを共有。どちらからでも書き換えられ、片方の変更がもう片方に見える"],
            ["Ruby", "同じく共有。後片付けは <code>ensure</code> やブロック付きメソッドで書く"]],
  quiz: [
    { q: "上のコードの出力順は？",
      choices: ["ブロックの中 → B を片付け → main の終わり → A を片付け", "ブロックの中 → main の終わり → B を片付け → A を片付け", "A を片付け → B を片付け → …", "片付けのタイミングは毎回変わる"],
      answer: 0, why: "スコープを抜けた瞬間に drop される。GC言語では「いつ回収されるか」は決まっていない。" },
    { q: "GCのある言語と比べたRustの強みは？",
      choices: ["解放のタイミングが決まっていて、GCによる一時停止がない", "メモリのことを一切考えなくてよい", "コンパイルが速い", "循環参照があっても必ず解放される"],
      answer: 0, why: "代わりに所有権を考える必要がある。なお Rc の循環参照はリークしうる（Weak で回避）。" },
    { q: "TSでよくある「別の変数経由で書き換わっていた」バグがRustで起きにくい理由は？",
      choices: ["書き込みできる参照は同時に1つだけだから", "すべての値が自動でコピーされるから", "変数がすべて不変だから", "GCが監視しているから"],
      answer: 0, why: "共有するなら読み取り専用、書き換えるなら独占。両立できないのがポイント。" }
  ]
},
{
  id: 103, versus: true, title: "null とエラーの扱い", goal: "「ないかも」「失敗するかも」を型で表す意味",
  points: [
    "<b>TS</b>：<code>undefined</code> / <code>null</code>。strictNullChecks で型に出せるが、<code>!</code> や any で抜けられる。例外は型に出ないので、どの関数が throw するかわからない。",
    "<b>Ruby</b>：nil はどこからでも来る（<code>&amp;.</code> で回避）。失敗は raise、または <code>to_i</code> のように「静かに 0 を返す」こともある。",
    "<b>Rust</b>：「ないかも」は <code>Option</code>、「失敗するかも」は <code>Result</code> として<b>戻り値の型に必ず出る</b>。無視するとコンパイルエラーか警告。",
    "代償：毎回扱いを書く必要がある（<code>?</code> や <code>unwrap_or</code> で短くはできる）。"
  ],
  code: `fn parse_age(s: &str) -> Result<u8, String> {
    let n: u8 = s.parse().map_err(|_| format!("数字じゃない: {s}"))?;
    if n > 150 {
        return Err(format!("大きすぎ: {n}"));
    }
    Ok(n)
}

fn main() {
    for s in ["31", "abc", "200"] {
        match parse_age(s) {
            Ok(n) => println!("OK {n}"),
            Err(e) => println!("NG {e}"),
        }
    }
}`,
  compare: [["TS", "<code>function parseAge(s: string): number</code><br>throw するかどうかはシグネチャからわからない"],
            ["Ruby", "<code>Integer(\"abc\")</code> は ArgumentError、<code>\"abc\".to_i</code> は 0（静かに失敗）"]],
  quiz: [
    { q: "TSの <code>function f(): number</code> が例外を投げるかどうかは？",
      choices: ["型からはわからない", "number なら投げない", "コンパイラが警告する", "throws 句で必ず宣言される"],
      answer: 0, why: "Rustなら失敗しうる関数は Result を返すので、シグネチャを見ればわかる。" },
    { q: "Rubyの <code>\"abc\".to_i</code> は 0 を返す。Rustの <code>\"abc\".parse::&lt;i32&gt;()</code> は？",
      choices: ["Err を返す", "0 を返す", "panic", "None を返す"],
      answer: 0, why: "失敗を値として返すので、「0 と失敗の区別がつかない」ことがない。" },
    { q: "上のコードで <code>\"200\"</code> の結果は？",
      choices: ["NG 大きすぎ: 200", "OK 200", "NG 数字じゃない: 200", "panic（u8 に入らない）"],
      answer: 0, why: "u8 は 0〜255 なので 200 は変換できる。その後の 150 チェックで Err になる。" }
  ]
},
{
  id: 104, versus: true, title: "性能とゼロコスト抽象化", goal: "Rustはなぜ速く、どこで差が出るか",
  points: [
    "<b>Ruby</b> はインタプリタ（YJIT で一部をJIT）、<b>TS</b> は V8 などのJSエンジン（JIT）で動く。<b>Rust</b> は事前に機械語へコンパイルされる。",
    "<b>ゼロコスト抽象化</b>：イテレータやジェネリクスで抽象的に書いても、手書きのループと同じくらい速いコードになる。",
    "GCがないので、メモリ使用量が小さく、速度も安定しやすい。",
    "差が大きいのはCPUを使う処理（計算・パース・画像など）。DBや外部APIの待ち時間が中心のWebアプリでは差が縮む。"
  ],
  code: `fn main() {
    let total: u64 = (1..=1_000_000u64)
        .filter(|x| x % 2 == 0)
        .map(|x| x * x)
        .sum();
    // 中間の配列は作られず、1回のループにまとまる
    println!("{total}");
}`,
  compare: [["TS", "<code>arr.filter(...).map(...)</code> は段階ごとに新しい配列を作る"],
            ["Ruby", "<code>select.map</code> も同じ。<code>.lazy</code> を付けると中間配列を作らないが遅くなりがち"]],
  quiz: [
    { q: "「ゼロコスト抽象化」の意味は？",
      choices: ["抽象的に書いても、手書きと同じくらい速いコードになる", "ライブラリが無料", "抽象化すると実行時に消える型がある", "メモリを一切使わない"],
      answer: 0, why: "ジェネリクスは型ごとに展開され、イテレータは1つのループにまとめられる。" },
    { q: "上のコードで、filter と map の間に中間の Vec は作られる？",
      choices: ["作られない", "filter の結果だけ作られる", "2つ作られる", "sum のときに作られる"],
      answer: 0, why: "イテレータは遅延評価で、要素を1つずつ流していく。collect するまで Vec はできない。" },
    { q: "Rustにしても性能差が小さくなりやすいのは？",
      choices: ["DBや外部APIの待ち時間が中心のWebアプリ", "画像の変換処理", "大きなJSONのパース", "数値計算"],
      answer: 0, why: "待ち時間は言語では速くならない。それでも、メモリ使用量の少なさや応答時間の安定は効いてくる。" }
  ]
},
{
  id: 105, versus: true, title: "ツールと配布", goal: "Cargo と単一バイナリの強み",
  points: [
    "<b>Cargo</b> 1つで、ビルド・依存管理・テスト・整形（<code>cargo fmt</code>）・リント（<code>cargo clippy</code>）・ドキュメントまでそろう。",
    "TSは npm / tsc / ESLint / Prettier / Jest…を組み合わせる。Rubyは bundler / rake / RuboCop / RSpec。",
    "配布は<b>実行ファイル1つ</b>。相手の環境に Node.js や Ruby は要らない（Goも同じ強み）。他のOS向けにもビルドできる。",
    "代償：コンパイルが遅い（特に初回や依存が多いとき）。"
  ],
  code: `// ターミナルで実行するコマンド
cargo new mytool
cargo add clap --features derive
cargo fmt          // 整形（Prettier / RuboCop 相当）
cargo clippy       // リント（ESLint / RuboCop 相当）
cargo test
cargo build --release
// → target/release/mytool を渡すだけ`,
  play: false,
  compare: [["TS", "npx で配ると、相手に Node.js が必要。ツールの設定ファイルが増えがち"],
            ["Ruby", "gem install。相手に Ruby（とバージョン管理）が必要"]],
  quiz: [
    { q: "Rust製のCLIを人に渡すとき、相手の環境に必要なものは？",
      choices: ["その OS 向けにビルドした実行ファイルだけ", "Rust のコンパイラ", "Cargo と依存crate", "Node.js"],
      answer: 0, why: "ランタイムを同梱した1ファイルになる。社内ツールの配布がとても楽。" },
    { q: "Prettier や RuboCop に当たる、Rustの標準ツールは？",
      choices: ["cargo fmt と cargo clippy", "rustc --lint", "cargo check だけ", "標準では存在しない"],
      answer: 0, why: "どちらも Rust のインストールに最初から含まれるので、チームで設定を揃えやすい。" },
    { q: "Rustのツールまわりの弱みは？",
      choices: ["コンパイルに時間がかかる", "パッケージマネージャがない", "テストを書く仕組みがない", "Windows で動かない"],
      answer: 0, why: "開発中は <code>cargo check</code>（型チェックだけ）を使うと待ち時間を減らせる。" }
  ]
},
{
  id: 106, versus: true, title: "並行処理と、Rustを選ぶとき", goal: "強み・弱みをまとめて「いつ使うか」を言えるようにする",
  points: [
    "<b>Node.js</b>：シングルスレッド＋イベントループ。CPUを使う重い処理が1つあると、サーバー全体が詰まる。",
    "<b>Ruby</b>：GVL があり、同時に動く Ruby コードは1つ。Rails はプロセスを増やしてさばく。",
    "<b>Rust</b>：tokio がCPUの全コアでタスクを動かす。データ競合はコンパイル時に防がれる（Goもgoroutineで手軽だが、競合は実行時の検出）。",
    "向いている：CLI、高負荷・低遅延なAPI、メモリを抑えたいサービス、Wasm。向いていない：最速で試作したいとき、CRUD中心で Rails で十分なとき、チームが Rust に慣れていないとき。"
  ],
  code: `#[tokio::main]
async fn main() {
    let mut handles = Vec::new();
    for i in 0..4 {
        handles.push(tokio::spawn(async move {
            (1..=1000u64).map(|x| x * i).sum::<u64>()
        }));
    }
    for h in handles {
        println!("{}", h.await.unwrap());
    }
}`,
  compare: [["TS", "1つのリクエストで重い計算をすると、その間ほかのリクエストも待たされる"],
            ["Ruby", "Puma のスレッドを増やしても、Ruby のコードが同時に動くのは1つ（I/O 待ちの間は切り替わる）"]],
  quiz: [
    { q: "Node.js のサーバーで、1つのリクエストが数秒かかる計算をすると？",
      choices: ["その間、他のリクエストも待たされる", "自動で別スレッドに逃がされる", "そのリクエストだけタイムアウトする", "影響はない"],
      answer: 0, why: "イベントループが1本なので、CPUを占有すると全体が止まる。" },
    { q: "Rails（CRuby）でCPUを並列に使うための一般的な方法は？",
      choices: ["プロセスを複数起動する", "スレッドを増やす", "async を付ける", "何もしなくても並列"],
      answer: 0, why: "GVL があるのでスレッドではCPU並列にならない。Puma の worker を増やす。" },
    { q: "Rustが向いていないケースは？",
      choices: ["最短で試作して、需要を確かめたいCRUDアプリ", "社内に配るCLIツール", "高負荷で低遅延が必要なAPI", "メモリの少ない環境で動くサービス"],
      answer: 0, why: "速く作るなら Rails や TS が有利。「速く動かす」「長く安全に保守する」ほど Rust の強みが出る。" }
  ]
}
);
