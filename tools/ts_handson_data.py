# TS・Node タブのハンズオン（Rust 版と同じ題材を TypeScript で作る）
# code の行頭 "+" はこのステージで追加した行。full: tshandson/<name>.ts を完成コードとして表示
# check: "standalone" のコードは tsc で型チェックしてから実行して確認する

PROJECTS = [
  ("grep", "grep を作る（TS）"),
  ("shell", "Shell を作る（TS）"),
  ("http", "HTTPサーバーを作る（TS）"),
  ("redis", "Redis を作る（TS）"),
  ("git", "Git を作る（TS）"),
]

STAGES = []
def S(**kw):
    STAGES.append(kw)

def Q(q, choices, why, code=None):
    d = {"q": q, "choices": choices, "why": why}
    if code: d["code"] = code
    return d

# ───────────────────────── grep ─────────────────────────
S(id=301, project="grep", title="入力とパターンを受け取る", goal="process.argv・標準入力・終了コード",
  points=[
    "Rust 版と同じ <code>grep</code> を TypeScript で作る。使い方は <code>echo \"apple123\" | node mygrep.ts -E \"\\d\"</code>。一致したら終了コード 0、しなければ 1。",
    "引数は <code>process.argv</code>（[0] は node、[1] はスクリプト）。分割代入 <code>const [, , flag, pat] = process.argv</code> で取り出す。",
    "標準入力は <code>readFileSync(0, \"utf8\")</code>（0 は標準入力のファイル番号）。小さな CLI ならこれが一番簡単。",
    "終了コードは <code>process.exitCode = 1</code>。<code>process.exit()</code> と違い、出力を書き終えてから終わる。"
  ],
  code=r'''import { readFileSync } from "node:fs";

const [, , flag, pat] = process.argv;
if (flag !== "-E" || pat === undefined) {
  console.error("使い方: mygrep -E <パターン>");
  process.exit(2);
}

const input = readFileSync(0, "utf8"); // 0 = 標準入力
process.exitCode = input.includes(pat) ? 0 : 1;''',
  check="standalone", run={"stdin": "apple123", "args": ["-E", "123"], "exit": 0},
  compare=[["Rust", "<code>env::args()</code> と <code>io::stdin().read_to_string()</code>、<code>process::exit</code>"],
           ["Ruby", "<code>ARGV</code> と <code>$stdin.read</code>、<code>exit</code>"]],
  quiz=[
    Q("<code>node mygrep.ts -E abc</code> のとき <code>process.argv[2]</code> は？", ["\"-E\"", "\"abc\"", "\"mygrep.ts\"", "node のパス"],
      "[0] が node、[1] がスクリプトのパス、[2] から引数。"),
    Q("<code>readFileSync(0, \"utf8\")</code> の 0 は？", ["標準入力（ファイル記述子 0）", "最初のファイル", "0 バイト目から", "エラーなしの意味"],
      "1 が標準出力、2 が標準エラー出力。"),
    Q("<code>process.exitCode = 1</code> と <code>process.exit(1)</code> の違いは？", ["exitCode は残りの処理と出力が終わってから終了する", "違いはない", "exitCode は 0 以外を設定できない", "exit は非同期"],
      "パイプへの出力が途中で切れるのを防げる。"),
  ])

S(id=302, project="grep", title="\\d と \\w", goal="判別共用体で「1文字の条件」を表す",
  points=[
    "<code>\\d</code> や <code>\\w</code> を扱うため、パターンを「1文字ぶんの条件」（<code>Atom</code>）の配列にパースしてから照合する。",
    "Rust の enum の代わりに、TS では<b>判別共用体</b>：<code>{ kind: \"char\"; c: string } | { kind: \"digit\" } | ...</code>。",
    "<code>switch (a.kind)</code> で分岐すると、各 case で型が絞り込まれる。戻り値の型を書いておけば、case の書き忘れもエラーになる。",
    "<code>matchHere</code> は「先頭を判定して、残りは自分自身に任せる」再帰関数。開始位置を 1 つずつずらして試す。"
  ],
  code=r'''type Atom =
  | { kind: "char"; c: string } // a
  | { kind: "digit" }           // \d
  | { kind: "word" };           // \w

function matchesAtom(a: Atom, c: string): boolean {
  switch (a.kind) {
    case "char": return a.c === c;
    case "digit": return /[0-9]/.test(c);
    case "word": return /[A-Za-z0-9_]/.test(c);
  }
}

// パターンをテキストの「先頭から」当てはめる
function matchHere(atoms: Atom[], text: string[]): boolean {
  if (atoms.length === 0) return true; // 使い切った = 一致
  const [atom, ...rest] = atoms;
  return text.length > 0 && matchesAtom(atom, text[0]) && matchHere(rest, text.slice(1));
}

function isMatch(atoms: Atom[], input: string): boolean {
  const text = Array.from(input); // 文字の配列（絵文字や日本語も 1 文字ずつ）
  for (let i = 0; i <= text.length; i++) {
    if (matchHere(atoms, text.slice(i))) return true;
  }
  return false;
}

console.log(isMatch([{ kind: "digit" }], "abc123"), isMatch([{ kind: "digit" }], "abc"));''',
  check="standalone", run={"out": "true false\n"},
  compare=[["Rust", "<code>enum Atom { Char(char), Digit, Word }</code> + <code>match</code>。TS は判別共用体 + switch で同じことをする"]],
  quiz=[
    Q("<code>input.split(\"\")</code> ではなく <code>Array.from(input)</code> を使う理由は？", ["絵文字など UTF-16 で 2 つ分の文字も 1 文字として扱えるから", "速いから", "split は配列を返さないから", "違いはない"],
      "<code>\"😀\".split(\"\")</code> は壊れた 2 要素になる。Array.from は文字（コードポイント）単位。",
      code='console.log("😀a".split("").length, Array.from("😀a").length);'),
    Q("<code>matchesAtom</code> に新しい kind（\"any\"）を Atom に足して case を書き忘れると？", ["コンパイルエラー（戻り値が boolean にならない経路がある）", "false を返す", "実行時エラー", "警告だけ"],
      "strict では「すべての経路で return していない」とエラーになる。網羅チェックの代わりになる。"),
    Q("<code>const [atom, ...rest] = atoms;</code> は何をしている？", ["先頭の要素と、残りの配列に分ける（分割代入）", "配列をコピーする", "最後の要素を取る", "配列を逆にする"],
      "Rust の <code>split_first()</code> と同じ役目。"),
  ])

S(id=303, project="grep", title="文字クラス [abc]", goal="[...] と [^...] をパースする",
  points=[
    "<code>[abc]</code> は a・b・c のどれか、<code>[^abc]</code> はそれ以外。Atom に <code>{ kind: \"class\"; set: string[]; neg: boolean }</code> を足す。",
    "パース中に <code>[</code> を見つけたら <code>chars.indexOf(\"]\", i)</code> で閉じかっこを探し、間の文字を集める。",
    "見つからなければ -1。例外を投げて使い方の間違いを知らせる。",
    "判定は <code>a.set.includes(c) !== a.neg</code> の1行（bool 同士の !== は XOR）。"
  ],
  code=r'''type Atom =
  | { kind: "char"; c: string }
  | { kind: "digit" }
  | { kind: "word" }
+  | { kind: "class"; set: string[]; neg: boolean }; // [abc] / [^abc]

// parse の中: "[" を見つけたら "]" までを集める
+} else if (c === "[") {
+  const close = chars.indexOf("]", i);
+  if (close === -1) throw new Error("] がありません");
+  const set = chars.slice(i + 1, close);
+  const neg = set[0] === "^";
+  if (neg) set.shift();
+  atom = { kind: "class", set, neg };
+  i = close;

function matchesAtom(a: Atom, c: string): boolean {
  switch (a.kind) {
    // ...
+    case "class": return a.set.includes(c) !== a.neg;
  }
}''',
  quiz=[
    Q("<code>\"aaa\"</code> に <code>[^a]</code> は？", ["一致しない（終了コード 1）", "一致する", "エラー", "空文字に一致"],
      "どの文字も a なので「a 以外」は見つからない。"),
    Q("<code>chars.indexOf(\"]\", i)</code> で見つからないときの戻り値は？", ["-1", "undefined", "null", "例外"],
      "Rust の position は Option を返した。JS は -1 という「特別な値」を返すので、チェックを忘れやすい。"),
    Q("<code>set.shift()</code> は？", ["配列の先頭の要素を取り除く（元の配列が変わる）", "新しい配列を返す", "最後を取り除く", "並び替える"],
      "ここでは自分で作った配列なので、変更して問題ない。"),
  ])

