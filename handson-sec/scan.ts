// コードに混ざった秘密情報（鍵・トークン）を見つけるスキャナ（完成版）
// 使い方: node scan.ts <フォルダ>   見つかったら終了コード 1
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative } from "node:path";

// ① 形が決まっている秘密はパターンで見つける
const RULES: { name: string; re: RegExp }[] = [
  { name: "AWS アクセスキー", re: /\b(AKIA|ASIA)[0-9A-Z]{16}\b/ },
  { name: "GitHub トークン", re: /\bgh[pousr]_[A-Za-z0-9]{36}\b/ },
  { name: "秘密鍵", re: /-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----/ },
  { name: "Slack トークン", re: /\bxox[abpr]-[A-Za-z0-9-]{10,}\b/ },
];

// ② 形が決まっていない秘密は「ランダムさ（エントロピー）」で見つける
export function entropy(s: string): number {
  const n = new Map<string, number>();
  for (const ch of s) n.set(ch, (n.get(ch) ?? 0) + 1);
  let h = 0;
  for (const c of n.values()) { const p = c / s.length; h -= p * Math.log2(p); }
  return h; // 1 文字あたりのビット数
}
const ASSIGN = /(?:secret|token|password|api_?key)\w*\s*[:=]\s*["']([^"']{16,})["']/i;

export type Finding = { file: string; line: number; rule: string; preview: string };

// 見つけた値をそのまま表示しない（ログに秘密を広げない）
const mask = (s: string) => s.slice(0, 4) + "*".repeat(Math.max(0, s.length - 4));

export function scanText(file: string, text: string): Finding[] {
  const out: Finding[] = [];
  text.split("\n").forEach((line, i) => {
    if (line.includes("secret-scan:allow")) return; // ④ 例外は行ごとに明示する
    for (const r of RULES) {
      const m = r.re.exec(line);
      if (m) out.push({ file, line: i + 1, rule: r.name, preview: mask(m[0]) });
    }
    const a = ASSIGN.exec(line);
    if (a && entropy(a[1]) > 3.5) out.push({ file, line: i + 1, rule: "ランダムな文字列の代入", preview: mask(a[1]) });
  });
  return out;
}

// ③ フォルダをたどる（依存と .git は飛ばす、大きいファイル・バイナリも飛ばす）
const SKIP = new Set(["node_modules", ".git", "dist"]);
export function* walk(dir: string): Generator<string> {
  for (const e of readdirSync(dir, { withFileTypes: true })) {
    if (SKIP.has(e.name)) continue;
    const p = join(dir, e.name);
    if (e.isDirectory()) yield* walk(p);
    else if (e.isFile() && statSync(p).size < 1_000_000) yield p;
  }
}

export function scanDir(root: string): Finding[] {
  const all: Finding[] = [];
  for (const p of walk(root)) {
    const buf = readFileSync(p);
    if (buf.includes(0)) continue; // NUL があればバイナリとみなす
    all.push(...scanText(relative(root, p), buf.toString("utf8")));
  }
  return all;
}

if (import.meta.main) {
  const found = scanDir(process.argv[2] ?? ".");
  for (const f of found) console.log(`${f.file}:${f.line}  ${f.rule}  ${f.preview}`);
  process.exitCode = found.length ? 1 : 0;
}
