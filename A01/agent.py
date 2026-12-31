"""Vòng lặp agent có giới hạn.

Model chỉ đề nghị. Vòng lặp này quyết định: còn được chạy tiếp không, tool nào được chạy, và khi nào thì xong.
"""
import json
import time
from collections import Counter
from dataclasses import dataclass, field
from typing import Callable


@dataclass
class Limits:
    max_turns: int = 25            # số lần gọi model
    budget_tokens: int = 200_000   # tổng token vào và ra của cả lần chạy
    deadline_s: float = 15 * 60    # tổng thời gian
    repeat_limit: int = 3          # cùng một lời gọi, khi file chưa đổi: tới lần thứ 3 thì dừng
    max_tool_retries: int = 2      # một tool được lỗi rồi thử lại tối đa 2 lần liên tiếp
    max_gate_retries: int = 2      # báo xong nhưng test chưa xanh: được làm tiếp tối đa 2 lần
    max_output_tokens: int = 8_000  # giới hạn cho một câu trả lời, được tăng gấp đôi đúng 1 lần


@dataclass
class Result:
    status: str   # done: xong, đã kiểm chứng | partial: dừng giữa chừng | escalated: cần người xem
    reason: str   # mã lý do dừng, luôn có
    detail: str
    turns: int = 0
    tokens: int = 0
    seconds: float = 0
    stop_reasons: list[str] = field(default_factory=list)
    text: str = ""


class Stop(Exception):
    """Dừng vòng lặp, luôn kèm trạng thái và lý do."""

    def __init__(self, status: str, reason: str, detail: str):
        self.status, self.reason, self.detail = status, reason, detail


