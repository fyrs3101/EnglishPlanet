# -*- coding: utf-8 -*-
"""语法小课堂：讲解 + 例句朗读 + 练习。"""
import random
import tkinter as tk

from . import theme as T
from . import widgets as W
from .pages_play import QuizView


LEVEL_ORDER = ["三上", "三下", "四上", "四下"]
LEVEL_NAME = {"三上": "三年级上册", "三下": "三年级下册",
              "四上": "四年级上册", "四下": "四年级下册"}


class GrammarPage(tk.Frame):
    def __init__(self, app, master):
        super().__init__(master, bg=T.BG, highlightthickness=0, bd=0)
        self.app = app
        self.topics = sorted(app.content.grammar,
                             key=lambda t: LEVEL_ORDER.index(t["level"])
                             if t.get("level") in LEVEL_ORDER else 9)
        self.cur = 0
        self._build()

    def _build(self):
        tk.Label(self, text="语法小课堂", font=T.cn(24, "bold"), fg=T.TEXT, bg=T.BG).place(x=24, y=16)
        tk.Label(self, text="每个语法点先讲清楚，再动手练 5 道题", font=T.cn(11),
                 fg=T.MUTED, bg=T.BG).place(x=26, y=56)

        # ---------- 左侧目录 ----------
        left = W.Card(self, 300, 604, r=22, fill=T.CARD, outline=T.LINE, pad=0)
        left.place(x=24, y=84)
        tk.Label(left.body, text="全部语法点", font=T.cn(13, "bold"), fg=T.TEXT,
                 bg=T.CARD).place(x=18, y=16)
        tk.Label(left.body, text="共 %d 讲" % len(self.topics), font=T.cn(10), fg=T.MUTED,
                 bg=T.CARD).place(x=234, y=18)
        area = W.ScrollArea(left.body, 284, 542, bg=T.CARD, fill=T.CARD)
        area.place(x=8, y=48)
        self.rows = []
        last_level = None
        for i, t in enumerate(self.topics):
            if t.get("level") != last_level:
                last_level = t.get("level")
                head = tk.Frame(area.inner, bg=T.CARD, height=24)
                head.pack(fill="x", pady=(10, 2))
                tk.Label(head, text=LEVEL_NAME.get(last_level, last_level),
                         font=T.cn(10, "bold"), fg=T.MUTED, bg=T.CARD).pack(side="left", padx=6)
            row = tk.Frame(area.inner, bg=T.CARD, height=48, cursor="hand2")
            row.pack(fill="x", pady=1)
            row.pack_propagate(False)
            hl = tk.Frame(row, bg=T.CARD, width=4, height=26)
            hl.place(x=0, y=11)
            tl = tk.Label(row, text=t["title"], font=T.cn(11), fg=T.TEXT, bg=T.CARD,
                          anchor="w", justify="left", wraplength=240)
            tl.place(x=14, y=5)
            sl = tk.Label(row, text=t.get("sub", ""), font=T.cn(9), fg=T.MUTED,
                          bg=T.CARD, anchor="w", justify="left", wraplength=240)
            sl.place(x=14, y=28)
            W.clickable(row, lambda k=i: self.select(k))
            self.rows.append((row, hl, tl, sl))

        # ---------- 右侧讲解 ----------
        self.detail = W.Card(self, 588, 604, r=22, fill=T.CARD, outline=T.LINE, pad=0)
        self.detail.place(x=348, y=84)
        self.d_title = tk.Label(self.detail.body, text="", font=T.cn(20, "bold"), fg=T.TEXT, bg=T.CARD)
        self.d_title.place(x=28, y=20)
        self.d_sub = tk.Label(self.detail.body, text="", font=T.cn(11), fg=T.MUTED, bg=T.CARD)
        self.d_sub.place(x=30, y=56)
        self.d_area = W.ScrollArea(self.detail.body, 540, 440, bg=T.CARD, fill=T.CARD)
        self.d_area.place(x=24, y=84, width=540, height=440)
        self.practice_btn = W.RoundButton(self.detail.body, "开始练习", icon="✏️", w=150, h=46,
                                          radius=23, color=T.MINT, bg=T.CARD)
        self.practice_btn.place(x=28, y=536)
        self.practice_btn.set_command(self._practice)
        W.RoundButton(self.detail.body, "听全部例句", icon="🔊", w=160, h=46, radius=23,
                      color=T.PRIMARY_SOFT, fg=T.PRIMARY_DARK, command=self._play_examples,
                      font=T.cn(12, "bold"), bg=T.CARD).place(x=196, y=536)
        tk.Label(self.detail.body, text="点例句前的 🔊 可以单独听一句",
                 font=T.cn(9), fg=T.MUTED, bg=T.CARD).place(x=372, y=552)
        self.select(0)

    # ---------- 交互 ----------
    def select(self, i):
        self.cur = i
        for k, (row, hl, tl, sl) in enumerate(self.rows):
            active = k == i
            bg = T.PRIMARY_SOFT if active else T.CARD
            row.configure(bg=bg)
            tl.configure(bg=bg, fg=T.PRIMARY_DARK if active else T.TEXT)
            sl.configure(bg=bg)
            hl.configure(bg=T.PRIMARY if active else T.CARD)
        t = self.topics[i]
        self.d_title.configure(text=t["title"])
        self.d_sub.configure(text="%s · %s" % (t.get("level", ""), t.get("sub", "")))
        for w in list(self.d_area.inner.winfo_children()):
            w.destroy()
        for p in t.get("points", []):
            head = tk.Label(self.d_area.inner, text="● " + p["t"], font=T.cn(13, "bold"),
                            fg=T.TEXT, bg=T.CARD, anchor="w", justify="left",
                            wraplength=500)
            head.pack(fill="x", pady=(8, 0))
            desc = tk.Label(self.d_area.inner, text=p["d"], font=T.cn(12), fg=T.TEXT_SUB,
                            bg=T.CARD, anchor="w", justify="left", wraplength=490)
            desc.pack(fill="x", padx=(14, 0), pady=(2, 0))
        tk.Frame(self.d_area.inner, bg=T.LINE, height=1).pack(fill="x", pady=(12, 8))
        tk.Label(self.d_area.inner, text="例句 Examples", font=T.cn(12, "bold"), fg=T.MUTED,
                 bg=T.CARD, anchor="w").pack(fill="x", pady=(0, 4))
        for ex in t.get("examples", []):
            row = tk.Frame(self.d_area.inner, bg=T.CARD)
            row.pack(fill="x", pady=3)
            W.RoundButton(row, "", icon="🔊", w=30, h=30, radius=15, color=T.PRIMARY_SOFT,
                          command=lambda s=ex["e"]: self.app.audio.speak(s), bg=T.CARD).pack(
                side="left", anchor="n")
            txt = tk.Frame(row, bg=T.CARD)
            txt.pack(side="left", fill="x", padx=(8, 0))
            tk.Label(txt, text=ex["e"], font=T.en(13), fg=T.TEXT, bg=T.CARD,
                     anchor="w", justify="left", wraplength=420).pack(fill="x")
            tk.Label(txt, text=ex["c"], font=T.cn(10), fg=T.MUTED, bg=T.CARD,
                     anchor="w", justify="left", wraplength=420).pack(fill="x")
        self.d_area.scroll_to_top()
        self.topic = t

    def _play_examples(self):
        if not hasattr(self, "topic"):
            return
        self.app.audio.play_sequence([e["e"] for e in self.topic.get("examples", [])])

    def _practice(self):
        t = self.topic
        rng = random.Random()
        qs = []
        for q in t.get("quiz", []):
            qs.append({
                "kind": "grammar", "prompt": q["q"], "sub": t["title"], "audio": "",
                "word": None, "options": list(q["o"]), "correct": q["a"],
                "why": q["why"], "topic": t["id"],
            })
        rng.shuffle(qs)
        QuizView(self, mode="game", questions=qs, title="语法练习 · " + t["title"].split("：")[0],
                 mid=None, on_exit=lambda: self.app.show("grammar"),
                 on_retry=lambda: self.app.show("grammar")).place(x=0, y=0, width=959, height=700)
