# -*- coding: utf-8 -*-
"""预生成全部发音音频（edge-tts）与音效，离线随软件打包。"""
import asyncio, glob, hashlib, json, math, os, struct, wave

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO = os.path.join(BASE, "assets", "audio")
SFX = os.path.join(BASE, "assets", "sfx")
VOICE = "en-US-AnaNeural"

UI_TEXTS = [
    "Great job!", "Well done!", "Perfect!", "Try again!", "Almost there!",
    "Let's learn!", "Listen and choose the word.", "Spell the word.",
    "Match the words.", "Look and choose.", "Let's read together.",
    "Well done! You got a star!", "Listen again.", "Say it with me.",
]


def key(text: str) -> str:
    return hashlib.md5(text.strip().encode("utf-8")).hexdigest()[:12]


def collect():
    texts = set(UI_TEXTS)
    for f in sorted(glob.glob(os.path.join(BASE, "data", "content", "g*.json"))):
        if os.path.basename(f).startswith("grammar"):
            continue
        data = json.load(open(f, encoding="utf-8"))
        for m in data["modules"]:
            texts.add(m["t"])
            for w in m["words"]:
                texts.add(w["w"])
                texts.add(w["s"])
            for p in m.get("pat", []):
                texts.add(p["e"])
            for line in m["d"]["lines"]:
                texts.add(line["e"])
    g = json.load(open(os.path.join(BASE, "data", "content", "grammar.json"), encoding="utf-8"))
    for t in g["grammar"]:
        for ex in t["examples"]:
            texts.add(ex["e"])
    return sorted(t for t in texts if t.strip())


def tone(freq, dur, vol=0.35, sr=44100):
    n = int(sr * dur)
    out = []
    for i in range(n):
        t = i / sr
        env = min(1.0, t / 0.012) * min(1.0, (dur - t) / 0.09)
        v = math.sin(2 * math.pi * freq * t) + 0.28 * math.sin(4 * math.pi * freq * t)
        out.append(int(vol * env * v / 1.28 * 32767))
    return out


def silence(dur, sr=44100):
    return [0] * int(sr * dur)


def write_wav(path, samples, sr=44100):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(struct.pack("<%dh" % len(samples), *samples))


def build_sfx():
    os.makedirs(SFX, exist_ok=True)
    correct = tone(784, 0.12) + tone(988, 0.12) + tone(1319, 0.20)
    write_wav(os.path.join(SFX, "correct.wav"), correct)
    wrong = tone(392, 0.14, 0.28) + silence(0.03) + tone(311, 0.22, 0.28)
    write_wav(os.path.join(SFX, "wrong.wav"), wrong)
    click = tone(1200, 0.05, 0.18)
    write_wav(os.path.join(SFX, "click.wav"), click)
    star = tone(1047, 0.10) + tone(1319, 0.10) + tone(1568, 0.10) + tone(2093, 0.22)
    write_wav(os.path.join(SFX, "star.wav"), star)
    print("sfx ok")


async def synth(texts, voice, rate="-8%"):
    import edge_tts
    sem = asyncio.Semaphore(6)
    done = 0
    todo = []
    for t in texts:
        p = os.path.join(AUDIO, key(t) + ".mp3")
        if os.path.exists(p) and os.path.getsize(p) > 600:
            continue
        todo.append((t, p))

    async def one(t, p):
        nonlocal done
        async with sem:
            for attempt in range(3):
                try:
                    c = edge_tts.Communicate(t, voice, rate=rate)
                    await c.save(p)
                    done += 1
                    if done % 50 == 0:
                        print("done", done, "/", len(todo), flush=True)
                    return
                except Exception as e:
                    if attempt == 2:
                        print("FAIL:", t, e, flush=True)
                    await asyncio.sleep(1.5)

    await asyncio.gather(*(one(t, p) for t, p in todo))
    print("synth finished, generated", done, "of", len(todo))


def main():
    os.makedirs(AUDIO, exist_ok=True)
    build_sfx()
    texts = collect()
    print("texts:", len(texts))
    asyncio.run(synth(texts, VOICE))


if __name__ == "__main__":
    main()
