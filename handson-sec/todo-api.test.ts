import { test } from "node:test";
import assert from "node:assert/strict";
import { app } from "./todo-api.ts";

const srv = app.listen(0);
const base = `http://127.0.0.1:${(srv.address() as { port: number }).port}`;
const O = { origin: "https://todo.example.com", "content-type": "application/json" };
const post = (p: string, body: unknown, h: Record<string, string> = {}) => fetch(base + p, { method: "POST", headers: { ...O, ...h }, body: JSON.stringify(body) });
async function login(email: string) {
  await post("/signup", { email, password: "correct horse battery" });
  const r = await post("/login", { email, password: "correct horse battery" });
  return r.headers.get("set-cookie")!.split(";")[0];
}

test("all", async () => {
  const a = await login("a@x"), b = await login("b@x");
  const sc = (await post("/login", { email: "a@x", password: "correct horse battery" })).headers.get("set-cookie")!;
  for (const attr of ["HttpOnly", "Secure", "SameSite=Lax"]) assert.ok(sc.includes(attr));
  assert.equal((await post("/login", { email: "a@x", password: "wrong wrong wrong" })).status, 401);
  assert.equal((await post("/login", { email: "nobody@x", password: "wrong wrong wrong" })).status, 401);
  const t = await (await post("/todos", { title: "milk", owner: 2, id: 99 }, { cookie: a })).json();
  assert.deepEqual(t, { id: 1, title: "milk", done: false });
  await post("/todos", { title: "secret of b" }, { cookie: b });
  // SQLi
  const inj = await (await fetch(base + "/todos?q=" + encodeURIComponent("' OR 1=1 --"), { headers: { cookie: a } })).json();
  assert.deepEqual(inj, []);
  const mine = await (await fetch(base + "/todos", { headers: { cookie: a } })).json();
  assert.equal(mine.length, 1);
  // IDOR
  assert.equal((await fetch(base + "/todos/2", { method: "DELETE", headers: { ...O, cookie: a } })).status, 404);
  assert.equal((await fetch(base + "/todos/1", { method: "DELETE", headers: { ...O, cookie: a } })).status, 204);
  // CSRF
  assert.equal((await post("/todos", { title: "x" }, { cookie: a, origin: "https://evil.example" })).status, 403);
  // no login
  assert.equal((await fetch(base + "/todos")).status, 401);
  // headers
  const h = (await fetch(base + "/todos")).headers;
  assert.ok(h.get("content-security-policy")); assert.equal(h.get("x-powered-by"), null);
  // validation
  assert.equal((await post("/todos", { title: "" }, { cookie: a })).status, 400);
  assert.equal((await post("/todos", { title: "x", done: "yes" }, { cookie: a })).status, 400);
  // error handler
  const bad = await fetch(base + "/todos", { method: "POST", headers: { ...O, cookie: a }, body: "{bad json" });
  assert.equal(bad.status, 400);
  srv.close();
});
