import { test } from "node:test";
import assert from "node:assert/strict";
import express from "express";
import { TokenBucket, rateLimit, byUserOrIp } from "./ratelimit.ts";

test("bucket", () => {
  const b = new TokenBucket(3, 1, 0);
  assert.deepEqual([b.take(0).ok, b.take(0).ok, b.take(0).ok, b.take(0).ok], [true, true, true, false]);
  assert.equal(b.take(0).retryAfter, 1);
  assert.equal(b.take(1000).ok, true);
  assert.equal(b.take(1000).ok, false);
  assert.equal(b.take(10_000).remaining, 2); // 補充は容量まで
});

test("middleware", async () => {
  let t = 0;
  const app = express();
  const rl = rateLimit({ capacity: 2, refill: 0.5, key: byUserOrIp, now: () => t });
  app.post("/login", rl, (_q, s) => { s.json({ ok: true }); });
  const srv = app.listen(0);
  const url = `http://127.0.0.1:${(srv.address() as { port: number }).port}/login`;
  const codes = [];
  for (let i = 0; i < 3; i++) codes.push((await fetch(url, { method: "POST" })).status);
  assert.deepEqual(codes, [200, 200, 429]);
  const r = await fetch(url, { method: "POST" });
  assert.equal(r.headers.get("retry-after"), "2");
  t += 2000;
  assert.equal((await fetch(url, { method: "POST" })).status, 200);
  assert.equal(rl.size(), 1);
  srv.close();
});