S(id=304, project="grep", title="アンカー ^ と $", goal="先頭・末尾の条件",
  points=[
    "<code>^log</code> は先頭が log、<code>dog$</code> は末尾が dog のときだけ一致。",
    "パースの最初に取り除き、<code>Pattern</code> 型の <code>start</code> / <code>end</code> に記録する。",
    "<code>start</code> なら開始位置 0 からだけ試す。<code>end</code> なら、パターンを使い切ったときにテキストも空である必要がある。",
    "<code>chars.at(-1)</code> で最後の要素（ES2022）。"
  ],
  code=r'''+type Pattern = { start: boolean; end: boolean; tokens: Token[] };

// parse の最初
+const chars = Array.from(p);
+const start = chars[0] === "^";
+if (start) chars.shift();
+const end = chars.at(-1) === "$";
+if (end) chars.pop();

function matchHere(tokens: Token[], text: string[], end: boolean): boolean {
+  if (tokens.length === 0) return !end || text.length === 0;
  // ...
}

function isMatch(pattern: Pattern, input: string): boolean {
  const text = Array.from(input);
+  if (pattern.start) return matchHere(pattern.tokens, text, pattern.end);
  for (let i = 0; i <= text.length; i++) {
    if (matchHere(pattern.tokens, text.slice(i), pattern.end)) return true;
  }
  return false;
}''',
  quiz=[
    Q("<code>\"dogs\"</code> に <code>dog$</code> は？", ["一致しない", "一致する", "エラー", "\"dog\" を返す"],
      "パターンを使い切った時点で s が残っている。"),
    Q("<code>[1, 2, 3].at(-1)</code> は？", ["3", "undefined", "1", "エラー"],
      "負の数で後ろから数える。<code>arr[arr.length - 1]</code> と同じ。"),
    Q("<code>\"slog\"</code> に <code>^log</code> は？", ["一致しない", "一致する", "エラー", "\"log\" に一致"],
      "start が true なので位置 0 からしか試さない。"),
  ])

S(id=305, project="grep", title="+ と ?（バックトラック）", goal="量指定子とくり返し",
  points=[
    "<code>Token = { atom, quant }</code> の quant を、文字列リテラルのユニオン <code>\"one\" | \"oneOrMore\" | \"zeroOrOne\"</code> にする。",
    "<code>?</code> は「使う」「使わない」の両方を試す（<code>||</code>）。",
    "<code>+</code> は取れるだけ取ってから、1文字ずつ戻して残りを試す（<b>バックトラック</b>）。",
    "<code>text.slice(k)</code> は毎回新しい配列を作る。Rust のスライス（コピーなし）と違い、長い入力では遅くなる。本気でやるなら開始位置の数字（index）を渡す。"
  ],
  code=r'''+type Quant = "one" | "oneOrMore" | "zeroOrOne"; // そのまま / + / ?
+type Token = { atom: Atom; quant: Quant };

function matchHere(tokens: Token[], text: string[], end: boolean): boolean {
  if (tokens.length === 0) return !end || text.length === 0;
  const [tok, ...rest] = tokens;
  const firstOk = text.length > 0 && matchesAtom(tok.atom, text[0]);
+  switch (tok.quant) {
+    case "one":
+      return firstOk && matchHere(rest, text.slice(1), end);
+    case "zeroOrOne":
+      return (firstOk && matchHere(rest, text.slice(1), end)) || matchHere(rest, text, end);
+    case "oneOrMore": {
+      let n = 0;
+      while (n < text.length && matchesAtom(tok.atom, text[n])) n++;
+      // 取れるだけ取ってから、1文字ずつ戻して試す
+      for (let k = n; k >= 1; k--) {
+        if (matchHere(rest, text.slice(k), end)) return true;
+      }
+      return false;
+    }
+  }
}''',
  compare=[["Rust", "Rust 版は <code>&amp;text[k..]</code>（スライス）でコピーなし。TS の slice は毎回コピーする"]],
  quiz=[
    Q("<code>\"aaab\"</code> に <code>^a+ab$</code> は？", ["一致する（a+ が aa まで戻ると ab が合う）", "一致しない", "エラー", "無限ループ"],
      "最初は aaa まで取るが、残りの \"b\" が \"ab\" に合わないので 1 文字戻す。"),
    Q("<code>arr.slice(1)</code> は？", ["インデックス 1 以降のコピーを新しい配列で返す", "元の配列から 1 つ削除する", "1 番目の要素を返す", "元の配列を指す"],
      "元は変わらない（イミュータブル）。ただしコピーのコストがかかる。"),
    Q("<code>\"caat\"</code> に <code>ca?t</code> は？", ["一致しない", "一致する", "エラー", "\"cat\" に一致"],
      "a は 0 回か 1 回まで。"),
  ])

S(id=306, project="grep", title="ワイルドカード . と全体", goal="完成コードを通して読む",
  points=[
    "<code>.</code> は任意の1文字。<code>{ kind: \"any\" }</code> を足し、判定は常に true。",
    "流れ：<code>process.argv</code> → <code>parse</code> → <code>isMatch</code> → <code>process.exitCode</code>。",
    "本番では組み込みの <code>RegExp</code> を使う。V8 の正規表現エンジン（Irregexp）もバックトラック型なので、ReDoS（特定の入力で極端に遅くなる）に注意する。",
    "Rust 版との違い：判別共用体 vs enum、Array.from vs chars()、slice のコピー。考え方は同じ。"
  ],
  code=r'''type Atom =
  | { kind: "char"; c: string }
  | { kind: "digit" }
  | { kind: "word" }
+  | { kind: "any" } // .
  | { kind: "class"; set: string[]; neg: boolean };

// parse の中
+} else if (c === ".") {
+  atom = { kind: "any" };

function matchesAtom(a: Atom, c: string): boolean {
  switch (a.kind) {
    // ...
+    case "any": return true;
    case "class": return a.set.includes(c) !== a.neg;
  }
}''',
  full="mygrep",
  quiz=[
    Q("<code>\"dog\"</code> に <code>d.g</code> は？", ["一致する", "一致しない", ". という文字を探す", "エラー"],
      ". は任意の 1 文字。"),
    Q("JS の組み込み RegExp のエンジンについて正しいのは？", ["バックトラック型なので、パターンによっては ReDoS の危険がある", "絶対に遅くならない", "Rust の regex crate と同じ方式", "使ってはいけない"],
      "ユーザーが入力したパターンをそのまま RegExp にするのは危険。"),
    Q("この自作 grep を本番で使うべき？", ["使わず、組み込みの RegExp や grep コマンドを使う", "使うべき", "Rust 版より速いので使う", "テストがあれば使う"],
      "自作は仕組みを理解するため。"),
  ])

# ───────────────────────── Shell ─────────────────────────
S(id=311, project="shell", title="REPL を作る", goal="readline で 1 行ずつ読む",
  points=[
    "<code>readline.createInterface</code> に標準入力を渡し、<code>prompt: \"$ \"</code> を設定する。",
    "<code>for await (const line of rl)</code> で 1 行ずつ読める。入力が終わる（Ctrl-D）とループも自然に終わる。",
    "読んだ行を処理したら <code>rl.prompt()</code> で次のプロンプトを出す。",
    "まだ何も知らないので、すべて <code>xxx: command not found</code>。"
  ],
  code=r'''import { createInterface } from "node:readline";

const rl = createInterface({ input: process.stdin, output: process.stdout, prompt: "$ " });
rl.prompt();

for await (const line of rl) {
  const cmd = line.trim();
  if (cmd) console.log(`${cmd}: command not found`);
  rl.prompt();
}''',
  check="standalone", run={"stdin": "foo\n", "out": "$ foo: command not found\n$ "},
  compare=[["Rust", "Rust 版は read_line が 0 を返したら break が必要だった。<code>for await</code> は入力の終わりで自然に抜ける"],
           ["Ruby", "<code>while (line = gets)</code> と同じ感覚"]],
  quiz=[
    Q("Ctrl-D（入力の終わり）を押すと、<code>for await</code> のループは？", ["終わる", "無限ループになる", "空文字が届き続ける", "エラー"],
      "readline のインターフェースが閉じると、非同期イテレーターも終わる。"),
    Q("<code>for await (const line of rl)</code> の line に改行は？", ["含まれない", "含まれる", "\\r\\n が付く", "場合による"],
      "readline が行の区切りを取り除いて渡してくれる。"),
    Q("<code>for await</code> をファイルのトップレベルで使えるのは？", ["ESM（.mts / \"type\": \"module\"）だから", "どこでも使える", "CommonJS だから", "readline の特別な機能"],
      "top-level await は ESM の機能。"),
  ])

