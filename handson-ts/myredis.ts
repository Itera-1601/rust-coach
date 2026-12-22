import net from "node:net";

type Entry = { value: string; expires?: number };
const db = new Map<string, Entry>(); // 全クライアントで共有（スレッドは1つなのでロック不要）

// "*2\r\n$4\r\nECHO\r\n$3\r\nhey\r\n" → ["ECHO", "hey"]
function parseResp(text: string): string[] | null {
  const lines = text.split("\r\n");
  if (!lines[0]?.startsWith("*")) return null;
  const count = Number(lines[0].slice(1));
  if (!Number.isInteger(count)) return null;
  const parts: string[] = [];
  for (let i = 0; i < count; i++) {
    const value = lines[2 + i * 2]; // "$4" のような長さの行を飛ばす
    if (value === undefined) return null;
    parts.push(value);
  }
  return parts;
}

const simple = (s: string) => `+${s}\r\n`;
const bulk = (s: string) => `$${Buffer.byteLength(s)}\r\n${s}\r\n`;
const NULL = "$-1\r\n";

function execute(cmd: string[]): string {
  const name = (cmd[0] ?? "").toUpperCase();
  switch (name) {
    case "PING":
      return simple("PONG");
    case "ECHO":
      return bulk(cmd[1] ?? "");
    case "SET": {
      const [, key, value, opt, ms] = cmd;
      if (key === undefined || value === undefined) return "-ERR wrong number of arguments\r\n";
      // SET key value PX 100 → 100ミリ秒後に期限切れ
      const expires = opt?.toUpperCase() === "PX" && ms ? Date.now() + Number(ms) : undefined;
      db.set(key, { value, expires });
      return simple("OK");
    }
    case "GET": {
      const key = cmd[1];
      if (key === undefined) return NULL;
      const e = db.get(key);
      if (!e) return NULL;
      if (e.expires !== undefined && Date.now() >= e.expires) {
        db.delete(key); // 期限切れは消して「ない」と返す
        return NULL;
      }
      return bulk(e.value);
    }
    default:
      return `-ERR unknown command '${name}'\r\n`;
  }
}

const server = net.createServer(socket => {
  socket.setEncoding("utf8");
  socket.on("data", (text: string) => {
    const cmd = parseResp(text);
    socket.write(cmd ? execute(cmd) : "-ERR protocol error\r\n");
  });
  socket.on("error", () => {});
});

server.listen(6379, "127.0.0.1");
