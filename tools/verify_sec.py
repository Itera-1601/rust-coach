# セキュリティタブの検証（開発環境のパスに依存）
import json, subprocess, pathlib, shutil, sys, yaml, hcl2, io, os
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from sec_data import LESSONS
W = pathlib.Path("/tmp/secverify"); shutil.rmtree(W, ignore_errors=True); W.mkdir()
TSC = "/home/claude/reactcheck/node_modules/.bin/tsc"
NM = "/home/claude/reactcheck/node_modules"
def sh(cmd, cwd, timeout=120): return subprocess.run(cmd, cwd=cwd, shell=isinstance(cmd, str), capture_output=True, text=True, timeout=timeout)
fail = 0
def bad(*a):
    global fail; fail += 1; print("FAIL", *a)
DOCKER = {"FROM","WORKDIR","COPY","RUN","ENV","USER","EXPOSE","CMD","ARG","ENTRYPOINT","HEALTHCHECK"}

ts = W / "ts"; ts.mkdir()
shutil.copy(ROOT / "handson-sec/tsconfig.json", ts); (ts / "package.json").write_text('{"type":"module"}'); os.symlink(NM, ts / "node_modules")
runs = []
for l in LESSONS:
    if l.get("handson"): continue
    lang, code, i = l.get("lang"), l["code"], l["id"]
    if lang == "ts":
        (ts / f"l{i}.ts").write_text(code + "\n")
        if l.get("run"): runs.append(l)
    elif lang == "json":
        try: json.loads(code)
        except Exception as e: bad(i, "json", e)
    elif lang == "yaml":
        try: docs = list(yaml.safe_load_all(code))
        except Exception as e: bad(i, "yaml", e); continue
        d = W / f"y{i}"; d.mkdir()
        if any(isinstance(x, dict) and "jobs" in x for x in docs):
            (d / ".github/workflows").mkdir(parents=True); (d / ".github/workflows/w.yml").write_text(code)
            r = sh("actionlint -shellcheck= -pyflakes= .github/workflows/w.yml", d)
            if r.returncode: bad(i, "actionlint", r.stdout)
        if any(isinstance(x, dict) and "apiVersion" in x for x in docs):
            (d / "k.yaml").write_text(code)
            r = sh("kubernetes-validate --strict k.yaml", d)
            if r.returncode: bad(i, "k8s", r.stdout + r.stderr)
    elif lang == "hcl":
        try: hcl2.load(io.StringIO(code))
        except Exception as e: bad(i, "hcl", e)
    elif lang == "dockerfile":
        for line in code.splitlines():
            t = line.strip()
            if t and not t.startswith("#") and t.split()[0] not in DOCKER: bad(i, "docker", t)

r = sh([TSC, "-p", "tsconfig.json"], ts)
if r.returncode: bad("tsc", r.stdout[:2000])
for l in runs:
    r = sh(["node", "--no-warnings", f"l{l['id']}.ts"], ts)
    if r.returncode: bad(l["id"], "exit", r.returncode, r.stderr[-400:])
    if r.stdout != l["out"]: bad(l["id"], "out", repr(r.stdout), "want", repr(l["out"]))

# ハンズオンの完成版：型チェックとテスト
hs = ROOT / "handson-sec"
r = sh([TSC, "-p", "tsconfig.json"], hs)
if r.returncode: bad("handson tsc", r.stdout)
for t in ["todo-api", "jwt", "scan", "ratelimit"]:
    r = sh(["node", "--test", "--test-force-exit", "--no-warnings", f"{t}.test.ts"], hs)
    if r.returncode: bad("handson test", t, r.stdout[-800:])

# ハンズオンのステージのコードが、完成版と食い違っていないか（+ の行が完成版にあるか）
for l in LESSONS:
    if not l.get("handson"): continue
    full = (hs / f"{l['full']}.ts").read_text()
    norm = lambda s: " ".join(s.split())
    for line in l["code"].splitlines():
        if line.startswith("+") and not line[1:].strip().startswith("//"):
            body = line[1:].strip()
            if body and norm(body) not in norm(full): bad(l["id"], "not in full:", body)
print("lessons", len(LESSONS), "fail", fail)
sys.exit(1 if fail else 0)