S(id=312, project="shell", title="exit と echo", goal="コマンドと引数に分けて分岐",
  points=[
    "<code>line.trim().split(/\\s+/)</code> で単語に分け、<code>filter(Boolean)</code> で空文字を取り除く。",
    "<code>const [cmd, ...args] = ...</code> でコマンド名と引数に。空行なら cmd は <code>undefined</code>。",
    "<code>switch (cmd)</code> で組み込みコマンドを分岐。<code>case undefined:</code> で空行も扱える。",
    "<code>exit 3</code> は <code>Number(args[0]) || 0</code>。数値にできなければ NaN → <code>|| 0</code> で 0。"
  ],
  code=r'''for await (const line of rl) {
+  const [cmd, ...args] = line.trim().split(/\s+/).filter(Boolean);
+  switch (cmd) {
+    case undefined:
+      break; // 空行
+    case "exit":
+      process.exit(Number(args[0]) || 0);
+    case "echo":
+      console.log(args.join(" "));
+      break;
+    default:
+      console.log(`${cmd}: command not found`);
+  }
  rl.prompt();
}''',
  quiz=[
    Q("<code>\"\".trim().split(/\\s+/)</code> の結果は？", ["[\"\"]（空文字が 1 つ入った配列）", "[]", "undefined", "エラー"],
      "だから <code>filter(Boolean)</code> で空文字を取り除いている。",
      code='console.log("".trim().split(/\\s+/));'),
    Q("<code>exit abc</code> の終了コードは？", ["0", "1", "NaN", "エラー"],
      "<code>Number(\"abc\")</code> は NaN、<code>NaN || 0</code> は 0。"),
    Q("<code>case \"exit\":</code> の後に break がないのは？", ["process.exit で必ず終了し、次の case に進まないから", "書き忘れ", "switch の仕様で不要", "echo も実行したいから"],
      "ふつうは break を忘れると次の case に落ちる（fallthrough）ので注意。"),
  ])

S(id=313, project="shell", title="type と PATH", goal="実行できるファイルを探す",
  points=[
    "PATH は <code>process.env.PATH</code>。区切りは OS で違うので <code>path.delimiter</code>（Linux・Mac は <code>:</code>）。",
    "各ディレクトリで <code>statSync(full).isFile()</code> を確かめ、<code>accessSync(full, constants.X_OK)</code> で<b>実行権限</b>も確かめる。",
    "どちらもファイルがないと<b>例外</b>を投げるので、try/catch で「次へ」。",
    "Rust 版は <code>is_file()</code> だけで実行権限は見ていなかった。こちらの方が本物のシェルに近い。"
  ],
  code=r'''+const BUILTINS = ["exit", "echo", "type", "pwd", "cd"];

+function findInPath(name: string): string | undefined {
+  for (const dir of (process.env.PATH ?? "").split(path.delimiter)) {
+    const full = path.join(dir, name);
+    try {
+      if (statSync(full).isFile()) {
+        accessSync(full, constants.X_OK); // 実行権限があるか
+        return full;
+      }
+    } catch {
+      // ない・実行できない → 次のディレクトリへ
+    }
+  }
+  return undefined;
+}

// switch の中
+case "type":
+  for (const name of args) {
+    const found = findInPath(name);
+    if (BUILTINS.includes(name)) console.log(`${name} is a shell builtin`);
+    else if (found) console.log(`${name} is ${found}`);
+    else console.log(`${name}: not found`);
+  }
+  break;''',
  quiz=[
    Q("<code>process.env.PATH</code> の型は？", ["string | undefined", "string", "string[]", "any"],
      "環境変数はないこともある。だから <code>?? \"\"</code> で既定値を入れている。"),
    Q("<code>statSync</code> にないファイルを渡すと？", ["例外（ENOENT）を投げる", "undefined を返す", "false を返す", "空のオブジェクトを返す"],
      "<code>statSync(p, { throwIfNoEntry: false })</code> にすると undefined を返す。"),
    Q("<code>path.delimiter</code> を使う理由は？", ["Windows では PATH の区切りが ; なので、OS に合わせるため", "速いから", "必須だから", "path.join のため"],
      "パスの区切り（/ と \\）は <code>path.sep</code>。"),
  ])

S(id=314, project="shell", title="外部コマンドを実行する", goal="child_process.spawnSync",
  points=[
    "<code>spawnSync(cmd, args, { stdio: \"inherit\" })</code> で子プロセスを起動し、終わるまで待つ。",
    "<code>stdio: \"inherit\"</code> で、子の入出力を親（シェル）のものにつなぐ。だから ls の出力がそのまま画面に出る。",
    "引数を配列で渡すので、シェルを通らず、<b>コマンドインジェクションが起きない</b>。",
    "サーバーの中では <code>spawnSync</code>（同期）を使わない。待っている間、イベントループが止まるから。CLI なら問題ない。"
  ],
  code=r'''default:
+  if (findInPath(cmd)) {
+    // 子プロセスを起動し、終わるまで待つ（入出力は親から引き継ぐ）
+    spawnSync(cmd, args, { stdio: "inherit" });
+  } else {
    console.log(`${cmd}: command not found`);
+  }''',
  compare=[["Rust", "<code>Command::new(cmd).args(args).status()</code> と同じ"],
           ["Ruby", "<code>system(cmd, *args)</code>"]],
  quiz=[
    Q("<code>stdio: \"inherit\"</code> を付けないと、ls の出力は？", ["画面に出ない（子の出力は親にパイプでたまる）", "同じように画面に出る", "エラーになる", "ファイルに書かれる"],
      "デフォルトは \"pipe\"。<code>result.stdout</code> で受け取れる。"),
    Q("Web サーバーの中で <code>spawnSync</code> を使うと？", ["子が終わるまで、他のすべてのリクエストが止まる", "問題ない", "自動で非同期になる", "エラー"],
      "サーバーでは <code>spawn</code> や <code>execFile</code>（非同期）を使う。"),
    Q("<code>spawnSync(\"ls\", [userInput])</code> が安全な理由は？", ["シェルを通らないので、; や | が特別な意味を持たない", "ls が安全なコマンドだから", "Node が自動でエスケープするから", "安全ではない"],
      "<code>{ shell: true }</code> を付けると危険になる。"),
  ])

S(id=315, project="shell", title="pwd と cd", goal="作業ディレクトリ",
  points=[
    "<code>process.cwd()</code> で今のディレクトリ、<code>process.chdir(dir)</code> で移動。",
    "cd は外部コマンドにできない（子プロセスのディレクトリを変えても、親には影響しない）。",
    "<code>~</code> は <code>args[0].replace(/^~/, home)</code> で HOME に置き換える（先頭の ~ だけ）。",
    "移動できなければ <code>chdir</code> が例外を投げるので、catch してメッセージを出す。"
  ],
  code=r'''+case "pwd":
+  console.log(process.cwd());
+  break;
+case "cd": {
+  const home = process.env.HOME ?? "";
+  const target = args[0] === undefined ? home : args[0].replace(/^~/, home);
+  try {
+    process.chdir(target);
+  } catch {
+    console.log(`cd: ${target}: No such file or directory`);
+  }
+  break;
+}''',
  quiz=[
    Q("HOME が /root のとき、<code>\"~/work\".replace(/^~/, home)</code> は？", ["/root/work", "~/work", "/work", "/root"],
      "^ で先頭の ~ だけを置き換える。"),
    Q("<code>case \"cd\": { ... }</code> と波かっこで囲む理由は？", ["case の中で const を宣言するため（ブロックのスコープを作る）", "必須の構文", "速くなる", "break を省くため"],
      "囲まないと、別の case の同じ名前の const と衝突する。"),
    Q("cd を組み込みコマンドにする理由は？", ["子プロセスでディレクトリを変えても、親のシェルには反映されないから", "速いから", "PATH にないから", "Node の制限"],
      "Rust 版と同じ理由。OS のプロセスの仕組み。"),
  ])

