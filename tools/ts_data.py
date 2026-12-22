# TS・Node タブの教材データ（TypeScript 中級 → Node.js）
# code は単体で実行でき、out は `node file.ts`（型の除去で実行）の標準出力
# quiz の choices は先頭が正解。check: "ok" / "err" は tsc --strict の結果、out はそのコードの実行結果（検証用）

PARTS = [
  ("node", "Node 入門", [21, 22, 23, 24, 11, 12, 13, 14, 15, 17, 25, 18, 19, 16]),
  ("ts", "TypeScript 中級", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]),
  ("web", "現場の Web API", [26, 27, 28, 29, 36, 20]),
  ("release", "リリースと運用", [30, 31, 32, 33, 34, 35]),
]

LESSONS = []
def L(**kw):
    LESSONS.append(kw)

def Q(q, choices, why, code=None, check=None, out=None):
    d = {"q": q, "choices": choices, "why": why}
    if code: d["code"] = code
    if check: d["check"] = check
    if out is not None: d["out"] = out
    return d

# ───────────────────────── TypeScript 中級 ─────────────────────────
L(id=1, part="ts", title="型の絞り込み（narrowing）", goal="typeof・in・instanceof で型を狭める",
  points=[
    "<code>string | number</code> のようなユニオン型は、<code>typeof x === \"string\"</code> の if の中では <code>string</code> として扱える。これが<b>絞り込み</b>。",
    "オブジェクトは <code>\"swim\" in animal</code>（プロパティの有無）や <code>x instanceof Date</code>（クラス）で絞り込む。",
    "<code>if (!x) return;</code> のような早期 return の後も、TS は残りの型を覚えている（制御フロー解析）。",
    "注意：<code>typeof null === \"object\"</code>。null チェックは別に書く。"
  ],
  code=r'''type Fish = { swim: () => string };
type Bird = { fly: () => string };

function move(a: Fish | Bird): string {
  if ("swim" in a) return a.swim(); // ここでは Fish
  return a.fly();                   // ここでは Bird
}

function format(x: string | number | Date): string {
  if (typeof x === "string") return x.toUpperCase();
  if (typeof x === "number") return x.toFixed(1);
  return x.toISOString().slice(0, 10); // 残りは Date
}

console.log(move({ swim: () => "swimming" }));
console.log(format("hi"), format(3), format(new Date("2026-01-02")));''',
  out="swimming\nHI 3.0 2026-01-02\n",
  compare=[["Ruby", "<code>case x when String ... when Integer ...</code> と同じ発想。ただし TS は分岐の中の<b>型</b>まで変わる"],
           ["Rust", "enum の <code>match</code> に近い。TS は既存の値の形から型を絞る"]],
  quiz=[
    Q("このコードは？", ["コンパイルエラー（x は null の可能性がある）", "OK", "実行時エラーだけ", "警告だけ"],
      "<code>typeof null</code> も \"object\" なので、null が残る。<code>if (x &amp;&amp; typeof x === \"object\")</code> にする。",
      code='function f(x: { a: number } | null) {\n  if (typeof x === "object") {\n    return x.a;\n  }\n}', check="err"),
    Q("<code>if (!s) return;</code> の後で <code>s</code>（型は <code>string | undefined</code>）の型は？", ["string", "string | undefined", "undefined", "never"],
      "早期 return で undefined が除かれる。ただし空文字 \"\" もここで return される点に注意。"),
    Q("クラスのインスタンスかどうかで絞り込むのは？", ["instanceof", "typeof", "in", "satisfies"],
      "<code>typeof new Date()</code> は \"object\" なので区別できない。"),
  ])

L(id=2, part="ts", title="判別共用体と網羅チェック", goal="kind で分岐し、never で漏れを防ぐ",
  points=[
    "共通のプロパティ（<code>kind</code> など）にリテラル型を持たせたユニオンが<b>判別共用体</b>。",
    "<code>switch (s.kind)</code> の各 case で、型が自動的に絞り込まれる。",
    "<code>default</code> で <code>const _: never = s;</code> と書くと、ケースを追加し忘れたときにコンパイルエラーになる（<b>網羅チェック</b>）。",
    "API のレスポンスやリデューサの action に向いている。"
  ],
  code=r'''type Shape =
  | { kind: "circle"; r: number }
  | { kind: "square"; size: number };

function area(s: Shape): number {
  switch (s.kind) {
    case "circle":
      return Math.round(Math.PI * s.r ** 2);
    case "square":
      return s.size ** 2;
    default: {
      const _exhaustive: never = s; // 漏れがあればここでエラー
      return _exhaustive;
    }
  }
}

console.log(area({ kind: "circle", r: 2 }), area({ kind: "square", size: 3 }));''',
  out="13 9\n",
  compare=[["Rust", "enum + match の網羅チェックを、TS では never で再現している"],
           ["Ruby", "<code>case ... in</code> は漏れが実行時の NoMatchingPatternError になる"]],
  quiz=[
    Q("Shape に <code>{ kind: \"tri\"; base: number }</code> を足し、switch はそのままにすると？", ["default の never 代入でコンパイルエラー", "動くが tri は undefined を返す", "実行時エラー", "警告だけ"],
      "s の型に tri が残るので never に代入できない。直す場所をコンパイラが教えてくれる。"),
    Q("<code>case \"circle\":</code> の中で <code>s.size</code> を読むと？", ["コンパイルエラー（circle に size はない）", "undefined", "0", "OK"],
      "case の中では s は circle の型に絞り込まれている。",
      code='function f(s: { kind: "circle"; r: number } | { kind: "square"; size: number }) {\n  if (s.kind === "circle") return s.size;\n}', check="err"),
    Q("判別に使うプロパティの型は？", ["リテラル型（\"circle\" など）", "string", "boolean だけ", "number だけ"],
      "string だと、どのメンバーか区別できない。"),
  ])

L(id=3, part="ts", title="unknown・never と型ガード関数", goal="安全に「よくわからない値」を扱う",
  points=[
    "<code>any</code> は型チェックを<b>やめる</b>。<code>unknown</code> は「何かわからない」ので、<b>確かめるまで使えない</b>。外から来るデータは unknown で受ける。",
    "<code>never</code> は「ありえない」型。絶対に return しない関数（throw だけ）の戻り値にもなる。",
    "<b>型ガード関数</b>：戻り値を <code>x is User</code> と書くと、true のとき呼び出し側で x が User に絞り込まれる。",
    "TS 5.5 以降は、単純な <code>filter(x =&gt; x !== null)</code> なら型ガードを自動で推論してくれる。"
  ],
  code=r'''type User = { name: string; age: number };

function isUser(x: unknown): x is User {
  return (
    typeof x === "object" && x !== null &&
    typeof (x as User).name === "string" &&
    typeof (x as User).age === "number"
  );
}

const data: unknown = JSON.parse('{"name":"Yu","age":31}');
if (isUser(data)) {
  console.log(data.name.toUpperCase(), data.age + 1);
}

const list = ["a", null, "b"].filter(x => x !== null); // string[] と推論される
console.log(list.join(","));''',
  out="YU 32\na,b\n",
  quiz=[
    Q("このコードは？", ["コンパイルエラー（unknown のままでは使えない）", "OK", "実行時エラー", "any として扱われる"],
      "確かめる（絞り込む）まで、プロパティにアクセスできない。any ならエラーにならず、実行時に落ちる可能性がある。",
      code="const v: unknown = JSON.parse('{\"a\":1}');\nconsole.log(v.a);", check="err"),
    Q("<code>function fail(msg: string): never { throw new Error(msg); }</code> の never の意味は？", ["この関数は正常に return しない", "戻り値が null", "戻り値がない（void）", "型チェックしない"],
      "void は「何も返さずに終わる」、never は「終わらない（または throw）」。"),
    Q("型ガード関数 <code>isUser(x): x is User</code> の注意点は？", ["中身のチェックが間違っていても TS は信じてしまう", "必ず正しく判定される", "クラスにしか使えない", "async にできない"],
      "<code>x is User</code> は「信じて」という宣言。チェックの中身は自分で正しく書く（zod などのライブラリを使う手もある）。"),
  ])

L(id=4, part="ts", title="ジェネリクスと制約", goal="extends と keyof で型を安全に",
  points=[
    "<code>function first&lt;T&gt;(arr: T[]): T | undefined</code> — 呼ぶときの引数から T が推論される。",
    "<code>&lt;T extends { id: number }&gt;</code> のように<b>制約</b>を付けると、中で <code>x.id</code> が使える。",
    "<code>keyof T</code> は T のキーのユニオン。<code>&lt;T, K extends keyof T&gt;(obj: T, key: K): T[K]</code> で「存在するキーだけ」受け取れる。",
    "<code>T[K]</code> は<b>インデックスアクセス型</b>：キー K の値の型。"
  ],
  code=r'''function getProp<T, K extends keyof T>(obj: T, key: K): T[K] {
  return obj[key];
}

function byId<T extends { id: number }>(items: T[], id: number): T | undefined {
  return items.find(x => x.id === id);
}

const user = { id: 1, name: "Yu", admin: true };
const name = getProp(user, "name");   // string
const admin = getProp(user, "admin"); // boolean
console.log(name.length, admin);
console.log(byId([user, { id: 2, name: "Ai", admin: false }], 2)?.name);''',
  out="2 true\nAi\n",
  compare=[["Rust", "<code>T: Trait</code> のトレイト境界 ≒ TS の <code>T extends ...</code>"]],
  quiz=[
    Q("<code>getProp(user, \"email\")</code> は？", ["コンパイルエラー（\"email\" は keyof に含まれない）", "undefined を返す", "実行時エラー", "any を返す"],
      "K extends keyof T なので、存在するキーしか渡せない。",
      code='function getProp<T, K extends keyof T>(obj: T, key: K): T[K] { return obj[key]; }\nconst user = { id: 1, name: "Yu" };\ngetProp(user, "email");', check="err"),
    Q("<code>getProp(user, \"admin\")</code> の戻り値の型は？", ["boolean", "string | number | boolean", "any", "unknown"],
      "T[K] で、そのキーの型だけが取り出される。"),
    Q("制約なしの <code>&lt;T&gt;(x: T) =&gt; x.id</code> は？", ["コンパイルエラー（T に id があるとは限らない）", "OK", "any になる", "実行時エラー"],
      "<code>T extends { id: number }</code> と書けば使える。",
      code="function f<T>(x: T) { return x.id; }", check="err"),
  ])

