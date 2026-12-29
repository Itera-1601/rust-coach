// JWT（HS256）の発行と検証を自作する（完成版）
import { createHmac, timingSafeEqual } from "node:crypto";

export type Claims = { sub: string; iss: string; aud: string; exp: number; nbf?: number };

// ① base64url：+ / を - _ に、末尾の = を取る
export const b64url = (b: Buffer | string): string => Buffer.from(b).toString("base64url");
export const fromB64url = (s: string): Buffer => Buffer.from(s, "base64url");

// ② 署名：header.payload を HMAC-SHA256 で
function sign(data: string, secret: Buffer): Buffer {
  return createHmac("sha256", secret).update(data).digest();
}
export function issue(claims: Claims, secret: Buffer): string {
  const head = b64url(JSON.stringify({ alg: "HS256", typ: "JWT" }));
  const body = b64url(JSON.stringify(claims));
  return `${head}.${body}.${b64url(sign(`${head}.${body}`, secret))}`;
}

export class JwtError extends Error {}

type Expect = { iss: string; aud: string; now?: number; leeway?: number };

export function verify(token: string, secret: Buffer, want: Expect): Claims {
  const parts = token.split(".");
  if (parts.length !== 3) throw new JwtError("malformed");
  const [head, body, sig] = parts;

  // ④ alg はトークンに従わず、こちらで決めた HS256 だけを受け付ける（"none" 攻撃を防ぐ）
  const header = JSON.parse(fromB64url(head).toString("utf8"));
  if (header.alg !== "HS256") throw new JwtError("unexpected alg");

  // ③ 署名を計算し直して、定数時間で比べる
  const expected = sign(`${head}.${body}`, secret);
  const got = fromB64url(sig);
  if (got.length !== expected.length || !timingSafeEqual(got, expected)) throw new JwtError("bad signature");

  // ⑤ 署名が正しいと分かってから中身を信じる
  const c = JSON.parse(fromB64url(body).toString("utf8")) as Claims;
  const now = want.now ?? Math.floor(Date.now() / 1000);
  const leeway = want.leeway ?? 30; // 時計のずれを少しだけ許す
  if (typeof c.exp !== "number" || now > c.exp + leeway) throw new JwtError("expired");
  if (c.nbf !== undefined && now + leeway < c.nbf) throw new JwtError("not yet valid");
  if (c.iss !== want.iss) throw new JwtError("bad issuer");
  if (c.aud !== want.aud) throw new JwtError("bad audience");
  return c;
}