S(id=316, project="shell", title="仕上げと次の一歩", goal="完成コードを通して読む",
  points=[
    "全体：readline で 1 行読む → 単語に分ける → 組み込みか外部コマンドかで分岐 → プロンプト。",
    "Rust 版との違い：入力の終わりは for await が処理してくれる。外部コマンドは spawnSync。例外が多いので try/catch が増える。",
    "まだないもの：クォート（<code>'a b'</code>）、パイプ、リダイレクト、変数展開。",
    "パイプは <code>spawn(cmd1, { stdio: [\"inherit\", \"pipe\", \"inherit\"] })</code> の stdout を、次の spawn の stdin に <code>pipe()</code> でつなげば作れる。"
  ],
  code=r'''switch (cmd) {
  case undefined: break;                  // 空行
  case "exit": process.exit(Number(args[0]) || 0);
  case "echo": console.log(args.join(" ")); break;
  case "type": /* 組み込みか、PATH のどこにあるか */ break;
  case "pwd": console.log(process.cwd()); break;
  case "cd": { /* シェル自身の作業ディレクトリを変える */ break; }
  default: /* PATH から探して子プロセスで実行 */
}''',
  full="mysh",
  quiz=[
    Q("このシェルで <code>echo 'a   b'</code> は？", ["'a b'", "a   b", "a b", "エラー"],
      "クォートを解釈していないので、\"'a\" と \"b'\" の 2 単語になる。"),
    Q("パイプ（<code>ls | grep x</code>）を作るには？", ["1 つ目の子の stdout を、2 つ目の子の stdin につなぐ", "2 つを同時に spawnSync する", "Worker を使う", "ファイルに一度書き出す"],
      "Node の stream の pipe がそのまま使える。"),
    Q("<code>process.exit()</code> を呼ぶと、for await のループは？", ["その場でプロセスごと終了する", "ループの最後まで進む", "次の行を待つ", "エラー"],
      "後片付けが必要な処理があるなら、ループを抜けてから終わる方が安全。"),
  ])

# ───────────────────────── HTTP ─────────────────────────
S(id=321, project="http", title="TCP で接続を受ける", goal="node:net で生の TCP",
  points=[
    "http モジュールを使わず、<code>node:net</code> の TCP サーバーで HTTP を自分で話す。http モジュールの中で何が起きているか分かる。",
    "<code>net.createServer(socket =&gt; ...)</code> は接続ごとに呼ばれる。socket は読み書きできる Stream。",
    "最小のレスポンスは <code>HTTP/1.1 200 OK\\r\\n\\r\\n</code>。<code>socket.end(データ)</code> で書いて接続を閉じる。",
    "Rust 版は incoming() をループで回した。Node は「接続が来たらこの関数を呼んで」とイベントで書く。"
  ],
  code=r'''import net from "node:net";

const server = net.createServer(socket => {
  socket.end("HTTP/1.1 200 OK\r\n\r\n");
});

server.listen(4221, "127.0.0.1", () => console.log("listening on 4221"));''',
  check="tsc",
  compare=[["Rust", "<code>TcpListener::bind</code> と <code>for stream in listener.incoming()</code>"],
           ["Ruby", "<code>TCPServer.new(4221)</code> と <code>server.accept</code>"]],
  quiz=[
    Q("このサーバーに <code>curl localhost:4221/abc</code> すると？", ["200 が返る（リクエストを読んでいないので何でも 200）", "404", "接続できない", "エラー"],
      "次のステージでリクエストを読む。"),
    Q("<code>socket.end(data)</code> は？", ["data を書いてから接続を閉じる", "接続を閉じるだけ", "data を読む", "サーバーを止める"],
      "<code>socket.write(data)</code> は書くだけで閉じない。"),
    Q("Node のこの書き方と Rust 版の違いは？", ["Node は接続ごとにコールバックが呼ばれる（イベント駆動）、Rust 版はループで1つずつ受け取る", "違いはない", "Node は1接続しか受けられない", "Rust 版の方が新しい"],
      "Node ではループを書かなくても、イベントループが次の接続を待ってくれる。"),
  ])

S(id=322, project="http", title="リクエストを読んでパスで分岐", goal="data イベントとバッファ",
  points=[
    "データは <code>socket.on(\"data\", chunk =&gt; ...)</code> で<b>何回かに分かれて</b>届くことがある。<code>Buffer.concat</code> でためていく。",
    "ヘッダの終わり（<code>\\r\\n\\r\\n</code>）が来るまでは、まだ処理しない（<code>return null</code> で続きを待つ）。",
    "1 行目を <code>split(\" \")</code> してメソッドとパスを取り出し、<code>if</code> で分岐。どれでもなければ 404。",
    "<code>Buffer</code> は Node のバイト列（Uint8Array の仲間）。<code>indexOf</code> で文字列も探せる。"
  ],
  code=r'''+function parseRequest(buf: Buffer): Request | null {
+  const headEnd = buf.indexOf("\r\n\r\n");
+  if (headEnd === -1) return null; // まだ届いていない
+  const [line, ...headerLines] = buf.subarray(0, headEnd).toString("latin1").split("\r\n");
+  const [method = "", target = "/"] = line.split(" ");
+  // ...
+}

const server = net.createServer(socket => {
+  let buf = Buffer.alloc(0);
+  let done = false;
+  socket.on("data", async (chunk: Buffer) => {
+    if (done) return;
+    buf = Buffer.concat([buf, chunk]);
+    const req = parseRequest(buf);
+    if (!req) return; // 続きを待つ
+    done = true;
+    socket.end(await handle(req));
+  });
});''',
  quiz=[
    Q("1 回の data イベントでリクエスト全体が届くとは限らないのはなぜ？", ["TCP はバイトの流れで、どこで区切られて届くか決まっていないから", "Node のバグ", "HTTP の仕様", "いつも全体が届く"],
      "だからヘッダの終わりや Content-Length を見て、そろうまで待つ。"),
    Q("<code>const [method = \"\", target = \"/\"] = line.split(\" \")</code> の <code>= \"/\"</code> は？", ["要素がないときのデフォルト値", "代入", "比較", "型注釈"],
      "分割代入でもデフォルト値が使える。"),
    Q("<code>done</code> フラグがないと？", ["リクエストの後に余分なデータが来たとき、二重に処理してしまう", "何も変わらない", "最初のリクエストが処理されない", "サーバーが落ちる"],
      "1 接続 1 リクエストで閉じる、という単純な作りにしている。"),
  ])

S(id=323, project="http", title="/echo とレスポンスの組み立て", goal="ヘッダとボディを返す",
  points=[
    "ボディを返すには <code>Content-Type</code> と <code>Content-Length</code>。Content-Length は<b>バイト数</b>。",
    "<code>Buffer.from(\"こんにちは\").length</code> は 15（UTF-8 で 1 文字 3 バイト）。<code>\"こんにちは\".length</code> は 5（UTF-16 の単位数）なので使えない。",
    "ヘッダ部分とボディを <code>Buffer.concat</code> でつなぐ。",
    "パスは <code>p.startsWith(\"/echo/\")</code> で判定し、<code>p.slice(\"/echo/\".length)</code> で後ろを取り出す。"
  ],
  code=r'''+function response(status: string, contentType: string, body: Buffer | string = ""): Buffer {
+  const b = typeof body === "string" ? Buffer.from(body) : body;
+  const head = `HTTP/1.1 ${status}\r\nContent-Type: ${contentType}\r\nContent-Length: ${b.length}\r\n\r\n`;
+  return Buffer.concat([Buffer.from(head), b]);
+}

async function handle(req: Request): Promise<Buffer> {
  const { method, path: p } = req;
  if (method === "GET" && p === "/") return response("200 OK", "text/plain");
+  if (method === "GET" && p.startsWith("/echo/")) {
+    return response("200 OK", "text/plain", p.slice("/echo/".length));
+  }
  return response("404 Not Found", "text/plain");
}''',
  quiz=[
    Q("<code>\"こんにちは\".length</code> を Content-Length に使うと？", ["5 になり、実際の 15 バイトと合わず、ボディが途中で切れる", "正しく 15 になる", "エラー", "自動で直される"],
      "<code>Buffer.byteLength(s)</code> か <code>Buffer.from(s).length</code> を使う。",
      code='console.log("こんにちは".length, Buffer.byteLength("こんにちは"));'),
    Q("<code>const { method, path: p } = req</code> の <code>path: p</code> は？", ["req.path を p という名前で取り出す", "型注釈", "デフォルト値", "path モジュールを読む"],
      "import した path モジュールと名前がかぶるので、別名にしている。"),
    Q("<code>\"/echo/abc\".slice(\"/echo/\".length)</code> は？", ["\"abc\"", "\"/abc\"", "\"echo/abc\"", "6"],
      "\"/echo/\" は 6 文字なので、6 文字目以降。"),
  ])