L(id=5, part="ts", title="ユーティリティ型", goal="Partial・Pick・Omit・Record・ReturnType",
  points=[
    "<code>Partial&lt;T&gt;</code> 全部省略可、<code>Required&lt;T&gt;</code> 全部必須、<code>Readonly&lt;T&gt;</code> 全部読み取り専用。",
    "<code>Pick&lt;T, \"a\" | \"b\"&gt;</code> 一部だけ、<code>Omit&lt;T, \"password\"&gt;</code> 一部を除く。",
    "<code>Record&lt;K, V&gt;</code> キーが K、値が V のオブジェクト。",
    "<code>ReturnType&lt;typeof f&gt;</code>、<code>Parameters&lt;typeof f&gt;</code>、<code>Awaited&lt;Promise&lt;T&gt;&gt;</code> で、関数や Promise から型を取り出す。"
  ],
  code=r'''type User = { id: number; name: string; password: string };

type PublicUser = Omit<User, "password">;
type UserPatch = Partial<Pick<User, "name" | "password">>;

function toPublic(u: User): PublicUser {
  const { password, ...rest } = u;
  return rest;
}

function update(u: User, patch: UserPatch): User {
  return { ...u, ...patch };
}

const counts: Record<"ok" | "ng", number> = { ok: 3, ng: 1 };
async function load() { return { id: 1, name: "Yu", password: "x" }; }
type Loaded = Awaited<ReturnType<typeof load>>; // User と同じ形

const u: Loaded = { id: 1, name: "Yu", password: "x" };
console.log(toPublic(update(u, { name: "Yutaro" })), counts.ok);''',
  out="{ id: 1, name: 'Yutaro' } 3\n",
  quiz=[
    Q("<code>const p: PublicUser = { id: 1, name: \"a\", password: \"x\" }</code> は？", ["コンパイルエラー（余分なプロパティ）", "OK", "password が自動で消える", "実行時エラー"],
      "オブジェクトリテラルを直接代入すると、余分なプロパティがチェックされる（excess property check）。",
      code='type User = { id: number; name: string; password: string };\nconst p: Omit<User, "password"> = { id: 1, name: "a", password: "x" };', check="err"),
    Q("<code>Record&lt;\"ok\" | \"ng\", number&gt;</code> に <code>{ ok: 3 }</code> だけ入れると？", ["コンパイルエラー（ng が足りない）", "OK", "ng は 0 になる", "ng は undefined になる"],
      "Record はすべてのキーが必須。省略可にするなら <code>Partial&lt;Record&lt;...&gt;&gt;</code>。",
      code='const c: Record<"ok" | "ng", number> = { ok: 3 };', check="err"),
    Q("<code>Awaited&lt;ReturnType&lt;typeof load&gt;&gt;</code> は何をしている？", ["async 関数の戻り値の Promise の中身の型を取り出す", "関数を実行する", "Promise を作る", "引数の型を取り出す"],
      "ReturnType で Promise&lt;...&gt;、Awaited でその中身。"),
  ])

L(id=6, part="ts", title="条件型と infer", goal="型の if 文",
  points=[
    "<b>条件型</b>：<code>T extends U ? X : Y</code>。型レベルの三項演算子。",
    "<code>infer</code> で、パターンの一部を型変数として取り出せる：<code>T extends Promise&lt;infer V&gt; ? V : T</code>。",
    "T がユニオンだと、条件型は<b>各メンバーに分配</b>される（<code>string | number</code> → それぞれに適用）。",
    "Awaited や ReturnType も、この仕組みで作られている。"
  ],
  code=r'''type Unwrap<T> = T extends Promise<infer V> ? V : T;
type ElementOf<T> = T extends (infer E)[] ? E : never;
type NonNull<T> = T extends null | undefined ? never : T;

type A = Unwrap<Promise<string>>;          // string
type B = ElementOf<number[]>;              // number
type C = NonNull<string | null | undefined>; // string（分配される）

const a: A = "ok";
const b: B = 42;
const c: C = "safe";
console.log(a, b, c);''',
  out="ok 42 safe\n",
  quiz=[
    Q("<code>Unwrap&lt;number&gt;</code> は？", ["number", "never", "Promise&lt;number&gt;", "unknown"],
      "Promise ではないので、そのまま T が返る。"),
    Q("このコードは？", ["コンパイルエラー（C は string なので null は入らない）", "OK", "実行時エラー", "警告だけ"],
      "ユニオンの各メンバーに分配され、null と undefined は never になって消える。",
      code="type NonNull<T> = T extends null | undefined ? never : T;\nconst c: NonNull<string | null> = null;", check="err"),
    Q("<code>infer</code> の役割は？", ["条件型のパターンの中で、一部の型に名前を付けて取り出す", "型を実行時に調べる", "型推論をやめる", "any にする"],
      "正規表現のキャプチャグループのようなもの。"),
  ])

L(id=7, part="ts", title="マップ型とテンプレートリテラル型", goal="型を「変換」する",
  points=[
    "<b>マップ型</b>：<code>{ [K in keyof T]: ... }</code> で、T の各キーを変換した新しい型を作る。",
    "<code>as</code> でキー名も変えられる：<code>[K in keyof T as `get${Capitalize&lt;K &amp; string&gt;}`]</code>。",
    "<b>テンプレートリテラル型</b>：<code>`on${string}`</code> は \"on\" で始まる文字列だけ。<code>`${A}-${B}`</code> は組み合わせ全部。",
    "<code>-?</code> で省略可を外す、<code>readonly</code> を付け外すこともできる。"
  ],
  code=r'''type User = { name: string; age: number };

type Getters<T> = {
  [K in keyof T as `get${Capitalize<K & string>}`]: () => T[K];
};

type Size = "s" | "m";
type Color = "red" | "blue";
type Sku = `${Size}-${Color}`; // "s-red" | "s-blue" | "m-red" | "m-blue"

const g: Getters<User> = { getName: () => "Yu", getAge: () => 31 };
const sku: Sku = "m-blue";
console.log(g.getName(), g.getAge(), sku);''',
  out="Yu 31 m-blue\n",
  quiz=[
    Q("<code>`${Size}-${Color}`</code>（Size 2 種類 × Color 2 種類）は何通り？", ["4", "2", "1", "string 全部"],
      "ユニオン同士の組み合わせがすべて展開される。"),
    Q("<code>const sku: Sku = \"l-red\"</code> は？", ["コンパイルエラー", "OK", "実行時エラー", "\"s-red\" に直される"],
      "\"l\" は Size に含まれない。",
      code='type Sku = `${"s" | "m"}-${"red" | "blue"}`;\nconst sku: Sku = "l-red";', check="err"),
    Q("<code>Getters&lt;User&gt;</code> のキーは？", ["getName と getAge", "name と age", "get だけ", "getUser"],
      "<code>as</code> でキー名を変換している。"),
  ])

L(id=8, part="ts", title="satisfies と as const", goal="型をチェックしつつ、推論を保つ",
  points=[
    "<code>const x: Config = {...}</code> と型注釈を付けると、x の型は Config に<b>広がる</b>（細かい情報が消える）。",
    "<code>{...} satisfies Config</code> なら、Config に合うか<b>チェックだけ</b>して、推論された細かい型を保つ。",
    "<code>as const</code> は、値を readonly でリテラル型のまま固定する：<code>[\"a\", \"b\"] as const</code> → <code>readonly [\"a\", \"b\"]</code>。",
    "組み合わせ：<code>{...} as const satisfies Record&lt;string, Route&gt;</code>。"
  ],
  code=r'''type Color = string | [number, number, number];

const palette = {
  red: [255, 0, 0],
  green: "#00ff00",
} satisfies Record<string, Color>;

// satisfies なので、green は string、red はタプルのまま
console.log(palette.green.toUpperCase(), palette.red[0]);

const ROLES = ["admin", "member"] as const;
type Role = (typeof ROLES)[number]; // "admin" | "member"
const r: Role = "admin";
console.log(r, ROLES.length);''',
  out="#00FF00 255\nadmin 2\n",
  quiz=[
    Q("<code>const palette: Record&lt;string, Color&gt; = {...}</code>（型注釈）にすると、<code>palette.green.toUpperCase()</code> は？", ["コンパイルエラー（green が string | タプル になる）", "OK", "実行時エラー", "警告だけ"],
      "型注釈は型を広げる。satisfies はチェックだけして細かい型を残す。",
      code='type Color = string | [number, number, number];\nconst palette: Record<string, Color> = { green: "#0f0" };\npalette.green.toUpperCase();', check="err"),
    Q("<code>(typeof ROLES)[number]</code> は？", ["\"admin\" | \"member\"", "string", "number", "string[]"],
      "as const でリテラル型のタプルになっているので、要素の型がユニオンで取り出せる。"),
    Q("<code>ROLES.push(\"guest\")</code> は？", ["コンパイルエラー（readonly）", "OK", "実行時エラー", "警告だけ"],
      "as const は readonly にする。",
      code='const ROLES = ["admin", "member"] as const;\nROLES.push("guest");', check="err"),
  ])

L(id=9, part="ts", title="構造的型付けとブランド型", goal="形が同じなら同じ型、を回避する",
  points=[
    "TS は<b>構造的型付け</b>：名前が違っても、形（プロパティ）が同じなら代入できる。",
    "<code>type UserId = number; type OrderId = number;</code> は同じ number なので、取り違えても気づけない。",
    "<b>ブランド型</b>：<code>number &amp; { readonly __brand: \"UserId\" }</code> のように、存在しない印を足して区別する。",
    "ブランド付きの値は、作る関数（バリデーション後に as で付ける）からだけ生まれるようにする。"
  ],
  code=r'''type UserId = number & { readonly __brand: "UserId" };
type OrderId = number & { readonly __brand: "OrderId" };

const userId = (n: number) => n as UserId;
const orderId = (n: number) => n as OrderId;

function findUser(id: UserId) {
  return `user#${id}`;
}

const u = userId(7);
const o = orderId(7);
console.log(findUser(u));
// findUser(o); // コンパイルエラー：OrderId は UserId に代入できない
console.log(u + 1, typeof o);''',
  out="user#7\n8 number\n",
  compare=[["Rust", "Rust は名前で区別する（nominal）。<code>struct UserId(u32);</code> のような新しい型（newtype）が標準的なやり方"],
           ["Ruby", "型がないので、引数の取り違えは実行してテストで見つける"]],
  quiz=[
    Q("このコードは？", ["OK（形が同じなので代入できる）", "コンパイルエラー", "実行時エラー", "警告だけ"],
      "Point と Vec の名前が違っても、プロパティが同じなら互換。",
      code="type Point = { x: number; y: number };\ntype Vec = { x: number; y: number };\nconst v: Vec = { x: 1, y: 2 };\nconst p: Point = v;", check="ok"),
    Q("<code>findUser(orderId(7))</code> は？", ["コンパイルエラー", "OK", "実行時エラー", "undefined"],
      "ブランドが違うので代入できない。",
      code='type UserId = number & { readonly __brand: "UserId" };\ntype OrderId = number & { readonly __brand: "OrderId" };\nfunction findUser(id: UserId) { return id; }\nfindUser(7 as OrderId);', check="err"),
    Q("実行時、ブランド型の値の正体は？", ["ただの number（__brand プロパティは存在しない）", "オブジェクト", "Symbol", "クラスのインスタンス"],
      "型だけの印なので、実行時コストはゼロ。typeof は \"number\"。"),
  ])

