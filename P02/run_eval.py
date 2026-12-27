"""Chạy P04-P07 và so sánh v1/v2 trên holdout. Cần Claude Code CLI đã đăng nhập.
python run_eval.py        : gọi model rồi chấm điểm
python run_eval.py score  : chỉ chấm lại output đã lưu"""
import json, subprocess, sys, tempfile, unicodedata, uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
B = Path(__file__).resolve().parent
RUNS, MODEL = 2, "sonnet"
P = lambda n: (B/"prompts"/f"{n}.txt").read_text(encoding="utf8")
hold = json.loads((B/"holdout.json").read_text(encoding="utf8"))
work = tempfile.mkdtemp()

def ask(prompt, *extra):
    extra = extra or ("--no-session-persistence",)
    r = subprocess.run(["claude","-p","--safe-mode","--strict-mcp-config","--tools","",
        "--model",MODEL,"--output-format","json","--system-prompt","You are a helpful assistant.",*extra],
        input=prompt, capture_output=True, text=True, encoding="utf8", cwd=work, timeout=150)
    d = json.loads(r.stdout)
    if d.get("is_error"): raise RuntimeError(d.get("result"))
    return d["result"]

def p05():
    s = str(uuid.uuid4())
    a = ask(P("p05_1"), "--session-id", s)
    return a, ask(P("p05_2"), "--resume", s)

def norm(k, v):
    if isinstance(v, list): return sorted(map(str, v))
    if k == "diem_den" and isinstance(v, str):
        v = unicodedata.normalize("NFD", v.replace("Đ","D").replace("đ","d"))
        return "".join(c for c in v if not unicodedata.combining(c)).lower()
    return v

def grade(raw, exp):
    t = raw.strip(); ok = True
    try: d = json.loads(t)
    except ValueError:
        ok = False
        try: d = json.loads(t[t.index("{"):t.rindex("}")+1])
        except ValueError: d = {}
    wrong = [k for k in exp if k not in d or norm(k,d[k]) != norm(k,exp[k])]
    return {"raw_json": ok, "wrong": wrong, "norm": {k: norm(k,d.get(k)) for k in exp}}

if "score" not in sys.argv:
    with ThreadPoolExecutor(8) as ex:
        jobs = {n: ex.submit(ask, P(n)) for n in ("p04","p04_rewrite","p06","p07")}
        j5 = ex.submit(p05)
        ev = [(v,h["id"],r,ex.submit(ask, P(v).replace("{{INPUT}}",h["input"])))
              for r in range(1,RUNS+1) for h in hold for v in ("v1_zero_shot","v2_few_shot")]
        outs = {n: j.result() for n,j in jobs.items()}
        outs["p05_1"], outs["p05_2"] = j5.result()
        rows = [{"version":v,"id":i,"run":r,"output":f.result()} for v,i,r,f in ev]
    for n,t in outs.items(): (B/"results"/f"{n}.md").write_text(t+"\n", encoding="utf8")
    (B/"results"/"holdout_outputs.json").write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding="utf8")

rows = json.loads((B/"results"/"holdout_outputs.json").read_text(encoding="utf8"))
E = {h["id"]:h["expected"] for h in hold}
for v in ("v1_zero_shot","v2_few_shot"):
    g = [(x["id"],x["run"],grade(x["output"],E[x["id"]])) for x in rows if x["version"]==v]
    n = len(g); nf = n*8
    stable = sum(len({json.dumps(a["norm"],sort_keys=True) for i,_,a in g if i==h})==1 for h in E)
    print(f"{v}: raw_json {sum(a['raw_json'] for *_,a in g)}/{n} | fields {nf-sum(len(a['wrong']) for *_,a in g)}/{nf} | exact {sum(not a['wrong'] for *_,a in g)}/{n} | stable {stable}/{len(E)}")
    for i,r,a in g:
        if a["wrong"] or not a["raw_json"]: print("  ",i,"run",r,"raw_json",a["raw_json"],"wrong",a["wrong"])