S(id=324, project="http", title="ヘッダを読む", goal="Map に入れて User-Agent を返す",
  points=[
    "ヘッダは <code>Name: value</code> の行。最初のコロンの位置 <code>indexOf(\":\")</code> で分ける（値の中のコロンは残す）。",
    "名前は大文字小文字を区別しないので <code>toLowerCase()</code> して <code>Map</code> に入れる。",
    "<code>Map</code> は「キー → 値」の辞書。普通のオブジェクトと違い、<code>__proto__</code> のような特別なキーでも安全。",
    "<code>req.headers.get(\"user-agent\") ?? \"\"</code> で、なければ空文字。"
  ],
  code=r'''// parseRequest の中
+const headers = new Map<string, string>();
+for (const h of headerLines) {
+  const i = h.indexOf(":");
+  if (i > 0) headers.set(h.slice(0, i).trim().toLowerCase(), h.slice(i + 1).trim());
+}

// handle の中
+if (method === "GET" && p === "/user-agent") {
+  return response("200 OK", "text/plain", req.headers.get("user-agent") ?? "");
+}''',
  compare=[["Rust", "<code>HashMap</code> と <code>split_once(':')</code>"]],
  quiz=[
    Q("<code>\"Host: localhost:4221\"</code> から値を取り出すと？", ["\"localhost:4221\"", "\"localhost\"", "\"4221\"", "\"Host\""],
      "最初のコロンの後ろ全部を trim している。"),
    Q("ヘッダの辞書に普通のオブジェクトではなく Map を使う利点は？", ["外から来るキー（__proto__ など）でも安全に扱える", "速くない", "JSON にできる", "違いはない"],
      "オブジェクトに外部のキーをそのまま入れると、プロトタイプ汚染の原因になることがある。"),
    Q("<code>map.get(\"x\") ?? \"\"</code> の ?? は？", ["左が null か undefined のときだけ右を使う", "左が falsy のとき右を使う", "比較", "エラーを捕まえる"],
      "<code>||</code> だと空文字や 0 も置き換わってしまう。"),
  ])

S(id=325, project="http", title="複数の接続を同時にさばく", goal="Node はすでに並行",
  points=[
    "Rust 版では接続ごとに <code>thread::spawn</code> した。Node では<b>何もしなくても</b>、イベントループが複数の接続を同時に扱う。",
    "ファイルの読み書き（<code>await readFile</code>）を待っている間に、別の接続の処理が進む。",
    "ただし<b>CPU を使う重い同期処理</b>を書くと、その間はすべての接続が止まる（スレッドは 1 つ）。",
    "本当に CPU を使うなら worker_threads に逃がすか、プロセスを複数起動する（クラスタ・コンテナを複数）。"
  ],
  code=r'''// 何も足さなくても、3 つの接続は同時に処理される
// curl localhost:4221/echo/p1 & curl localhost:4221/echo/p2 & curl localhost:4221/echo/p3

// NG：これを handle の中に書くと、2 秒間すべての接続が止まる
// const until = Date.now() + 2000;
// while (Date.now() < until) {}

// OK：待つだけなら、他の接続の処理が進む
// await new Promise(r => setTimeout(r, 2000));''',
  compare=[["Rust", "スレッドを接続ごとに作った（または tokio のタスク）。Node は 1 スレッドのイベントループ"],
           ["Ruby", "Puma はスレッドで並行処理する"]],
  quiz=[
    Q("handle の中で <code>await readFile(...)</code> している間、別の接続は？", ["処理が進む", "待たされる", "拒否される", "エラー"],
      "I/O の待ち時間は、イベントループが他の処理に使う。"),
    Q("handle の中に 2 秒の busy ループ（while）を書くと？", ["その 2 秒間、すべての接続が止まる", "その接続だけ遅くなる", "自動で別スレッドになる", "タイムアウトする"],
      "JS のスレッドは 1 つ。"),
    Q("CPU を使う重い処理をさばく方法は？", ["worker_threads に逃がす、またはプロセスを複数起動する", "async を付ける", "await を増やす", "setTimeout で包む"],
      "async を付けても、同期の計算は速くならず、止まるのも変わらない。"),
  ])

S(id=326, project="http", title="ファイルを返す", goal="fs/promises で読んで返す",
  points=[
    "<code>node myhttp.ts --directory /tmp/files</code> で起動し、<code>GET /files/a.txt</code> でそのファイルを返す。",
    "<code>await readFile(file)</code> は Buffer を返すので、画像なども返せる。",
    "ファイルがないと例外になるので、catch して 404。",
    "<code>path.join</code> は <code>..</code> を解決するが、<b>フォルダの外に出ないことは保証しない</b>。<code>path.resolve</code> した結果が dir の中か確かめる必要がある（パストラバーサル対策）。"
  ],
  code=r'''+const dir = process.argv[3] ?? "."; // myhttp --directory /tmp/files

// handle の中
+if (p.startsWith("/files/")) {
+  const file = path.join(dir, p.slice("/files/".length));
+  if (method === "GET") {
+    try {
+      return response("200 OK", "application/octet-stream", await readFile(file));
+    } catch {
+      return response("404 Not Found", "text/plain");
+    }
+  }
+}''',
  quiz=[
    Q("<code>path.join(\"/tmp/files\", \"../../etc/passwd\")</code> は？", ["/etc/passwd（フォルダの外に出てしまう）", "/tmp/files/etc/passwd", "エラー", "/tmp/files"],
      "join は .. を解決するだけ。外に出ないかは自分でチェックする。",
      code='import path from "node:path";\nconsole.log(path.join("/tmp/files", "../../etc/passwd"));'),
    Q("<code>readFile(file)</code>（エンコーディングなし）の戻り値は？", ["Buffer", "string", "string[]", "Stream"],
      "バイナリのまま返せる。"),
    Q("<code>catch { ... }</code>（引数なし）は？", ["エラーの中身を使わないときの書き方（ES2019）", "構文エラー", "全部のエラーを無視する特別な構文", "finally と同じ"],
      "<code>catch (e)</code> の e が不要なら省ける。"),
  ])

S(id=327, project="http", title="POST とボディ", goal="完成コードを通して読む",
  points=[
    "ボディの長さは <code>Content-Length</code>。届いた分が足りなければ <code>null</code> を返して、続きの data を待つ。",
    "<code>POST /files/b.txt</code> のボディを <code>writeFile</code> で保存して <code>201 Created</code>。",
    "Rust 版との違い：スレッドの代わりにイベントループ、<code>read_exact</code> の代わりに「足りなければ待つ」、Buffer で バイトを扱う。",
    "本物の http モジュールは、keep-alive・chunked・ヘッダの上限・タイムアウトなどもやってくれる。Express や Hono はさらにその上。"
  ],
  code=r'''// parseRequest の最後
+const len = Number(headers.get("content-length") ?? 0);
+const body = buf.subarray(headEnd + 4, headEnd + 4 + len);
+if (body.length < len) return null; // ボディがまだ全部届いていない
return { method, path: target, headers, body };

// handle の中
+if (method === "POST") {
+  await writeFile(file, req.body);
+  return response("201 Created", "text/plain");
+}''',
  full="myhttp",
  quiz=[
    Q("Content-Length が 100 で、まだ 40 バイトしか届いていないと？", ["null を返して、次の data イベントを待つ", "40 バイトで保存する", "エラーを返す", "接続を切る"],
      "Rust 版の read_exact が、届くまで待ってくれていたのと同じことを自分でやっている。"),
    Q("<code>buf.subarray(a, b)</code> は？", ["コピーせずに、元の Buffer の一部を指す", "コピーを作る", "元の Buffer を切り詰める", "文字列を返す"],
      "Rust のスライスに近い。<code>slice</code> も Buffer では同じくコピーしない（配列の slice とは違う）。"),
    Q("POST で保存に成功したときのステータスは？", ["201 Created", "200 OK", "204", "302"],
      "「新しく作った」ことを表す。"),
  ])

