"""Pre-generate sentence audio with Piper, one mp3 per unique English statement.

Runs inside the container built by scripts/vi/tts.Dockerfile:
    python gen_audio.py <courses_dir> <voices_dir> <out_dir> <accent>=<voice> [...]
        [--tts-text tts_text.json] [--limit N] [--workers N]
e.g. us=en_US-lessac-high gb=en_GB-cori-high. Existing files are skipped, so reruns only add new sentences.
--tts-text maps an English statement to the text spoken for it (punctuation added by punctuate.py,
so questions get rising intonation); delete the affected mp3s first when that file changes.
The file name must match audioSlug() in apps/client/composables/user/pronunciation.ts.
"""
import argparse
import concurrent.futures as cf
import io
import json
import pathlib
import re
import subprocess
import wave

LENGTH_SCALE = 1.1  # a little slower than natural speech, for learners


def audio_slug(english):
    s = re.sub(r"['’]", "", english.lower())
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def sentences(courses_dir):
    seen = {}
    for f in sorted(pathlib.Path(courses_dir).glob("*.json")):
        for s in json.loads(f.read_text()):
            slug = audio_slug(s["english"])
            if slug:
                seen.setdefault(slug, s["english"])
    return seen


_voice = None


def init(model_path):
    global _voice
    from piper import PiperVoice
    _voice = PiperVoice.load(model_path)


def synth(job):
    text, out = job
    from piper import SynthesisConfig
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wav:
        _voice.synthesize_wav(text, wav, syn_config=SynthesisConfig(length_scale=LENGTH_SCALE))
    tmp = out.with_suffix(".tmp.mp3")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "pipe:0", "-ac", "1", "-codec:a", "libmp3lame",
                    "-b:a", "48k", str(tmp)], input=buf.getvalue(), check=True)
    tmp.rename(out)
    return out.name


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("courses_dir")
    ap.add_argument("voices_dir")
    ap.add_argument("out_dir")
    ap.add_argument("voices", nargs="+", help="accent=voice, e.g. us=en_US-lessac-high")
    ap.add_argument("--tts-text")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()

    spoken = json.loads(pathlib.Path(a.tts_text).read_text()) if a.tts_text else {}
    items = [(slug, spoken.get(text, text)) for slug, text in sentences(a.courses_dir).items()]
    if a.limit:
        items = items[: a.limit]
    for spec in a.voices:
        accent, voice = spec.split("=", 1)
        out_dir = pathlib.Path(a.out_dir) / accent
        out_dir.mkdir(parents=True, exist_ok=True)
        jobs = [(text, out_dir / f"{slug}.mp3") for slug, text in items if not (out_dir / f"{slug}.mp3").exists()]
        print(f"{accent} ({voice}): {len(jobs)} to generate, {len(items) - len(jobs)} already present", flush=True)
        model = str(pathlib.Path(a.voices_dir) / f"{voice}.onnx")
        with cf.ProcessPoolExecutor(a.workers, initializer=init, initargs=(model,)) as ex:
            for i, _ in enumerate(ex.map(synth, jobs, chunksize=8), 1):
                if i % 250 == 0 or i == len(jobs):
                    print(f"  {accent}: {i}/{len(jobs)}", flush=True)


if __name__ == "__main__":
    main()
