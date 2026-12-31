"""Bắt đầu hoặc chạy tiếp việc refactor: python run.py [thư mục làm việc] [--api]

Thư mục mặc định là run/. Đã có state.json trong đó thì chạy tiếp, chưa có thì bắt đầu mới.
"""
import json
import sys
from pathlib import Path

from planner import Job, StateError
from models import ApiModel, ClaudeCodeModel

ROOT = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf8", line_buffering=True)
folders = [a for a in sys.argv[1:] if not a.startswith("--")]
kind = ApiModel if "--api" in sys.argv else ClaudeCodeModel
job = Job(Path(folders[0]) if folders else ROOT / "run", lambda tools, system: kind(tools, system=system))
try:
    status = job.run(ROOT / "project", json.loads((ROOT / "goal.json").read_text(encoding="utf8")))
except StateError as e:
    sys.exit(f"KHÔNG CHẠY ĐƯỢC: {e}")
sys.exit(0 if status == "done" else 1)
