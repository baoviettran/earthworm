"""Rewrite Chinese UI text in source files to Vietnamese, one file per `claude -p` call.

Usage: python3 -I scripts/vi/translate_ui.py <repo_root> <lines_file> [workers]
<lines_file> holds grep -n output (path:line:text) with paths relative to repo_root;
only those lines are rewritten. Lines whose code skeleton changes are reported for review.
"""
import collections
import concurrent.futures as cf
import json
import pathlib
import re
import subprocess
import sys

SYSTEM = """Bạn Việt hoá giao diện một web app luyện gõ câu tiếng Anh (Vue/Nuxt + NestJS) cho người Việt.
Bạn nhận toàn bộ một file mã nguồn và danh sách dòng (số dòng + nội dung) có chữ tiếng Trung.
Với mỗi dòng, trả về dòng đó viết lại: chỉ thay phần chữ tiếng Trung (kể cả dấu câu toàn chiều như ，。！？：；“”（）) bằng tiếng Việt tự nhiên, ngắn gọn, giọng thân thiện.

Bắt buộc:
- Giữ nguyên tuyệt đối mọi phần mã: thụt lề, tên biến, thuộc tính, thẻ, ${...}, {{ ... }}, dấu nháy, ngoặc, dấu chấm phẩy.
- Đổi dấu câu toàn chiều sang dấu câu thường (, . ! ? : ;) với khoảng trắng phù hợp; không thêm/bớt dấu nháy hay ngoặc của mã.
- Được đổi trật tự từ quanh ${...} hoặc {{ ... }} cho đúng ngữ pháp tiếng Việt, nhưng biểu thức bên trong giữ nguyên.
- Thuật ngữ: 课程包 = gói bài học, 课程/课 = bài học, 关卡 = bài, 会员 = thành viên, 创始会员 = thành viên sáng lập, 登录 = đăng nhập, 注册 = đăng ký, 退出登录 = đăng xuất, 快捷键 = phím tắt, 设置 = cài đặt, 掌握 = đã thuộc, 复习 = ôn tập, 听写 = nghe chép, 中译英 = dịch Việt–Anh, 中文/汉语 (khi nói về nghĩa câu) = tiếng Việt, 音标 = phiên âm, 发音 = phát âm, 学习 = học, 排行榜 = bảng xếp hạng.
- Chữ "Earthworm" giữ nguyên. Chú thích nằm cùng dòng với mã cũng dịch sang tiếng Việt.

Trả về JSON đúng schema, mỗi dòng đầu vào đúng một mục, "text" là toàn bộ dòng mới (không có ký tự xuống dòng)."""

SCHEMA = json.dumps({
    "type": "object",
    "properties": {"lines": {"type": "array", "items": {
        "type": "object",
        "properties": {"line": {"type": "integer"}, "text": {"type": "string"}},
        "required": ["line", "text"]}}},
    "required": ["lines"]})

CJK = re.compile(r"[　-〿一-鿿＀-￯“”‘’]")
GUARD = "\"'`{}<>()$[]=;"


def skeleton(s):
    return collections.Counter(ch for ch in s if ch in GUARD)


def translate_file(root, rel, linenos):
    path = root / rel
    src = path.read_text().split("\n")
    numbered = "\n".join(f"{i}\t{l}" for i, l in enumerate(src, 1))
    wanted = "\n".join(json.dumps({"line": n, "text": src[n - 1]}, ensure_ascii=False) for n in linenos)
    prompt = f"FILE: {rel}\n<<<FILE\n{numbered}\nFILE>>>\n\nCác dòng cần Việt hoá:\n{wanted}"
    cmd = ["claude", "-p", "--model", "opus", "--tools", "", "--strict-mcp-config",
           "--no-session-persistence", "--setting-sources", "", "--output-format", "json",
           "--system-prompt", SYSTEM, "--json-schema", SCHEMA]
    out = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=900)
    if out.returncode != 0:
        raise RuntimeError(out.stderr[-400:] or out.stdout[-400:])
    res = json.loads(out.stdout)
    data = res.get("structured_output") or json.loads(res["result"])
    got = {it["line"]: it["text"] for it in data["lines"]}
    problems = []
    for n in linenos:
        new = got.get(n)
        if new is None or "\n" in new:
            problems.append(f"{rel}:{n} missing")
            continue
        old = src[n - 1]
        if CJK.search(new):
            problems.append(f"{rel}:{n} still has CJK")
        if skeleton(old) != skeleton(new):
            problems.append(f"{rel}:{n} code skeleton changed\n    old: {old.strip()}\n    new: {new.strip()}")
        src[n - 1] = new
    path.write_text("\n".join(src))
    return problems, res.get("total_cost_usd") or 0


def main():
    root, lines_file = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    by_file = collections.defaultdict(list)
    for raw in lines_file.read_text().splitlines():
        rel, n, _ = raw.split(":", 2)
        by_file[rel].append(int(n))

    def run(item):
        rel, ns = item
        err = ""
        for _ in range(2):
            try:
                return rel, *translate_file(root, rel, sorted(set(ns)))
            except Exception as e:
                err = str(e)
        return rel, [f"{rel} FAILED: {err}"], 0

    total = 0
    with cf.ThreadPoolExecutor(workers) as ex:
        for rel, problems, cost in ex.map(run, by_file.items()):
            total += cost
            print(f"done {rel}" + "".join("\n  ! " + p for p in problems), flush=True)
    print(f"cost ${total:.2f}", flush=True)


if __name__ == "__main__":
    main()
