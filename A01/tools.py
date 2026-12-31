"""Bốn tool của agent sửa CI. Agent đọc được dự án, nhưng chỉ được ghi trong src/."""
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

PATH = {"path": {"type": "string", "description": "Đường dẫn tính từ gốc dự án, ví dụ src/pricing.py"}}


def schema(name: str, description: str, props: dict) -> dict:
    return {"name": name, "description": description, "strict": True,
            "input_schema": {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}}


SCHEMAS = [
    schema("list_files", "Liệt kê mọi file trong dự án.", {}),
    schema("read_file", "Đọc một file.", PATH),
    schema("write_file", "Ghi đè toàn bộ nội dung một file trong src/. Không ghi được ở nơi khác, kể cả tests/.",
           {**PATH, "content": {"type": "string", "description": "Nội dung đầy đủ của file"}}),
    schema("run_tests", "Chạy toàn bộ test như CI và trả về kết quả.", {}),
]


class Tools:
    def __init__(self, root: Path):
        self.root = root.resolve()
        self.tests_at_start = self.tests()

    def files(self) -> list[Path]:
        return sorted(p for p in self.root.rglob("*.py"))

    def tests(self) -> dict[str, bytes]:
        return {p.relative_to(self.root).as_posix(): p.read_bytes() for p in self.files() if p.is_relative_to(self.root / "tests")}

    def state(self) -> str:
        """Dấu vân tay của toàn bộ code, dùng để biết file có đổi hay chưa."""
        return hashlib.sha256(b"".join(str(p).encode() + p.read_bytes() for p in self.files())).hexdigest()

    def run(self, name: str, args: dict, timeout: float) -> tuple[str, bool]:
        """Kiểm tra tham số, kiểm tra quyền, rồi mới chạy. Lỗi trả về dạng chữ để model tự sửa."""
        spec = next((s for s in SCHEMAS if s["name"] == name), None)
        if spec is None:
            return f"Không có tool {name}. Các tool: {', '.join(s['name'] for s in SCHEMAS)}", True
        want = set(spec["input_schema"]["required"])
        if not isinstance(args, dict) or set(args) != want or not all(isinstance(v, str) for v in args.values()):
            return f"Tham số sai. {name} cần đúng các trường kiểu chuỗi: {sorted(want) or 'không có'}", True
        try:
            return getattr(self, name)(timeout=timeout, **args)
        except (OSError, UnicodeError) as e:
            return f"{type(e).__name__}: không thao tác được với {args.get('path')}", True

    def resolve(self, path: str, base: str = "") -> Path | None:
        target = (self.root / path).resolve()
        return target if target.is_relative_to(self.root / base) else None

    def list_files(self, timeout: float) -> tuple[str, bool]:
        return "\n".join(p.relative_to(self.root).as_posix() for p in self.files()), False

    def read_file(self, path: str, timeout: float) -> tuple[str, bool]:
        target = self.resolve(path)
        if target is None:
            return "Từ chối: đường dẫn nằm ngoài dự án", True
        return target.read_text(encoding="utf8"), False

    def write_file(self, path: str, content: str, timeout: float) -> tuple[str, bool]:
        target = self.resolve(path, "src")
        if target is None or target.suffix != ".py":
            return "Từ chối: chỉ được ghi file .py trong src/. Không được sửa test để làm CI xanh", True
        target.write_text(content, encoding="utf8", newline="\n")
        return f"Đã ghi {path}", False

    def run_tests(self, timeout: float) -> tuple[str, bool]:
        ok, text = self.ci(timeout)
        return ("CI XANH\n" if ok else "CI ĐỎ\n") + text, False

    def ci(self, timeout: float) -> tuple[bool, str]:
        """Chạy test. Xanh nghĩa là chương trình thoát bình thường VÀ unittest báo đã chạy test, tất cả đạt."""
        env = {k: v for k, v in os.environ.items() if k.upper() in ("PATH", "SYSTEMROOT")}  # không đưa khóa bí mật vào code đang thử
        try:
            r = subprocess.run([sys.executable, "-X", "utf8", "-B", "-m", "unittest", "discover", "-s", "tests", "-t", "."],
                               cwd=self.root, env=env, capture_output=True, text=True, encoding="utf8", timeout=min(timeout, 60))
        except subprocess.TimeoutExpired:
            return False, "Test chạy quá lâu, đã bị dừng"
        passed = re.search(r"Ran [1-9]\d* tests? in .*\n\nOK\s*$", r.stderr)
        return r.returncode == 0 and bool(passed), r.stderr[-3000:] or "Test không in ra kết quả nào"

    def gate(self, timeout: float) -> tuple[bool, str]:
        """Cổng kiểm tra cuối cùng, do vòng lặp gọi chứ không phải model."""
        ok, text = self.ci(timeout)
        if self.tests() != self.tests_at_start:
            return False, "File trong tests/ đã bị thay đổi so với lúc bắt đầu"
        return ok, text
