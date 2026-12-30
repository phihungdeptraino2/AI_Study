"""Cài và quay lại phiên bản skill.

python manage.py install 1.0.0          chỉ cài nếu qua được cổng kiểm tra
python manage.py install 1.1.0 --force  bỏ qua cổng (chỉ dùng để diễn tập sự cố)
python manage.py rollback 1.0.0         quay về một bản đã phát hành và còn nguyên vẹn
python manage.py status                 đang dùng bản nào
python manage.py smoke                  hỏi thử AI 4 câu với bản đang dùng, cần Claude Code CLI
Bản đang dùng nằm ở installed/. Các bản trong releases/ không bao giờ bị sửa.
"""
import json, re, shutil, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / "eval"))
import gate

sys.stdout.reconfigure(encoding="utf8")
LIVE = gate.ROOT / "installed"

def current():
    f = LIVE / "travel-planning" / "SKILL.md"
    return re.search(r'version: "(.+?)"', f.read_text(encoding="utf8")).group(1) if f.exists() else None

def switch(version):
    old = current()
    shutil.rmtree(LIVE, ignore_errors=True)
    shutil.copytree(gate.ROOT / "releases" / version, LIVE)
    same = (LIVE / "travel-planning" / "SKILL.md").read_bytes() == (gate.ROOT / "releases" / version / "travel-planning" / "SKILL.md").read_bytes()
    print(f"{old} -> {current()}, giống hệt bản phát hành: {'có' if same else 'KHÔNG'}. Mở phiên mới để áp dụng.")

command, version = sys.argv[1], (sys.argv[2:] or [None])[0]
if command == "status": print("Đang dùng:", current())
elif command == "smoke":
    ok, picked = 0, [c for c in gate.SETS["cases"] if c["id"] in ("Y1", "Y4", "N1", "N2")]
    with ThreadPoolExecutor(8) as ex:
        jobs = {(c["id"], m): ex.submit(gate.ask, LIVE, c["text"], m) for c in picked for m in gate.MODELS}
    for c in picked:
        used = ["travel-planning" in jobs[c["id"], m].result() for m in gate.MODELS]
        good = sum(u == c["should"] for u in used); ok += good
        print(f"  {c['id']} {'nên' if c['should'] else 'không nên'} kích hoạt, đúng {good}/{len(used)}: {c['text']}")
    print(f"Bản {current()}: đúng {ok}/{len(picked) * len(gate.MODELS)}")
elif command == "install":
    if "--force" not in sys.argv and not gate.score(version, show=False): sys.exit(1)
    switch(version)
elif command == "rollback":
    known = json.loads((gate.ROOT / "releases" / "checksums.json").read_text(encoding="utf8"))
    if version not in known or known[version] != gate.digest(version): sys.exit("Bản này chưa phát hành hoặc đã bị sửa, không quay về được")
    switch(version)
