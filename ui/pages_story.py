# -*- coding: utf-8 -*-
"""课文剧场：整段朗读、逐句点读、角色扮演。"""
import tkinter as tk

from . import theme as T
from . import widgets as W
from .selectors import ModuleSelector

AVATAR = {"A": "🧑‍🏫", "B": "🧒"}
ROLE_NAME = {"A": "同学 A", "B": "同学 B"}


class StoryPage(tk.Frame):
    def __init__(self, app, master):
        super().__init__(master, bg=T.BG, highlightthickness=0, bd=0)
        self.app = app
        self.p = app.progress
        self.role = "all"
        self.show_cn = bool(self.p.settings.get("show_cn", True))
        self.playing = False
        self.rows = []
        self._build()

    def _build(self):
        tk.Label(self, text="课文剧场", font=T.cn(24, "bold"), fg=T.TEXT, bg=T.BG).place(x=24, y=16)
        tk.Label(self, text="先听整段，再分角色演一演，口语就这么练出来", font=T.cn(11),
                 fg=T.MUTED, bg=T.BG).place(x=26, y=56)
        self.selector = ModuleSelector(self, self.app, self._on_module, width=912)
        self.selector.place(x=24, y=82)

        card = W.Card(self, 912, 448, r=24, fill=T.CARD, outline=T.LINE, pad=0)
        card.place(x=24, y=174)
        mid = self.app.state["module"]
        mod = self.app.content.module(mid) or {}
        self.mod = mod
        d = mod.get("d", {"t": "Let's talk", "lines": []})
        tk.Label(card.body, text=d.get("t", "Let's talk"), font=T.cn(15, "bold"),
                 fg=T.TEXT, bg=T.CARD).place(x=24, y=18)
        tk.Label(card.body, text="%d 句 · 点句子右边 🔊 单独听" % len(d.get("lines", [])),
                 font=T.cn(10), fg=T.MUTED, bg=T.CARD).place(x=250, y=22)
        self.area = W.ScrollArea(card.body, 872, 380, bg=T.CARD, fill=T.CARD)
        self.area.place(x=20, y=56)
        self.lines = d.get("lines", [])
        self._render_lines()

        # ---------- 控制栏 ----------
        W.RoundButton(self, "播放全文", icon="▶️", w=140, h=46, radius=23, color=T.PRIMARY,
                      command=self.play_all, font=T.cn(13, "bold")).place(x=24, y=634)
        W.RoundButton(self, "停止", icon="⏹️", w=104, h=46, radius=23, color="#FFFFFF",
                      fg=T.TEXT_SUB, outline=T.LINE, command=self.stop, font=T.cn(12, "bold")).place(x=176, y=634)
        self.cn_btn = W.RoundButton(self, "中文对照", icon="🈶", w=132, h=46, radius=23,
                                    color=T.MINT_SOFT, fg=T.darken(T.MINT, 0.3),
                                    command=self.toggle_cn, font=T.cn(12, "bold"))
        self.cn_btn.place(x=292, y=634)

        tk.Label(self, text="角色扮演：", font=T.cn(12), fg=T.TEXT_SUB, bg=T.BG).place(x=444, y=650)
        self.role_btns = {}
        for i, (key, txt) in enumerate([("all", "全听"), ("A", "我是 A"), ("B", "我是 B")]):
            b = W.RoundButton(self, txt, w=94, h=40, radius=20,
                              color=T.PURPLE if self.role == key else T.PURPLE_SOFT,
                              fg="#FFFFFF" if self.role == key else T.PURPLE,
                              command=lambda k=key: self.set_role(k), font=T.cn(11, "bold"))
            b.place(x=536 + i * 102, y=637)
            self.role_btns[key] = b
        self.tip = tk.Label(self, text="", font=T.cn(9), fg=T.MUTED, bg=T.BG)
        self.tip.place(x=24, y=684)

    # ---------- 渲染 ----------
    def _render_lines(self):
        for w in list(self.area.inner.winfo_children()):
            w.destroy()
        self.rows = []
        for i, line in enumerate(self.lines):
            self.rows.append(self._render_line(i, line))

    def _render_line(self, i, line):
        sp = line.get("s", "A")
        hide = (self.role == "B" and sp == "B") or (self.role == "A" and sp == "A")
        row = tk.Frame(self.area.inner, bg=T.BG_SOFT, height=58 if self.show_cn else 44)
        row.pack(fill="x", pady=2)
        row.pack_propagate(False)
        av = tk.Canvas(row, width=34, height=34, bg=T.BG_SOFT, highlightthickness=0, bd=0)
        av.place(x=10, y=4)
        img = T.emoji_photo(AVATAR.get(sp, "🧑"), 26)
        if img:
            av.create_image(17, 17, image=img)
            av.image = img
        else:
            av.create_text(17, 17, text=AVATAR.get(sp, "🧑"), font=T.cn(12))
        name = tk.Label(row, text=ROLE_NAME.get(sp, sp), font=T.cn(9, "bold"),
                        fg=T.PRIMARY if sp == "A" else T.PINK, bg=T.BG_SOFT)
        name.place(x=50, y=1, height=14)
        en_txt = line.get("e", "")
        if hide:
            en_txt = "（轮到你啦，看着提示自己说一遍）"
        en = tk.Label(row, text=en_txt, font=T.en(14) if not hide else T.cn(11),
                      fg=T.TEXT if not hide else T.MUTED, bg=T.BG_SOFT, anchor="w",
                      justify="left", wraplength=740)
        en.place(x=50, y=15, height=27)
        cn = tk.Label(row, text=line.get("c", ""), font=T.cn(10), fg=T.MUTED,
                      bg=T.BG_SOFT, anchor="w")
        if self.show_cn:
            cn.place(x=50, y=42, height=15)
        btn = W.RoundButton(row, "", icon="🔊", w=34, h=34, radius=17, color=T.PRIMARY_SOFT,
                            icon_size=18, bg=T.BG_SOFT,
                            command=lambda t=line.get("e", ""): self.app.audio.speak(t))
        btn.place(x=828, y=8)
        return {"frame": row, "labels": [name, en, cn, av], "btn": btn, "sp": sp}

    def _paint(self, idx, on):
        for k, r in enumerate(self.rows):
            bg = T.PRIMARY_SOFT if (on and k == idx) else T.BG_SOFT
            r["frame"].configure(bg=bg)
            for w in r["labels"]:
                try:
                    w.configure(bg=bg)
                except Exception:
                    pass
            r["btn"].configure(bg=bg)

    # ---------- 交互 ----------
    def _on_module(self, gid, mid):
        self.app.show("story")

    def set_role(self, key):
        self.role = key
        for k, b in self.role_btns.items():
            b.set_color(T.PURPLE if k == key else T.PURPLE_SOFT)
            b._fg = "#FFFFFF" if k == key else T.PURPLE
            b._text = {"all": "全听", "A": "我是 A", "B": "我是 B"}[k]
            b._draw()
        self._render_lines()
        tips = {
            "all": "全听模式：先完整听一遍对话，注意语音语调。",
            "A": "你是 A：B 的台词会藏起来，听完 A 的句子，请大声说出你的部分。",
            "B": "你是 B：A 的台词会藏起来，轮到你时大声说出台词。",
        }
        self.tip.configure(text=tips.get(key, ""))

    def toggle_cn(self):
        self.show_cn = not self.show_cn
        self.p.set_setting("show_cn", self.show_cn)
        self._render_lines()

    def play_all(self):
        self.stop()
        idx_list = [i for i, l in enumerate(self.lines)
                    if not ((self.role == "B" and l.get("s") == "B") or
                            (self.role == "A" and l.get("s") == "A"))]
        texts = [self.lines[i]["e"] for i in idx_list]

        def on_index(k):
            self._paint(idx_list[k], True)

        def done():
            for i in range(len(self.lines)):
                self._paint(i, False)
            self.playing = False

        self.playing = True
        self.app.audio.play_sequence(texts, on_index=on_index, on_done=done)

    def stop(self):
        self.app.audio.stop()
        self.playing = False
        for i in range(len(self.lines)):
            self._paint(i, False)
