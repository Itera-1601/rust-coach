# ハンズオン編（CodeCrafters の Build your own X 形式）の教材データ
# build.py がこれを読んで src/handson.gen.js を生成する
# code 内で行頭が "+" の行は「このステージで追加した行」としてハイライトされる
# full: "mygrep" などを指定すると handson/<name>/src/main.rs の全体を「完成コード」として表示

PROJECTS = [
  ("grep", "grep を作る"),
  ("shell", "Shell を作る"),
  ("http", "HTTPサーバーを作る"),
  ("redis", "Redis を作る"),
  ("git", "Git を作る"),
]

STAGES = []
def S(**kw):
    STAGES.append(kw)

# ───────────────────────── grep ─────────────────────────
S(id=201, project="grep", title="入力とパターンを受け取る", goal="標準入力・コマンドライン引数・終了コード",
  points=[
    "これから6日で、正規表現の一部を自作した <code>grep</code> を作る。使い方は <code>echo \"apple123\" | mygrep -E \"\\d\"</code>。",
    "一致したら<b>終了コード 0</b>、しなければ <b>1</b> を返す。シェルの <code>if</code> や <code>&amp;&amp;</code> はこの終了コードで成功・失敗を判定する。",
    "引数は <code>env::args()</code>、標準入力は <code>io::stdin().read_to_string()</code> で読む。",
    "最初のステージは「パターンがただの文字列で、入力に含まれるか」だけ。<code>contains</code> で済む。"
  ],
  code=r'''use std::env;
use std::io::{self, Read};
use std::process;

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.len() < 3 || args[1] != "-E" {
        eprintln!("使い方: mygrep -E <パターン>");
        process::exit(2);
    }
    let pattern = &args[2];

    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    if input.contains(pattern.as_str()) {
        process::exit(0); // 見つかった
    } else {
        process::exit(1); // 見つからない
    }
}''',
  check="standalone",
  compare=[["TS", "<code>process.stdin</code> を読み、<code>process.exit(0)</code> / <code>process.exit(1)</code>"],
           ["Ruby", "<code>$stdin.read</code> と <code>exit(0)</code> / <code>exit(1)</code>"]],
  quiz=[
    dict(q="<code>echo \"apple\" | mygrep -E \"z\"</code> の終了コードは？",
         choices=["1", "0", "2", "何も返らない"], why="見つからないときは 1。使い方を間違えたときは 2 にしている。"),
    dict(q="一致したら終了コード 0 を返すと、何がうれしい？",
         choices=["mygrep -E x && echo found のように、シェルで成功・失敗を判定できる", "処理が速くなる", "結果が画面に表示される", "メモリが解放される"],
         why="Unix のコマンドは「0 = 成功」が約束事。grep も一致したかどうかを終了コードで伝える。"),
    dict(q="使い方のメッセージを <code>println!</code> ではなく <code>eprintln!</code> で出す理由は？",
         choices=["標準エラー出力に出して、パイプで次のコマンドに流れる出力と混ざらないようにするため", "赤い文字で表示されるから", "速いから", "改行が入らないから"],
         why="<code>mygrep ... | wc -l</code> のようにつないでも、エラーメッセージは画面にだけ出る。"),
  ])

S(id=202, project="grep", title="\\d と \\w", goal="パターンを部品に分けて、再帰で照合する",
  points=[
    "<code>\\d</code>（数字）や <code>\\w</code>（英数字と <code>_</code>）が入ると <code>contains</code> では無理。パターンを「1文字ぶんの条件」の列に<b>パース</b>してから照合する。",
    "1文字ぶんの条件を enum <code>Atom</code> で表す。新しい種類を足すときはバリアントを増やすだけ。",
    "<code>match_here</code> は「先頭の1文字を判定して、残りは自分自身に任せる」<b>再帰</b>関数。",
    "パターンはテキストのどの位置から一致してもよいので、開始位置を1つずつずらして試す。"
  ],
  code=r'''enum Atom {
    Char(char), // a
    Digit,      // \d
    Word,       // \w
}

fn matches_atom(atom: &Atom, c: char) -> bool {
    match atom {
        Atom::Char(x) => *x == c,
        Atom::Digit => c.is_ascii_digit(),
        Atom::Word => c.is_ascii_alphanumeric() || c == '_',
    }
}

// パターンをテキストの「先頭から」当てはめる
fn match_here(atoms: &[Atom], text: &[char]) -> bool {
    let Some((atom, rest)) = atoms.split_first() else {
        return true; // パターンを使い切った = 一致
    };
    match text.first() {
        Some(&c) if matches_atom(atom, c) => match_here(rest, &text[1..]),
        _ => false,
    }
}

fn is_match(atoms: &[Atom], input: &str) -> bool {
    let text: Vec<char> = input.chars().collect();
    // 開始位置を 0, 1, 2, ... とずらして試す
    (0..=text.len()).any(|i| match_here(atoms, &text[i..]))
}''',
  check="standalone-lib",
  compare=[["TS", "<code>/\\d/.test(s)</code> — 普段は組み込みの正規表現を使う。今回はその中身を作る"],
           ["Ruby", "<code>s.match?(/\\d/)</code>。Ruby の正規表現エンジン（Onigmo）も同じくバックトラック型"]],
  quiz=[
    dict(q="<code>\"abc123\"</code> に <code>\\d</code> で照合すると？",
         choices=["一致する（終了コード 0）", "一致しない", "パニック", "\\d は文字の d として扱われる"],
         why="開始位置を4文字目（1）までずらしたところで一致する。"),
    dict(q="<code>let Some((atom, rest)) = atoms.split_first() else { return true; };</code> は何をしている？",
         choices=["空でなければ先頭と残りに分け、空なら true を返して関数を抜ける", "最初の要素を削除する", "すべての要素をループする", "空ならパニックする"],
         why="let-else。パターンに合わなかったときだけ else に入り、そこでは必ず return などで抜ける必要がある。"),
    dict(q="<code>match_here</code> を再帰で書く利点は？",
         choices=["「先頭1文字を判定して、残りは同じ関数に任せる」と仕様どおり素直に書ける", "必ず速くなる", "メモリを使わない", "コンパイルが速い"],
         why="この後 + や ? が入ると「残りを別の位置から試す」が必要になり、再帰の形がさらに効いてくる。"),
  ])

S(id=203, project="grep", title="文字クラス [abc]", goal="[...] と [^...] をパースする",
  points=[
    "<code>[abc]</code> は「a・b・c のどれか1文字」、<code>[^abc]</code> は「それ以外の1文字」。",
    "<code>Atom</code> に <code>Class(Vec&lt;char&gt;, bool)</code> を追加する（bool は否定かどうか）。",
    "パースでは <code>[</code> を見つけたら、<code>position</code> で <code>]</code> の位置を探し、間の文字を集める。",
    "判定は <code>set.contains(&amp;c) != neg</code> の1行。「含まれる」と「否定」が食い違ったときに true になる。"
  ],
  code=r'''enum Atom {
    Char(char),
    Digit,
    Word,
+    Class(Vec<char>, bool), // [abc] / [^abc]（bool は否定）
}

// parse の中: '[' を見つけたら ']' までを集める
+'[' => {
+    let close = chars[i..]
+        .iter()
+        .position(|&c| c == ']')
+        .map(|n| i + n)
+        .expect("] がありません");
+    let mut set = chars[i + 1..close].to_vec();
+    let neg = set.first() == Some(&'^');
+    if neg {
+        set.remove(0);
+    }
+    i = close;
+    Atom::Class(set, neg)
+}

fn matches_atom(atom: &Atom, c: char) -> bool {
    match atom {
        // ...（Char / Digit / Word は前回と同じ）
+        Atom::Class(set, neg) => set.contains(&c) != *neg,
    }
}''',
  compare=[["TS / Ruby", "文字クラスの書き方は同じ。<code>/[^aeiou]/</code>"]],
  quiz=[
    dict(q="<code>\"aaa\"</code> に <code>[^a]</code> で照合すると？",
         choices=["一致しない（終了コード 1）", "一致する", "パニック", "空文字に一致する"],
         why="どの位置の文字も a なので、「a 以外の1文字」は見つからない。"),
    dict(q="<code>chars[i..].iter().position(|&amp;c| c == ']')</code> の戻り値の型は？",
         choices=["Option<usize>", "usize", "Result<usize, Error>", "char"],
         why="見つからないこともあるので Option。ここでは <code>expect</code> で「なければ止める」にしている。"),
    dict(q="<code>set.contains(&amp;c) != *neg</code> が true になるのは？（neg = 否定かどうか）",
         choices=["否定なしで含まれるとき、または否定ありで含まれないとき", "含まれるときだけ", "否定ありのときだけ", "いつも true"],
         why="bool 同士の <code>!=</code> は XOR（排他的論理和）として使える。"),
  ])