def run_agent(task: str, model, tools, gate: Callable[[float], tuple[bool, str]], limits: Limits = Limits(),
              log: Callable[[str], None] = print, clock: Callable[[], float] = time.monotonic) -> Result:
    """model.call(messages, max_tokens, timeout) trả về dict giống phản hồi của Claude Messages API.

    tools.run(name, args, timeout) trả về (kết quả, có lỗi không). gate(timeout) trả về (đạt không, giải thích).
    """
    start = clock()
    messages: list[dict] = [{"role": "user", "content": task}]
    calls, tool_errors, retries = Counter(), Counter(), Counter()
    max_tokens = limits.max_output_tokens
    gate_state = None  # trạng thái file ở lần kiểm tra chưa đạt gần nhất
    out = Result("", "", "")

    def left() -> float:
        return limits.deadline_s - (clock() - start)

    def check_limits() -> None:
        if out.turns >= limits.max_turns:
            raise Stop("partial", "max_turns", f"đã dùng hết {limits.max_turns} lượt")
        if out.tokens >= limits.budget_tokens:
            raise Stop("partial", "budget_tokens", f"đã dùng {out.tokens} token, giới hạn {limits.budget_tokens}")
        check_deadline()

    def check_deadline() -> None:
        if left() <= 0:
            raise Stop("partial", "deadline", f"đã chạy {clock() - start:.0f} giây, giới hạn {limits.deadline_s:g} giây")

    def retry_once(why: str) -> None:
        retries[why] += 1
        if retries[why] > 1:
            raise Stop("partial", why, f"{why} lặp lại sau khi đã thử lại 1 lần")

    def run_tools(blocks: list[dict]) -> list[dict]:
        results = []
        for b in blocks:
            name, args = b["name"], b["input"]
            # Trạng thái file nằm trong khóa: chạy lại test sau khi sửa code thì không bị tính là lặp
            key = json.dumps([name, args, tools.state()], sort_keys=True)
            calls[key] += 1
            if calls[key] >= limits.repeat_limit:
                raise Stop("partial", "loop_detected", f"gọi {name} giống hệt nhau lần thứ {calls[key]} mà file không đổi")
            check_deadline()
            text, is_error = tools.run(name, args, left())
            log(f"  tool  {name} {short(args)} -> {'LỖI ' if is_error else ''}{short(text)}")
            tool_errors[name] = tool_errors[name] + 1 if is_error else 0
            if tool_errors[name] > limits.max_tool_retries:
                raise Stop("partial", "tool_failing", f"{name} lỗi {tool_errors[name]} lần liên tiếp: {short(text)}")
            results.append({"type": "tool_result", "tool_use_id": b["id"], "content": text, "is_error": is_error})
        return results

    log(f"BẮT ĐẦU giới hạn: {limits.max_turns} lượt, {limits.budget_tokens} token, {limits.deadline_s:g} giây")
    try:
        while True:
            check_limits()
            out.turns += 1
            try:
                reply = model.call(messages, max_tokens, left())
            except TimeoutError:
                raise Stop("partial", "deadline", "hết giờ khi đang chờ model trả lời")
            except Exception as e:  # lỗi mạng, hết hạn mức, sai khóa... sau khi SDK đã tự thử lại
                raise Stop("escalated", "model_error", f"{type(e).__name__}: {short(str(e))}")
            u, stop, content = reply["usage"], reply["stop_reason"], reply["content"]
            out.tokens += sum(u.get(k) or 0 for k in ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
            out.stop_reasons.append(str(stop))
            log(f"LƯỢT {out.turns}: stop_reason={stop}, đã dùng {out.tokens} token, {clock() - start:.1f} giây")
            text = " ".join(b["text"] for b in content if b["type"] == "text")
            if text:
                log(f"  model {short(text)}")

            if stop == "tool_use":
                blocks = [b for b in content if b["type"] == "tool_use"]
                if not blocks:
                    raise Stop("escalated", "bad_response", "stop_reason là tool_use nhưng không có lời gọi tool")
                messages += [{"role": "assistant", "content": content}, {"role": "user", "content": run_tools(blocks)}]

            elif stop == "end_turn":
                # Model nói xong chưa có nghĩa là xong: tự kiểm tra lại
                out.text = text
                check_deadline()
                ok, why = gate(left())
                log(f"  cổng kiểm tra: {'ĐẠT' if ok else 'CHƯA ĐẠT'} - {short(why)}")
                if ok:
                    raise Stop("done", "gate_passed", why)
                retries["gate"] += 1
                if tools.state() == gate_state:
                    raise Stop("escalated", "gate_failed", f"model báo xong lần nữa mà không sửa gì thêm, kiểm tra vẫn chưa đạt: {short(why)}")
                gate_state = tools.state()
                if retries["gate"] > limits.max_gate_retries:
                    raise Stop("escalated", "gate_failed", f"model báo xong {retries['gate']} lần nhưng kiểm tra vẫn chưa đạt: {short(why)}")
                if content:
                    messages.append({"role": "assistant", "content": content})
                messages.append({"role": "user", "content": f"Chưa xong, kiểm tra tự động báo:\n{why}\nNếu không thể sửa được thì nói rõ vì sao."})

            elif stop == "max_tokens":
                # Câu trả lời bị cắt: bỏ đi, không chạy tool trong đó, hỏi lại với giới hạn gấp đôi
                retry_once("max_tokens")
                max_tokens *= 2
                log(f"  câu trả lời bị cắt, bỏ đi và hỏi lại với max_tokens={max_tokens}")

            elif stop == "schema_enforcement_failed":
                retry_once("schema_enforcement_failed")
                log("  câu trả lời sai schema, bỏ đi và hỏi lại")

            elif stop == "pause_turn":
                # Tool phía server còn dang dở: gửi lại nguyên văn để model làm tiếp. Vẫn tính vào số lượt
                messages.append({"role": "assistant", "content": content})

            elif stop == "refusal":
                info = reply.get("stop_details") or {}
                raise Stop("escalated", "refusal", f"model từ chối (nhóm: {info.get('category')}). Không tự hỏi lại, cần người xem")

            elif stop == "model_context_window_exceeded":
                raise Stop("partial", "context_full", "hội thoại đã đầy bộ nhớ của model")

            elif stop == "stop_sequence":
                raise Stop("escalated", "stop_sequence", f"gặp chuỗi dừng {reply.get('stop_sequence')!r} dù vòng lặp này không cài chuỗi nào")

            else:
                raise Stop("escalated", "unknown_stop_reason", f"stop_reason lạ: {stop!r}")
    except Stop as s:
        out.status, out.reason, out.detail = s.status, s.reason, s.detail
    out.seconds = round(clock() - start, 1)
    log(f"DỪNG status={out.status} reason={out.reason}: {short(out.detail, 300)}")
    log(f"  tổng: {out.turns} lượt, {out.tokens} token, {out.seconds} giây")
    return out


def short(value, limit: int = 160) -> str:
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    text = " ".join(text.split())
    return text if len(text) <= limit else text[:limit] + "..."