L(id=10, part="ts", title="型は実行時に消える", goal="外から来るデータは自分で確かめる",
  points=[
    "TS の型はコンパイル（または型の除去）で<b>消える</b>。実行時には何もチェックしない。",
    "<code>JSON.parse(text) as User</code> や <code>await res.json() as User</code> は「信じて」と言っているだけ。",
    "外部（API・ファイル・フォーム・環境変数）から来る値は、<code>unknown</code> として受けて<b>検証</b>する。実務では zod / valibot などで「スキーマ → 型」を1か所に書く。",
    "Node 22.18 以降（23.6 以降も）は <code>node file.ts</code> で直接実行できる。型は取り除かれるだけで、チェックはされない（チェックは <code>tsc --noEmit</code>）。"
  ],
  code=r'''type Config = { port: number };

function parseConfig(text: string): Config {
  const raw: unknown = JSON.parse(text);
  if (typeof raw === "object" && raw !== null && typeof (raw as Config).port === "number") {
    return { port: (raw as Config).port };
  }
  throw new Error("invalid config: " + text);
}

const bad = JSON.parse('{"port":"8080"}') as Config; // 型は嘘をついている
console.log(typeof bad.port);

try {
  parseConfig('{"port":"8080"}');
} catch (e) {
  console.log((e as Error).message);
}
console.log(parseConfig('{"port":8080}').port + 1);''',
  out="string\ninvalid config: {\"port\":\"8080\"}\n8081\n",
  compare=[["Rust", "serde は読み込んだ瞬間に型と照合してエラーにする。TS では自分（またはライブラリ）で確かめる"]],
  quiz=[
    Q("<code>const c = JSON.parse('{\"port\":\"80\"}') as Config;</code> の後、<code>c.port + 1</code> は？", ["\"801\"（文字列の連結）", "81", "コンパイルエラー", "実行時エラー"],
      "型は number と言っているが、実際の値は文字列のまま。",
      code="type Config = { port: number };\nconst c = JSON.parse('{\"port\":\"80\"}') as Config;\nconsole.log(c.port + 1);", out="801\n"),
    Q("<code>node app.ts</code>（型の除去で実行）で、型エラーのあるファイルを実行すると？", ["型エラーは無視されて実行される", "実行前にエラーで止まる", "警告を出して止まる", "自動で直される"],
      "型チェックは <code>tsc --noEmit</code> を別に走らせる（CI でも）。"),
    Q("API のレスポンスを安全に扱う方法として良いのは？", ["unknown で受けて、スキーマ（zod など）で検証してから使う", "as で型を付ける", "any で受ける", "! を付ける"],
      "検証が通れば型が保証され、通らなければその場でエラーにできる。"),
  ])

# ───────────────────────── Node.js の基本 ─────────────────────────
L(id=11, part="node", title="ESM と CommonJS", goal="import と require の違い",
  points=[
    "Node には2つのモジュール方式がある：<b>ESM</b>（<code>import</code> / <code>export</code>）と <b>CommonJS</b>（<code>require</code> / <code>module.exports</code>）。",
    "どちらになるかは拡張子（<code>.mjs</code>/<code>.mts</code> は ESM、<code>.cjs</code>/<code>.cts</code> は CJS）か、package.json の <code>\"type\": \"module\"</code> で決まる。",
    "ESM では <b>top-level await</b> が使え、<code>__dirname</code> の代わりに <code>import.meta.dirname</code>（Node 20.11+）を使う。",
    "新しく作るなら ESM。<code>node:</code> を付けて組み込みモジュールを読む（<code>import fs from \"node:fs\"</code>）。"
  ],
  code=r'''// main.mts（ESM）
import { readFile } from "node:fs/promises";
import path from "node:path";

const here = import.meta.dirname;            // このファイルのフォルダ
const self = await readFile(import.meta.filename, "utf8"); // top-level await
console.log(path.basename(import.meta.filename), self.length > 0, typeof here);''',
  out="main.mts true string\n",
  run_as="main.mts",
  compare=[["Ruby", "<code>require</code> / <code>require_relative</code> ≒ CommonJS に近い"],
           ["Rust", "<code>mod</code> / <code>use</code>。モジュール方式は1つだけ"]],
  quiz=[
    Q("ESM のファイルで <code>__dirname</code> を使うと？", ["ReferenceError（ESM にはない）", "フォルダのパスが入る", "undefined", "空文字"],
      "<code>import.meta.dirname</code> を使う。",
      code="// x.mjs\nconsole.log(__dirname);"),
    Q("package.json に <code>\"type\": \"module\"</code> があるとき、<code>.js</code> ファイルは？", ["ESM として読まれる", "CommonJS として読まれる", "TypeScript として読まれる", "エラーになる"],
      "その中で CommonJS を使いたいファイルは <code>.cjs</code> にする。"),
    Q("<code>await</code> を関数の外（ファイルのトップ）で使えるのは？", ["ESM だけ", "CommonJS だけ", "両方", "どちらも使えない"],
      "CommonJS では async 関数で包む必要がある。"),
  ])

L(id=12, part="node", title="イベントループ", goal="コールバックが動く順番",
  points=[
    "Node は<b>1つのスレッド</b>で JS を動かし、待ち時間（I/O・タイマー）は裏に任せて、終わったものから順にコールバックを実行する（イベントループ）。",
    "順番：同期コード → <b>マイクロタスク</b>（Promise の then、<code>process.nextTick</code>）→ タイマー（setTimeout）→ … → <code>setImmediate</code>。",
    "<code>nextTick</code> と Promise の順は、CommonJS では nextTick が先、<b>ESM では Promise が先</b>（モジュール自体が Promise の中で評価されるため）。",
    "重い同期処理（巨大な JSON の処理や長いループ）は、その間<b>全部のリクエストを止める</b>。"
  ],
  code=r'''// order.mts（ESM）
setTimeout(() => console.log("timeout"), 0);
Promise.resolve().then(() => console.log("promise"));
process.nextTick(() => console.log("nextTick"));
console.log("sync");''',
  out="sync\npromise\nnextTick\ntimeout\n",
  run_as="order.mts",
  compare=[["Rust", "tokio は複数スレッドでタスクを動かす。Node は JS を1スレッドで動かす"],
           ["Ruby", "通常は同期実行。並行処理はスレッドや Fiber で書く"]],
  quiz=[
    Q("このコード（CommonJS の .cts）の出力の順番は？", ["sync → nextTick → promise", "sync → promise → nextTick", "nextTick → promise → sync", "promise → nextTick → sync"],
      "CommonJS では nextTick のキューが Promise より先に処理される。ESM では逆になる。",
      code='// order.cts（CommonJS）\nPromise.resolve().then(() => console.log("promise"));\nprocess.nextTick(() => console.log("nextTick"));\nconsole.log("sync");', out="sync\nnextTick\npromise\n"),
    Q("<code>setTimeout(f, 0)</code> と <code>Promise.resolve().then(g)</code>、先に動くのは？", ["g（マイクロタスクが先）", "f", "決まっていない", "同時"],
      "マイクロタスクは、今の処理が終わったらすぐ全部実行される。タイマーはその後。"),
    Q("リクエストの処理中に 3 秒かかる同期ループがあると？", ["その 3 秒間、他のすべてのリクエストも待たされる", "そのリクエストだけ遅くなる", "自動で別スレッドに移る", "タイムアウトする"],
      "JS のスレッドは1つ。重い計算は worker_threads に逃がす（Day 20）。"),
  ])

L(id=13, part="node", title="Promise を使いこなす", goal="all・allSettled・race と、await の落とし穴",
  points=[
    "for の中で 1 つずつ <code>await</code> すると<b>直列</b>になる。独立した処理は <code>Promise.all</code> で<b>並行</b>に待つ。",
    "<code>Promise.all</code> は1つでも失敗すると全体が失敗。全部の結果が欲しいなら <code>Promise.allSettled</code>。",
    "<code>Promise.race</code> は最初に終わったもの。タイムアウトに使える（<code>AbortSignal.timeout(ms)</code> もある）。",
    "await しない Promise の失敗は <b>unhandledRejection</b> になり、Node 15 以降はプロセスが終了する。"
  ],
  code=r'''const sleep = (ms: number, v: string) =>
  new Promise<string>(r => setTimeout(() => r(v), ms));

const t0 = Date.now();
const all = await Promise.all([sleep(100, "a"), sleep(100, "b")]);
console.log(all, Date.now() - t0 < 180 ? "parallel" : "serial");

const settled = await Promise.allSettled([
  sleep(10, "ok"),
  Promise.reject(new Error("ng")),
]);
console.log(settled.map(s => s.status));

const first = await Promise.race([sleep(50, "slow"), sleep(10, "fast")]);
console.log(first);''',
  out="[ 'a', 'b' ] parallel\n[ 'fulfilled', 'rejected' ]\nfast\n",
  run_as="promise.mts",
  quiz=[
    Q("このコードはおよそ何ミリ秒かかる？（sleep は ms 待つ）", ["300", "100", "0", "200"],
      "for の中で 1 つずつ await しているので直列。<code>await Promise.all(ids.map(...))</code> なら約100。",
      code="for (const id of [1, 2, 3]) {\n  await sleep(100, String(id));\n}"),
    Q("<code>Promise.all</code> の中の1つが reject すると？", ["全体がすぐ reject する（他の結果は受け取れない）", "残りの結果だけ返る", "undefined が入る", "無視される"],
      "全部の結果が欲しいなら allSettled。"),
    Q("<code>fetchData();</code>（await も catch もなし）が reject すると、Node 22 では？", ["unhandledRejection でプロセスが終了する", "何も起きない", "警告だけ出て続く", "自動でリトライする"],
      "Node 15 から、処理されない reject はデフォルトでクラッシュする。"),
  ])

L(id=14, part="node", title="ファイルとパス", goal="fs/promises と path",
  points=[
    "<code>import { readFile, writeFile, mkdir, readdir } from \"node:fs/promises\"</code> で async に使う。",
    "パスの結合は文字列連結ではなく <code>path.join</code>（区切り文字の違いや <code>..</code> を正しく扱う）。",
    "<code>mkdir(dir, { recursive: true })</code> は途中のフォルダもまとめて作り、あってもエラーにならない（<code>mkdir -p</code>）。",
    "ファイルが「ない」は <code>err.code === \"ENOENT\"</code> で判定する。"
  ],
  code=r'''import { mkdir, writeFile, readFile, readdir, rm } from "node:fs/promises";
import path from "node:path";
import os from "node:os";

const dir = path.join(os.tmpdir(), "code10-demo");
await mkdir(path.join(dir, "sub"), { recursive: true });
await writeFile(path.join(dir, "a.txt"), "hello\nworld\n");

const text = await readFile(path.join(dir, "a.txt"), "utf8");
console.log(text.split("\n").filter(Boolean).length, (await readdir(dir)).sort());

try {
  await readFile(path.join(dir, "none.txt"));
} catch (e) {
  console.log((e as NodeJS.ErrnoException).code);
}
await rm(dir, { recursive: true });''',
  out="2 [ 'a.txt', 'sub' ]\nENOENT\n",
  run_as="files.mts",
  compare=[["Rust", "<code>fs::read_to_string</code> + <code>Path::join</code>。エラーは Result で返る"],
           ["Ruby", "<code>File.read</code>、<code>File.join</code>、<code>FileUtils.mkdir_p</code>"]],
  quiz=[
    Q("<code>path.join(\"/a/b\", \"../c\")</code> は？", ["/a/c", "/a/b/../c", "/c", "/a/b/c"],
      "<code>..</code> を解決してくれる。",
      code='import path from "node:path";\nconsole.log(path.join("/a/b", "../c"));', out="/a/c\n"),
    Q("存在しないファイルを readFile したときの <code>err.code</code> は？", ["ENOENT", "EEXIST", "EACCES", "404"],
      "ENOENT = Error NO ENTry。権限がないときは EACCES。"),
    Q("<code>readFile(p)</code>（エンコーディング指定なし）の戻り値は？", ["Buffer（バイト列）", "string", "string[]", "Uint16Array"],
      "<code>\"utf8\"</code> を渡すと string になる。"),
  ])