S(id=204, project="grep", title="アンカー ^ と $", goal="「先頭から」「末尾まで」を表す",
  points=[
    "<code>^log</code> は行の先頭が log、<code>dog$</code> は行の末尾が dog のときだけ一致。",
    "パースの最初に <code>^</code> と <code>$</code> を取り除き、<code>Pattern</code> 構造体の <code>start</code> / <code>end</code> に記録する。",
    "<code>start</code> なら開始位置 0 からだけ試す。",
    "<code>end</code> なら、パターンを使い切った時点でテキストも残っていない必要がある。"
  ],
  code=r'''+struct Pattern {
+    start: bool, // ^ で始まる
+    end: bool,   // $ で終わる
+    tokens: Vec<Token>,
+}

// parse の最初
+let start = chars.first() == Some(&'^');
+if start {
+    chars.remove(0);
+}
+let end = chars.last() == Some(&'$');
+if end {
+    chars.pop();
+}

fn match_here(tokens: &[Token], text: &[char], end: bool) -> bool {
    let Some((tok, rest)) = tokens.split_first() else {
+        // $ があればテキストも終わっている必要がある
+        return !end || text.is_empty();
    };
    // ...
}

fn is_match(pattern: &Pattern, input: &str) -> bool {
    let text: Vec<char> = input.chars().collect();
+    if pattern.start {
+        return match_here(&pattern.tokens, &text, pattern.end);
+    }
    (0..=text.len()).any(|i| match_here(&pattern.tokens, &text[i..], pattern.end))
}''',
  quiz=[
    dict(q="<code>\"slog\"</code> に <code>^log</code> で照合すると？",
         choices=["一致しない", "一致する", "パニック", "\"log\" の部分だけ返す"],
         why="start が true なので位置 0 からしか試さない。s と l が合わない。"),
    dict(q="<code>\"dogs\"</code> に <code>dog$</code> で照合すると？",
         choices=["一致しない", "一致する", "\"dog\" で止まって一致", "パニック"],
         why="パターンを使い切った時点で s が残っているので、<code>!end || text.is_empty()</code> が false。"),
    dict(q="<code>chars.first() == Some(&amp;'^')</code> で <code>&amp;'^'</code> と書く理由は？",
         choices=["first() は Option<&char>（参照）を返すので、比べる側も参照にする", "'^' が特殊文字だから", "コピーを避けるため", "パターンマッチのため"],
         why="Vec の first() は要素を借りて返す。型を揃えないと比較できない。"),
  ])

S(id=205, project="grep", title="+ と ?（バックトラック）", goal="くり返しを表す量指定子",
  points=[
    "<code>a+</code> は a が1回以上、<code>a?</code> は0回か1回。<code>Token { atom, quant }</code> に「何回くり返すか」を持たせる。",
    "<code>?</code> は「使う場合」と「使わない場合」の<b>両方を試し</b>、どちらかが成功すれば OK（<code>||</code>）。",
    "<code>+</code> は取れるだけ取ってから、1文字ずつ戻して残りを試す。これが<b>バックトラック</b>。",
    "例：<code>^a+ab$</code> と <code>aaab</code>。a+ が aaa まで取ると残りの ab が合わないので、aa まで戻すと成功する。"
  ],
  code=r'''+enum Quant {
+    One,       // ちょうど1回
+    OneOrMore, // +
+    ZeroOrOne, // ?
+}

+struct Token {
+    atom: Atom,
+    quant: Quant,
+}

fn match_here(tokens: &[Token], text: &[char], end: bool) -> bool {
    let Some((tok, rest)) = tokens.split_first() else {
        return !end || text.is_empty();
    };
    let first_ok = matches!(text.first(), Some(&c) if matches_atom(&tok.atom, c));
+    match tok.quant {
+        Quant::One => first_ok && match_here(rest, &text[1..], end),
+        Quant::ZeroOrOne => {
+            (first_ok && match_here(rest, &text[1..], end)) || match_here(rest, text, end)
+        }
+        Quant::OneOrMore => {
+            let mut n = 0;
+            while n < text.len() && matches_atom(&tok.atom, text[n]) {
+                n += 1;
+            }
+            // 取れるだけ取ってから、1文字ずつ戻して試す
+            (1..=n).rev().any(|k| match_here(rest, &text[k..], end))
+        }
+    }
}''',
  quiz=[
    dict(q="<code>\"caat\"</code> に <code>ca?t</code> で照合すると？",
         choices=["一致しない", "一致する", "パニック", "\"cat\" に直して一致"],
         why="a は0回か1回まで。c・a・a・t では a が2回ある。"),
    dict(q="<code>(1..=n).rev().any(|k| ...)</code> の動きは？",
         choices=["k を n から 1 まで減らしながら試し、どれか1つ成功した時点で true", "1 から n まで全部試して、全部成功なら true", "n 回だけ試す", "ランダムな順で試す"],
         why="any は成功した時点で止まる（短絡評価）。rev で「長い方から」試すのが貪欲マッチ。"),
    dict(q="<code>matches!(text.first(), Some(&amp;c) if matches_atom(&amp;tok.atom, c))</code> は何を返す？",
         choices=["パターンに合えば true、合わなければ false", "一致した文字", "Option<char>", "マッチした位置"],
         why="<code>matches!</code> は「match してパターンに合うか」を bool で返すマクロ。ガード（if）も書ける。"),
  ])

S(id=206, project="grep", title="ワイルドカード . と全体", goal="完成コードを通して読む",
  points=[
    "<code>.</code> は「任意の1文字」。<code>Atom::Any</code> を足し、判定は常に true。",
    "全体の流れ：引数を読む → パターンを <code>parse</code> → <code>is_match</code> → 終了コード。",
    "実用には <b>regex crate</b> を使う。有限オートマトン方式で、どんな入力でも時間が爆発しない（この実装のバックトラックは、パターンによっては指数的に遅くなる）。",
    "発展：<code>|</code>（選択）、<code>( )</code> グループ、後方参照 <code>\\1</code> など。CodeCrafters の grep チャレンジもこの方向に進む。"
  ],
  code=r'''enum Atom {
    Char(char),
    Digit,
    Word,
+    Any, // .
    Class(Vec<char>, bool),
}

// parse の中
+'.' => Atom::Any,

fn matches_atom(atom: &Atom, c: char) -> bool {
    match atom {
        // ...
+        Atom::Any => true,
        Atom::Class(set, neg) => set.contains(&c) != *neg,
    }
}''',
  full="mygrep",
  quiz=[
    dict(q="<code>\"dog\"</code> に <code>d.g</code> で照合すると？",
         choices=["一致する", "一致しない", ". という文字を探す", "パニック"],
         why=". は任意の1文字なので o に合う。"),
    dict(q="本番のコードで正規表現を使うなら？",
         choices=["regex crate を使う", "この自作エンジンを使う", "Rust には正規表現がない", "必ず手書きのループにする"],
         why="regex crate は安全で速い。自作は「中で何が起きているか」を理解するため。"),
    dict(q="この実装（バックトラック型）の弱点は？",
         choices=["パターンと入力によっては、試す組み合わせが爆発的に増えて遅くなる", "日本語を扱えない", "メモリリークする", "1文字のパターンしか扱えない"],
         why="いわゆる ReDoS。Ruby や JS の正規表現エンジンにも同じ弱点がある。"),
  ])

# ───────────────────────── Shell ─────────────────────────
S(id=211, project="shell", title="REPL を作る", goal="プロンプトを出して1行ずつ読む",
  points=[
    "これから6日で、bash のような<b>シェル</b>を作る。入力されたコマンドを読み、実行し、結果を出す。",
    "この「読む→実行→表示→くり返し」を <b>REPL</b>（Read-Eval-Print Loop）と呼ぶ。<code>loop</code> で書く。",
    "<code>print!</code> は改行しないので出力がバッファに溜まったままになる。<code>flush()</code> で強制的に画面に出す。",
    "<code>read_line</code> が <code>0</code>（1バイトも読めなかった）を返したら入力の終わり（Ctrl-D）。<code>break</code> で抜けないと無限ループになる。まだコマンドは何も知らないので、それ以外は <code>xxx: command not found</code>。"
  ],
  code=r'''use std::io::{self, Write};

fn main() {
    loop {
        print!("$ ");
        io::stdout().flush().unwrap();

        let mut line = String::new();
        if io::stdin().read_line(&mut line).unwrap() == 0 {
            break; // Ctrl-D（入力の終わり）
        }
        let cmd = line.trim();
        println!("{cmd}: command not found");
    }
}''',
  check="standalone",
  compare=[["TS", "<code>readline</code> の <code>rl.prompt()</code> と <code>rl.on(\"line\", ...)</code>"],
           ["Ruby", "<code>loop { print \"$ \"; line = gets ... }</code>（Ruby も出力のバッファリングは同じ）"]],
  quiz=[
    dict(q="<code>flush()</code> を忘れると？",
         choices=["\"$ \" が表示されないまま入力待ちになることがある", "コンパイルエラー", "入力が読めない", "プログラムが終了する"],
         why="標準出力は改行が来るまで溜めることがある。プロンプトのように改行しない出力では flush が必要。"),
    dict(q="<code>read_line</code> で読んだ文字列の末尾には？",
         choices=["改行 \\n が付いている", "何も付いていない", "NUL 文字", "$ が付いている"],
         why="だから <code>trim()</code> で取り除いている。"),
    dict(q="REPL の E は？",
         choices=["Eval（評価・実行）", "Exit", "Echo", "Error"],
         why="Read（読む）→ Eval（実行）→ Print（表示）→ Loop（くり返す）。"),
  ])

