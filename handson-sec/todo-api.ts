// 穴をふさいだ TODO API（完成版）
import express from "express";
import type { Request, Response, NextFunction } from "express";
import { DatabaseSync } from "node:sqlite";
import { randomBytes, scryptSync, timingSafeEqual } from "node:crypto";

const db = new DatabaseSync(":memory:");
db.exec(`
  CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT UNIQUE NOT NULL, hash TEXT NOT NULL);
  CREATE TABLE todos (id INTEGER PRIMARY KEY, owner INTEGER NOT NULL, title TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0);
`);

// ① SQL はプレースホルダ（?）で値を渡す
const findTodos = db.prepare("SELECT id, title, done FROM todos WHERE owner = ? AND title LIKE ?");

// ② パスワードはソルト付きの scrypt で保存し、比較は timingSafeEqual
function hashPassword(pw: string): string {
  const salt = randomBytes(16);
  return salt.toString("hex") + ":" + scryptSync(pw, salt, 32).toString("hex");
}
function verifyPassword(pw: string, stored: string): boolean {
  const [saltHex, keyHex] = stored.split(":");
  const key = Buffer.from(keyHex, "hex");
  return timingSafeEqual(scryptSync(pw, Buffer.from(saltHex, "hex"), key.length), key);
}
const DUMMY = hashPassword("dummy-password");

// ③ セッション：推測できないトークン＋安全な Cookie 属性
const sessions = new Map<string, number>(); // token → userId
const COOKIE = "HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=3600";

function userId(req: Request): number | undefined {
  const m = /(?:^|;\s*)sid=([0-9a-f]{64})/.exec(req.headers.cookie ?? "");
  return m ? sessions.get(m[1]) : undefined;
}
function auth(req: Request, res: Response, next: NextFunction) {
  const id = userId(req);
  if (id === undefined) return res.status(401).json({ error: "login required" });
  res.locals.userId = id;
  next();
}

// ⑥ CSRF：状態を変えるリクエストは Origin を確認する
const ORIGIN = process.env.APP_ORIGIN ?? "https://todo.example.com";
function sameOrigin(req: Request, res: Response, next: NextFunction) {
  if (["GET", "HEAD", "OPTIONS"].includes(req.method)) return next();
  if (req.headers.origin !== ORIGIN) return res.status(403).json({ error: "bad origin" });
  next();
}

export const app = express();
app.disable("x-powered-by");
// ⑥ セキュリティヘッダ
app.use((_req, res, next) => {
  res.set({
    "Content-Security-Policy": "default-src 'self'; object-src 'none'; frame-ancestors 'none'",
    "X-Content-Type-Options": "nosniff",
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
    "Referrer-Policy": "strict-origin-when-cross-origin",
  });
  next();
});
app.use(express.json({ limit: "10kb" }));
app.use(sameOrigin);

app.post("/signup", (req, res) => {
  const { email, password } = req.body ?? {};
  if (typeof email !== "string" || typeof password !== "string" || password.length < 12)
    return res.status(400).json({ error: "invalid input" });
  try {
    db.prepare("INSERT INTO users (email, hash) VALUES (?, ?)").run(email, hashPassword(password));
  } catch {
    // 登録済みかどうかを教えない（アカウントの列挙を防ぐ）
  }
  res.status(201).json({ ok: true });
});

app.post("/login", (req, res) => {
  const { email, password } = req.body ?? {};
  if (typeof email !== "string" || typeof password !== "string") return res.status(400).json({ error: "invalid input" });
  const u = db.prepare("SELECT id, hash FROM users WHERE email = ?").get(email) as { id: number; hash: string } | undefined;
  const ok = verifyPassword(password, u?.hash ?? DUMMY) && u !== undefined; // ユーザーがいなくても同じ時間をかける
  if (!ok) return res.status(401).json({ error: "wrong email or password" });
  const token = randomBytes(32).toString("hex");
  sessions.set(token, u.id);
  res.set("Set-Cookie", `sid=${token}; ${COOKIE}`).json({ ok: true });
});

app.get("/todos", auth, (req, res) => {
  const q = typeof req.query.q === "string" ? req.query.q : "";
  res.json(findTodos.all(res.locals.userId, `%${q}%`));
});

// ⑤ 受け取る項目を自分で選ぶ（mass assignment を防ぐ）
function todoInput(body: unknown): { title: string; done: boolean } | null {
  if (typeof body !== "object" || body === null) return null;
  const { title, done = false } = body as Record<string, unknown>;
  if (typeof title !== "string" || title.length < 1 || title.length > 200) return null;
  if (typeof done !== "boolean") return null;
  return { title, done };
}

app.post("/todos", auth, (req, res) => {
  const t = todoInput(req.body);
  if (!t) return res.status(400).json({ error: "invalid input" });
  const r = db.prepare("INSERT INTO todos (owner, title, done) VALUES (?, ?, ?)").run(res.locals.userId, t.title, t.done ? 1 : 0);
  res.status(201).json({ id: Number(r.lastInsertRowid), ...t });
});

// ④ 他人の TODO を触らせない（owner も条件に入れる）
app.delete("/todos/:id", auth, (req, res) => {
  const r = db.prepare("DELETE FROM todos WHERE id = ? AND owner = ?").run(Number(req.params.id), res.locals.userId);
  if (r.changes === 0) return res.status(404).json({ error: "not found" }); // 403 ではなく 404（存在を教えない）
  res.status(204).end();
});

// ⑥ エラーの中身（スタックトレース・SQL）を返さない
app.use((err: { status?: number }, _req: Request, res: Response, _next: NextFunction) => {
  const status = err.status ?? 500;
  if (status >= 400 && status < 500) return res.status(status).json({ error: "bad request" }); // 壊れた JSON など
  console.error(err); // 詳細はサーバーのログにだけ残す
  res.status(500).json({ error: "internal error" });
});

if (import.meta.main) app.listen(3000);
