import json, subprocess, pathlib, shutil, yaml, hcl2
from dockerfile_parse import DockerfileParser
L = json.load(open("lessons.json"))
W = pathlib.Path("work"); shutil.rmtree(W, ignore_errors=True); W.mkdir()
fail = 0
def bad(*a):
    global fail; fail += 1; print("FAIL", *a)
def sh(cmd, cwd): return subprocess.run(cmd, cwd=cwd, shell=isinstance(cmd, str), capture_output=True, text=True, timeout=120)
def k8s(text, d, name="m.yaml"):
    (d / name).write_text(text)
    r = sh(["kubernetes-validate", "--strict", name], d)
    return r.returncode == 0, (r.stdout + r.stderr)[-600:]
INSTR = {"FROM","WORKDIR","COPY","RUN","ENV","USER","EXPOSE","CMD","ARG","LABEL","ENTRYPOINT","HEALTHCHECK","ADD"}
for l in L:
    d = W / f"l{l['id']}"; d.mkdir()
    v = l.get("verify"); code = l["code"]
    try:
        if v == "k8s":
            ok, msg = k8s(code, d)
            if not ok: bad(l["id"], "k8s", msg)
        elif v == "yaml":
            list(yaml.safe_load_all(code))
        elif v == "json":
            json.loads(code)
        elif v == "hcl":
            hcl2.loads(code)
        elif v in ("compose-override", "compose-profiles"):
            pass  # 専用のチェックで確認（overrides・profiles）
        elif v == "compose":
            (d / "compose.yaml").write_text(code); (d / "Dockerfile").write_text("FROM scratch\n")
            r = sh("docker compose -f compose.yaml config -q", d)
            if r.returncode: bad(l["id"], "compose", r.stderr[-500:])
        elif v == "actions":
            (d / ".github/workflows").mkdir(parents=True); (d / ".github/workflows/w.yml").write_text(code)
            r = sh("actionlint -shellcheck= -pyflakes= .github/workflows/w.yml", d)
            if r.returncode: bad(l["id"], "actionlint", r.stdout[-800:])
        elif v == "dockerfile":
            for line in code.splitlines():
                t = line.strip()
                if not t or t.startswith("#"): continue
                if line.startswith((" ", "\t")): continue  # 継続行
                if t.split()[0] not in INSTR: bad(l["id"], "instr", t)
                if " #" in t: bad(l["id"], "inline comment", t)
            df = DockerfileParser(path=str(d / "Dockerfile")); df.content = code
            for ins in df.structure:
                if ins["instruction"] in ("CMD", "ENTRYPOINT") and not ins["value"].startswith("["): bad(l["id"], "shell-form", ins["value"])
        elif v == "run":
            f = pathlib.Path("/home/claude/reactcheck/ts/work_infra"); f.mkdir(exist_ok=True)
            (f / l["run_as"]).write_text(code)
            r = sh(["node", l["run_as"]], f)
            if r.stdout != l["out"]: bad(l["id"], "out", repr(r.stdout), r.stderr[-300:])
    except Exception as e:
        bad(l["id"], v, e)
    for i, q in enumerate(l["quiz"]):
        if q.get("check") == "k8s-err":
            ok, msg = k8s(q["code"], d, f"q{i}.yaml")
            if ok: bad(l["id"], i, "should be invalid")
print("lessons", len(L), "fail", fail)