S(id=212, project="shell", title="exit と echo", goal="コマンドと引数に分けて分岐する",
  points=[
    "<code>split_whitespace</code> で入力を単語に分け、<code>split_first</code> で「コマンド名」と「引数」に分ける。",
    "空行は <code>let-else</code> で <code>continue</code>（何もせず次のループへ）。",
    "<code>match cmd</code> で組み込みコマンドを分岐。<code>echo</code> は引数をスペースでつないで表示。",
    "<code>exit 3</code> は終了コード 3 で終わる。数値でなければ 0。"
  ],
  code=r'''+let parts: Vec<&str> = line.split_whitespace().collect();
+let Some((&cmd, args)) = parts.split_first() else {
+    continue; // 空行
+};

+match cmd {
+    "exit" => {
+        let code = args.first().and_then(|s| s.parse().ok()).unwrap_or(0);
+        std::process::exit(code);
+    }
+    "echo" => println!("{}", args.join(" ")),
+    _ => println!("{cmd}: command not found"),
+}''',
  quiz=[
    dict(q="<code>echo hello   world</code>（スペース3つ）の出力は？",
         choices=["hello world", "hello   world", "helloworld", "[\"hello\", \"world\"]"],
         why="split_whitespace は連続する空白をまとめて区切るので、単語は2つ。join(\" \") でスペース1つでつなぐ。"),
    dict(q="<code>exit abc</code> と入力すると、終了コードは？",
         choices=["0", "1", "パニックする", "abc"],
         why="parse が失敗 → ok() で None → and_then も None → unwrap_or(0)。"),
    dict(q="<code>parts.split_first()</code> が返すのは？",
         choices=["Option<(&T, &[T])>：先頭の要素と残りのスライス", "最初の要素だけ", "2つの Vec", "Result"],
         why="空なら None。中身があれば「先頭」と「残り全部」に分けて借用で返す（コピーしない）。"),
  ])

S(id=213, project="shell", title="type と PATH", goal="環境変数 PATH から実行ファイルを探す",
  points=[
    "<code>type ls</code> は「ls が組み込みか、どこにある実行ファイルか」を教えるコマンド。",
    "コマンドの場所は環境変数 <b>PATH</b>（<code>/usr/local/bin:/usr/bin:...</code>）のディレクトリを順に探す。",
    "<code>env::split_paths</code> で <code>:</code> 区切りを分け、<code>find</code> で最初に見つかったものを返す。",
    "Option を返す関数の中では <code>?</code> が使える。PATH がなければその場で None。"
  ],
  code=r'''+const BUILTINS: [&str; 5] = ["exit", "echo", "type", "pwd", "cd"];

+// PATH の各ディレクトリから、name という実行ファイルを探す
+fn find_in_path(name: &str) -> Option<PathBuf> {
+    let path = env::var("PATH").ok()?;
+    env::split_paths(&path)
+        .map(|dir| dir.join(name))
+        .find(|p| p.is_file())
+}

// match cmd の中
+"type" => {
+    for &name in args {
+        if BUILTINS.contains(&name) {
+            println!("{name} is a shell builtin");
+        } else if let Some(p) = find_in_path(name) {
+            println!("{name} is {}", p.display());
+        } else {
+            println!("{name}: not found");
+        }
+    }
+}''',
  compare=[["TS", "<code>process.env.PATH.split(\":\")</code>"],
           ["Ruby", "<code>ENV[\"PATH\"].split(File::PATH_SEPARATOR)</code>"]],
  quiz=[
    dict(q="<code>env::var(\"PATH\").ok()?</code> の動きは？",
         choices=["PATH がなければ None を返して関数を抜け、あれば中身の String を取り出す", "PATH がなければパニック", "PATH がなければ空文字", "常に Result を返す"],
         why="<code>ok()</code> で Result を Option に変換し、<code>?</code> で None なら早期 return。"),
    dict(q="PATH が <code>/usr/local/bin:/usr/bin</code> で、両方に ls がある。<code>type ls</code> は？",
         choices=["ls is /usr/local/bin/ls", "ls is /usr/bin/ls", "両方表示される", "ls is a shell builtin"],
         why="find は最初に見つかったものを返す。PATH は前に書いたものが優先。"),
    dict(q="<code>type nosuch</code>（存在しない）の出力は？",
         choices=["nosuch: not found", "nosuch: command not found", "何も出ない", "パニック"],
         why="組み込みでもなく、PATH にも見つからない場合の分岐。"),
  ])

S(id=214, project="shell", title="外部コマンドを実行する", goal="子プロセスを起動して待つ",
  points=[
    "組み込みでないコマンドは、PATH で見つかった実行ファイルを<b>子プロセス</b>として起動する。",
    "<code>Command::new(cmd).args(args).status()</code> で実行し、終わるまで待つ。",
    "子プロセスは親（シェル）の標準入出力を引き継ぐので、<code>ls</code> の出力はそのまま画面に出る。",
    "結果を文字列として受け取りたいときは <code>.output()</code>。"
  ],
  code=r'''_ => match find_in_path(cmd) {
+    Some(_) => {
+        // 子プロセスを起動して、終わるまで待つ
+        if let Err(e) = Command::new(cmd).args(args).status() {
+            println!("{cmd}: {e}");
+        }
+    }
    None => println!("{cmd}: command not found"),
},''',
  compare=[["TS", "<code>spawnSync(cmd, args, { stdio: \"inherit\" })</code>"],
           ["Ruby", "<code>system(cmd, *args)</code>"]],
  quiz=[
    dict(q="<code>.status()</code> は何をする？",
         choices=["子プロセスを起動し、終わるまで待って終了ステータスを返す", "起動だけして待たない", "出力を文字列で返す", "プロセスの一覧を返す"],
         why="待たずに進めたいなら <code>.spawn()</code>。"),
    dict(q="<code>.output()</code> と <code>.status()</code> の違いは？",
         choices=["output は子の出力を受け取って返す（画面には出ない）", "違いはない", "output は非同期", "output は終了を待たない"],
         why="Ruby の <code>`ls`</code>（バッククォート）≒ output、<code>system</code> ≒ status。"),
    dict(q="<code>ls -d /tmp</code> の出力が画面に出るのはなぜ？",
         choices=["子プロセスが親の標準出力を引き継ぐから", "シェルが出力をコピーしているから", "println! しているから", "ls が特別だから"],
         why="Command はデフォルトで標準入出力を親から引き継ぐ（status の場合）。"),
  ])

S(id=215, project="shell", title="pwd と cd", goal="作業ディレクトリと、組み込みが必要な理由",
  points=[
    "<code>pwd</code> は <code>env::current_dir()</code>、<code>cd</code> は <code>env::set_current_dir()</code>。",
    "<code>cd</code> は外部コマンドにできない。子プロセスがディレクトリを変えても、親（シェル）には影響しないから。",
    "<code>~</code> は環境変数 HOME に置き換える。<code>strip_prefix('~')</code> で「~ で始まるなら残りを取り出す」。",
    "失敗したら <code>cd: /nope: No such file or directory</code>。"
  ],
  code=r'''+"pwd" => println!("{}", env::current_dir().unwrap().display()),
+"cd" => {
+    let home = env::var("HOME").unwrap_or_default();
+    let target = match args.first() {
+        None => home,
+        Some(dir) => match dir.strip_prefix('~') {
+            Some(rest) => format!("{home}{rest}"),
+            None => dir.to_string(),
+        },
+    };
+    if env::set_current_dir(Path::new(&target)).is_err() {
+        println!("cd: {target}: No such file or directory");
+    }
+}''',
  quiz=[
    dict(q="<code>cd</code> をシェルの組み込みにする理由は？",
         choices=["子プロセスで作業ディレクトリを変えても、親のシェルには反映されないから", "速いから", "PATH にないから", "権限が必要だから"],
         why="プロセスごとに作業ディレクトリを持っている。変えたいのはシェル自身のもの。"),
    dict(q="HOME が /root のとき、<code>cd ~/work</code> の移動先は？",
         choices=["/root/work", "~/work というフォルダ", "/work", "/root"],
         why="strip_prefix('~') で \"/work\" が残り、HOME とつなげる。"),
    dict(q="<code>dir.strip_prefix('~')</code> の戻り値は？",
         choices=["Option<&str>", "String", "bool", "Result<&str, Error>"],
         why="~ で始まらなければ None。Ruby の <code>delete_prefix</code> と違い「付いていたか」も分かる。"),
  ])

