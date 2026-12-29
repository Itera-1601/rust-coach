// レート制限（トークンバケット）を自作する（完成版）
import type { Request, Response, NextFunction } from "express";

// ① トークンバケット：容量 capacity、毎秒 refill 個ずつ補充。1 リクエストで 1 個使う
export class TokenBucket {
  private readonly capacity: number;
  private readonly refill: number;  // 1 秒あたりの補充数
  private tokens: number;
  private last: number;
  constructor(capacity: number, refill: number, now: number) {
    this.capacity = capacity;
    this.refill = refill;
    this.tokens = capacity;
    this.last = now;
  }
  take(now: number): { ok: boolean; retryAfter: number; remaining: number } {
    // ② 経過時間ぶんだけ補充（タイマーを使わず、来たときに計算する）
    this.tokens = Math.min(this.capacity, this.tokens + ((now - this.last) / 1000) * this.refill);
    this.last = now;
    if (this.tokens >= 1) {
      this.tokens -= 1;
      return { ok: true, retryAfter: 0, remaining: Math.floor(this.tokens) };
    }
    return { ok: false, retryAfter: Math.ceil((1 - this.tokens) / this.refill), remaining: 0 };
  }
  full(now: number): boolean {
    return this.tokens + ((now - this.last) / 1000) * this.refill >= this.capacity;
  }
}

type Opts = { capacity: number; refill: number; key: (req: Request) => string; now?: () => number };

// ③ Express のミドルウェアにする（429 と Retry-After を返す）
export function rateLimit(o: Opts) {
  const buckets = new Map<string, TokenBucket>();
  const now = o.now ?? Date.now;
  // ④ 満タンに戻ったバケツは捨てる（メモリが増え続けないように）
  const sweep = setInterval(() => {
    const t = now();
    for (const [k, b] of buckets) if (b.full(t)) buckets.delete(k);
  }, 60_000);
  sweep.unref();

  const mw = (req: Request, res: Response, next: NextFunction) => {
    const k = o.key(req), t = now();
    let b = buckets.get(k);
    if (!b) { b = new TokenBucket(o.capacity, o.refill, t); buckets.set(k, b); }
    const r = b.take(t);
    res.set("RateLimit-Limit", String(o.capacity));
    res.set("RateLimit-Remaining", String(r.remaining));
    if (!r.ok) {
      res.set("Retry-After", String(r.retryAfter));
      return res.status(429).json({ error: "too many requests" });
    }
    next();
  };
  return Object.assign(mw, { size: () => buckets.size }); // テスト用に数を見られるように
}

// キー：ログイン中はユーザー ID、それ以外は IP。
// プロキシの後ろでは app.set("trust proxy", 1) を設定しないと、全員が同じ IP（プロキシ）に見える
export const byUserOrIp = (req: Request): string => {
  const uid = (req as Request & { userId?: number }).userId;
  return uid !== undefined ? `u:${uid}` : `ip:${req.ip}`;
};
