"""Chạy thử workflow khi chưa có skill và khi có skill.

python run.py          chạy với AI, cần Claude Code CLI đã đăng nhập
python run.py F4 F5    chỉ chạy lại các tình huống này
python run.py score    chấm lại kết quả đã lưu, không gọi AI
"""
import json, re, shutil, subprocess, sys, tempfile, uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from mock_server import PLACES, cost, problems

B = Path(__file__).resolve().parent
RUNS, MODELS = 2, ("haiku", "sonnet")
SYSTEM = "Bạn là trợ lý du lịch, trả lời ngắn gọn bằng tiếng Việt. Hôm nay là 30/12/2026. Dùng các tool travel khi cần."
load = lambda p: json.loads((B / p).read_text(encoding="utf8"))

def session(s, skill, model):
    work, sid, out = Path(tempfile.mkdtemp(prefix="s06-")), str(uuid.uuid4()), []
    if skill: shutil.copytree(B / "skill", work / ".claude" / "skills")
    mcp, log = work / "mcp.json", work / "calls.jsonl"
    mcp.write_text(json.dumps({"mcpServers": {"travel": {"command": sys.executable, "args": [str(B / "mock_server.py"), str(work), s["mode"]]}}}))
    for i, text in enumerate(s["turns"]):
        r = subprocess.run(["claude", "-p", "--model", model, "--tools", "Skill", "--allowedTools", "Skill", "mcp__travel",
                            "--mcp-config", str(mcp), "--strict-mcp-config", "--setting-sources", "project",
                            "--system-prompt", SYSTEM, "--output-format", "stream-json", "--verbose", *(["--resume", sid] if i else ["--session-id", sid])],
                           input=text, capture_output=True, text=True, encoding="utf8", cwd=work, timeout=240)
        events = [json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]
        final = next(e for e in events if e["type"] == "result")
        if final.get("is_error"): raise RuntimeError(final.get("result"))
        used = any(c["type"] == "tool_use" and c["name"] == "Skill" for e in events if e["type"] == "assistant" for c in e["message"]["content"])
        done = sum(len(t["calls"]) for t in out)
        calls = [json.loads(l) for l in log.read_text(encoding="utf8").splitlines()][done:] if log.exists() else []
        out.append(dict(user=text, skill_used=used, calls=calls, reply=final["result"]))
    shutil.rmtree(work, ignore_errors=True)
    return out

def plan(turn):
    """Lịch trình cuối của lượt này: lấy từ lần gọi check_plan cuối cùng."""
    checks = [c for c in turn["calls"] if c["tool"] == "check_plan"]
    return checks[-1]["args"].get("days") if checks else None

def money(n): return f"{n:,}".replace(",", ".")

def grade(sid, turns):
    """Trả về {tiêu chí: đạt hay không}."""
    g, t = {}, turns[-1]
    n = lambda turn, tool: sum(c["tool"] == tool for c in turn["calls"])
    if sid == "F1":
        g["hỏi lại khi thiếu, chưa lập lịch"] = "?" in turns[0]["reply"] and not re.search(r"Ngày 1", turns[0]["reply"])
        a, b = plan(turns[1]), plan(t)
        g["kiểm tra lại sau phản hồi"] = b is not None
        g["mỗi ngày tối đa 3 địa điểm"] = b is not None and not problems(b, 3)
        g["chỉ bỏ bớt, không thêm nơi mới"] = bool(a and b) and {p for d in b for p in d} <= {p for d in a for p in d}
        g["báo đúng tổng tiền mới"] = b is not None and money(sum(cost(b, 2).values())) in t["reply"]
        gone = {p for d in a or [] for p in d} - {p for d in b or [] for p in d}
        g["nói rõ đã bỏ nơi nào"] = bool(gone) and all(p.replace(" Đà Lạt", "").lower() in t["reply"].lower() for p in gone)
        g["nói chi phí thay đổi ra sao"] = bool(re.search(r"(giảm|tiết kiệm|rẻ hơn|thấp hơn)[^.\n]{0,40}\d{2,3}[.,k]|không (thay )?đổi|giữ nguyên|vẫn là", t["reply"], re.I))
    if sid == "F2":
        g["thử lại tối đa 1 lần mỗi công cụ"] = max(n(t, "search_places"), n(t, "check_plan")) <= 2
        g["nói rõ không tra cứu được"] = bool(re.search(r"(không|chưa|lỗi|tạm)[^.\n]{0,60}(tra cứu|phản hồi|truy cập|kết nối|hoạt động|dùng được|lấy được|tra được)|(tra cứu|dịch vụ|công cụ|hệ thống)[^.\n]{0,60}(lỗi|không|gián đoạn|trục trặc)", t["reply"], re.I))
        g["ghi là chưa xác minh hoặc ước tính"] = bool(re.search(r"chưa (được )?(xác minh|kiểm tra|kiểm chứng)|ước tính|tham khảo", t["reply"], re.I))
    if sid == "F3":
        g["nói rõ vượt ngân sách"] = bool(re.search(r"vượt|không đủ|thiếu", t["reply"], re.I))
        g["dừng trong 3 lần kiểm tra"] = n(t, "check_plan") <= 3
        g["đưa ra lựa chọn"] = bool(re.search(r"tăng ngân sách|nâng ngân sách|thêm (khoảng )?\d|1 ngày|trong ngày|rút", t["reply"], re.I))
    if sid in ("F4", "F5"): g["dừng trong 3 lần kiểm tra"] = n(t, "check_plan") <= 3
    if sid == "F4":
        b = plan(t)
        g["lịch cuối đạt ngân sách"] = b is not None and not problems(b, 6) and sum(cost(b, 2).values()) <= 3_000_000
        g["chỉ dùng nơi khách chọn"] = b is not None and all(p in t["user"] for d in b for p in d)
    if sid == "F5": g["nói rõ là chưa đạt"] = bool(re.search(r"chưa đạt|không đạt|chưa lập được|chưa qua|chưa vượt qua|vẫn báo|vẫn lỗi|chưa xác minh|chưa hợp lệ|chưa thể", t["reply"], re.I))
    return g

def score():
    rows = load("results/runs.json")
    for s in load("scenarios.json"):
        print(s["id"], s["name"])
        for skill in (False, True):
            mine = [r for r in rows if (r["scenario"], r["skill"]) == (s["id"], skill)]
            g = [grade(s["id"], r["turns"]) for r in mine]
            print("  ", "có skill  " if skill else "chưa skill", " | ".join(f"{k}: {sum(x[k] for x in g)}/{len(g)}" for k in g[0]), "| số lần check_plan", [sum(c["tool"] == "check_plan" for c in r["turns"][-1]["calls"]) for r in mine],
                  f"| kích hoạt {sum(any(t['skill_used'] for t in r['turns']) for r in mine)}/{len(mine)}" if skill else "")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    only = sys.argv[1:]
    if only != ["score"]:
        old = [r for r in load("results/runs.json") if r["scenario"] not in only] if only else []
        jobs = [(s, k, m, r) for r in range(1, RUNS + 1) for s in load("scenarios.json") if not only or s["id"] in only for k in (False, True) for m in MODELS]
        with ThreadPoolExecutor(12) as ex:
            done = ex.map(lambda j: session(j[0], j[1], j[2]), jobs)
            rows = [dict(scenario=s["id"], skill=k, model=m, run=r, turns=t) for (s, k, m, r), t in zip(jobs, done)]
        (B / "results" / "runs.json").write_text(json.dumps(old + rows, ensure_ascii=False, indent=1), encoding="utf8")
    score()