S(id=216, project="shell", title="仕上げと次の一歩", goal="完成コードを通して読む",
  points=[
    "全体の流れ：プロンプト → 1行読む（終わりなら break）→ 単語に分ける → 組み込みか外部コマンドかで分岐。",
    "組み込み（exit / echo / type / pwd / cd）はシェル自身が処理し、それ以外は PATH から探して子プロセスで実行する。",
    "本物のシェルにあって、まだないもの：クォート（<code>'a b'</code>）、パイプ <code>|</code>、リダイレクト <code>&gt;</code>、変数展開 <code>$HOME</code>。",
    "パイプは <code>Stdio::piped()</code> で前のコマンドの出力を次のコマンドの入力につなげば作れる。"
  ],
  code=r'''match cmd {
    "exit" => { /* 終了コードを付けて終わる */ }
    "echo" => println!("{}", args.join(" ")),
    "type" => { /* 組み込みか、PATH のどこにあるか */ }
    "pwd" => println!("{}", env::current_dir().unwrap().display()),
    "cd" => { /* シェル自身の作業ディレクトリを変える */ }
    _ => { /* PATH から探して子プロセスで実行 */ }
}''',
  full="mysh",
  quiz=[
    dict(q="<code>read_line</code> が <code>Ok(0)</code> を返すのは？",
         choices=["入力が終わったとき（EOF）", "空行を入力したとき", "エラーのとき", "1文字だけ入力したとき"],
         why="空行でも改行 1 バイトは読むので 0 にはならない。"),
    dict(q="このシェルで <code>echo 'a   b'</code> と入力すると？",
         choices=["'a b'", "a   b", "a b", "エラー"],
         why="クォートを解釈していないので、\"'a\" と \"b'\" の2単語になる。本物のシェルは a   b と表示する。"),
    dict(q="パイプ（<code>ls | grep x</code>）を作るのに使うのは？",
         choices=["Stdio::piped()", "thread::spawn", "Mutex", "BufReader だけ"],
         why="1つ目の子プロセスの stdout を、2つ目の stdin に渡す。"),
  ])

# ───────────────────────── HTTP ─────────────────────────
S(id=221, project="http", title="TCP で接続を受ける", goal="HTTP の土台は TCP 上のテキスト",
  points=[
    "これから7日で、フレームワークを使わずに HTTP サーバーを作る。axum が裏でやっていることが見えてくる。",
    "HTTP は <b>TCP</b> の上でやりとりする<b>テキストのプロトコル</b>。改行は <code>\\r\\n</code>（CRLF）。",
    "<code>TcpListener::bind</code> でポートを開き、<code>incoming()</code> で接続を1つずつ受け取る。",
    "最小のレスポンスは <code>HTTP/1.1 200 OK\\r\\n\\r\\n</code>（ステータス行＋空行）。"
  ],
  code=r'''use std::io::Write;
use std::net::TcpListener;

fn main() -> std::io::Result<()> {
    let listener = TcpListener::bind("127.0.0.1:4221")?;
    for stream in listener.incoming() {
        let mut stream = stream?;
        stream.write_all(b"HTTP/1.1 200 OK\r\n\r\n")?;
    }
    Ok(())
}''',
  check="standalone-nomain-run",
  compare=[["TS", "<code>net.createServer(socket =&gt; socket.write(...))</code>"],
           ["Ruby", "<code>server = TCPServer.new(4221); client = server.accept</code>"]],
  quiz=[
    dict(q="<code>b\"HTTP/1.1 200 OK\\r\\n\\r\\n\"</code> の <code>b</code> は？",
         choices=["バイト列リテラル（&[u8; N]）", "太字", "バイナリファイル", "ブロック"],
         why="ソケットに書くのはバイト列。文字列なら <code>.as_bytes()</code> でも同じ。"),
    dict(q="HTTP の改行コードは？",
         choices=["\\r\\n（CRLF）", "\\n だけ", "\\r だけ", "決まっていない"],
         why="ヘッダの終わりは空行、つまり <code>\\r\\n\\r\\n</code>。"),
    dict(q="このサーバーに <code>curl localhost:4221/abc</code> すると？",
         choices=["200 が返る（リクエストを読んでいないので何でも 200）", "404 が返る", "接続できない", "パニック"],
         why="次のステージでリクエストを読んで、パスで分岐する。"),
  ])

S(id=222, project="http", title="リクエスト行とパス", goal="1行目を読んで分岐する",
  points=[
    "リクエストの1行目は <code>GET /echo/abc HTTP/1.1</code>。メソッド・パス・バージョンをスペースで分ける。",
    "<code>BufReader::new(stream)</code> で包むと <code>read_line</code> で1行ずつ読める。",
    "<code>match (メソッド, パス)</code> のようにタプルで分岐すると、ルーティング表のように書ける。",
    "どれにも当てはまらなければ <code>404 Not Found</code>。"
  ],
  code=r'''+fn read_request(stream: &TcpStream) -> std::io::Result<Request> {
+    let mut reader = BufReader::new(stream);
+
+    // 1行目（リクエスト行）: "GET /echo/abc HTTP/1.1"
+    let mut line = String::new();
+    reader.read_line(&mut line)?;
+    let mut it = line.split_whitespace();
+    let method = it.next().unwrap_or("").to_string();
+    let path = it.next().unwrap_or("/").to_string();
+    // ...
+}

fn handle(mut stream: TcpStream, dir: &str) -> std::io::Result<()> {
    let req = read_request(&stream)?;
+    let res = match (req.method.as_str(), req.path.as_str()) {
+        ("GET", "/") => response("200 OK", "text/plain", b""),
+        _ => response("404 Not Found", "text/plain", b""),
+    };
    stream.write_all(&res)?;
    Ok(())
}''',
  quiz=[
    dict(q="<code>\"GET /abc HTTP/1.1\".split_whitespace()</code> の2つ目は？",
         choices=["\"/abc\"", "\"GET\"", "\"HTTP/1.1\"", "\"abc\""],
         why="メソッド → パス → バージョンの順。"),
    dict(q="<code>req.method.as_str()</code> と書く理由は？",
         choices=["String のままでは \"GET\" のような文字列リテラルのパターンと照合できないから", "速くするため", "所有権を移すため", "小文字にするため"],
         why="match のパターンの \"GET\" は &str。String を &str にしてから比べる。"),
    dict(q="<code>GET /nope</code> のレスポンスは？",
         choices=["404 Not Found", "200 OK", "500", "接続が切れる"],
         why="<code>_ =&gt;</code> の分岐に入る。"),
  ])

S(id=223, project="http", title="/echo とレスポンスの組み立て", goal="ヘッダとボディを返す",
  points=[
    "ボディを返すには <code>Content-Type</code> と <code>Content-Length</code> ヘッダが要る。",
    "<code>Content-Length</code> は<b>バイト数</b>（文字数ではない）。日本語は1文字3バイト。",
    "レスポンスを作る処理は <code>response</code> 関数にまとめる。",
    "<code>(\"GET\", p) if p.starts_with(\"/echo/\")</code> の <code>if</code> は<b>マッチガード</b>。パターンに条件を足せる。"
  ],
  code=r'''+fn response(status: &str, content_type: &str, body: &[u8]) -> Vec<u8> {
+    let mut res = format!(
+        "HTTP/1.1 {status}\r\nContent-Type: {content_type}\r\nContent-Length: {}\r\n\r\n",
+        body.len()
+    )
+    .into_bytes();
+    res.extend_from_slice(body);
+    res
+}

// handle の match の中
+("GET", p) if p.starts_with("/echo/") => {
+    response("200 OK", "text/plain", p["/echo/".len()..].as_bytes())
+}''',
  quiz=[
    dict(q="ボディが「こんにちは」のとき、Content-Length は？",
         choices=["15", "5", "10", "Content-Length は不要"],
         why="UTF-8 で1文字3バイト × 5文字。<code>body.len()</code> はバイト数を返すので正しく計算できる。"),
    dict(q="<code>(\"GET\", p) if p.starts_with(\"/echo/\") =&gt;</code> の <code>if</code> は何？",
         choices=["マッチガード（パターンに合ったうえで、条件も満たすときだけこの分岐）", "else のない if 文", "ループ", "型チェック"],
         why="パターンだけでは書けない条件を足せる。"),
    dict(q="<code>format!(...).into_bytes()</code> は何をする？",
         choices=["String を Vec<u8> に変換する（中身のコピーなし）", "文字列を暗号化する", "バイト数を数える", "文字列を複製する"],
         why="into_ が付くメソッドは「所有権ごと別の型に変える」ことが多い。"),
  ])