# ───────────────────────── Redis ─────────────────────────
S(id=331, project="redis", title="PING に PONG を返す", goal="net で TCP サーバー",
  points=[
    "Rust 版と同じ Redis を Node で作る。ポート 6379、RESP 形式でやりとり。",
    "最初は何が来ても <code>+PONG\\r\\n</code>（<code>+</code> はシンプル文字列）。",
    "1 つの接続から何度もコマンドが来るので、<code>socket.on(\"data\")</code> で来るたびに返す（<code>end</code> せず <code>write</code>）。",
    "Rust 版は tokio で async にした。Node はもともと非同期なので、そのまま書ける。"
  ],
  code=r'''import net from "node:net";

const server = net.createServer(socket => {
  socket.on("data", () => {
    socket.write("+PONG\r\n");
  });
});

server.listen(6379, "127.0.0.1");''',
  check="tsc",
  compare=[["Rust", "<code>tokio::net::TcpListener</code> と <code>tokio::spawn</code>"]],
  quiz=[
    Q("<code>socket.end()</code> ではなく <code>socket.write()</code> を使う理由は？", ["同じ接続で次のコマンドも受けたいので、接続を閉じない", "速いから", "end は使えないから", "違いはない"],
      "redis-cli は 1 つの接続でいくつもコマンドを送る。"),
    Q("2 つのクライアントが同時につないだら？", ["それぞれの socket で data イベントが起き、両方に返す", "2 つ目は待たされる", "エラー", "1 つ目が切られる"],
      "Rust 版では tokio::spawn が必要だった。"),
    Q("<code>+PONG\\r\\n</code> の <code>+</code> は？", ["RESP のシンプル文字列の印", "足し算", "成功のコード", "改行"],
      "- はエラー、$ はバルク文字列、* は配列。"),
  ])

S(id=332, project="redis", title="RESP を解析して ECHO", goal="配列形式のコマンドを読む",
  points=[
    "コマンドは <code>*2\\r\\n$4\\r\\nECHO\\r\\n$3\\r\\nhey\\r\\n</code> → [\"ECHO\", \"hey\"]。",
    "<code>split(\"\\r\\n\")</code> して、1 行目の <code>*2</code> から要素数、その後は「長さの行」を飛ばして値の行を集める。",
    "失敗したら <code>null</code>。Rust の Option + ? の代わりに、if で早めに return する。",
    "ECHO の返事はバルク文字列：<code>$3\\r\\nhey\\r\\n</code>。長さは<b>バイト数</b>（<code>Buffer.byteLength</code>）。"
  ],
  code=r'''+function parseResp(text: string): string[] | null {
+  const lines = text.split("\r\n");
+  if (!lines[0]?.startsWith("*")) return null;
+  const count = Number(lines[0].slice(1));
+  if (!Number.isInteger(count)) return null;
+  const parts: string[] = [];
+  for (let i = 0; i < count; i++) {
+    const value = lines[2 + i * 2]; // "$4" のような長さの行を飛ばす
+    if (value === undefined) return null;
+    parts.push(value);
+  }
+  return parts;
+}

+const bulk = (s: string) => `$${Buffer.byteLength(s)}\r\n${s}\r\n`;''',
  compare=[["Rust", "Option を返す関数で <code>?</code> を並べた。TS は null チェックの if を並べる"]],
  quiz=[
    Q("<code>parseResp(\"*1\\r\\n$4\\r\\nPING\\r\\n\")</code> は？", ["[\"PING\"]", "[\"*1\", \"$4\", \"PING\"]", "null", "[\"4\", \"PING\"]"],
      "lines は [\"*1\", \"$4\", \"PING\", \"\"]。値は 2 番目から 2 つおき。"),
    Q("<code>lines[0]?.startsWith(\"*\")</code> の <code>?.</code> は？", ["lines[0] が undefined なら、エラーにせず undefined を返す", "必ず true", "型注釈", "比較演算子"],
      "オプショナルチェーン。"),
    Q("<code>bulk(\"日本\")</code> の長さの部分は？", ["6（UTF-8 のバイト数）", "2（文字数）", "4", "エラー"],
      "RESP の長さはバイト数。<code>s.length</code> だと間違える。",
      code='console.log(Buffer.byteLength("日本"));'),
  ])

S(id=333, project="redis", title="SET と GET", goal="Map で共有するストア",
  points=[
    "データは <code>new Map&lt;string, Entry&gt;()</code> に入れる。全クライアントで共有する。",
    "Rust 版では <code>Arc&lt;Mutex&lt;HashMap&gt;&gt;</code> が必要だった。Node は JS のスレッドが 1 つなので、<b>ロックなしで</b>共有できる。",
    "ただし、<code>await</code> をはさむと、その間に別のクライアントの処理が入ることは覚えておく（読んで→await→書く、の間に値が変わりうる）。",
    "ないキーは null バルク文字列 <code>$-1\\r\\n</code>。"
  ],
  code=r'''+type Entry = { value: string; expires?: number };
+const db = new Map<string, Entry>(); // 全クライアントで共有（ロック不要）

function execute(cmd: string[]): string {
  const name = (cmd[0] ?? "").toUpperCase();
  switch (name) {
+    case "SET": {
+      const [, key, value] = cmd;
+      if (key === undefined || value === undefined) return "-ERR wrong number of arguments\r\n";
+      db.set(key, { value });
+      return simple("OK");
+    }
+    case "GET": {
+      const e = cmd[1] === undefined ? undefined : db.get(cmd[1]);
+      return e ? bulk(e.value) : NULL;
+    }
    // ...
  }
}''',
  compare=[["Rust", "<code>Arc&lt;Mutex&lt;HashMap&lt;String, Entry&gt;&gt;&gt;</code> と <code>lock()</code>。Node は 1 スレッドなので不要"]],
  quiz=[
    Q("Node で共有の Map にロックが要らない理由は？", ["JS のコードは 1 スレッドで、1 つの関数の途中に別の処理が割り込まないから", "Map が特別だから", "Node が自動でロックするから", "実は要る"],
      "ただし await の前後では、他の処理が割り込める。"),
    Q("<code>const [, key, value] = cmd;</code> の先頭のカンマは？", ["1 つ目の要素（コマンド名）を飛ばす", "構文エラー", "空文字を入れる", "全部を入れる"],
      "分割代入で要素を飛ばせる。"),
    Q("存在しないキーの GET の応答は？", ["$-1\\r\\n", "+OK\\r\\n", "$0\\r\\n\\r\\n", "-ERR"],
      "「空文字」と「存在しない」を区別するため。"),
  ])

