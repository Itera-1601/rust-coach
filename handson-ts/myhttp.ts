import net from "node:net";
import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";

type Request = {
  method: string;
  path: string;
  headers: Map<string, string>;
  body: Buffer;
};

// 届いたバイト列から 1 つのリクエストを取り出す。まだ足りなければ null
function parseRequest(buf: Buffer): Request | null {
  const headEnd = buf.indexOf("\r\n\r\n");
  if (headEnd === -1) return null;
  const [line, ...headerLines] = buf.subarray(0, headEnd).toString("latin1").split("\r\n");
  const [method = "", target = "/"] = line.split(" ");

  const headers = new Map<string, string>();
  for (const h of headerLines) {
    const i = h.indexOf(":");
    if (i > 0) headers.set(h.slice(0, i).trim().toLowerCase(), h.slice(i + 1).trim());
  }

  const len = Number(headers.get("content-length") ?? 0);
  const body = buf.subarray(headEnd + 4, headEnd + 4 + len);
  if (body.length < len) return null; // ボディがまだ全部届いていない
  return { method, path: target, headers, body };
}

function response(status: string, contentType: string, body: Buffer | string = ""): Buffer {
  const b = typeof body === "string" ? Buffer.from(body) : body;
  const head = `HTTP/1.1 ${status}\r\nContent-Type: ${contentType}\r\nContent-Length: ${b.length}\r\n\r\n`;
  return Buffer.concat([Buffer.from(head), b]);
}

const dir = process.argv[3] ?? "."; // myhttp --directory /tmp/files

async function handle(req: Request): Promise<Buffer> {
  const { method, path: p } = req;
  if (method === "GET" && p === "/") return response("200 OK", "text/plain");
  if (method === "GET" && p.startsWith("/echo/")) {
    return response("200 OK", "text/plain", p.slice("/echo/".length));
  }
  if (method === "GET" && p === "/user-agent") {
    return response("200 OK", "text/plain", req.headers.get("user-agent") ?? "");
  }
  if (p.startsWith("/files/")) {
    const file = path.join(dir, p.slice("/files/".length));
    if (method === "GET") {
      try {
        return response("200 OK", "application/octet-stream", await readFile(file));
      } catch {
        return response("404 Not Found", "text/plain");
      }
    }
    if (method === "POST") {
      await writeFile(file, req.body);
      return response("201 Created", "text/plain");
    }
  }
  return response("404 Not Found", "text/plain");
}

const server = net.createServer(socket => {
  let buf = Buffer.alloc(0);
  let done = false;
  socket.on("data", async (chunk: Buffer) => {
    if (done) return;
    buf = Buffer.concat([buf, chunk]);
    const req = parseRequest(buf);
    if (!req) return; // 続きを待つ
    done = true;
    socket.end(await handle(req));
  });
  socket.on("error", () => {}); // 相手が急に切っても落ちないように
});

server.listen(4221, "127.0.0.1", () => console.log("listening on 4221"));