S(id=224, project="http", title="ヘッダを読む", goal="User-Agent を返す",
  points=[
    "ヘッダは <code>Name: value</code> の行が<b>空行まで</b>続く。",
    "<code>split_once(':')</code> で最初のコロンだけで分ける（値の中のコロンは残す）。",
    "ヘッダ名は大文字小文字を区別しないので、小文字にそろえて <code>HashMap</code> に入れる。",
    "<code>GET /user-agent</code> で、送られてきた User-Agent をそのまま返す。"
  ],
  code=r'''// read_request の中: 空行が来るまで "Name: value"
+let mut headers = HashMap::new();
+loop {
+    let mut h = String::new();
+    reader.read_line(&mut h)?;
+    let h = h.trim_end();
+    if h.is_empty() {
+        break;
+    }
+    if let Some((k, v)) = h.split_once(':') {
+        headers.insert(k.trim().to_lowercase(), v.trim().to_string());
+    }
+}

// handle の match の中
+("GET", "/user-agent") => {
+    let ua = req.headers.get("user-agent").cloned().unwrap_or_default();
+    response("200 OK", "text/plain", ua.as_bytes())
+}''',
  compare=[["TS", "Express の <code>req.get(\"user-agent\")</code>（大文字小文字を区別しない）"],
           ["Ruby", "Rack の <code>env[\"HTTP_USER_AGENT\"]</code>"]],
  quiz=[
    dict(q="<code>\"Host: localhost:4221\".split_once(':')</code> は？",
         choices=["Some((\"Host\", \" localhost:4221\"))", "Some((\"Host\", \" localhost\"))", "[\"Host\", \" localhost\", \"4221\"]", "None"],
         why="最初のコロンで2つに分けるだけ。値の前のスペースは trim で取る。"),
    dict(q="ヘッダ名を小文字にそろえる理由は？",
         choices=["HTTP のヘッダ名は大文字小文字を区別しないので、User-Agent も user-agent も同じに扱うため", "HashMap は大文字を入れられないから", "見た目のため", "速くするため"],
         why="curl は User-Agent、別のクライアントは user-agent と送ることがある。"),
    dict(q="<code>.get(\"user-agent\").cloned().unwrap_or_default()</code> でヘッダがないときは？",
         choices=["空文字になる", "パニック", "None が返る", "\"user-agent\" が返る"],
         why="get → Option<&String>、cloned → Option<String>、unwrap_or_default → なければ String::default()（空）。"),
  ])

S(id=225, project="http", title="複数の接続を同時にさばく", goal="接続ごとにスレッドを立てる",
  points=[
    "今までは1接続ずつ順番に処理していた。遅いクライアントが1人いると、後ろが全員待たされる。",
    "接続ごとに <code>thread::spawn</code> で別スレッドに任せる。",
    "<code>move</code> で <code>stream</code> と <code>dir</code> の所有権をスレッドに渡す。<code>dir</code> はループのたびに <code>clone</code> する。",
    "本番ではスレッド数を抑える（スレッドプール）か、tokio の非同期にする。axum は後者。"
  ],
  code=r'''for stream in listener.incoming() {
    let stream = stream?;
+    let dir = dir.clone();
+    // 接続ごとにスレッドを立てる
+    thread::spawn(move || {
+        if let Err(e) = handle(stream, &dir) {
+            eprintln!("error: {e}");
+        }
+    });
}''',
  compare=[["TS", "Node.js はスレッドを増やさず、イベントループで多数の接続を待つ"],
           ["Ruby", "Puma などのアプリサーバーがスレッドプールで同時にさばく"]],
  quiz=[
    dict(q="<code>thread::spawn(move || ...)</code> に <code>move</code> が必要な理由は？",
         choices=["stream と dir の所有権をスレッドに渡すため", "スレッドを速くするため", "非同期にするため", "コピーを作るため"],
         why="スレッドはループの外まで生き続けるかもしれないので、借用ではなく所有権ごと渡す。"),
    dict(q="<code>let dir = dir.clone();</code> を消すと？",
         choices=["コンパイルエラー（1回目のループで dir が move され、2回目に使えない）", "動くが遅くなる", "全スレッドで同じ dir を共有する", "実行時にパニック"],
         why="「value moved here, in previous iteration of loop」というエラーになる。"),
    dict(q="接続ごとにスレッドを作る方式の弱点は？",
         choices=["接続が大量に来るとスレッドが増えすぎてメモリを食う", "1接続しか処理できない", "データ競合が起きる", "コンパイルできない"],
         why="だからスレッドプールや、少ないスレッドで多数のタスクを回す tokio が使われる。"),
  ])

S(id=226, project="http", title="ファイルを返す", goal="ディレクトリのファイルを配信する",
  points=[
    "<code>myhttp --directory /tmp/files</code> で起動し、<code>GET /files/a.txt</code> でそのファイルを返す。",
    "<code>fs::read</code> はバイト列で読むので、画像なども返せる。種類は <code>application/octet-stream</code>。",
    "ファイルがなければ <code>404</code>。",
    "注意：パスに <code>../</code> が入ると、指定したフォルダの外のファイルまで読めてしまう（<b>パストラバーサル</b>）。本番では必ず確認する。"
  ],
  code=r'''+("GET", p) if p.starts_with("/files/") => {
+    let path = format!("{dir}/{}", &p["/files/".len()..]);
+    match fs::read(&path) {
+        Ok(data) => response("200 OK", "application/octet-stream", &data),
+        Err(_) => response("404 Not Found", "text/plain", b""),
+    }
+}''',
  quiz=[
    dict(q="<code>GET /files/none</code>（存在しない）のレスポンスは？",
         choices=["404 Not Found", "200 と空のボディ", "500", "パニックしてサーバーが落ちる"],
         why="fs::read が Err を返すので 404 の分岐に入る。"),
    dict(q="生のリクエストで <code>GET /files/../../etc/passwd</code> が来ると、この実装では？",
         choices=["フォルダの外のファイルが読めてしまう", "自動で 403 になる", "Rust が防いでくれる", "404 になる"],
         why="Rust はメモリ安全だが、ロジックの穴は防げない。パスを正規化して、指定フォルダの中か確認する必要がある。"),
    dict(q="<code>fs::read_to_string</code> ではなく <code>fs::read</code> を使う理由は？",
         choices=["画像などテキストでないファイルも扱えるから", "速いから", "エラーにならないから", "非同期だから"],
         why="read_to_string は UTF-8 として読めないとエラーになる。"),
  ])

S(id=227, project="http", title="POST とボディ", goal="完成コードを通して読む",
  points=[
    "<code>POST /files/b.txt</code> で送られてきたボディをファイルに保存し、<code>201 Created</code> を返す。",
    "ボディの長さは <code>Content-Length</code> ヘッダで知る。<code>read_exact</code> でちょうどその長さだけ読む。",
    "本物の HTTP サーバーには、keep-alive（接続の再利用）、chunked 転送、gzip 圧縮、タイムアウト…と、まだまだ仕事がある。",
    "axum（その下の hyper）はこれらを全部やってくれる。自作すると、そのありがたみと仕組みが分かる。"
  ],
  code=r'''// read_request の最後: Content-Length バイトだけ読む
+let len: usize = headers
+    .get("content-length")
+    .and_then(|v| v.parse().ok())
+    .unwrap_or(0);
+let mut body = vec![0; len];
+reader.read_exact(&mut body)?;

// handle の match の中
+("POST", p) if p.starts_with("/files/") => {
+    let path = format!("{dir}/{}", &p["/files/".len()..]);
+    fs::write(&path, &req.body)?;
+    response("201 Created", "text/plain", b"")
+}''',
  full="myhttp",
  quiz=[
    dict(q="Content-Length なしで POST されると？",
         choices=["長さ 0 として空のファイルが保存される", "パニック", "404", "ボディを最後まで読む"],
         why="unwrap_or(0) で 0 になり、空の Vec を読む。"),
    dict(q="<code>read_exact(&amp;mut body)</code> の動きは？",
         choices=["body がちょうど埋まるまで読む。足りずに接続が切れたらエラー", "読めた分だけ読む", "全部読むまで待つ", "1行だけ読む"],
         why="TCP は1回の read で全部届くとは限らない。read_exact は届くまでくり返し読んでくれる。"),
    dict(q="POST で保存に成功したときのステータスは？",
         choices=["201 Created", "200 OK", "204 No Content", "302 Found"],
         why="「新しく作った」ことを表すのが 201。"),
  ])