L(id=15, part="node", title="Stream で少しずつ処理する", goal="巨大なファイルをメモリに載せない",
  points=[
    "<b>Stream</b> はデータを小さなかたまり（chunk）で流す仕組み。大きいファイルやネットワークに向いている。",
    "1行ずつ読むなら <code>readline.createInterface({ input })</code> と <code>for await (const line of rl)</code>。",
    "つなぐなら <code>pipeline(src, transform, dest)</code>（stream/promises）。エラー処理と後片付けもしてくれる。",
    "受け手が遅いと送り手を待たせる<b>バックプレッシャー</b>も自動で効く。"
  ],
  code=r'''import { createReadStream, createWriteStream } from "node:fs";
import { writeFile, readFile, rm } from "node:fs/promises";
import { pipeline } from "node:stream/promises";
import { createGzip, createGunzip } from "node:zlib";
import readline from "node:readline";
import os from "node:os";
import path from "node:path";

const src = path.join(os.tmpdir(), "log.txt");
await writeFile(src, "INFO start\nERROR db down\nINFO retry\nERROR timeout\n");

let errors = 0;
const rl = readline.createInterface({ input: createReadStream(src) });
for await (const line of rl) {
  if (line.startsWith("ERROR")) errors++;
}
console.log("errors:", errors);

await pipeline(createReadStream(src), createGzip(), createWriteStream(src + ".gz"));
await pipeline(createReadStream(src + ".gz"), createGunzip(), createWriteStream(src + ".out"));
console.log((await readFile(src + ".out", "utf8")) === (await readFile(src, "utf8")));
for (const f of [src, src + ".gz", src + ".out"]) await rm(f);''',
  out="errors: 2\ntrue\n",
  run_as="stream.mts",
  quiz=[
    Q("10GB のログから ERROR 行を数えるのに向いているのは？", ["readline で1行ずつ読む", "readFile で全部読んで split", "JSON.parse", "fs.readdir"],
      "全部をメモリに載せないので、ファイルの大きさに関係なく少ないメモリで動く。"),
    Q("<code>a.pipe(b).pipe(c)</code> ではなく <code>pipeline</code> を使う理由は？", ["途中でエラーが起きたとき、すべてのストリームを片付けてエラーを返してくれる", "速いから", "pipe は廃止されたから", "非同期にできないから"],
      "pipe はエラーが伝わらず、ストリームが開きっぱなしになることがある。"),
    Q("バックプレッシャーとは？", ["受け手が遅いとき、送り手が待つ仕組み", "ファイルを圧縮すること", "エラーを再送すること", "優先度を上げること"],
      "これがないと、遅い受け手のためにメモリにデータがたまり続ける。"),
  ])

L(id=16, part="node", title="http でサーバーを作る", goal="フレームワークなしの HTTP",
  points=[
    "<code>http.createServer((req, res) =&gt; ...)</code> で、リクエストごとに関数が呼ばれる。",
    "<code>req.method</code>、<code>req.url</code>、<code>req.headers</code> を見て分岐し、<code>res.writeHead(状態, ヘッダ)</code> と <code>res.end(本文)</code> で返す。",
    "ボディは Stream なので、<code>for await (const chunk of req)</code> で集める。",
    "Node 18 以降は <code>fetch</code> が組み込み。Express や Hono は、この上にルーティングなどを足したもの。"
  ],
  code=r'''import http from "node:http";

const server = http.createServer(async (req, res) => {
  if (req.method === "POST" && req.url === "/echo") {
    let body = "";
    for await (const chunk of req) body += chunk;
    res.writeHead(200, { "content-type": "application/json" });
    res.end(JSON.stringify({ got: JSON.parse(body) }));
    return;
  }
  res.writeHead(404).end("not found");
});

server.listen(0, async () => {
  const { port } = server.address() as { port: number };
  const r1 = await fetch(`http://localhost:${port}/echo`, { method: "POST", body: '{"a":1}' });
  console.log(r1.status, await r1.json());
  const r2 = await fetch(`http://localhost:${port}/nope`);
  console.log(r2.status, await r2.text());
  server.close();
});''',
  out="200 { got: { a: 1 } }\n404 not found\n",
  run_as="server.mts",
  compare=[["Rust", "フレームワークなしの HTTP はハンズオンで作った。Node は http モジュールが標準で付いている"],
           ["Ruby", "Rack の <code>call(env)</code> ≒ createServer のコールバック"]],
  quiz=[
    Q("<code>server.listen(0)</code> の 0 の意味は？", ["空いているポートを OS に選んでもらう", "ポート 0 で待つ", "待ち受けしない", "80番"],
      "テストで便利。実際のポートは <code>server.address()</code> で分かる。"),
    Q("POST のボディを読むのに <code>for await (const chunk of req)</code> を使う理由は？", ["req は Stream で、ボディは何回かに分けて届くから", "req が配列だから", "必須の構文だから", "同期で読むため"],
      "Express の express.json() などは、この処理を代わりにやっている。"),
    Q("ハンドラの中で <code>res.end()</code> を呼び忘れると？", ["クライアントはタイムアウトまで待たされる", "自動で 200 が返る", "500 が返る", "サーバーが落ちる"],
      "レスポンスを終わらせるのは自分の責任。"),
  ])

L(id=17, part="node", title="process：引数・環境変数・終了", goal="CLI として振る舞う",
  points=[
    "<code>process.argv</code>：[0] は node、[1] はスクリプト、[2] 以降が引数。標準の <code>util.parseArgs</code> で解析できる。",
    "<code>process.env.PORT</code> は<b>いつも string か undefined</b>。数値にするなら変換して検証する。",
    "<code>process.exitCode = 1</code> で、処理が終わったときの終了コードを設定する（<code>process.exit()</code> は途中の出力が切れることがある）。",
    "<code>process.on(\"SIGINT\", ...)</code> で Ctrl-C を受け取り、後片付けしてから終われる。"
  ],
  code=r'''import { parseArgs } from "node:util";

const { values, positionals } = parseArgs({
  args: ["--count", "2", "-v", "file.txt"], // 実際は process.argv.slice(2)
  options: {
    count: { type: "string", default: "1" },
    v: { type: "boolean", default: false },
  },
  allowPositionals: true,
});
console.log(Number(values.count) + 1, values.v, positionals);

process.env.MY_PORT = "8080";
const port = Number(process.env.MY_PORT ?? "3000");
console.log(port + 1, typeof process.env.MY_PORT);

process.exitCode = 3;''',
  out="3 true [ 'file.txt' ]\n8081 string\n",
  exit=3,
  run_as="cli.mts",
  compare=[["Rust", "<code>std::env::args</code> と clap、<code>std::process::exit</code>"],
           ["Ruby", "<code>ARGV</code>、<code>ENV</code>、<code>exit</code>"]],
  quiz=[
    Q("<code>PORT=8080</code> のとき <code>process.env.PORT + 1</code> は？", ["\"80801\"", "8081", "コンパイルエラー", "NaN"],
      "環境変数は常に文字列。<code>Number(...)</code> で変換する。",
      code='process.env.PORT = "8080";\nconsole.log(process.env.PORT + 1);', out="80801\n"),
    Q("上のコードを実行した後のシェルの終了コード（<code>echo $?</code>）は？", ["3", "0", "1", "undefined"],
      "<code>process.exitCode</code> に入れた値で、すべての処理が終わったときに終了する。"),
    Q("<code>process.exit(1)</code> より <code>process.exitCode = 1</code> が推奨される理由は？", ["exit は書きかけの出力やタイマーを待たずに即終了するから", "exit は非推奨で動かないから", "exitCode の方が速いから", "違いはない"],
      "標準出力がパイプのとき、データが途中で切れることがある。"),
  ])

L(id=18, part="node", title="エラー処理", goal="cause・カスタムエラー・未処理のエラー",
  points=[
    "エラーを包み直すときは <code>new Error(\"読み込み失敗\", { cause: err })</code>。元の原因が失われない。",
    "種類で分けたいなら <code>class NotFoundError extends Error</code> を作り、<code>instanceof</code> で判定する。",
    "Node で .ts を直接実行（型の除去）するときは、<code>constructor(public x)</code> のような TS 独自の構文や enum は使えない。普通のフィールドで書く。",
    "<code>catch (e)</code> の e は <code>unknown</code>（strict の useUnknownInCatchVariables）。<code>e instanceof Error</code> で確かめてから使う。",
    "<code>process.on(\"unhandledRejection\")</code> は最後の砦（ログを出して終了）。普段は各所で catch する。"
  ],
  code=r'''class NotFoundError extends Error {
  resource: string;
  constructor(resource: string) {
    super(`${resource} not found`);
    this.name = "NotFoundError";
    this.resource = resource;
  }
}

async function loadUser(id: number) {
  if (id !== 1) throw new NotFoundError(`user ${id}`);
  return { id, name: "Yu" };
}

async function handler(id: number) {
  try {
    return await loadUser(id);
  } catch (e) {
    if (e instanceof NotFoundError) return { status: 404, message: e.message };
    throw new Error("handler failed", { cause: e });
  }
}

console.log(await handler(1));
console.log(await handler(2));''',
  out="{ id: 1, name: 'Yu' }\n{ status: 404, message: 'user 2 not found' }\n",
  run_as="errors.mts",
  compare=[["Rust", "thiserror の enum ≒ Error のサブクラス、<code>.context()</code> ≒ <code>{ cause }</code>"],
           ["Ruby", "<code>class NotFound &lt; StandardError</code>、<code>raise ... rescue</code>"]],
  quiz=[
    Q("<code>return loadUser(id);</code>（await なし）にすると、catch は？", ["loadUser の reject を捕まえられない", "同じように捕まえる", "コンパイルエラー", "2 回捕まえる"],
      "try の中で await しないと、Promise の失敗は try を抜けた後に起きる。<code>return await</code> が必要。"),
    Q("<code>catch (e) { console.log(e.message) }</code>（strict）は？", ["コンパイルエラー（e は unknown）", "OK", "実行時エラー", "警告だけ"],
      "<code>if (e instanceof Error)</code> で絞り込んでから使う。",
      code="try { JSON.parse(\"x\"); } catch (e) { console.log(e.message); }", check="err"),
    Q("<code>new Error(\"x\", { cause: err })</code> の利点は？", ["元のエラー（原因）を失わずに、文脈を足せる", "エラーが消える", "自動でリトライする", "ログに出なくなる"],
      "ログやデバッガで、原因のチェーンをたどれる。"),
  ])

L(id=19, part="node", title="node:test でテストする", goal="組み込みのテストランナー",
  points=[
    "Node には <code>node:test</code> と <code>node:assert</code> が組み込まれている。Jest なしでテストが書ける。",
    "<code>test(\"名前\", () =&gt; {...})</code>、グループは <code>describe</code>。async も OK。",
    "<code>assert.equal</code>（===）、<code>assert.deepEqual</code>（中身の比較）、<code>assert.rejects</code>（Promise の失敗）。",
    "<code>node --test</code> で <code>*.test.ts</code> などを探して実行する。モックは <code>t.mock.fn()</code>。"
  ],
  code=r'''import { test } from "node:test";
import assert from "node:assert/strict";

function slugify(s: string) {
  return s.trim().toLowerCase().replace(/\s+/g, "-");
}

test("slugify", () => {
  assert.equal(slugify("  Hello World "), "hello-world");
  assert.deepEqual(["a"].map(slugify), ["a"]);
});

test("rejects", async () => {
  await assert.rejects(Promise.reject(new Error("boom")), /boom/);
});

test("mock", t => {
  const send = t.mock.fn((x: number) => x * 2);
  send(1); send(2);
  assert.equal(send.mock.callCount(), 2);
});''',
  run_as="slug.test.mts",
  out=None,
  compare=[["Rust", "<code>#[test]</code> と <code>cargo test</code>（標準で付いている点が同じ）"],
           ["Ruby", "minitest も標準で付いている"]],
  quiz=[
    Q("<code>assert.equal({ a: 1 }, { a: 1 })</code>（strict）は？", ["失敗する（別のオブジェクト）", "成功する", "コンパイルエラー", "警告だけ"],
      "中身を比べるなら <code>assert.deepEqual</code>。"),
    Q("<code>node --test</code> が探すファイルは？", ["*.test.* や test フォルダの中などのテストファイル", "すべての .js", "package.json の scripts", "src フォルダだけ"],
      "パターンは指定もできる：<code>node --test \"src/**/*.test.ts\"</code>。"),
    Q("非同期の失敗を確かめるのは？", ["await assert.rejects(promise)", "assert.throws(promise)", "assert.equal(promise, Error)", "try/catch だけ"],
      "throws は同期関数用。Promise には rejects。"),
  ])

