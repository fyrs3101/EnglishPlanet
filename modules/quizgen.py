# -*- coding: utf-8 -*-
"""题目生成：听音选词、看词选义、拼写、语法选择。"""
import random


def _uniq_sample(pool, k, used):
    out = []
    for item in pool:
        if len(out) >= k:
            break
        if item["c"] in used:
            continue
        used.add(item["c"])
        out.append(item)
    return out


def _distractors(word, pool, k=3, rng=random, near=None):
    blocked = {word["c"]}
    picked = []
    seen = set()

    def collect(group):
        cands = []
        for w in group:
            if w["w"] == word["w"] or w["c"] in blocked or w["c"] in seen:
                continue
            cands.append(w)
        rng.shuffle(cands)
        for w in cands:
            if len(picked) >= k:
                return
            seen.add(w["c"])
            picked.append(w)

    collect(near or [])
    if len(picked) < k:
        collect(pool)
    return picked


def make_choice(word, pool, kind, rng=random, near=None):
    """kind: listen（听音选词）/ meaning（看词选义）。"""
    others = _distractors(word, pool, 3, rng, near)
    if len(others) < 3:
        others = _distractors(word, pool, 3, rng)
    if kind == "listen":
        opts = [word] + others
        rng.shuffle(opts)
        return {
            "kind": "listen",
            "prompt": "听一听，选出你听到的单词",
            "sub": "点 🔈 可以再听一次",
            "audio": word["w"],
            "word": word,
            "options": [o["w"] for o in opts],
            "correct": [o["w"] for o in opts].index(word["w"]),
            "why": "%s 的意思是「%s」" % (word["w"], word["c"]),
        }
    opts = [word] + others
    rng.shuffle(opts)
    return {
        "kind": "meaning",
        "prompt": "这个词是什么意思？",
        "sub": "",
        "audio": word["w"],
        "word": word,
        "options": [o["c"] for o in opts],
        "correct": [o["c"] for o in opts].index(word["c"]),
        "why": "%s = %s" % (word["w"], word["c"]),
    }


def make_spell(word, rng=random):
    target = word["w"]
    letters = [c for c in target if c.isalpha()]
    rng.shuffle(letters)
    return {
        "kind": "spell",
        "prompt": "把字母排成正确的单词",
        "sub": "",
        "audio": target,
        "word": word,
        "letters": letters,
        "answer": target,
        "why": "%s = %s" % (target, word["c"]),
    }


def make_grammar(topic, rng=random):
    q = rng.choice(topic["quiz"])
    opts = list(q["o"])
    idx = q["a"]
    order = list(range(len(opts)))
    rng.shuffle(order)
    options = [opts[i] for i in order]
    return {
        "kind": "grammar",
        "prompt": q["q"],
        "sub": topic["title"],
        "audio": "",
        "word": None,
        "options": options,
        "correct": order.index(idx),
        "why": q["why"],
        "topic": topic["id"],
    }


def build_challenge(mid, content, rng=None, n=10):
    """单元闯关：10 道混合题。"""
    rng = rng or random.Random()
    words = list(content.words(mid))
    rng.shuffle(words)
    pool = content.word_pool(mid)
    topics = content.module_grammar(mid)
    qs = []
    plan = ["listen", "listen", "meaning", "meaning", "spell",
            "listen", "meaning", "grammar", "grammar", "spell"]
    wi = 0
    for kind in plan:
        if kind == "grammar":
            if topics:
                qs.append(make_grammar(rng.choice(topics), rng))
            else:
                qs.append(make_choice(words[wi % len(words)], pool, "meaning", rng, words))
                wi += 1
        elif kind == "spell":
            cand = [w for w in words if w["w"].replace(" ", "").isalpha()]
            if cand:
                qs.append(make_spell(cand[wi % len(cand)], rng))
            else:
                qs.append(make_choice(words[wi % len(words)], pool, "listen", rng, words))
            wi += 1
        else:
            qs.append(make_choice(words[wi % len(words)], pool, kind, rng, words))
            wi += 1
    return qs[:n]


def build_game_round(mid, kind, content, rng=None, n=8):
    """单词游戏：同一种题型连续 n 题。"""
    rng = rng or random.Random()
    if kind not in ("listen", "meaning", "spell"):
        kind = "listen"
    words = list(content.words(mid))
    rng.shuffle(words)
    pool = content.word_pool(mid)
    qs = []
    for i in range(min(n, max(1, len(words)))):
        w = words[i % len(words)]
        if kind == "spell":
            cand = [x for x in words if x["w"].replace(" ", "").isalpha()]
            w = cand[i % len(cand)] if cand else w
            qs.append(make_spell(w, rng))
        else:
            qs.append(make_choice(w, pool, kind, rng, words))
    return qs


def build_wrong_review(words, content, rng=None, n=8):
    """错词复习：全部用看词选义。"""
    rng = rng or random.Random()
    pool = [w for _, w in content.all_words()]
    out = []
    for w in words[:n]:
        if w and isinstance(w, dict) and w.get("w"):
            out.append(make_choice(w, pool, "meaning", rng))
    return out
