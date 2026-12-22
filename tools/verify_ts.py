# 検証用（開発環境のパスに依存）。ts_data.py の LESSONS を lessons.json に書き出してから実行する
import json, subprocess, pathlib, shutil, yaml, textwrap, os
SEMVER = "/opt/node22/lib/node_modules/npm/node_modules/semver"
L = json.load(open("lessons.json"))
W = pathlib.Path("work"); shutil.rmtree(W, ignore_errors=True); W.mkdir()
TSC = "/home/claude/reactcheck/node_modules/.bin/tsc"
def sh(cmd, cwd, **kw): return subprocess.run(cmd, cwd=cwd, shell=isinstance(cmd, str), capture_output=True, text=True, timeout=120, **kw)
def tsc(d, extra=()):
    r = sh([TSC, "-p", "tsconfig.json", *extra], d); return r.returncode == 0, (r.stdout + r.stderr).strip()
fail = 0
def bad(*a):
    global fail; fail += 1; print("FAIL", *a)
DOCKER_INSTR = {"FROM","WORKDIR","COPY","RUN","ENV","USER","EXPOSE","CMD","ARG","LABEL","ENTRYPOINT","HEALTHCHECK"}
for l in L:
    d = W / f"l{l['id']}"; d.mkdir(); shutil.copy("tsconfig.json", d)
    lang = l.get("lang")
    if lang == "json":
        try: json.loads(l["code"])
        except Exception as e: bad(l["id"], "json", e)
    elif lang == "yaml":
        try: yaml.safe_load(l["code"])
        except Exception as e: bad(l["id"], "yaml", e)
    elif lang == "dockerfile":
        for line in l["code"].splitlines():
            t = line.strip()
            if t and not t.startswith("#") and t.split()[0] not in DOCKER_INSTR: bad(l["id"], "docker line", t)
    elif lang == "sh":
        pass
    else:
        name = l.get("run_as", f"l{l['id']}.mts"); f = d / name; f.write_text(l["code"] + "\n")
        ok, msg = tsc(d)
        if not ok: bad(l["id"], "tsc", msg[:500])
        for attempt in range(3 if l["id"] in (26, 33, 13) else 1):
            r = sh(["node", *(["--test"] if name.endswith(".test.mts") else []), name], d)
            if r.returncode != l.get("exit", 0): bad(l["id"], "exit", r.returncode, r.stderr[-500:])
            if l.get("out") is not None and r.stdout != l["out"]: bad(l["id"], "out", repr(r.stdout), "want", repr(l["out"]))
            for c in l.get("out_contains", []):
                if c not in r.stdout: bad(l["id"], "missing", c, repr(r.stdout))
            for c in l.get("out_not_contains", []):
                if c in r.stdout: bad(l["id"], "should not contain", c)
    if l.get("check_project"):
        p = W / "proj"; (p / "src").mkdir(parents=True)
        (p / "tsconfig.json").write_text(l["code"])
        (p / "package.json").write_text('{"type":"module"}')
        (p / "src/util.ts").write_text("export const add = (a: number, b: number): number => a + b;\nexport type Pair = [number, number];\n")
        (p / "src/server.ts").write_text("import { add } from './util.ts';\nimport type { Pair } from './util.ts';\nconst p: Pair = [1, 2];\nconsole.log(add(...p));\n")
        os.symlink("/home/claude/reactcheck/node_modules", p / "node_modules")
        ok, msg = tsc(p)
        if not ok: bad(24, "project build", msg)
        r1 = sh(["node", "dist/server.js"], p); r2 = sh(["node", "src/server.ts"], p)
        if r1.stdout != "3\n" or r2.stdout != "3\n": bad(24, "project run", r1.stdout, r1.stderr[-300:], r2.stdout)
    if l.get("check_npm_version"):
        g = W / "rel"; g.mkdir()
        sh("git init -q && git config user.email t@t && git config user.name t", g)
        (g / "package.json").write_text('{"name":"x","version":"1.2.3"}\n'); sh("git add -A && git commit -qm init", g)
        r = sh('npm version minor -m "release: v%s"', g)
        v = json.loads((g / "package.json").read_text())["version"]; tags = sh("git tag", g).stdout.split(); msg = sh("git log -1 --format=%s", g).stdout.strip()
        if (v, tags, msg) != ("1.3.0", ["v1.3.0"], "release: v1.3.0"): bad(34, "npm version", v, tags, msg, r.stderr)
    if l.get("check_pack"):
        k = W / "pack"; (k / "dist").mkdir(parents=True); (k / "src").mkdir()
        (k / "package.json").write_text(l["code"]); (k / "dist/index.js").write_text("export {}\n"); (k / "dist/cli.js").write_text("#!/usr/bin/env node\n")
        (k / "dist/index.d.ts").write_text("export {}\n"); (k / "src/index.ts").write_text(""); (k / ".env").write_text("SECRET=1")
        r = sh("npm pack --dry-run --json --ignore-scripts", k)
        files = sorted(f["path"] for f in json.loads(r.stdout)[0]["files"])
        if files != ["dist/cli.js", "dist/index.d.ts", "dist/index.js", "package.json"]: bad(35, "pack", files)
    for i, q in enumerate(l["quiz"]):
        c = q.get("check") or ""
        if c.startswith("semver:"):
            _, rng, ver = c.split(":"); wrong = [x for x in q["choices"][1:]]
            r = sh(["node", "-e", f"const s=require('{SEMVER}');console.log(JSON.stringify([s.satisfies('{ver}','{rng}'),...{json.dumps(wrong)}.map(v=>s.satisfies(v,'{rng}'))]))"], d)
            res = json.loads(r.stdout)
            if res != [True] + [False]*len(wrong): bad(l["id"], i, "semver", res)
            continue
        if c.startswith("npmversion:"):
            _, start, kind, want = c.split(":"); g = W / f"nv{i}"; g.mkdir()
            sh("git init -q && git config user.email t@t && git config user.name t", g)
            (g / "package.json").write_text(f'{{"name":"x","version":"{start}"}}\n'); sh("git add -A && git commit -qm init", g)
            sh(f"npm version {kind}", g)
            if json.loads((g/"package.json").read_text())["version"] != want or sh("git tag", g).stdout.split() != ["v"+want]: bad(l["id"], i, "npmversion")
            continue
        if not (c or q.get("out") is not None): continue
        qd = W / f"q{l['id']}_{i}"; qd.mkdir(); shutil.copy("tsconfig.json", qd)
        cjs = "order.cts" in q["code"]
        qf = qd / ("q.cts" if cjs else "q.mts"); qf.write_text(q["code"] + ("\nexport {};\n" if not cjs and "import" not in q["code"] else "\n"))
        if c in ("ok", "err"):
            ok, msg = tsc(qd)
            if ok != (c == "ok"): bad(l["id"], i, "qcheck", c, msg[:300])
        if c == "err-erasable":
            ok, msg = tsc(qd, ["--erasableSyntaxOnly"])
            if ok: bad(l["id"], i, "erasable should fail")
        if q.get("out") is not None:
            r = sh(["node", qf.name], qd)
            if r.stdout != q["out"]: bad(l["id"], i, "qout", repr(r.stdout), repr(q["out"]), r.stderr[-200:])
print("lessons", len(L), "fail", fail)
