import { mkdirSync, writeFileSync, readFileSync, readdirSync, statSync } from "node:fs";
import { inflateSync, deflateSync } from "node:zlib";
import { createHash } from "node:crypto";
import path from "node:path";

// ハッシュの先頭2文字がディレクトリ、残りがファイル名
const objectPath = (hash: string) => `.git/objects/${hash.slice(0, 2)}/${hash.slice(2)}`;

// オブジェクトを読む: zlib を展開 → "種類 サイズ\0中身"
function readObject(hash: string): { kind: string; content: Buffer } {
  const data = inflateSync(readFileSync(objectPath(hash)));
  const nul = data.indexOf(0);
  const kind = data.subarray(0, nul).toString().split(" ")[0];
  return { kind, content: data.subarray(nul + 1) };
}

// オブジェクトを書く: ヘッダを付けて SHA-1 → zlib で圧縮して保存
function writeObject(kind: string, content: Buffer): string {
  const data = Buffer.concat([Buffer.from(`${kind} ${content.length}\0`), content]);
  const hash = createHash("sha1").update(data).digest("hex");
  const file = objectPath(hash);
  mkdirSync(path.dirname(file), { recursive: true });
  writeFileSync(file, deflateSync(data));
  return hash;
}

// tree の中身: "モード 名前\0" + 20バイトのハッシュ、のくり返し
function parseTree(content: Buffer): { mode: string; name: string; hash: string }[] {
  const entries = [];
  let rest = content;
  while (rest.length > 0) {
    const nul = rest.indexOf(0);
    const [mode, name] = rest.subarray(0, nul).toString().split(" ");
    const hash = rest.subarray(nul + 1, nul + 21).toString("hex");
    entries.push({ mode, name, hash });
    rest = rest.subarray(nul + 21);
  }
  return entries;
}

// ディレクトリを再帰的に tree オブジェクトにする
function writeTree(dir: string): string {
  const names = readdirSync(dir).filter(n => n !== ".git").sort();
  const parts: Buffer[] = [];
  for (const name of names) {
    const full = path.join(dir, name);
    const isDir = statSync(full).isDirectory();
    const mode = isDir ? "40000" : "100644";
    const hash = isDir ? writeTree(full) : writeObject("blob", readFileSync(full));
    parts.push(Buffer.from(`${mode} ${name}\0`), Buffer.from(hash, "hex"));
  }
  return writeObject("tree", Buffer.concat(parts));
}

const [, , command, ...args] = process.argv;
switch (command) {
  case "init":
    mkdirSync(".git/objects", { recursive: true });
    mkdirSync(".git/refs", { recursive: true });
    writeFileSync(".git/HEAD", "ref: refs/heads/main\n");
    console.log("Initialized git directory");
    break;
  case "cat-file": // mygit cat-file -p <hash>
    process.stdout.write(readObject(args[1]).content);
    break;
  case "hash-object": // mygit hash-object -w <file>
    console.log(writeObject("blob", readFileSync(args[1])));
    break;
  case "ls-tree": // mygit ls-tree --name-only <hash>
    for (const e of parseTree(readObject(args[1]).content)) console.log(e.name);
    break;
  case "write-tree":
    console.log(writeTree("."));
    break;
  default:
    console.error("unknown command");
    process.exitCode = 1;
}