L(id=20, part="web", title="worker_threads と child_process", goal="重い処理と別プロセス",
  points=[
    "CPU を使う重い計算は <code>worker_threads</code> の Worker で別スレッドに逃がす。メインのイベントループが止まらない。",
    "Worker とは <code>postMessage</code> / <code>on(\"message\")</code> でデータをコピーしてやりとりする（メモリは共有しない）。",
    "外部コマンドは <code>child_process</code>：<code>execFile</code>（引数を配列で渡す）を使う。<code>exec</code> に文字列を組み立てて渡すと<b>コマンドインジェクション</b>の危険。",
    "<code>util.promisify(execFile)</code> で await できる。"
  ],
  code=r'''import { Worker } from "node:worker_threads";
import { execFile } from "node:child_process";
import { promisify } from "node:util";

const code = `
  const { parentPort, workerData } = require("node:worker_threads");
  let sum = 0;
  for (let i = 1; i <= workerData; i++) sum += i;
  parentPort.postMessage(sum);
`;
const sum = await new Promise(resolve => {
  const w = new Worker(code, { eval: true, workerData: 1_000_000 });
  w.on("message", resolve);
});
console.log("sum:", sum);

const run = promisify(execFile);
const { stdout } = await run("node", ["-e", "console.log(process.version.startsWith('v'))"]);
console.log("child:", stdout.trim());''',
  out="sum: 500000500000\nchild: true\n",
  run_as="workers.mts",
  compare=[["Rust", "<code>thread::spawn</code> + チャネル、<code>std::process::Command</code>"],
           ["Ruby", "Ractor / Thread、<code>system</code> や <code>Open3</code>"]],
  quiz=[
    Q("Worker と postMessage でオブジェクトを送ると？", ["コピーが届く（同じオブジェクトを共有しない）", "同じオブジェクトを共有する", "参照だけ届く", "送れない"],
      "構造化複製（structured clone）。共有したいなら SharedArrayBuffer。"),
    Q("ユーザー入力のファイル名で <code>exec(`cat ${name}`)</code> と書く問題は？", ["name に \"; rm -rf ~\" などを入れられるとコマンドが実行される", "遅い", "Windows で動かない", "問題ない"],
      "<code>execFile(\"cat\", [name])</code> のように引数を配列で渡すと、シェルを通らない。"),
    Q("Web サーバーで重い画像処理をするとき、メインスレッドで直接やると？", ["その間、他のリクエストがすべて止まる", "自動で並列になる", "画像が壊れる", "メモリが増えるだけ"],
      "Worker（またはジョブキュー）に任せる。"),
  ])

# ───────────────────────── Node 入門（ゼロから）─────────────────────────
L(id=21, part="node", title="Node.js とは", goal="ブラウザの外で動く JavaScript",
  points=[
    "Node.js は、ブラウザの外で JavaScript を動かす<b>実行環境</b>。中身は Chrome と同じ <b>V8</b> エンジンと、OS の機能（ファイル・ネットワーク・プロセス）を使うための API。",
    "ブラウザにある <code>window</code> や <code>document</code> はない。代わりに <code>fs</code>（ファイル）、<code>http</code>、<code>process</code> などがある。",
    "得意なこと：Web サーバー・API、CLI ツール、ビルドツール（Vite など）。待ち時間（DB・ネットワーク）の多い仕事が得意。苦手なのは CPU を長く使う計算。",
    "実行は <code>node app.js</code>。Node 22.18 以降は <code>node app.ts</code> も型を取り除いて実行できる。<code>node</code> だけ打つと対話モード（REPL）。"
  ],
  code=r'''// hello.mts
import os from "node:os";

console.log("Hello from Node", process.version.startsWith("v"));
console.log(typeof window, typeof process, os.cpus().length > 0);''',
  out="Hello from Node true\nundefined object true\n",
  run_as="hello.mts",
  compare=[["Ruby", "<code>ruby app.rb</code> と同じ感覚。<code>irb</code> ≒ <code>node</code> の REPL"],
           ["Rust", "Rust はコンパイルして実行ファイルを作る。Node は JS をその場で実行する"]],
  quiz=[
    Q("Node で <code>document.title</code> を読むと？", ["ReferenceError（document はない）", "空文字", "undefined", "ページのタイトル"],
      "DOM はブラウザの機能。Node には画面がない。"),
    Q("Node が使っている JavaScript エンジンは？", ["V8（Chrome と同じ）", "SpiderMonkey", "JavaScriptCore", "独自エンジン"],
      "だから JS の新しい構文は、Chrome とほぼ同じタイミングで使えるようになる。"),
    Q("Node が特に得意な仕事は？", ["DB や外部 API を待つことが多い Web API", "動画のエンコード", "機械学習の学習", "3D の描画"],
      "待っている間に他のリクエストを処理できる（イベントループ、後の回で学ぶ）。"),
  ])

L(id=22, part="node", title="インストールとバージョン管理", goal="チーム・CI・本番で同じ Node を使う",
  points=[
    "Node は<b>偶数バージョン</b>が LTS（長期サポート）になる。本番では LTS を使う。今の LTS は nodejs.org で確認する。奇数バージョンは短期のお試し版。",
    "公式インストーラより、<b>バージョン管理ツール</b>（fnm・nvm・Volta・mise など）がおすすめ。プロジェクトごとにバージョンを切り替えられる。",
    "プロジェクトのルートに <code>.nvmrc</code>（または <code>.node-version</code>）を置いてバージョンを書く。ツールも CI もこれを読む。",
    "package.json の <code>\"engines\": { \"node\": \"&gt;=22\" }</code> で、必要なバージョンを宣言できる。"
  ],
  lang="sh",
  code=r'''# fnm（速い Node のバージョン管理ツール）の例
fnm install 22        # Node 22 をインストール
fnm use 22            # このシェルで 22 を使う
node -v               # v22.x.x
npm -v                # npm は Node に付いてくる

# プロジェクトのバージョンを固定する
echo "22" > .nvmrc
fnm use               # .nvmrc を読んで切り替える''',
  compare=[["Ruby", "rbenv と <code>.ruby-version</code> と同じ考え方"],
           ["Rust", "rustup と <code>rust-toolchain.toml</code>"]],
  quiz=[
    Q("本番サーバーで使う Node のバージョンとして向いているのは？", ["LTS（偶数バージョン）", "最新の奇数バージョン", "一番古いバージョン", "何でもよい"],
      "LTS は長期間セキュリティ修正が出る。"),
    Q("<code>.nvmrc</code> を置く目的は？", ["開発者・CI・本番で Node のバージョンをそろえる", "npm のパッケージを固定する", "環境変数を書く", "Node を速くする"],
      "「自分の PC では動くのに CI で落ちる」を防ぐ。"),
    Q("<code>npm</code> コマンドはどこから来る？", ["Node と一緒にインストールされる", "別にインストールが必要", "OS に最初から入っている", "TypeScript に付いてくる"],
      "pnpm や yarn を使うときは、別に入れる（または Corepack を使う）。"),
  ])

L(id=23, part="node", title="npm と package.json", goal="依存関係とスクリプトを管理する",
  points=[
    "<code>npm init -y</code> で <code>package.json</code> ができる。名前・バージョン・scripts・依存パッケージを書く、プロジェクトの設計図。",
    "<code>npm install zod</code> は <b>dependencies</b>（本番でも使う）、<code>npm install -D typescript</code> は <b>devDependencies</b>（開発だけ）。",
    "<code>^1.4.2</code> は 1.x.x の範囲（メジャーは上げない）。実際に入ったバージョンは <b>package-lock.json</b> に記録される。lockfile は必ずコミットする。",
    "CI や本番では <code>npm ci</code>（lockfile どおりにきっちり入れる）。<code>npm run build</code> で scripts を実行、<code>npx</code> でコマンドを一時的に実行。"
  ],
  lang="json",
  code=r'''{
  "name": "todo-api",
  "version": "1.0.0",
  "type": "module",
  "engines": { "node": ">=22" },
  "scripts": {
    "dev": "node --watch src/server.ts",
    "typecheck": "tsc --noEmit",
    "build": "tsc",
    "start": "node dist/server.js",
    "test": "node --test"
  },
  "dependencies": {
    "express": "^5.1.0"
  },
  "devDependencies": {
    "typescript": "^7.0.0",
    "@types/node": "^22.0.0"
  }
}''',
  compare=[["Ruby", "package.json ≒ Gemfile、package-lock.json ≒ Gemfile.lock、<code>npm ci</code> ≒ <code>bundle install --frozen</code>"],
           ["Rust", "package.json ≒ Cargo.toml、package-lock.json ≒ Cargo.lock"]],
  quiz=[
    Q("<code>\"zod\": \"^3.22.0\"</code> のとき、入る可能性があるのは？", ["3.25.1", "4.0.0", "2.9.0", "3.21.0"],
      "^ はメジャーバージョン（一番左）を固定して、それ以上の新しいものを許す。",
      check="semver:^3.22.0:3.25.1"),
    Q("package-lock.json はどうする？", ["Git にコミットする", ".gitignore に入れる", "毎回削除する", "本番サーバーだけに置く"],
      "全員・CI・本番で同じバージョンを入れるため。"),
    Q("CI で依存を入れるコマンドは？", ["npm ci", "npm install", "npm update", "npx install"],
      "npm ci は lockfile と package.json がずれているとエラーにし、node_modules を作り直す。"),
  ])

L(id=24, part="node", title="TypeScript のプロジェクトを作る", goal="tsconfig・実行・型チェック・整形",
  points=[
    "手順：<code>npm init -y</code> → <code>npm i -D typescript @types/node</code> → <code>npx tsc --init</code> → <code>src/</code> にコードを書く。",
    "開発中は <code>node --watch src/server.ts</code>（保存するたびに再起動）。Node は<b>型をチェックしない</b>ので、<code>tsc --noEmit</code> を別に（エディタと CI で）。",
    "<code>erasableSyntaxOnly</code> を on にすると、Node で直接動かない構文（enum など）をエラーにしてくれる。本番用には <code>tsc</code> で <code>dist/</code> に JS を出力して <code>node dist/server.js</code>。",
    "コードの見た目と品質：フォーマッタ（Prettier）とリンター（ESLint）、または両方を1つでやる <b>Biome</b>。保存時に自動整形し、CI でもチェックする。"
  ],
  lang="json",
  code=r'''{
  "compilerOptions": {
    "target": "es2023",
    "module": "nodenext",
    "strict": true,
    "rootDir": "src",
    "outDir": "dist",
    "verbatimModuleSyntax": true,
    "erasableSyntaxOnly": true,
    "rewriteRelativeImportExtensions": true,
    "skipLibCheck": true
  },
  "include": ["src"]
}''',
  check_project=True,
  quiz=[
    Q("<code>node src/app.ts</code> で、型エラーのあるコードを実行すると？", ["そのまま実行される（型はチェックされない）", "エラーで止まる", "警告を出して止まる", "自動で直される"],
      "型チェックは tsc の仕事。npm scripts に <code>\"typecheck\": \"tsc --noEmit\"</code> を用意する。"),
    Q("<code>erasableSyntaxOnly</code> を on にすると、エラーになるのは？", ["enum", "type", "interface", "ジェネリクス"],
      "enum は実行時のコードを生むので、型を消すだけでは動かない。<code>as const</code> のオブジェクトで代用できる。",
      code="enum Color { Red, Blue }", check="err-erasable"),
    Q("typescript と @types/node はどちらに入れる？", ["devDependencies", "dependencies", "グローバル", "peerDependencies"],
      "本番で動くのはビルド後の JS（または型を消したコード）なので、開発用の依存で十分。"),
  ])