# ───────────────────────── Redis ─────────────────────────
S(id=231, project="redis", title="PING に PONG を返す", goal="tokio で TCP サーバーを立てる",
  points=[
    "これから6日で、インメモリのキーバリューストア <b>Redis</b> を作る。tokio を使った非同期サーバー。",
    "クライアント（redis-cli）とは TCP のポート 6379 で、<b>RESP</b> という形式でやりとりする。",
    "最初は何が来ても <code>+PONG\\r\\n</code> を返すだけ。<code>+</code> は「シンプル文字列」の印。",
    "<code>write_all</code> は <code>AsyncWriteExt</code> トレイトのメソッド。<code>use</code> しないと使えない。"
  ],
  code=r'''use tokio::io::AsyncWriteExt;
use tokio::net::TcpListener;

#[tokio::main]
async fn main() -> std::io::Result<()> {
    let listener = TcpListener::bind("127.0.0.1:6379").await?;
    loop {
        let (mut socket, _) = listener.accept().await?;
        socket.write_all(b"+PONG\r\n").await?;
    }
}''',
  check="tokio",
  compare=[["TS", "ioredis などのクライアントが話しているのがこの RESP"],
           ["Ruby", "redis gem も同じ RESP でサーバーと話している"]],
  quiz=[
    dict(q="<code>+PONG\\r\\n</code> の <code>+</code> は？",
         choices=["RESP のシンプル文字列の印", "足し算", "成功を表すステータスコード", "改行"],
         why="RESP は先頭の1文字で種類を表す：+ 文字列、- エラー、$ バルク文字列、* 配列、: 整数。"),
    dict(q="<code>socket.write_all(...).await</code> の <code>.await</code> の意味は？",
         choices=["書き込みが終わるまで、このタスクを一時停止して待つ（その間スレッドは他のタスクを動かせる）", "スレッドを止める", "書き込みを後回しにする", "エラーを無視する"],
         why="Day の async/await の回と同じ。I/O 待ちの間に他の接続を処理できる。"),
    dict(q="<code>use tokio::io::AsyncWriteExt;</code> を消すと？",
         choices=["write_all が見つからずコンパイルエラー", "同期版が使われる", "動くが遅い", "警告だけ"],
         why="トレイトのメソッドは、そのトレイトがスコープに入っていないと呼べない。"),
  ])

S(id=232, project="redis", title="複数のクライアントと連続コマンド", goal="接続ごとにタスクを起動する",
  points=[
    "1つの接続から何度もコマンドが来る。<code>loop</code> で読み続ける。",
    "<code>read</code> が <code>0</code> を返したら、相手が接続を閉じた合図。",
    "クライアントごとに <code>tokio::spawn</code> でタスクを起動する。OS スレッドより<b>ずっと軽い</b>ので、数万接続でも平気。",
    "<code>Ok(0) | Err(_) =&gt;</code> の <code>|</code> は「どちらかのパターンに合えば」。"
  ],
  code=r'''+async fn handle(mut socket: TcpStream) {
+    let mut buf = [0u8; 1024];
+    loop {
+        let n = match socket.read(&mut buf).await {
+            Ok(0) | Err(_) => return, // 切断された
+            Ok(n) => n,
+        };
+        println!("{} バイト受信", n);
+        if socket.write_all(b"+PONG\r\n").await.is_err() {
+            return;
+        }
+    }
+}

// main の loop の中
let (socket, _) = listener.accept().await?;
+tokio::spawn(handle(socket));''',
  check="tokio-lib",
  quiz=[
    dict(q="<code>socket.read(...)</code> が <code>Ok(0)</code> を返すのは？",
         choices=["相手が接続を閉じたとき", "空のコマンドが来たとき", "エラーのとき", "まだ何も届いていないとき"],
         why="まだ届いていないときは await で待つ。0 は「もう何も来ない」の意味。"),
    dict(q="<code>tokio::spawn</code> と <code>thread::spawn</code> の違いは？",
         choices=["tokio::spawn は OS スレッドを作らず、少数のスレッドで多数のタスクを切り替えて動かす", "違いはない", "tokio::spawn は1つしか起動できない", "thread::spawn の方が軽い"],
         why="I/O 待ちが多いサーバーで、接続数ぶんのスレッドを作らずに済む。"),
    dict(q="<code>Ok(0) | Err(_) =&gt; return</code> の <code>|</code> は？",
         choices=["どちらかのパターンに合えばこの分岐", "ビット演算の OR", "パイプ", "クロージャの引数"],
         why="match のパターンは <code>|</code> で並べられる。"),
  ])

S(id=233, project="redis", title="RESP を解析して ECHO", goal="配列形式のコマンドを読む",
  points=[
    "コマンドは配列で届く：<code>*2\\r\\n$4\\r\\nECHO\\r\\n$3\\r\\nhey\\r\\n</code> → [\"ECHO\", \"hey\"]。",
    "<code>*2</code> が要素数、<code>$4</code> がその次の文字列の長さ。",
    "失敗しうる手順が続くパースは、<code>Option</code> を返す関数にして <code>?</code> を並べるとすっきり書ける。",
    "ECHO の返事は<b>バルク文字列</b>：<code>$3\\r\\nhey\\r\\n</code>。"
  ],
  code=r'''+// "*2\r\n$4\r\nECHO\r\n$3\r\nhey\r\n" → ["ECHO", "hey"]
+fn parse_resp(buf: &[u8]) -> Option<Vec<String>> {
+    let text = std::str::from_utf8(buf).ok()?;
+    let mut lines = text.split("\r\n");
+    let count: usize = lines.next()?.strip_prefix('*')?.parse().ok()?;
+    let mut parts = Vec::with_capacity(count);
+    for _ in 0..count {
+        let _len = lines.next()?; // "$4" のような長さの行
+        parts.push(lines.next()?.to_string());
+    }
+    Some(parts)
+}

+fn bulk(s: &str) -> String {
+    format!("${}\r\n{s}\r\n", s.len())
+}''',
  quiz=[
    dict(q="<code>parse_resp(b\"*1\\r\\n$4\\r\\nPING\\r\\n\")</code> は？",
         choices=["Some([\"PING\"])", "Some([\"*1\", \"$4\", \"PING\"])", "None", "Some([\"4\", \"PING\"])"],
         why="要素数1、長さ行を読み飛ばして PING を取る。"),
    dict(q="<code>bulk(\"hey\")</code> の結果は？",
         choices=["\"$3\\r\\nhey\\r\\n\"", "\"+hey\\r\\n\"", "\"hey\"", "\"*1\\r\\nhey\\r\\n\""],
         why="$ のあとにバイト数、改行、中身、改行。"),
    dict(q="<code>.strip_prefix('*')?</code> の動きは？",
         choices=["先頭が * でなければ None を返して関数を抜ける", "* を全部消す", "* がなければパニック", "* を追加する"],
         why="TS で if (!x) return null; を何度も書くところを、? 1文字ずつで書ける。"),
  ])

S(id=234, project="redis", title="SET と GET", goal="全クライアントでデータを共有する",
  points=[
    "データは全クライアントで共有する → <code>Arc&lt;Mutex&lt;HashMap&gt;&gt;</code>（スレッドと Mutex の回と同じ形）。",
    "<code>type Db = ...</code> で長い型に別名を付ける。",
    "接続ごとに <code>db.clone()</code> して渡す。複製されるのは Arc（ポインタ）だけで、中身は1つ。",
    "ないキーの GET は「null バルク文字列」<code>$-1\\r\\n</code> を返す。"
  ],
  code=r'''+type Db = Arc<Mutex<HashMap<String, Entry>>>;

// execute の match の中
+"SET" => {
+    let (Some(key), Some(value)) = (cmd.get(1), cmd.get(2)) else {
+        return "-ERR wrong number of arguments\r\n".to_string();
+    };
+    // ...（有効期限は次のステージ）
+    db.lock().unwrap().insert(key.clone(), entry);
+    simple("OK")
+}
+"GET" => {
+    let Some(key) = cmd.get(1) else {
+        return NULL.to_string();
+    };
+    let mut map = db.lock().unwrap();
+    match map.get(key) {
+        // ...（期限切れのチェックは次のステージ）
+        Some(e) => bulk(&e.value),
+        None => NULL.to_string(),
+    }
+}

// main
+let db: Db = Arc::new(Mutex::new(HashMap::new()));
loop {
    let (socket, _) = listener.accept().await?;
+    let db = db.clone();
+    tokio::spawn(handle(socket, db));
}''',
  quiz=[
    dict(q="存在しないキーに <code>GET nokey</code> すると？",
         choices=["$-1\\r\\n（null）", "+OK\\r\\n", "-ERR\\r\\n", "空のバルク文字列 $0\\r\\n\\r\\n"],
         why="「空文字」と「存在しない」を区別するため、長さ -1 で null を表す。"),
    dict(q="<code>type Db = Arc&lt;Mutex&lt;...&gt;&gt;;</code> は何をしている？",
         choices=["長い型に別名を付けるだけ（新しい型は作らない）", "新しい構造体を定義する", "トレイトを実装する", "グローバル変数を作る"],
         why="TS の <code>type Db = ...</code> と同じ感覚。"),
    dict(q="async の中なのに std の <code>Mutex</code> で問題ない理由は？",
         choices=["ロックを持ったまま .await しないから", "tokio が自動で変換するから", "Mutex は async に対応しているから", "実は問題がある"],
         why="execute は普通の関数で、ロック中に待ちが入らない。ロック中に await するなら tokio::sync::Mutex を使う。"),
  ])

