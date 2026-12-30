"""Đo xem agent có chọn đúng skill không.

python run.py v1 cases       chạy bộ câu dùng để sửa mô tả
python run.py v2 holdout     chạy bộ câu giữ riêng để kiểm tra lần cuối
python run.py v3 repeat      chạy lặp 3 câu quan trọng, mỗi model 5 lần
python run.py score          chấm lại kết quả đã lưu, không gọi AI
Cần Claude Code CLI đã đăng nhập. Agent chỉ được dùng công cụ Skill.
"""
import json, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

B = Path(__file__).resolve().parent
MODELS, RUNS = ("haiku", "sonnet"), dict(cases=2, holdout=2, repeat=5)
load = lambda p: json.loads((B / p).read_text(encoding="utf8"))

def ask(version, text, model):
    """Mỗi câu chạy trong một phiên mới, thư mục tạm mới. Trả về các skill đã được gọi."""
    with tempfile.TemporaryDirectory(prefix="s04-", ignore_cleanup_errors=True) as work:
        skills = Path(work) / ".claude" / "skills"
        for folder in (version, "neighbor"): shutil.copytree(B / "skills" / folder, skills, dirs_exist_ok=True)
        r = subprocess.run(["claude", "-p", "--model", model, "--tools", "Skill", "--allowedTools", "Skill", "--strict-mcp-config",
                            "--setting-sources", "project", "--no-session-persistence", "--max-turns", "2",
                            "--system-prompt", "Bạn là trợ lý, trả lời ngắn gọn bằng tiếng Việt.",
                            "--output-format", "stream-json", "--verbose"],
                           input=text, capture_output=True, text=True, encoding="utf8", cwd=work, timeout=120)
    events = [json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]
    listed = next(e for e in events if e.get("subtype") == "init").get("skills", [])
    assert {"travel-planning", "travel-booking"} <= set(listed), listed
    final = next(e for e in events if e["type"] == "result")
    if final.get("is_error") and final.get("subtype") != "error_max_turns": raise RuntimeError(final)
    return [c["input"].get("skill") for e in events if e["type"] == "assistant" for c in e["message"]["content"]
            if c["type"] == "tool_use" and c["name"] == "Skill"]

def run(version, name):
    jobs = [(c, m, r) for r in range(1, RUNS[name] + 1) for c in load(f"{name}.json") for m in MODELS]
    with ThreadPoolExecutor(10) as ex:
        used = ex.map(lambda j: ask(version, j[0]["text"], j[1]), jobs)
        rows = [dict(id=c["id"], model=m, run=r, skills=u) for (c, m, r), u in zip(jobs, used)]
    (B / "results" / f"{name}_{version}.json").write_text("[\n " + ",\n ".join(json.dumps(x) for x in rows) + "\n]\n", encoding="utf8")

def score():
    for name in RUNS:
        for f in sorted((B / "results").glob(f"{name}_v*.json")):
            rows, total = json.loads(f.read_text(encoding="utf8")), [0, 0]
            print("==", f.stem)
            for c in load(f"{name}.json"):
                mine = [r for r in rows if r["id"] == c["id"]]
                hit = sum("travel-planning" in r["skills"] for r in mine)
                other = sum("travel-booking" in r["skills"] for r in mine)
                if c["should"] is None: mark = "mơ hồ "
                else:
                    good = hit if c["should"] else len(mine) - hit
                    total[0] += good; total[1] += len(mine)
                    mark = f"{good}/{len(mine)} đúng"
                print(f"  {c['id']:4}{mark} | planning {hit}, booking {other} |", {True: "nên", False: "không", None: "?"}[c["should"]], "|", c["text"],
                      [r["model"] for r in mine if c["should"] is not None and ("travel-planning" in r["skills"]) != c["should"]] or "")
            print("  Tổng", f"{total[0]}/{total[1]}")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    score() if sys.argv[1] == "score" else run(*sys.argv[1:3])
