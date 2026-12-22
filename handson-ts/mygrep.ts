import { readFileSync } from "node:fs";

// パターンの部品（1文字ぶんの条件）
type Atom =
  | { kind: "char"; c: string }                  // a
  | { kind: "digit" }                            // \d
  | { kind: "word" }                             // \w
  | { kind: "any" }                              // .
  | { kind: "class"; set: string[]; neg: boolean }; // [abc] / [^abc]

type Quant = "one" | "oneOrMore" | "zeroOrOne"; // そのまま / + / ?
type Token = { atom: Atom; quant: Quant };
type Pattern = { start: boolean; end: boolean; tokens: Token[] };

function parse(p: string): Pattern {
  const chars = Array.from(p);
  const start = chars[0] === "^";
  if (start) chars.shift();
  const end = chars.at(-1) === "$";
  if (end) chars.pop();

  const tokens: Token[] = [];
  let i = 0;
  while (i < chars.length) {
    let atom: Atom;
    const c = chars[i];
    if (c === "\\") {
      i++;
      const n = chars[i];
      atom = n === "d" ? { kind: "digit" } : n === "w" ? { kind: "word" } : { kind: "char", c: n ?? "\\" };
    } else if (c === "[") {
      const close = chars.indexOf("]", i);
      if (close === -1) throw new Error("] がありません");
      const set = chars.slice(i + 1, close);
      const neg = set[0] === "^";
      if (neg) set.shift();
      atom = { kind: "class", set, neg };
      i = close;
    } else if (c === ".") {
      atom = { kind: "any" };
    } else {
      atom = { kind: "char", c };
    }
    i++;
    let quant: Quant = "one";
    if (chars[i] === "+") { quant = "oneOrMore"; i++; }
    else if (chars[i] === "?") { quant = "zeroOrOne"; i++; }
    tokens.push({ atom, quant });
  }
  return { start, end, tokens };
}

function matchesAtom(a: Atom, c: string): boolean {
  switch (a.kind) {
    case "char": return a.c === c;
    case "digit": return /[0-9]/.test(c);
    case "word": return /[A-Za-z0-9_]/.test(c);
    case "any": return true;
    case "class": return a.set.includes(c) !== a.neg;
  }
}

// tokens をテキストの「先頭から」当てはめる（再帰）
function matchHere(tokens: Token[], text: string[], end: boolean): boolean {
  if (tokens.length === 0) return !end || text.length === 0;
  const [tok, ...rest] = tokens;
  const firstOk = text.length > 0 && matchesAtom(tok.atom, text[0]);
  switch (tok.quant) {
    case "one":
      return firstOk && matchHere(rest, text.slice(1), end);
    case "zeroOrOne":
      return (firstOk && matchHere(rest, text.slice(1), end)) || matchHere(rest, text, end);
    case "oneOrMore": {
      let n = 0;
      while (n < text.length && matchesAtom(tok.atom, text[n])) n++;
      // 取れるだけ取ってから、1文字ずつ戻して試す（バックトラック）
      for (let k = n; k >= 1; k--) {
        if (matchHere(rest, text.slice(k), end)) return true;
      }
      return false;
    }
  }
}

function isMatch(pattern: Pattern, input: string): boolean {
  const text = Array.from(input);
  if (pattern.start) return matchHere(pattern.tokens, text, pattern.end);
  for (let i = 0; i <= text.length; i++) {
    if (matchHere(pattern.tokens, text.slice(i), pattern.end)) return true;
  }
  return false;
}

const [, , flag, pat] = process.argv;
if (flag !== "-E" || pat === undefined) {
  console.error("使い方: mygrep -E <パターン>");
  process.exit(2);
}
const input = readFileSync(0, "utf8").replace(/\n+$/, ""); // 0 = 標準入力
process.exitCode = isMatch(parse(pat), input) ? 0 : 1;
