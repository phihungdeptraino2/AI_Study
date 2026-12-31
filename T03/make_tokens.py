"""Tạo token thử cho từng vai trò: python make_tokens.py

Token nằm trong .secrets/ (git bỏ qua). Server chỉ giữ mã băm, nên lộ tokens.json cũng không lộ token.
Chạy lại lệnh này thì mọi token cũ mất hiệu lực.
"""
import hashlib
import json
import secrets
import sys
from pathlib import Path

ROOT = Path(__file__).parent


def make_tokens(root: Path = ROOT) -> dict[str, str]:
    folder = root / ".secrets"
    folder.mkdir(exist_ok=True)
    roles = json.loads((root / "policy.json").read_text(encoding="utf8"))["roles"]
    tokens = {role: "issk_" + secrets.token_urlsafe(24) for role in roles}
    for role, token in tokens.items():
        (folder / f"{role}.txt").write_text(token, encoding="utf8")
    hashes = {hashlib.sha256(t.encode()).hexdigest(): role for role, t in tokens.items()}
    (folder / "tokens.json").write_text(json.dumps(hashes, indent=2), encoding="utf8")
    return tokens


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    print("Đã tạo token cho:", ", ".join(make_tokens()), "(xem trong .secrets/, đừng đẩy lên Git)")