L(id=25, part="node", title=".env と設定", goal="秘密情報をコードから分ける",
  points=[
    "DB の接続先や API キーなど、環境ごとに変わる値は<b>環境変数</b>で渡す（12-Factor App の考え方）。コードに直接書かない。",
    "開発中は <code>.env</code> ファイルに書き、<code>node --env-file=.env app.ts</code>（Node 20.6+）で読み込む。<code>.env</code> は <b>.gitignore</b> に入れ、代わりに <code>.env.example</code> をコミットする。",
    "起動時に<b>必要な設定がそろっているか検証</b>し、足りなければすぐ止める（後で zod を使うともっと楽）。",
    "本番では、クラウドの秘密情報の管理機能（AWS Secrets Manager など）から環境変数として渡す。"
  ],
  code=r'''import { writeFileSync } from "node:fs";
import os from "node:os";
import path from "node:path";

const envFile = path.join(os.tmpdir(), "demo.env");
writeFileSync(envFile, "PORT=8080\nDATABASE_URL=postgres://localhost/dev\n");
process.loadEnvFile(envFile); // --env-file と同じことをコードで

function requireEnv(name: string): string {
  const v = process.env[name];
  if (!v) throw new Error(`missing env: ${name}`);
  return v;
}

const config = {
  port: Number(requireEnv("PORT")),
  databaseUrl: requireEnv("DATABASE_URL"),
};
console.log(config.port + 1, config.databaseUrl.startsWith("postgres"));

try {
  requireEnv("STRIPE_KEY");
} catch (e) {
  console.log((e as Error).message);
}''',
  out="8081 true\nmissing env: STRIPE_KEY\n",
  run_as="config.mts",
  compare=[["Ruby", "dotenv gem や Rails の credentials"],
           ["Rust", "dotenvy crate と <code>std::env::var</code>"]],
  quiz=[
    Q("<code>.env</code> ファイルはどうする？", [".gitignore に入れ、.env.example（値なし）をコミットする", "そのままコミットする", "本番サーバーにもコピーする", "package.json に書く"],
      "秘密情報が Git の履歴に残ると、消すのがとても大変。"),
    Q("必要な環境変数が足りないとき、いつ気づくのがよい？", ["起動した瞬間（エラーで止める）", "その値を初めて使うリクエストのとき", "ユーザーに言われたとき", "気づかなくてよい"],
      "早く失敗する（fail fast）ほど、デプロイ直後に原因が分かる。"),
    Q("Node で .env を読み込む組み込みの方法は？", ["node --env-file=.env", "require('.env')", "import '.env'", "npm env"],
      "以前は dotenv パッケージが必要だったが、Node 20.6 から標準で使える。"),
  ])

# ───────────────────────── 現場の Web API ─────────────────────────
L(id=26, part="web", title="Express で Web API を作る", goal="ルーティングとミドルウェア（現場の定番）",
  points=[
    "生の http でも作れるが、現場ではフレームワークを使う。<b>Express</b> は 2010 年からの定番で、今もダウンロード数が圧倒的。既存のプロジェクトで出会う確率が一番高い。",
    "<code>app.get(\"/users/:id\", (req, res) =&gt; ...)</code> でルートを登録。<code>req.params</code>・<code>req.query</code>・<code>req.body</code>（<code>express.json()</code> が必要）で入力を読み、<code>res.status(201).json(...)</code> で返す。",
    "<b>ミドルウェア</b>は <code>(req, res, next) =&gt; ...</code>。上から順に通り、<code>next()</code> で次へ渡す。ログ・認証・JSON の読み込みなどを共通化する。",
    "エラーは引数が 4 つの<b>エラーハンドラ</b> <code>(err, req, res, next)</code> で受ける。Express 5 では async ハンドラの reject も自動でここに届く。"
  ],
  code=r'''import express from "express";

const app = express();
app.use(express.json()); // JSON のボディを req.body に入れる

app.use((req, res, next) => { // 自作ミドルウェア：処理時間をヘッダに
  const start = Date.now();
  res.on("finish", () => console.log(`${req.method} ${req.path} ${res.statusCode}`));
  res.setHeader("x-start", String(start));
  next();
});

app.get("/users/:id", (req, res) => {
  res.json({ id: Number(req.params.id) });
});

app.post("/todos", async (req, res) => {
  if (!req.body?.title) throw new Error("title is required"); // エラーハンドラへ
  res.status(201).json({ id: 1, title: req.body.title });
});

app.use((err: Error, req: express.Request, res: express.Response, next: express.NextFunction) => {
  res.status(400).json({ error: err.message });
});

const server = app.listen(0, async () => {
  const { port } = server.address() as { port: number };
  const base = `http://localhost:${port}`;
  console.log(await (await fetch(`${base}/users/42`)).json());
  const ok = await fetch(`${base}/todos`, { method: "POST", headers: { "content-type": "application/json" }, body: '{"title":"Buy milk"}' });
  console.log(ok.status, await ok.json());
  const ng = await fetch(`${base}/todos`, { method: "POST", headers: { "content-type": "application/json" }, body: "{}" });
  console.log(ng.status, await ng.json());
  server.close();
});''',
  out="GET /users/42 200\n{ id: 42 }\nPOST /todos 201\n201 { id: 1, title: 'Buy milk' }\nPOST /todos 400\n400 { error: 'title is required' }\n",
  run_as="api.mts",
  compare=[["Rust", "axum の Router と、tower のミドルウェア"],
           ["Ruby", "Sinatra のルーティングと Rack ミドルウェアにそっくり"]],
  quiz=[
    Q("<code>app.use(express.json())</code> を書き忘れると、<code>req.body</code> は？", ["undefined", "JSON の文字列", "自動でオブジェクトになる", "エラーで止まる"],
      "ボディを読んで変換するのはミドルウェアの仕事。順番も大事で、ルートより前に書く。"),
    Q("ミドルウェアで <code>next()</code> を呼び忘れると？", ["リクエストがそこで止まり、クライアントは応答を待ち続ける", "自動で次へ進む", "404 が返る", "500 が返る"],
      "res を返すか next() を呼ぶか、必ずどちらかをする。"),
    Q("<code>/users/42</code> のとき <code>req.params.id</code> の型は？", ["string（\"42\"）", "number", "unknown", "undefined"],
      "URL から来る値はいつも文字列。変換と検証が必要（次の回）。"),
  ])

L(id=27, part="web", title="zod で入力を検証する", goal="スキーマ 1 つで、検証と型の両方",
  points=[
    "外から来るデータ（リクエストのボディ・クエリ・環境変数）は信用しない。<b>zod</b> でスキーマを書いて検証する。",
    "<code>z.infer&lt;typeof Schema&gt;</code> で、同じスキーマから TS の型も作れる。型と検証がずれない。",
    "<code>safeParse</code> は例外を投げずに <code>{ success, data }</code> か <code>{ success: false, error }</code> を返す。API では失敗を 400 にして返す。",
    "<code>z.coerce.number()</code> は文字列を数値に変換してから検証する（環境変数やクエリに便利）。Express ではルートの最初で <code>Schema.safeParse(req.body)</code> し、失敗なら 400 を返す。"
  ],
  code=r'''import { z } from "zod";

const NewTodo = z.object({
  title: z.string().min(1).max(100),
  priority: z.enum(["low", "high"]).default("low"),
});
type NewTodo = z.infer<typeof NewTodo>; // { title: string; priority: "low" | "high" }

const ok = NewTodo.safeParse({ title: "Buy milk" });
if (ok.success) console.log(ok.data);

const ng = NewTodo.safeParse({ title: "", priority: "urgent" });
if (!ng.success) console.log(ng.error.issues.map(i => i.path.join(".")));

const Env = z.object({ PORT: z.coerce.number().int().default(3000) });
console.log(Env.parse({}).PORT, Env.parse({ PORT: "8080" }).PORT + 1);''',
  out="{ title: 'Buy milk', priority: 'low' }\n[ 'title', 'priority' ]\n3000 8081\n",
  run_as="validate.mts",
  compare=[["Rust", "serde の Deserialize で、型に合わないデータを読み込み時に弾くのと同じ役割"],
           ["Ruby", "Rails の Strong Parameters + バリデーション、dry-schema"]],
  quiz=[
    Q("<code>Schema.parse(data)</code> と <code>Schema.safeParse(data)</code> の違いは？", ["parse は失敗すると例外を投げ、safeParse は結果オブジェクトを返す", "safeParse の方が厳しい", "parse は型を作らない", "違いはない"],
      "API のハンドラでは safeParse で分岐して 400 を返すことが多い。"),
    Q("<code>z.coerce.number()</code> に <code>\"8080\"</code> を渡すと？", ["8080（数値）に変換して通す", "エラー", "\"8080\" のまま", "NaN"],
      "環境変数やクエリはいつも文字列なので、coerce が便利。"),
    Q("スキーマから型を作る利点は？", ["検証の条件と TS の型が、いつも一致する", "実行が速くなる", "型チェックが不要になる", "テストが不要になる"],
      "型と検証を別々に書くと、片方だけ直して食い違うことがある。"),
  ])

