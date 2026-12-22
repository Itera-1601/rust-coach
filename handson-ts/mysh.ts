import { createInterface } from "node:readline";
import { spawnSync } from "node:child_process";
import { statSync, accessSync, constants } from "node:fs";
import path from "node:path";

const BUILTINS = ["exit", "echo", "type", "pwd", "cd"];

// PATH の各ディレクトリから、実行できる name を探す
function findInPath(name: string): string | undefined {
  for (const dir of (process.env.PATH ?? "").split(path.delimiter)) {
    const full = path.join(dir, name);
    try {
      if (statSync(full).isFile()) {
        accessSync(full, constants.X_OK); // 実行権限があるか
        return full;
      }
    } catch {
      // ない・実行できない → 次のディレクトリへ
    }
  }
  return undefined;
}

const rl = createInterface({ input: process.stdin, output: process.stdout, prompt: "$ " });
rl.prompt();

for await (const line of rl) {
  const [cmd, ...args] = line.trim().split(/\s+/).filter(Boolean);
  switch (cmd) {
    case undefined:
      break; // 空行
    case "exit":
      process.exit(Number(args[0]) || 0);
    case "echo":
      console.log(args.join(" "));
      break;
    case "type":
      for (const name of args) {
        const found = findInPath(name);
        if (BUILTINS.includes(name)) console.log(`${name} is a shell builtin`);
        else if (found) console.log(`${name} is ${found}`);
        else console.log(`${name}: not found`);
      }
      break;
    case "pwd":
      console.log(process.cwd());
      break;
    case "cd": {
      const home = process.env.HOME ?? "";
      const target = args[0] === undefined ? home : args[0].replace(/^~/, home);
      try {
        process.chdir(target);
      } catch {
        console.log(`cd: ${target}: No such file or directory`);
      }
      break;
    }
    default:
      if (findInPath(cmd)) {
        // 子プロセスを起動し、終わるまで待つ（入出力は親から引き継ぐ）
        spawnSync(cmd, args, { stdio: "inherit" });
      } else {
        console.log(`${cmd}: command not found`);
      }
  }
  rl.prompt();
}