S(id=334, project="redis", title="有効期限 PX", goal="時間で消えるキー",
  points=[
    "<code>SET key value PX 100</code> は 100 ミリ秒後に期限切れ。期限は <code>Date.now() + Number(ms)</code>（ミリ秒の数値）。",
    "期限なしもあるので <code>expires?: number</code>（省略可能なプロパティ）。",
    "GET のときに期限切れなら削除して null（遅延削除）。",
    "<code>Date.now()</code> はシステム時刻なので、時刻が変更されるとずれる。厳密に経過時間を測るなら <code>performance.now()</code>（Rust の Instant に相当）。"
  ],
  code=r'''case "SET": {
+  const [, key, value, opt, ms] = cmd;
  if (key === undefined || value === undefined) return "-ERR wrong number of arguments\r\n";
+  // SET key value PX 100 → 100ミリ秒後に期限切れ
+  const expires = opt?.toUpperCase() === "PX" && ms ? Date.now() + Number(ms) : undefined;
+  db.set(key, { value, expires });
  return simple("OK");
}
case "GET": {
  const key = cmd[1];
  if (key === undefined) return NULL;
  const e = db.get(key);
  if (!e) return NULL;
+  if (e.expires !== undefined && Date.now() >= e.expires) {
+    db.delete(key); // 期限切れは消して「ない」と返す
+    return NULL;
+  }
  return bulk(e.value);
}''',
  quiz=[
    Q("<code>expires?: number</code> の型は実質？", ["number | undefined", "number", "number | null", "any"],
      "省略可能なプロパティは、読むと undefined のことがある。"),
    Q("<code>SET t v PX 100</code> の 200 ミリ秒後に <code>GET t</code> は？", ["$-1\\r\\n", "$1\\r\\nv\\r\\n", "-ERR expired", "+OK"],
      "期限切れなので削除して null。"),
    Q("経過時間を正確に測りたいときに使うのは？", ["performance.now()", "Date.now()", "new Date().getHours()", "process.uptime() だけ"],
      "performance.now() は単調増加でシステム時刻の変更の影響を受けない。"),
  ])

S(id=335, project="redis", title="コマンドの実行をまとめる", goal="execute と data イベントをつなぐ",
  points=[
    "data イベントで届いた文字列を <code>parseResp</code> → <code>execute</code> → <code>socket.write</code>。",
    "<code>socket.setEncoding(\"utf8\")</code> にすると、data に Buffer ではなく文字列が届く。",
    "コマンド名は <code>toUpperCase()</code> してから比べる（ping も PING も同じ）。",
    "解析できなければ <code>-ERR protocol error</code>。知らないコマンドは <code>-ERR unknown command</code>。"
  ],
  code=r'''const server = net.createServer(socket => {
+  socket.setEncoding("utf8");
+  socket.on("data", (text: string) => {
+    const cmd = parseResp(text);
+    socket.write(cmd ? execute(cmd) : "-ERR protocol error\r\n");
+  });
+  socket.on("error", () => {});
});

function execute(cmd: string[]): string {
+  const name = (cmd[0] ?? "").toUpperCase();
  switch (name) {
    case "PING": return simple("PONG");
    case "ECHO": return bulk(cmd[1] ?? "");
    // ...SET / GET
+    default: return `-ERR unknown command '${name}'\r\n`;
  }
}''',
  quiz=[
    Q("<code>socket.on(\"error\", () =&gt; {})</code> がないと、クライアントが突然切断したとき？", ["未処理のエラーイベントでプロセス全体が落ちることがある", "何も起きない", "そのクライアントだけ切れる", "自動で再接続する"],
      "EventEmitter の \"error\" はリスナーがないと例外として投げられる。"),
    Q("<code>socket.setEncoding(\"utf8\")</code> の効果は？", ["data イベントで文字列が届く", "送信が UTF-8 になる", "接続が暗号化される", "速くなる"],
      "付けないと Buffer が届く。"),
    Q("小文字の <code>ping</code> を送ると？", ["+PONG\\r\\n", "-ERR unknown command", "何も返らない", "$4\\r\\nping"],
      "比べる前に大文字にしている。"),
  ])

S(id=336, project="redis", title="全体と限界", goal="完成コードを通して読む",
  points=[
    "Rust 版との違い：<code>Arc&lt;Mutex&gt;</code> が不要、<code>tokio::spawn</code> が不要（イベントループ）、Option の <code>?</code> の代わりに null チェック。",
    "同じ限界：1 回の data に 1 コマンドの前提（パイプライン未対応）、値の中の <code>\\r\\n</code> に未対応。",
    "直すには、届いたバイトをバッファにためて、「1 つのコマンドがそろったら取り出す」を繰り返す（HTTP のステージと同じ考え方）。",
    "発展：永続化（定期的にファイルへ保存）、Pub/Sub（<code>Map&lt;channel, Set&lt;socket&gt;&gt;</code>）、レプリケーション。"
  ],
  code=r'''// 2 つのコマンドが 1 回の data でまとめて届くと…
// "*1\r\n$4\r\nPING\r\n*1\r\n$4\r\nPING\r\n"
// → parseResp は最初の 1 つしか読まないので、返事は 1 回だけ

// 直し方の方針
// let buf = "";
// socket.on("data", (t: string) => {
//   buf += t;
//   let r;
//   while ((r = takeOneCommand(buf))) {   // 1 コマンドぶん取り出す
//     socket.write(execute(r.cmd));
//     buf = buf.slice(r.used);              // 使った分を捨てる
//   }
// });''',
  full="myredis",
  quiz=[
    Q("この実装でパイプライン（複数コマンドをまとめて送る）をすると？", ["最初の 1 つしか処理されない", "全部処理される", "エラー", "接続が切れる"],
      "Rust 版と同じ限界。"),
    Q("Rust 版で必要だった <code>Arc&lt;Mutex&gt;</code> が Node 版で不要なのは？", ["JS のコードは 1 スレッドで動くから", "Map がスレッド安全だから", "Node が自動でコピーするから", "実は必要"],
      "その代わり、CPU を使う処理を書くと全クライアントが止まる。"),
    Q("Pub/Sub を作るときのデータ構造の例は？", ["チャンネル名 → 購読している socket の Set（Map&lt;string, Set&lt;Socket&gt;&gt;）", "配列 1 つ", "文字列", "ファイル"],
      "PUBLISH されたら、その Set の全 socket に write する。"),
  ])

# ───────────────────────── Git ─────────────────────────
S(id=341, project="git", title="init と .git の中身", goal="Git の正体はファイル",
  points=[
    "Git の正体は <code>.git</code> フォルダ。<code>objects/</code> に全データ、<code>refs/</code> にブランチ、<code>HEAD</code> に今のブランチ。",
    "オブジェクトは主に 3 種類：blob（ファイルの中身）、tree（ディレクトリ）、commit。",
    "<code>mkdirSync(p, { recursive: true })</code> は途中のフォルダもまとめて作る（mkdir -p）。",
    "コマンドの分岐は <code>switch (command)</code>。Rust 版の <code>match args.get(1)</code> と同じ。"
  ],
  code=r'''import { mkdirSync, writeFileSync } from "node:fs";

const [, , command] = process.argv;
switch (command) {
  case "init":
    mkdirSync(".git/objects", { recursive: true });
    mkdirSync(".git/refs", { recursive: true });
    writeFileSync(".git/HEAD", "ref: refs/heads/main\n");
    console.log("Initialized git directory");
    break;
  default:
    console.error("unknown command");
    process.exitCode = 1;
}''',
  check="standalone", run={"args": ["init"], "out": "Initialized git directory\n", "tmpdir": True},
  quiz=[
    Q("<code>.git/HEAD</code> の中身は？", ["ref: refs/heads/main", "最新のコミット", "ファイル一覧", "リモートの URL"],
      "今どのブランチにいるかを指すだけ。"),
    Q("<code>mkdirSync(p, { recursive: true })</code> で、p がすでにあると？", ["エラーにならない", "エラーになる", "中身が消える", "上書きされる"],
      "recursive を付けないと EEXIST エラーになる。"),
    Q("ブランチ（refs/heads/main）の中身は？", ["コミットのハッシュ（40 文字）が書かれたテキストファイル", "ファイルのコピー", "差分", "ZIP"],
      "ブランチは「コミットへの名札」にすぎない。"),
  ])