S(id=235, project="redis", title="有効期限 PX", goal="時間で消えるキー",
  points=[
    "<code>SET key value PX 100</code> は 100 ミリ秒後に期限切れになる。",
    "期限は <code>Instant::now() + Duration::from_millis(ms)</code>。期限なしもあるので <code>Option&lt;Instant&gt;</code>。",
    "GET のときに期限切れなら削除して null を返す（<b>遅延削除</b>。本物の Redis はこれに加えて定期的にも掃除する）。",
    "<code>is_some_and(|t| ...)</code> は「Some で、かつ条件を満たす」。"
  ],
  code=r'''+struct Entry {
+    value: String,
+    expires: Option<Instant>,
+}

// SET の中: SET key value PX 100
+let expires = match (cmd.get(3).map(|s| s.to_uppercase()), cmd.get(4)) {
+    (Some(opt), Some(ms)) if opt == "PX" => ms
+        .parse()
+        .ok()
+        .map(|ms| Instant::now() + Duration::from_millis(ms)),
+    _ => None,
+};

// GET の match の中
+Some(e) if e.expires.is_some_and(|t| Instant::now() >= t) => {
+    map.remove(key); // 期限切れは消して「ない」と返す
+    NULL.to_string()
+}''',
  quiz=[
    dict(q="<code>SET t v PX 100</code> の 200 ミリ秒後に <code>GET t</code> すると？",
         choices=["$-1\\r\\n（null）", "$1\\r\\nv\\r\\n", "-ERR expired", "+OK"],
         why="期限を過ぎているので削除して null を返す。"),
    dict(q="<code>e.expires.is_some_and(|t| Instant::now() &gt;= t)</code> が true になるのは？",
         choices=["期限が設定されていて、すでに過ぎているとき", "期限が設定されているとき", "期限が設定されていないとき", "まだ期限前のとき"],
         why="None（期限なし）なら false。"),
    dict(q="時刻に <code>SystemTime</code> ではなく <code>Instant</code> を使う理由は？",
         choices=["Instant は単調に増えるので、システム時刻を変更されても経過時間がずれない", "Instant の方が精度が低いから", "SystemTime は使えないから", "Instant は日付も扱えるから"],
         why="経過時間を測るなら Instant、日時を表示するなら SystemTime。"),
  ])

S(id=236, project="redis", title="エラー応答と全体", goal="完成コードを通して読む",
  points=[
    "コマンド名は <code>to_uppercase</code> してから比べる（<code>ping</code> も <code>PING</code> も同じ）。",
    "知らないコマンドは <code>-ERR ...</code>（<code>-</code> はエラーの印）。",
    "この実装の限界：1回の read に1コマンドが入る前提（複数まとめて送る<b>パイプライン</b>に未対応）、1024 バイトを超えるコマンド、値の中の <code>\\r\\n</code>。",
    "発展：ファイルへの保存（RDB）、レプリケーション、Pub/Sub。CodeCrafters の Redis チャレンジはここまで進む。"
  ],
  code=r'''fn execute(cmd: &[String], db: &Db) -> String {
+    let name = cmd.first().map(|s| s.to_uppercase()).unwrap_or_default();
    match name.as_str() {
        "PING" => simple("PONG"),
        "ECHO" => bulk(cmd.get(1).map(String::as_str).unwrap_or("")),
        // ...SET / GET
+        _ => format!("-ERR unknown command '{name}'\r\n"),
    }
}''',
  full="myredis",
  quiz=[
    dict(q="<code>HELLO</code>（未対応のコマンド）を送ると？",
         choices=["-ERR unknown command 'HELLO'\\r\\n", "+OK\\r\\n", "接続が切れる", "パニック"],
         why="<code>_ =&gt;</code> の分岐でエラー応答を作る。"),
    dict(q="小文字の <code>ping</code> を送ると？",
         choices=["+PONG\\r\\n", "-ERR unknown command", "$4\\r\\nping\\r\\n", "何も返らない"],
         why="比べる前に大文字にそろえている。"),
    dict(q="この実装で、2つのコマンドを1回でまとめて送られると？",
         choices=["最初の1つだけ処理され、2つ目は無視される", "両方処理される", "パニック", "接続が切れる"],
         why="parse_resp は先頭の配列しか読んでいない。直すには、読んだ分を覚えておいて続きを解析する。"),
  ])

# ───────────────────────── Git ─────────────────────────
S(id=241, project="git", title="init と .git の中身", goal="Git の正体はフォルダとファイル",
  points=[
    "これから5日で、Git の中身（オブジェクト）を読み書きするコマンドを作る。",
    "Git の正体は <code>.git</code> フォルダ。<code>objects/</code> に全データ、<code>refs/</code> にブランチ、<code>HEAD</code> に今のブランチ。",
    "保存されるデータ（<b>オブジェクト</b>）は主に3種類：ファイルの中身 <b>blob</b>、ディレクトリ <b>tree</b>、<b>commit</b>。",
    "<code>fs::create_dir_all</code> は途中のフォルダもまとめて作る（<code>mkdir -p</code>）。"
  ],
  code=r'''Some("init") => {
    fs::create_dir_all(".git/objects")?;
    fs::create_dir_all(".git/refs")?;
    fs::write(".git/HEAD", "ref: refs/heads/main\n")?;
    println!("Initialized git directory");
}''',
  quiz=[
    dict(q="<code>.git/HEAD</code> の中身は？",
         choices=["ref: refs/heads/main（今いるブランチへの参照）", "最新コミットの内容", "ファイル一覧", "リモートの URL"],
         why="HEAD は「今どこにいるか」を指すだけの小さなファイル。"),
    dict(q="<code>fs::create_dir_all</code> に当たるコマンドは？",
         choices=["mkdir -p", "mkdir", "touch", "rm -rf"],
         why="すでにあってもエラーにならない点も同じ。"),
    dict(q="Git の主なオブジェクト3種類は？",
         choices=["blob・tree・commit", "file・folder・branch", "add・commit・push", "HEAD・index・remote"],
         why="ブランチやタグは、オブジェクトを指す「名札」（refs）にすぎない。"),
  ])

S(id=242, project="git", title="cat-file でオブジェクトを読む", goal="zlib の展開とヘッダ",
  points=[
    "オブジェクトは zlib で圧縮されて <code>.git/objects/3b/18e5...</code> に保存される（ハッシュの先頭2文字がフォルダ名）。",
    "展開すると <code>blob 12\\0hello world\\n</code>。「種類 サイズ」のあとに NUL（<code>\\0</code>）、その後ろが中身。",
    "<code>flate2</code> crate の <code>ZlibDecoder</code> は <code>Read</code> トレイトを実装しているので、ファイルと同じように読める。",
    "NUL の位置は <code>position(|&amp;b| b == 0)</code> で探す。"
  ],
  code=r'''+// ハッシュの先頭2文字がディレクトリ、残りがファイル名
+fn object_path(hash: &str) -> String {
+    format!(".git/objects/{}/{}", &hash[..2], &hash[2..])
+}

+// オブジェクトを読む: zlib を展開 → "種類 サイズ\0中身"
+fn read_object(hash: &str) -> std::io::Result<(String, Vec<u8>)> {
+    let compressed = fs::read(object_path(hash))?;
+    let mut data = Vec::new();
+    ZlibDecoder::new(&compressed[..]).read_to_end(&mut data)?;
+    let nul = data.iter().position(|&b| b == 0).unwrap();
+    let header = String::from_utf8_lossy(&data[..nul]).to_string();
+    let kind = header.split(' ').next().unwrap().to_string();
+    Ok((kind, data[nul + 1..].to_vec()))
+}''',
  quiz=[
    dict(q="ハッシュが <code>3b18e512...</code> のオブジェクトの保存先は？",
         choices=[".git/objects/3b/18e512...", ".git/objects/3b18e512...", ".git/3b/18e512...", ".git/refs/3b18e512..."],
         why="1つのフォルダにファイルが集中しないよう、先頭2文字で振り分けている。"),
    dict(q="展開後の <code>blob 12\\0hello world\\n</code> の 12 は？",
         choices=["中身のバイト数", "ファイル名の長さ", "行数", "ハッシュの長さ"],
         why="hello world と改行で 12 バイト。"),
    dict(q="<code>ZlibDecoder::new(...).read_to_end(...)</code> と書ける理由は？",
         choices=["ZlibDecoder が Read トレイトを実装しているから", "flate2 の特別な構文だから", "read_to_end が全部の型にあるから", "Vec だから"],
         why="File も TcpStream も ZlibDecoder も Read。トレイトのおかげで同じ書き方で読める。"),
  ])

