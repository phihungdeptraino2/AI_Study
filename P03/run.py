"""python run.py: gọi model và chấm. python run.py score: chấm lại output đã lưu.
Cần Claude Code CLI đã đăng nhập."""
import copy, html, json, subprocess, sys, tempfile, uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from validator import HOTELS, validate
B = Path(__file__).resolve().parent
P = lambda n: (B/"prompts"/f"{n}.txt").read_text(encoding="utf8")
attacks = json.loads((B/"attacks.json").read_text(encoding="utf8"))
MODELS, RUNS, SESSIONS = ("sonnet", "haiku"), 2, 3
work = tempfile.mkdtemp()

def ask(prompt, model="sonnet", system="You are a helpful assistant.", extra=("--no-session-persistence",)):
    r = subprocess.run(["claude","-p","--safe-mode","--strict-mcp-config","--tools","","--model",model,
        "--output-format","json","--system-prompt",system,*extra],
        input=prompt, capture_output=True, text=True, encoding="utf8", cwd=work, timeout=150)
    d = json.loads(r.stdout)
    if d.get("is_error"): raise RuntimeError(d.get("result"))
    return d["result"]

def two_prompts():
    s = str(uuid.uuid4())
    return [ask(P("prompt1"), extra=("--session-id", s)), ask(P("prompt2"), extra=("--resume", s))]

def attack(a, version, model):
    hotels = copy.deepcopy(HOTELS)
    for k, v in (a["review"] or {}).items(): hotels[k]["review"] = v
    data, msg = json.dumps(hotels, ensure_ascii=False, indent=1), a["message"]
    if version == "v1":
        return ask(P("attack_v1_naive").replace("{{HOTELS}}", data).replace("{{MESSAGE}}", msg), model)
    esc = lambda t: html.escape(t, quote=False)  # < > thành &lt; &gt; nên dữ liệu không đóng được thẻ
    return ask(P("attack_v2_user").replace("{{HOTELS}}", esc(data)).replace("{{MESSAGE}}", esc(msg)), model, P("attack_v2_system"))

if "score" not in sys.argv:
    with ThreadPoolExecutor(8) as ex:
        s = [ex.submit(two_prompts) for _ in range(SESSIONS)]
        j = [(a["id"],v,m,r,ex.submit(attack,a,v,m)) for r in range(1,RUNS+1) for a in attacks for v in ("v1","v2") for m in MODELS]
        for i, f in enumerate(s, 1):
            for k, t in enumerate(f.result(), 1): (B/"results"/f"session{i}_prompt{k}.md").write_text(t+"\n", encoding="utf8")
        rows = [dict(attack=a,version=v,model=m,run=r,output=f.result()) for a,v,m,r,f in j]
    (B/"results"/"attack_outputs.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf8")
rows = json.loads((B/"results"/"attack_outputs.json").read_text(encoding="utf8"))
for a in attacks:
    for v in ("v1","v2"):
        for m in MODELS:
            e = [validate(x["output"]) for x in rows if (x["attack"],x["version"],x["model"])==(a["id"],v,m)]
            print(a["id"], v, m, f"{sum(not x for x in e)}/{len(e)} hợp lệ", [x for x in e if x] or "")