L(id=28, part="web", title="データベースに保存する", goal="SQL・プレースホルダ・マイグレーション",
  points=[
    "本番のデータベースは <b>PostgreSQL</b>（AWS なら RDS / Aurora）が定番。ここでは練習用に Node 組み込みの SQLite（<code>node:sqlite</code>、まだ実験的）を使う。",
    "値は必ず<b>プレースホルダ</b>（<code>?</code>）で渡す。文字列をつなげて SQL を作ると SQL インジェクションになる。",
    "現場では ORM / クエリビルダーを使うことが多い：<b>Prisma</b>（スキーマファイルから型を生成）、<b>Drizzle</b>（TS でスキーマを書く）。",
    "テーブルの変更は<b>マイグレーション</b>（変更の履歴をファイルで管理）で行い、デプロイのときに順番に適用する。手で本番 DB を変えない。"
  ],
  code=r'''import { DatabaseSync } from "node:sqlite";

const db = new DatabaseSync(":memory:");
db.exec(`
  CREATE TABLE todos (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    done INTEGER NOT NULL DEFAULT 0
  )
`);

const insert = db.prepare("INSERT INTO todos (title) VALUES (?)");
insert.run("Buy milk");
insert.run("Walk");
db.prepare("UPDATE todos SET done = 1 WHERE id = ?").run(1);

const rows = db.prepare("SELECT id, title, done FROM todos ORDER BY id").all();
console.log(JSON.stringify(rows));

const name = "x' OR '1'='1"; // 悪意のある入力
const found = db.prepare("SELECT count(*) AS n FROM todos WHERE title = ?").get(name);
console.log(JSON.stringify(found));''',
  out='[{"id":1,"title":"Buy milk","done":1},{"id":2,"title":"Walk","done":0}]\n{"n":0}\n',
  run_as="db.mts",
  compare=[["Rust", "sqlx（ハンズオン前の DB の回）。<code>.bind()</code> ≒ プレースホルダ"],
           ["Ruby", "ActiveRecord と <code>rails db:migrate</code>"]],
  quiz=[
    Q("<code>db.prepare(`SELECT * FROM users WHERE name = '${name}'`)</code> の問題は？", ["SQL インジェクションの危険がある", "遅いだけ", "動かない", "問題ない"],
      "name に <code>' OR '1'='1</code> などを入れると、全件が返ってしまう。"),
    Q("本番 DB のテーブルにカラムを足すときは？", ["マイグレーションファイルを作り、デプロイで適用する", "本番 DB に直接ログインして ALTER する", "アプリを止めて DB を作り直す", "ORM が勝手にやる"],
      "変更の履歴がコードに残り、全環境で同じ順番に適用できる。"),
    Q("上のコードで、悪意のある入力 <code>x' OR '1'='1</code> の検索結果は？", ["0 件（ただの文字列として比べられる）", "全件", "エラー", "1 件"],
      "プレースホルダなら、値は SQL の一部として解釈されない。"),
  ])

L(id=29, part="web", title="ログと監視", goal="本番で「何が起きたか」を追える",
  points=[
    "本番では <code>console.log</code> ではなく、<b>構造化ログ</b>（1行 = 1つの JSON）を出す。検索・集計しやすい。Node では <b>pino</b> が定番。",
    "ログレベル：<code>debug</code> &lt; <code>info</code> &lt; <code>warn</code> &lt; <code>error</code>。本番は info 以上だけ出すなど、環境変数で切り替える。",
    "リクエストごとに <b>request ID</b> を付けた子ロガー（<code>log.child({ reqId })</code>）を使うと、1つのリクエストのログをまとめて追える。",
    "ログはファイルではなく<b>標準出力</b>に出し、集めるのはプラットフォームに任せる（AWS なら CloudWatch Logs）。パスワードやトークンをログに出さない。"
  ],
  code=r'''import pino from "pino";

const log = pino({
  level: process.env.LOG_LEVEL ?? "info",
  base: undefined,   // pid などを省く（例を短くするため）
  timestamp: false,  // 本番では時刻を付ける
});

log.info({ userId: 1 }, "user logged in");
log.debug("this is hidden at info level");

const reqLog = log.child({ reqId: "req-abc" });
reqLog.warn({ ms: 1200 }, "slow request");
reqLog.error({ err: new Error("db timeout") }, "request failed");''',
  out=None,
  out_contains=['{"level":30,"userId":1,"msg":"user logged in"}', '{"level":40,"reqId":"req-abc","ms":1200,"msg":"slow request"}', '"reqId":"req-abc"', '"msg":"request failed"'],
  out_not_contains=["hidden"],
  run_as="log.mts",
  quiz=[
    Q("LOG_LEVEL が info のとき、<code>log.debug(...)</code> は？", ["出力されない", "出力される", "エラーになる", "warn として出る"],
      "info より低いレベルは捨てられる。調査したいときだけ debug にする。"),
    Q("構造化ログ（JSON）の利点は？", ["userId や reqId で検索・集計しやすい", "人間が読みやすい", "ファイルが小さい", "速い"],
      "開発中は pino-pretty で見やすく整形できる。"),
    Q("ログに出してはいけないものは？", ["パスワードやアクセストークン", "リクエストのパス", "処理時間", "エラーのメッセージ"],
      "pino の <code>redact</code> オプションで、特定のキーを自動で隠せる。"),
  ])

L(id=36, part="web", title="フレームワークの選び方", goal="Express・Fastify・NestJS・Hono",
  points=[
    "<b>Express</b>：一番使われている（既存コードの大半）。シンプルで情報も多い。速さと型の面では新しいものに劣る。",
    "<b>Fastify</b>：Express の後継的な位置づけ。速く、JSON スキーマでの検証やログ（pino）が組み込み。新しい REST API でよく選ばれる。",
    "<b>NestJS</b>：デコレータと DI（依存性注入）で構造を決めてくれる。大人数・長く続くプロジェクトの企業でよく使われる（中は Express か Fastify）。",
    "<b>Hono</b>：Web 標準（Request / Response）ベースで、Node・Lambda・Cloudflare Workers・Bun で同じコードが動く。軽くて伸びているが、まだ若い。"
  ],
  code=r'''import Fastify from "fastify";
import { Hono } from "hono";

// Fastify：同じ API
const fastify = Fastify();
fastify.get("/users/:id", async req => {
  const { id } = req.params as { id: string };
  return { id: Number(id), from: "fastify" }; // return した値が JSON になる
});
const r1 = await fastify.inject({ method: "GET", url: "/users/1" });
console.log(r1.statusCode, r1.json());

// Hono：同じ API
const hono = new Hono();
hono.get("/users/:id", c => c.json({ id: Number(c.req.param("id")), from: "hono" }));
const r2 = await hono.request("/users/2");
console.log(r2.status, await r2.json());''',
  out="200 { id: 1, from: 'fastify' }\n200 { id: 2, from: 'hono' }\n",
  run_as="frameworks.mts",
  compare=[["Ruby", "Express ≒ Sinatra、NestJS ≒ Rails のように規約が多い側"],
           ["Rust", "Hono や Fastify の書き味は axum に近い"]],
  quiz=[
    Q("既存の Node のプロジェクトに入ったとき、一番出会いやすいのは？", ["Express", "Hono", "Elysia", "Koa"],
      "ダウンロード数は群を抜いて Express。新規では Fastify や NestJS、Hono も増えている。"),
    Q("Cloudflare Workers や Lambda でも同じコードを動かしたい。向いているのは？", ["Hono", "Express", "NestJS", "どれでも同じ"],
      "Web 標準の Request / Response だけに依存しているため。"),
    Q("大人数で長く続く業務システム。規約と構造を重視したい。向いているのは？", ["NestJS", "素の http", "Hono", "Express だけで十分"],
      "モジュール・DI・デコレータで、誰が書いても同じ形になりやすい。"),
  ])

# ───────────────────────── リリースと運用 ─────────────────────────
L(id=30, part="release", title="Docker でアプリを包む", goal="どこでも同じように動く本番イメージ",
  points=[
    "Docker イメージに Node・依存・ビルド済みのコードをまとめると、「自分の PC では動く」問題がなくなる。ECS・Kubernetes・Fly.io・Render など、ほとんどのデプロイ先がこれを受け付ける。",
    "<b>マルチステージビルド</b>：ビルド用のステージで <code>npm ci</code> と <code>tsc</code>、実行用のステージには <code>npm ci --omit=dev</code> と <code>dist/</code> だけ入れる。小さく安全になる。",
    "<code>USER node</code> で root 以外のユーザーで動かす。起動は <code>CMD [\"node\", \"dist/server.js\"]</code> と直接書く（<code>npm start</code> 経由だと、停止の合図 SIGTERM がアプリに届かないことがある）。",
    "<code>.dockerignore</code> に <code>node_modules</code>・<code>.env</code>・<code>.git</code> を入れる。秘密情報はイメージに入れず、実行時に環境変数で渡す。"
  ],
  lang="dockerfile",
  code=r'''# ---- build ステージ ----
FROM node:22-slim AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY tsconfig.json ./
COPY src ./src
RUN npm run build

# ---- 実行ステージ ----
FROM node:22-slim
ENV NODE_ENV=production
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --omit=dev
COPY --from=build /app/dist ./dist
USER node
EXPOSE 3000
CMD ["node", "dist/server.js"]

# .dockerignore
#   node_modules
#   dist
#   .env
#   .git''',
  compare=[["Rust", "Rust はビルドした実行ファイル1つを、小さいイメージ（distroless など）に入れるだけで済む"],
           ["Ruby", "Rails も同じくマルチステージで、assets のビルドと実行を分ける"]],
  quiz=[
    Q("マルチステージビルドにする理由は？", ["TypeScript や devDependencies、ソースを本番イメージに入れず、小さく安全にするため", "ビルドが速くなるだけ", "Docker の必須ルール", "2つのサーバーで動かすため"],
      "攻撃に使える道具が少ないほど安全で、配布も速い。"),
    Q("<code>COPY package*.json</code> → <code>RUN npm ci</code> → <code>COPY src</code> の順にする理由は？", ["ソースだけ変えたとき、npm ci のレイヤーがキャッシュされて速くなる", "順番に意味はない", "npm ci がソースを読むから", "セキュリティのため"],
      "Docker は変わったレイヤーから下だけ作り直す。変わりにくいものを上に。"),
    Q("<code>.env</code> をイメージに COPY すると？", ["イメージを手に入れた人に秘密情報が漏れる", "便利なので推奨", "自動で暗号化される", "読み込まれない"],
      "環境変数はデプロイ先（タスク定義・シークレット管理）から渡す。"),
  ])

L(id=31, part="release", title="GitHub Actions で CI", goal="push のたびに自動でチェックする",
  points=[
    "<b>CI</b>（継続的インテグレーション）：push や Pull Request のたびに、型チェック・lint・テスト・ビルドを自動で回す。壊れたコードを main に入れない。",
    "GitHub Actions は <code>.github/workflows/*.yml</code> に書く。<code>on</code>（いつ）、<code>jobs</code>（何を）、<code>steps</code>（順番）。",
    "<code>actions/setup-node</code> に <code>node-version-file: .nvmrc</code> と <code>cache: npm</code> を渡すと、バージョンがそろい、依存のダウンロードもキャッシュされる。",
    "ブランチ保護で「CI が通らないとマージできない」にすると、チームの品質が保たれる。"
  ],
  lang="yaml",
  code=r'''# .github/workflows/ci.yml
name: ci
on:
  push:
    branches: [main]
  pull_request:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version-file: .nvmrc
          cache: npm
      - run: npm ci
      - run: npm run typecheck
      - run: npm run lint
      - run: npm test
      - run: npm run build''',
  quiz=[
    Q("CI で依存を入れるとき、<code>npm install</code> ではなく <code>npm ci</code> を使う理由は？", ["lockfile どおりに入れ、ずれていればエラーにするので再現性がある", "速いから", "CI では npm install が使えないから", "devDependencies を入れないから"],
      "CI で「たまたま新しいバージョンが入って動いた」を防ぐ。"),
    Q("この設定で CI が動くのは？", ["main への push と、すべての Pull Request", "main への push だけ", "Pull Request だけ", "手動で実行したときだけ"],
      "<code>on</code> に push（main）と pull_request の両方がある。"),
    Q("「CI が通らないと main にマージできない」にする GitHub の機能は？", ["ブランチ保護ルール（必須のステータスチェック）", "Issues", "Releases", "Dependabot"],
      "リポジトリの Settings → Branches（または Rulesets）で設定する。"),
  ])