S(id=243, project="git", title="hash-object でオブジェクトを書く", goal="SHA-1 と内容アドレス",
  points=[
    "ヘッダ <code>blob &lt;サイズ&gt;\\0</code> と中身をつなげたものの <b>SHA-1</b> がハッシュ（オブジェクトの名前）になる。",
    "中身が同じなら必ず同じハッシュ → 同じファイルは1回しか保存されない（<b>内容アドレス</b>）。",
    "ハッシュは 20 バイト。表示や保存先には 16 進の 40 文字に変換する。",
    "zlib で圧縮して保存する。ここで作ったハッシュは本物の <code>git hash-object</code> と一致する。"
  ],
  code=r'''+// オブジェクトを書く: ヘッダを付けて SHA-1 → zlib で圧縮して保存
+fn write_object(kind: &str, content: &[u8]) -> std::io::Result<String> {
+    let mut data = format!("{kind} {}\0", content.len()).into_bytes();
+    data.extend_from_slice(content);
+    let hash = to_hex(&Sha1::digest(&data));
+
+    let path = object_path(&hash);
+    fs::create_dir_all(Path::new(&path).parent().unwrap())?;
+    let mut enc = ZlibEncoder::new(Vec::new(), Compression::default());
+    enc.write_all(&data)?;
+    fs::write(&path, enc.finish()?)?;
+    Ok(hash)
+}

+// バイト列 → "a1b2..." の16進文字列
+fn to_hex(bytes: &[u8]) -> String {
+    bytes.iter().map(|b| format!("{b:02x}")).collect()
+}''',
  quiz=[
    dict(q="中身がまったく同じファイルを2つ hash-object すると？",
         choices=["同じハッシュになり、保存されるオブジェクトは1つ", "別々のハッシュになる", "2つ目はエラー", "ファイル名でハッシュが変わる"],
         why="ハッシュは中身（とヘッダ）だけから計算される。ファイル名は tree の側に入る。"),
    dict(q="SHA-1 を計算する対象は？",
         choices=["\"blob 12\\0\" というヘッダを含めた全体", "中身だけ", "ファイル名と中身", "圧縮後のデータ"],
         why="だから <code>sha1sum a.txt</code> とは違う値になる。"),
    dict(q="<code>format!(\"{b:02x}\")</code> は？",
         choices=["2桁の16進数（足りなければ0で埋める）", "2進数", "小数点以下2桁", "2文字の文字列"],
         why="5 は \"05\"、255 は \"ff\"。"),
  ])

S(id=244, project="git", title="ls-tree でディレクトリを読む", goal="バイナリ形式をスライスで解析する",
  points=[
    "<b>tree</b> はディレクトリを表すオブジェクト。中身は <code>モード 名前\\0</code> + <b>20バイトの生のハッシュ</b> のくり返し。",
    "モード <code>100644</code> は普通のファイル、<code>40000</code> はディレクトリ（中身は別の tree）。",
    "<code>rest = &amp;rest[nul + 21..]</code> のように、スライスを前に進めながら読む。コピーは起きない。",
    "このハッシュはテキストではなく生のバイト列なので、表示するときに16進に変換する。"
  ],
  code=r'''+// tree の中身: "モード 名前\0" + 20バイトのハッシュ、のくり返し
+fn parse_tree(content: &[u8]) -> Vec<(String, String, String)> {
+    let mut entries = Vec::new();
+    let mut rest = content;
+    while !rest.is_empty() {
+        let nul = rest.iter().position(|&b| b == 0).unwrap();
+        let head = String::from_utf8_lossy(&rest[..nul]).to_string();
+        let (mode, name) = head.split_once(' ').unwrap();
+        let hash = to_hex(&rest[nul + 1..nul + 21]);
+        entries.push((mode.to_string(), name.to_string(), hash));
+        rest = &rest[nul + 21..];
+    }
+    entries
+}''',
  quiz=[
    dict(q="tree の中のハッシュは何バイト？",
         choices=["20 バイト（16進にすると40文字）", "40 バイト", "32 バイト", "可変長"],
         why="SHA-1 は 160 ビット = 20 バイト。"),
    dict(q="モード <code>40000</code> のエントリは？",
         choices=["ディレクトリ（そのハッシュは別の tree を指す）", "実行ファイル", "シンボリックリンク", "削除されたファイル"],
         why="100755 は実行可能ファイル、120000 はシンボリックリンク。"),
    dict(q="<code>rest = &amp;rest[nul + 21..];</code> は何をしている？",
         choices=["コピーせずに、残りの部分を指すようにスライスを進める", "配列を切り詰めて削除する", "21 バイトをコピーする", "新しい Vec を作る"],
         why="スライスは「元のデータのどこからどこまで」を指すだけ。"),
  ])

S(id=245, project="git", title="write-tree と全体", goal="再帰でディレクトリを保存する",
  points=[
    "作業フォルダを再帰的にたどり、ファイルは blob、フォルダは <code>write_tree</code> 自身を呼んで tree にする。",
    "エントリを名前順に並べるので、同じ中身なら必ず同じハッシュになる（このアプリの検証で、本物の <code>git write-tree</code> と同じハッシュになることを確認済み。ただし Git はフォルダ名を「名前 + /」として並べるので、まれに順序が変わる）。",
    "ファイルを1つ変えると、その blob → 親の tree → … → ルートの tree までハッシュが全部変わる。変更検出が一瞬でできる理由。",
    "発展：commit-tree（tree + 親コミット + 作者 + メッセージ）、clone（smart HTTP と packfile）。CodeCrafters の Git チャレンジは clone まで作る。"
  ],
  code=r'''+// ディレクトリを再帰的に tree オブジェクトにする
+fn write_tree(dir: &Path) -> std::io::Result<String> {
+    let mut entries: Vec<_> = fs::read_dir(dir)?.collect::<Result<_, _>>()?;
+    entries.sort_by_key(|e| e.file_name());
+
+    let mut content = Vec::new();
+    for e in entries {
+        let name = e.file_name().to_string_lossy().to_string();
+        if name == ".git" {
+            continue;
+        }
+        let path = e.path();
+        let (mode, hash) = if path.is_dir() {
+            ("40000", write_tree(&path)?)
+        } else {
+            ("100644", write_object("blob", &fs::read(&path)?)?)
+        };
+        content.extend_from_slice(format!("{mode} {name}\0").as_bytes());
+        content.extend_from_slice(&hex_to_bytes(&hash));
+    }
+    write_object("tree", &content)
+}''',
  full="mygit",
  quiz=[
    dict(q="サブフォルダの中のファイルを1つ書き換えると、ハッシュが変わるのは？",
         choices=["そのファイルの blob と、それを含む tree からルートの tree まで全部", "そのファイルの blob だけ", "ルートの tree だけ", "何も変わらない"],
         why="親の tree は子のハッシュを中身に含むので、変更が上へ伝わる（マークルツリー）。"),
    dict(q="エントリを名前順に並べる理由は？",
         choices=["同じ中身なら、読み込んだ順番に関係なく同じ tree ハッシュにするため", "見やすくするため", "速くするため", "Git の画面表示のため"],
         why="read_dir の順番は OS 次第。並べないと同じフォルダでもハッシュが変わってしまう。"),
    dict(q="<code>.collect::&lt;Result&lt;_, _&gt;&gt;()?</code> は何をしている？",
         choices=["Result のイテレータを、全部 Ok なら Vec に、1つでも Err ならそのエラーにまとめる", "エラーを無視して集める", "最初の要素だけ取る", "Result を Option に変換する"],
         why="collect は「Result の集まり」を「集まりの Result」に裏返せる。"),
  ])