S(id=342, project="git", title="cat-file でオブジェクトを読む", goal="zlib と Buffer",
  points=[
    "オブジェクトは zlib で圧縮されて <code>.git/objects/3b/18e5...</code> に保存されている。",
    "Node は zlib が<b>組み込み</b>：<code>inflateSync</code>（展開）・<code>deflateSync</code>（圧縮）。Rust 版は flate2 crate が必要だった。",
    "展開すると <code>blob 12\\0hello world\\n</code>。<code>data.indexOf(0)</code> で NUL（値 0 のバイト）の位置を探す。",
    "<code>process.stdout.write(buffer)</code> で、中身をバイトのまま出力する（console.log だと改行が足される）。"
  ],
  code=r'''+const objectPath = (hash: string) => `.git/objects/${hash.slice(0, 2)}/${hash.slice(2)}`;

+function readObject(hash: string): { kind: string; content: Buffer } {
+  const data = inflateSync(readFileSync(objectPath(hash)));
+  const nul = data.indexOf(0);
+  const kind = data.subarray(0, nul).toString().split(" ")[0];
+  return { kind, content: data.subarray(nul + 1) };
+}

// switch の中
+case "cat-file": // mygit cat-file -p <hash>
+  process.stdout.write(readObject(args[1]).content);
+  break;''',
  compare=[["Rust", "flate2 の <code>ZlibDecoder</code>（Read トレイト）。Node は zlib が標準で付いている"]],
  quiz=[
    Q("<code>buf.indexOf(0)</code> は？", ["値が 0 のバイト（NUL）の位置", "最初の \"0\" という文字の位置", "常に 0", "-1"],
      "Buffer の indexOf は数値（バイトの値）でも探せる。"),
    Q("<code>console.log(content)</code> ではなく <code>process.stdout.write(content)</code> を使う理由は？", ["中身をそのまま出し、余計な改行や Buffer の表示形式を付けないため", "速いから", "console.log は Buffer を出せないから", "違いはない"],
      "console.log(buffer) は <code>&lt;Buffer 68 65 ...&gt;</code> と表示される。"),
    Q("ハッシュ 3b18e512... の保存先は？", [".git/objects/3b/18e512...", ".git/objects/3b18e512...", ".git/3b/18e512...", ".git/refs/3b18e512..."],
      "先頭 2 文字でフォルダを分ける。"),
  ])

S(id=343, project="git", title="hash-object でオブジェクトを書く", goal="crypto の SHA-1",
  points=[
    "ヘッダ <code>blob &lt;サイズ&gt;\\0</code> と中身をつなげ、その SHA-1 がハッシュになる。",
    "<code>createHash(\"sha1\").update(data).digest(\"hex\")</code> で 40 文字の 16 進文字列。Node は crypto も組み込み。",
    "サイズは <code>content.length</code>（Buffer なのでバイト数）。文字列の length を使うと日本語でずれる。",
    "<code>deflateSync</code> で圧縮して保存。本物の <code>git hash-object</code> と同じハッシュになる。"
  ],
  code=r'''+function writeObject(kind: string, content: Buffer): string {
+  const data = Buffer.concat([Buffer.from(`${kind} ${content.length}\0`), content]);
+  const hash = createHash("sha1").update(data).digest("hex");
+  const file = objectPath(hash);
+  mkdirSync(path.dirname(file), { recursive: true });
+  writeFileSync(file, deflateSync(data));
+  return hash;
+}

// switch の中
+case "hash-object": // mygit hash-object -w <file>
+  console.log(writeObject("blob", readFileSync(args[1])));
+  break;''',
  compare=[["Rust", "sha1 crate と、16 進文字列への変換を自分で書いた（to_hex）。Node は digest(\"hex\") で一発"]],
  quiz=[
    Q("<code>createHash(\"sha1\").update(\"abc\").digest(\"hex\")</code> の長さは？", ["40 文字", "20 文字", "32 文字", "64 文字"],
      "SHA-1 は 20 バイト = 16 進で 40 文字。",
      code='import { createHash } from "node:crypto";\nconsole.log(createHash("sha1").update("abc").digest("hex").length);'),
    Q("ヘッダのサイズに文字列の <code>.length</code> を使うと？", ["日本語などを含むファイルで、バイト数とずれて違うハッシュになる", "正しい", "エラー", "速くなる"],
      "ファイルは Buffer で読み、Buffer の length（バイト数）を使う。"),
    Q("同じ内容の 2 つのファイルのハッシュは？", ["同じ", "違う", "ファイル名で変わる", "毎回ランダム"],
      "中身だけから計算する（内容アドレス）。"),
  ])

S(id=344, project="git", title="ls-tree でディレクトリを読む", goal="バイナリの解析",
  points=[
    "tree の中身は <code>モード 名前\\0</code> + <b>20 バイトの生のハッシュ</b> のくり返し。",
    "<code>rest.subarray(nul + 1, nul + 21).toString(\"hex\")</code> で 40 文字の 16 進に。",
    "<code>rest = rest.subarray(nul + 21)</code> で次のエントリへ進む（コピーなし）。",
    "戻り値は <code>{ mode, name, hash }[]</code>。型を書かなくても推論される。"
  ],
  code=r'''+function parseTree(content: Buffer): { mode: string; name: string; hash: string }[] {
+  const entries = [];
+  let rest = content;
+  while (rest.length > 0) {
+    const nul = rest.indexOf(0);
+    const [mode, name] = rest.subarray(0, nul).toString().split(" ");
+    const hash = rest.subarray(nul + 1, nul + 21).toString("hex");
+    entries.push({ mode, name, hash });
+    rest = rest.subarray(nul + 21);
+  }
+  return entries;
+}

// switch の中
+case "ls-tree": // mygit ls-tree --name-only <hash>
+  for (const e of parseTree(readObject(args[1]).content)) console.log(e.name);
+  break;''',
  quiz=[
    Q("<code>Buffer.from([0xab, 0x01]).toString(\"hex\")</code> は？", ["\"ab01\"", "\"ab1\"", "\"171,1\"", "\"0xab0x01\""],
      "各バイトが 2 桁の 16 進になる（0 埋めあり）。",
      code='console.log(Buffer.from([0xab, 0x01]).toString("hex"));'),
    Q("モード <code>40000</code> は？", ["ディレクトリ（別の tree）", "実行ファイル", "シンボリックリンク", "削除済み"],
      "普通のファイルは 100644。"),
    Q("<code>const entries = [];</code> の型は（push の後）？", ["push した値から推論される（Rust のように型を書かなくてよい）", "any[]", "never[]", "unknown[]"],
      "TS は「後から push される型」まで追いかけて推論する（evolving array）。"),
  ])

S(id=345, project="git", title="write-tree と全体", goal="再帰でディレクトリを保存",
  points=[
    "<code>readdirSync</code> で名前を集め、<code>.git</code> を除いて<b>名前順</b>に並べる。ファイルは blob、フォルダは <code>writeTree</code> を再帰。",
    "各エントリは <code>Buffer.from(`${mode} ${name}\\0`)</code> と <code>Buffer.from(hash, \"hex\")</code>（20 バイト）を並べる。",
    "このアプリの検証で、本物の <code>git write-tree</code> と同じハッシュになることを確認済み（Rust 版と同じ）。",
    "Rust 版と比べると：zlib・crypto が組み込み、Buffer でバイトを扱う、例外ベースのエラー。どちらも同じ Git の仕組みを話している。"
  ],
  code=r'''+function writeTree(dir: string): string {
+  const names = readdirSync(dir).filter(n => n !== ".git").sort();
+  const parts: Buffer[] = [];
+  for (const name of names) {
+    const full = path.join(dir, name);
+    const isDir = statSync(full).isDirectory();
+    const mode = isDir ? "40000" : "100644";
+    const hash = isDir ? writeTree(full) : writeObject("blob", readFileSync(full));
+    parts.push(Buffer.from(`${mode} ${name}\0`), Buffer.from(hash, "hex"));
+  }
+  return writeObject("tree", Buffer.concat(parts));
+}''',
  full="mygit",
  quiz=[
    Q("<code>Buffer.from(\"3b18e5...\", \"hex\")</code> は？", ["16 進の文字列を、元のバイト列（半分の長さ）に戻す", "文字列をそのままバイトにする", "ハッシュを計算する", "エラー"],
      "40 文字の 16 進 → 20 バイト。"),
    Q("<code>[\"b\", \"a\", \"B\"].sort()</code> は？", ["[\"B\", \"a\", \"b\"]（文字コード順）", "[\"a\", \"b\", \"B\"]", "[\"a\", \"B\", \"b\"]", "そのまま"],
      "大文字は小文字より前。Git もバイト順で並べるので、ここでは都合がよい。",
      code='console.log(["b", "a", "B"].sort());'),
    Q("TS 版と Rust 版で、生成される tree のハッシュは？", ["同じ（同じ Git の形式で書いているから）", "違う", "言語によってランダム", "TS 版は 32 文字"],
      "形式（プロトコル）さえ守れば、どの言語で書いても同じ結果になる。"),
  ])
