"""Cổng kiểm tra trước khi phát hành một phiên bản skill.

python eval/gate.py run 1.1.0      chạy với AI rồi chấm, cần Claude Code CLI đã đăng nhập
python eval/gate.py score 1.1.0    chấm lại kết quả đã lưu, không gọi AI
Thêm một phiên bản ở cuối để chọn bản làm mốc so sánh; mặc định là bản trong releases/STABLE.
Phải đạt cả hai bộ câu: cases.json và new_cases.json (viết sau, không dùng để sửa mô tả).
Thoát với mã 1 nếu không được phát hành.
"""
import hashlib, json, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SETS = {n: json.loads((ROOT / "eval" / f"{n}.json").read_text(encoding="utf8")) for n in ("cases", "new_cases")}
MODELS, RUNS = ("haiku", "sonnet"), 2
MIN_RECALL, MAX_WRONG = 0.90, 0.05  # kích hoạt đúng ít nhất 90%, kích hoạt nhầm tối đa 5%
MAX_DROP = 2  # không câu nào được kém bản đang dùng (releases/STABLE) từ 2 lượt trở lên

def ask(source, text, model):
    with tempfile.TemporaryDirectory(prefix="s07-", ignore_cleanup_errors=True) as work:
        skills = Path(work) / ".claude" / "skills"
        shutil.copytree(source, skills)
        shutil.copytree(ROOT / "eval" / "neighbor", skills, dirs_exist_ok=True)
        r = subprocess.run(["claude", "-p", "--model", model, "--tools", "Skill", "--allowedTools", "Skill", "--strict-mcp-config",
                            "--setting-sources", "project", "--no-session-persistence", "--max-turns", "2",
                            "--system-prompt", "Bạn là trợ lý, trả lời ngắn gọn bằng tiếng Việt.", "--output-format", "stream-json", "--verbose"],
                           input=text, capture_output=True, text=True, encoding="utf8", cwd=work, timeout=120)
    events = [json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]
    assert "travel-planning" in next(e for e in events if e.get("subtype") == "init")["skills"]
    final = next(e for e in events if e["type"] == "result")
    if final.get("is_error") and final.get("subtype") != "error_max_turns": raise RuntimeError(final)
    return [c["input"].get("skill") for e in events if e["type"] == "assistant" for c in e["message"]["content"] if c["type"] == "tool_use" and c["name"] == "Skill"]

def run(version, name):
    jobs = [(c, m, r) for r in range(1, RUNS + 1) for c in SETS[name] for m in MODELS]
    with ThreadPoolExecutor(10) as ex:
        rows = [dict(id=c["id"], model=m, run=r, skills=u) for (c, m, r), u in zip(jobs, ex.map(lambda j: ask(ROOT / "releases" / version, j[0]["text"], j[1]), jobs))]
    (ROOT / "results" / f"{name}_{version}.json").write_text("[\n " + ",\n ".join(map(json.dumps, rows)) + "\n]\n", encoding="utf8")

def problems(version):
    """Kiểm tra hồ sơ phát hành, không cần AI."""
    s, e = (ROOT / "releases" / version / "travel-planning" / "SKILL.md").read_text(encoding="utf8"), []
    if f'version: "{version}"' not in s: e.append("số phiên bản trong SKILL.md không khớp")
    if not re.search(r"owner: \S+", s): e.append("chưa có người phụ trách")
    if f"## [{version}]" not in (ROOT / "CHANGELOG.md").read_text(encoding="utf8"): e.append("chưa ghi changelog")
    known = json.loads((ROOT / "releases" / "checksums.json").read_text(encoding="utf8"))
    if version in known and known[version] != digest(version): e.append("bản đã phát hành bị sửa đè")
    return e

def digest(version):
    text = (ROOT / "releases" / version / "travel-planning" / "SKILL.md").read_text(encoding="utf8")
    return hashlib.sha256(text.encode()).hexdigest()

def hits(name, version):
    """Số lượt đúng của từng câu."""
    rows = json.loads((ROOT / "results" / f"{name}_{version}.json").read_text(encoding="utf8"))
    return {c["id"]: sum(("travel-planning" in r["skills"]) == c["should"] for r in rows if r["id"] == c["id"]) for c in SETS[name]}

def score(version, base=None, show=True):
    e, stable = problems(version), base or (ROOT / "releases" / "STABLE").read_text(encoding="utf8").strip()
    for name, cases in SETS.items():
        f = ROOT / "results" / f"{name}_{version}.json"
        if not f.exists(): e.append(f"chưa thử bộ {name}"); continue
        rows, total = json.loads(f.read_text(encoding="utf8")), {True: [0, 0], False: [0, 0]}
        for c in cases:
            hit = ["travel-planning" in r["skills"] for r in rows if r["id"] == c["id"]]
            total[c["should"]][0] += sum(hit); total[c["should"]][1] += len(hit)
            if show: print(f"  {c['id']:4}kích hoạt {sum(hit)}/{len(hit)} ({'nên' if c['should'] else 'không nên'}) {c['text']}")
        (a, b), (x, y) = total[True], total[False]
        print(f"{version} {name}: kích hoạt đúng {a}/{b}, kích hoạt nhầm {x}/{y}")
        new, base = hits(name, version), hits(name, stable)
        worse = [f"{i} {base[i]}→{new[i]}" for i in new if base[i] - new[i] >= MAX_DROP]
        if worse: e.append(f"{name}: kém bản {stable} ở câu " + ", ".join(worse))
        if a / b < MIN_RECALL: e.append(f"{name}: bỏ sót quá nhiều")
        if x / y > MAX_WRONG: e.append(f"{name}: kích hoạt nhầm quá nhiều")
    print("KHÔNG ĐƯỢC PHÁT HÀNH: " + "; ".join(e) if e else "ĐƯỢC PHÁT HÀNH")
    return not e

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    if sys.argv[1] == "run":
        for name in SETS: run(sys.argv[2], name)
    sys.exit(not score(*sys.argv[2:4]))
