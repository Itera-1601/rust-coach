import { test } from "node:test";
import assert from "node:assert/strict";
import { createHmac, randomBytes } from "node:crypto";
import { issue, verify, b64url, JwtError } from "./jwt.ts";

const key = randomBytes(32), now = 1_800_000_000;
const want = { iss: "auth.example.com", aud: "todo-api", now };
const claims = { sub: "42", iss: "auth.example.com", aud: "todo-api", exp: now + 900 };

test("jwt", () => {
  const t = issue(claims, key);
  assert.equal(verify(t, key, want).sub, "42");
  assert.ok(!/[+/=]/.test(t));
  // 改ざん
  const [h, , s] = t.split(".");
  const evil = b64url(JSON.stringify({ ...claims, sub: "1" }));
  assert.throws(() => verify(`${h}.${evil}.${s}`, key, want), /bad signature/);
  // alg none
  const none = b64url(JSON.stringify({ alg: "none", typ: "JWT" }));
  assert.throws(() => verify(`${none}.${evil}.`, key, want), /unexpected alg/);
  // 別の鍵
  assert.throws(() => verify(t, randomBytes(32), want), /bad signature/);
  // 期限
  assert.throws(() => verify(t, key, { ...want, now: now + 900 + 31 }), /expired/);
  assert.equal(verify(t, key, { ...want, now: now + 900 + 30 }).sub, "42");
  assert.throws(() => verify(t, key, { ...want, aud: "other" }), /bad audience/);
  assert.throws(() => verify(issue({ ...claims, nbf: now + 100 }, key), key, want), /not yet valid/);
  assert.throws(() => verify("a.b", key, want), JwtError);
  // 外部の実装と同じ署名になる
  const exp = createHmac("sha256", key).update(t.split(".").slice(0, 2).join(".")).digest("base64url");
  assert.equal(t.split(".")[2], exp);
});