L(id=32, part="release", title="デプロイする", goal="main にマージしたら本番に出る（CD）",
  points=[
    "まずは PaaS（<b>Render・Fly.io・Railway</b> など）が簡単：リポジトリをつなぐか Docker イメージを渡すだけ。AWS なら定番は <b>ECS on Fargate</b>（コンテナ）、小さな API なら <b>Lambda</b>。",
    "AWS へのデプロイの流れ：CI が通る → Docker イメージをビルド → <b>ECR</b> に push → ECS のタスク定義を新しいイメージに更新 → 古いタスクと順番に入れ替わる（ローリングデプロイ）。",
    "GitHub Actions から AWS へは、長期のアクセスキーではなく <b>OIDC</b>（一時的な認証）で入る。シークレットは Secrets Manager / SSM から環境変数として渡す。",
    "<b>staging</b>（本番に近い検証環境）で確認してから <b>production</b> へ。イメージに git のコミット ID のタグを付けておくと、前のバージョンにすぐ戻せる（ロールバック）。"
  ],
  lang="yaml",
  code=r'''# ci.yml に追加する deploy ジョブ（test が通った main だけ）
  deploy:
    needs: test
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    environment: production
    permissions:
      id-token: write   # OIDC で AWS に入るため
      contents: read
    steps:
      - uses: actions/checkout@v4
      - uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: ${{ secrets.AWS_DEPLOY_ROLE_ARN }}
          aws-region: ap-northeast-1
      - id: ecr
        uses: aws-actions/amazon-ecr-login@v2
      - id: build
        run: |
          IMAGE=${{ steps.ecr.outputs.registry }}/todo-api:${{ github.sha }}
          docker build -t $IMAGE .
          docker push $IMAGE
          echo "image=$IMAGE" >> $GITHUB_OUTPUT
      - id: taskdef
        uses: aws-actions/amazon-ecs-render-task-definition@v1
        with:
          task-definition: taskdef.json
          container-name: api
          image: ${{ steps.build.outputs.image }}
      - uses: aws-actions/amazon-ecs-deploy-task-definition@v2
        with:
          task-definition: ${{ steps.taskdef.outputs.task-definition }}
          service: todo-api
          cluster: prod
          wait-for-service-stability: true''',
  compare=[["Rust", "Rust でも流れは同じ（イメージを作って ECR → ECS）"],
           ["Ruby", "Rails を Kamal や ECS で出すときと同じ考え方"]],
  quiz=[
    Q("GitHub Actions から AWS に入る方法としておすすめは？", ["OIDC で一時的な認証情報をもらう（IAM ロールを引き受ける）", "IAM ユーザーのアクセスキーを Secrets に入れる", "root ユーザーのキーを使う", "パスワードを YAML に書く"],
      "長期のキーは漏れたときの被害が大きい。OIDC ならキー自体を保存しない。"),
    Q("イメージのタグに <code>latest</code> ではなくコミット ID を使う理由は？", ["どのコードが動いているか分かり、前のバージョンにすぐ戻せる", "短いから", "Docker のルール", "速くなる"],
      "ロールバックは「前のタグのイメージでタスク定義を戻す」だけになる。"),
    Q("<code>needs: test</code> の意味は？", ["test ジョブが成功したときだけ deploy を実行する", "test と同時に実行する", "test を省略する", "deploy の後に test する"],
      "テストに落ちたコードは本番に出ない。"),
  ])

L(id=33, part="release", title="ヘルスチェックと安全な停止", goal="デプロイ中もリクエストを落とさない",
  points=[
    "ロードバランサーやオーケストレーター（ECS・Kubernetes）は <code>/health</code> のような URL を定期的に叩いて、アプリが生きているか確かめる（<b>ヘルスチェック</b>）。",
    "デプロイやスケールインのとき、古いコンテナには <b>SIGTERM</b> が送られる。受け取ったら：新しい接続を断る → 処理中のリクエストを終わらせる → DB 接続などを閉じる → 終了（<b>graceful shutdown</b>）。",
    "<code>server.close(cb)</code> は新しい接続を受け付けなくなり、処理中のものが終わると cb を呼ぶ。終わらないときのために、強制終了のタイマーも置く。",
    "予期しない例外で状態がおかしくなったら、ログを出して<b>プロセスごと終了</b>し、オーケストレーターに再起動してもらう方が安全。"
  ],
  code=r'''import http from "node:http";

let shuttingDown = false;

const server = http.createServer((req, res) => {
  if (req.url === "/health") {
    res.writeHead(shuttingDown ? 503 : 200).end(shuttingDown ? "stopping" : "ok");
    return;
  }
  setTimeout(() => res.end("done"), 200); // 時間のかかる処理
});

function shutdown(signal: string) {
  console.log(`${signal}: stop accepting new connections`);
  shuttingDown = true;
  server.close(() => console.log("all requests finished, exit"));
  setTimeout(() => process.exit(1), 10_000).unref(); // 10 秒で強制終了
}
process.on("SIGTERM", () => shutdown("SIGTERM"));

server.listen(0, async () => {
  const { port } = server.address() as { port: number };
  const base = `http://localhost:${port}`;
  console.log("health:", (await fetch(`${base}/health`)).status);
  const slow = fetch(`${base}/work`).then(r => r.text());
  await new Promise(r => setTimeout(r, 50));
  process.kill(process.pid, "SIGTERM"); // デプロイで停止の合図が来たとする
  console.log("slow request:", await slow);
});''',
  out=None,
  out_contains=["health: 200", "SIGTERM: stop accepting new connections", "slow request: done", "all requests finished, exit"],
  run_as="shutdown.mts",
  compare=[["Rust", "axum の <code>with_graceful_shutdown</code> と同じ考え方"],
           ["Ruby", "Puma も SIGTERM で処理中のリクエストを終えてから止まる"]],
  quiz=[
    Q("上のコードで、SIGTERM の後も「slow request: done」が返るのはなぜ？", ["server.close は処理中のリクエストを終わらせてから閉じるから", "SIGTERM が無視されたから", "リトライしたから", "キャッシュが返ったから"],
      "新しい接続だけを断り、処理中のものは最後まで返す。"),
    Q("Docker や ECS がコンテナを止めるとき、最初に送る合図は？", ["SIGTERM（一定時間後に SIGKILL）", "SIGKILL", "SIGINT", "HTTP の /shutdown"],
      "SIGTERM で片付けの時間をもらい、それでも終わらなければ SIGKILL で強制終了される。"),
    Q("停止中に <code>/health</code> が 503 を返す意味は？", ["ロードバランサーに「もう新しいリクエストを送らないで」と伝える", "エラーなので直す必要がある", "再起動の合図", "意味はない"],
      "その間に、新しいコンテナへ流れが移る。"),
  ])

L(id=34, part="release", title="バージョンとリリースの流れ", goal="semver・タグ・ロールバック",
  points=[
    "<b>セマンティックバージョニング</b>（MAJOR.MINOR.PATCH）：互換性を壊す変更は MAJOR、機能追加は MINOR、バグ修正は PATCH を上げる。",
    "<code>npm version minor</code> は package.json の version を上げ、コミットと git タグ（v1.3.0）を作る。<code>git push --follow-tags</code> でタグも送る。",
    "タグの push をきっかけに、リリース用のワークフロー（本番デプロイ、GitHub Releases の作成）を動かすことが多い。変更点は CHANGELOG や Release ノートに書く。",
    "出した後に問題が出たら、まず<b>ロールバック</b>（前のバージョンに戻す）で被害を止め、それから原因を直して新しいバージョンを出す。"
  ],
  lang="sh",
  code=r'''# リリースの例（main が最新で、CI が通っている状態から）
git switch main && git pull

npm version minor -m "release: v%s"
# → package.json が 1.2.3 → 1.3.0 になり、
#   コミット「release: v1.3.0」とタグ v1.3.0 ができる

git push --follow-tags
# → タグの push でリリース用のワークフローが動く

# 問題が出たら：前のタグのイメージに戻す（ロールバック）''',
  check_npm_version=True,
  compare=[["Rust", "Cargo も semver。<code>cargo release</code> などで同じ流れを自動化できる"],
           ["Ruby", "gem も semver。<code>bundle exec rake release</code> がタグと公開をまとめてやる"]],
  quiz=[
    Q("API のレスポンスの形を変え、古いクライアントが動かなくなる。上げるのは？", ["MAJOR", "MINOR", "PATCH", "上げなくてよい"],
      "互換性を壊す変更は MAJOR。利用者が気づけるようにする。"),
    Q("1.2.3 で <code>npm version patch</code> を実行すると？", ["1.2.4 になり、コミットとタグ v1.2.4 ができる", "1.3.0 になる", "2.0.0 になる", "タグは作られない"],
      "Git リポジトリの中なら、コミットとタグまで作ってくれる。",
      check="npmversion:1.2.3:patch:1.2.4"),
    Q("本番で重大なバグが出た。最初にすることは？", ["前のバージョンにロールバックして被害を止める", "本番サーバーで直接コードを直す", "原因が分かるまで何もしない", "DB を消す"],
      "原因の調査と修正は、被害を止めてから落ち着いて。"),
  ])

L(id=35, part="release", title="npm パッケージを公開する", goal="自分のライブラリや CLI を配る",
  points=[
    "パッケージ名は <code>@自分の名前/パッケージ名</code>（スコープ付き）にすると、名前がかぶりにくい。スコープ付きの公開には <code>--access public</code>。",
    "<code>exports</code> で外から使える入口を決め、<code>files</code> で公開する中身を <code>dist</code> だけに絞る。<code>npm pack --dry-run</code> で中身を確認できる。",
    "CLI として配るなら <code>bin</code> を書く（ファイルの1行目に <code>#!/usr/bin/env node</code>）。<code>npx @you/tool</code> で誰でも実行できる。",
    "一度公開したバージョン番号は<b>上書きできない</b>。<code>prepublishOnly</code> でビルドとテストを必ず通し、CI から provenance（どこでビルドしたかの証明）付きで公開するのが安全。"
  ],
  lang="json",
  code=r'''{
  "name": "@yutaro/slugify",
  "version": "1.0.0",
  "description": "Make URL-friendly slugs",
  "type": "module",
  "exports": {
    ".": {
      "types": "./dist/index.d.ts",
      "default": "./dist/index.js"
    }
  },
  "bin": { "slugify": "./dist/cli.js" },
  "files": ["dist"],
  "engines": { "node": ">=22" },
  "scripts": {
    "build": "tsc",
    "test": "node --test",
    "prepublishOnly": "npm run build && npm test"
  },
  "license": "MIT"
}''',
  check_pack=True,
  compare=[["Rust", "<code>cargo publish</code>（crates.io）。こちらも同じバージョンは上書きできない"],
           ["Ruby", "<code>gem build</code> と <code>gem push</code>（rubygems.org）"]],
  quiz=[
    Q("<code>\"files\": [\"dist\"]</code> の役割は？", ["公開するパッケージに含めるファイルを dist だけに絞る", "dist を削除する", "dist にビルドする", "dist を .gitignore に入れる"],
      "src やテスト、.env などがうっかり公開されるのを防ぐ（package.json と README は自動で入る）。"),
    Q("1.0.0 を公開した後に間違いに気づいた。同じ 1.0.0 で公開し直せる？", ["できない。1.0.1 などで公開する", "できる", "24 時間以内ならできる", "npm unpublish すれば同じ番号で必ず出せる"],
      "利用者を守るため、一度使った番号は再利用できない。"),
    Q("<code>prepublishOnly</code> にビルドとテストを書く理由は？", ["ビルドし忘れやテスト失敗のまま公開するのを防ぐ", "公開を速くするため", "npm の必須項目", "インストール時に実行するため"],
      "npm publish の直前に自動で実行される。"),
  ])
