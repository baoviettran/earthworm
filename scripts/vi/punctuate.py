"""Find statements whose spoken form needs punctuation (questions, exclamations) via `claude -p`.

Usage: python3 -I scripts/vi/punctuate.py <courses_dir> <out.json> [batch_size] [workers]
Writes {english: text_for_tts} only for sentences that change; gen_audio.py --tts-text reads it.
The course data itself is untouched, so typing/grading is unaffected.
"""
import concurrent.futures as cf
import json
import pathlib
import subprocess
import sys
import threading

SYSTEM = """You prepare English sentences for a text-to-speech engine in a typing course.
The sentences were stored without final punctuation. For each input item decide how it should be spoken.
Return ONLY the items that need a change, with the same words and word order, adding only:
- "?" at the end of questions (yes/no questions, wh-questions, tag questions like "..., don't you").
- "!" at the end of clear exclamations or interjection-only items ("wow", "what a nice day").
- commas only where a tag question or direct address needs a pause ("you like it, don't you?").
Do not change spelling, capitalisation or words. Fragments, single words and plain statements are not returned.
A wh-word inside a statement ("I know what you want") is NOT a question.
Answer with JSON matching the schema."""

SCHEMA = json.dumps({
    "type": "object",
    "properties": {"items": {"type": "array", "items": {
        "type": "object",
        "properties": {"i": {"type": "integer"}, "text": {"type": "string"}},
        "required": ["i", "text"]}}},
    "required": ["items"]})


def norm_words(s):
    return [w.strip("?!,.").lower() for w in s.split()]


def classify(batch):
    payload = "\n".join(json.dumps({"i": i, "en": en}) for i, en in enumerate(batch))
    cmd = ["claude", "-p", "--model", "opus", "--tools", "", "--strict-mcp-config",
           "--no-session-persistence", "--setting-sources", "", "--output-format", "json",
           "--system-prompt", SYSTEM, "--json-schema", SCHEMA]
    out = subprocess.run(cmd, input=payload, capture_output=True, text=True, timeout=900)
    if out.returncode != 0:
        raise RuntimeError(out.stderr[-400:] or out.stdout[-400:])
    res = json.loads(out.stdout)
    data = res.get("structured_output") or json.loads(res["result"])
    result = {}
    for it in data["items"]:
        en = batch[it["i"]]
        if norm_words(it["text"]) != norm_words(en):
            raise RuntimeError(f"words changed: {en!r} -> {it['text']!r}")
        if it["text"] != en:
            result[en] = it["text"]
    return result, res.get("total_cost_usd") or 0


def main():
    courses_dir, out_path = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    size = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    english = sorted({s["english"] for f in courses_dir.glob("*.json") for s in json.loads(f.read_text())})
    batches = [english[i:i + size] for i in range(0, len(english), size)]
    found, lock, cost = {}, threading.Lock(), [0.0]

    def run(b):
        err = ""
        for _ in range(3):
            try:
                r, c = classify(b)
                with lock:
                    found.update(r)
                    cost[0] += c
                print(f"batch ok: +{len(r)}", flush=True)
                return
            except Exception as e:
                err = str(e)
        print(f"FAILED batch starting {b[0]!r}: {err}", flush=True)

    with cf.ThreadPoolExecutor(workers) as ex:
        list(ex.map(run, batches))
    out_path.write_text(json.dumps(dict(sorted(found.items())), ensure_ascii=False, indent=1) + "\n")
    print(f"{len(found)} sentences need punctuation; cost ${cost[0]:.2f}")


if __name__ == "__main__":
    main()
