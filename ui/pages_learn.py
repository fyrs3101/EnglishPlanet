# -*- coding: utf-8 -*-
"""单词乐园：单词卡 + 单词表。"""
import tkinter as tk

from . import theme as T
from . import widgets as W
from .selectors import ModuleSelector


class LearnPage(tk.Frame):
    def __init__(self, app, master):
        super().__init__(master, bg=T.BG, highlightthickness=0, bd=0)
        self.app = app
        self.p = app.progress
        self.idx = 0
        self.show_cn = bool(self.p.settings.get("show_cn", True))
        self._counted = set()
        self._build()

    # ---------- 布局 ----------
    def _build(self):
        mid = self.app.state["module"]
        mod = self.app.content.module(mid) or {}
        self.mod = mod
        self.words = list(mod.get("words", []))

        tk.Label(self, text="单词乐园", font=T.cn(24, "bold"), fg=T.TEXT, bg=T.BG).place(x=24, y=16)
        tk.Label(self, text="点卡片看中文，点 🔊 听发音，记住就点亮小星星", font=T.cn(11),
                 fg=T.MUTED, bg=T.BG).place(x=26, y=56)

        self.selector = ModuleSelector(self, self.app, self._on_module, width=912)
        self.selector.place(x=24, y=82)

        # ---------- 单词卡 ----------
        card = W.Card(self, 560, 400, r=26, fill=T.CARD, outline=T.LINE, pad=0)
        card.place(x=24, y=182)
        self.card = card
        body = card.body
        self.emoji_lbl = tk.Label(body, bg=T.CARD, bd=0)
        self.emoji_lbl.place(x=232, y=22, width=96, height=96)
        self.word_lbl = tk.Label(body, text="", font=T.en(40), fg=T.TEXT, bg=T.CARD)
        self.word_lbl.place(relx=0.5, y=128, anchor="n")
        self.ph_lbl = tk.Label(body, text="", font=T.cn(13), fg=T.MUTED, bg=T.CARD)
        self.ph_lbl.place(relx=0.5, y=192, anchor="n")
        self.cn_lbl = tk.Label(body, text="", font=T.cn(17, "bold"), fg=T.PRIMARY_DARK, bg=T.CARD)
        self.cn_lbl.place(relx=0.5, y=222, anchor="n")
        tk.Frame(body, height=1, bg=T.LINE).place(x=60, y=264, width=440)
        self.sen_lbl = tk.Label(body, text="", font=T.en(15), fg=T.TEXT_SUB, bg=T.CARD,
                                wraplength=470, justify="center")
        self.sen_lbl.place(relx=0.5, y=282, anchor="n")
        self.sen_cn_lbl = tk.Label(body, text="", font=T.cn(11), fg=T.MUTED, bg=T.CARD,
                                   wraplength=470, justify="center")
        self.sen_cn_lbl.place(relx=0.5, y=320, anchor="n")

        self.speaker = W.RoundButton(body, "", w=46, h=46, radius=23, color=T.PRIMARY_SOFT,
                                     icon="🔊", icon_size=22, command=self._speak, bg=T.CARD)
        self.speaker.place(x=488, y=18)
        self.star = W.RoundButton(body, "", w=46, h=46, radius=23, color=T.YELLOW_SOFT,
                                  icon="⭐", icon_size=22, command=self._toggle_master, bg=T.CARD)
        self.star.place(x=488, y=72)
        W.clickable(body, self._flip)

        # ---------- 单词表 ----------
        listcard = W.Card(self, 336, 400, r=22, fill=T.CARD, outline=T.LINE, pad=0)
        listcard.place(x=600, y=182)
        head = tk.Frame(listcard.body, bg=T.CARD, height=38)
        head.place(x=0, y=0, width=336, height=38)
        tk.Label(head, text="本单元单词", font=T.cn(13, "bold"), fg=T.TEXT, bg=T.CARD).place(x=18, y=10)
        self.progress_lbl = tk.Label(head, text="", font=T.cn(10), fg=T.MUTED, bg=T.CARD)
        self.progress_lbl.place(x=250, y=13)

        self.list_area = W.ScrollArea(listcard.body, 320, 344, bg=T.CARD, fill=T.CARD)
        self.list_area.place(x=8, y=44)

        # ---------- 底部控制 ----------
        W.RoundButton(self, "听发音", icon="🔊", w=140, h=46, radius=23, color=T.PRIMARY,
                      command=self._speak, font=T.cn(13, "bold")).place(x=24, y=596)
        W.RoundButton(self, "看中文", icon="🔄", w=132, h=46, radius=23, color=T.PURPLE_SOFT,
                      fg=T.PURPLE, command=self._flip, font=T.cn(13, "bold")).place(x=176, y=596)
        W.RoundButton(self, "我记住了", icon="✅", w=148, h=46, radius=23, color=T.MINT,
                      command=self._toggle_master, font=T.cn(13, "bold")).place(x=320, y=596)

        self.counter = tk.Label(self, text="", font=T.cn(12, "bold"), fg=T.TEXT_SUB, bg=T.BG)
        self.counter.place(x=492, y=608)
        W.RoundButton(self, "上一个", w=96, h=46, radius=23, color="#FFFFFF",
                      fg=T.TEXT_SUB, outline=T.LINE, command=lambda: self.step(-1),
                      font=T.cn(12, "bold")).place(x=628, y=596)
        W.RoundButton(self, "下一个", w=96, h=46, radius=23, color=T.PRIMARY,
                      command=lambda: self.step(1), font=T.cn(12, "bold")).place(x=732, y=596)
        W.RoundButton(self, "去闯关", icon="🎯", w=112, h=46, radius=23, color=T.ORANGE,
                      command=lambda: self.app.goto_module(self.app.state["module"], "play", "challenge"),
                      font=T.cn(12, "bold")).place(x=828, y=596)

        self._render_list()
        self._show_word(0)

    # ---------- 数据 ----------
    def _on_module(self, gid, mid):
        self.app.show("learn")

    def _render_list(self):
        for w in list(self.list_area.inner.winfo_children()):
            w.destroy()
        for i, wd in enumerate(self.words):
            self._list_row(i, wd)

    def _list_row(self, i, wd):
        row = tk.Frame(self.list_area.inner, bg=T.CARD, height=32, cursor="hand2")
        row.pack(fill="x")
        row.pack_propagate(False)
        mastered = self.p.is_mastered(self.mod["id"], wd["w"])
        dot = tk.Canvas(row, width=10, height=10, bg=T.CARD, highlightthickness=0, bd=0)
        dot.place(x=10, y=11)
        dot.create_oval(2, 2, 9, 9, fill=T.MINT if mastered else "#DCE3F5", outline="")
        img = T.emoji_photo(wd.get("e", "🔤"), 18)
        if img:
            lbl = tk.Label(row, image=img, bg=T.CARD, bd=0)
            lbl.image = img
            lbl.place(x=26, y=7)
        else:
            tk.Label(row, text=wd.get("e", ""), font=T.cn(11), bg=T.CARD).place(x=26, y=7)
        tk.Label(row, text=wd["w"], font=T.en(13), fg=T.TEXT, bg=T.CARD).place(x=50, y=5)
        tk.Label(row, text=wd["c"], font=T.cn(10), fg=T.MUTED, bg=T.CARD).place(x=196, y=8)
        W.clickable(row, lambda idx=i: self._show_word(idx))

    def _refresh_row(self, i):
        row = self.list_area.inner.winfo_children()[i]
        canvases = [c for c in row.winfo_children() if isinstance(c, tk.Canvas)]
        if canvases:
            canvases[0].delete("all")
            mastered = self.p.is_mastered(self.mod["id"], self.words[i]["w"])
            canvases[0].create_oval(2, 2, 9, 9, fill=T.MINT if mastered else "#DCE3F5", outline="")

    # ---------- 显示 ----------
    def _show_word(self, i):
        if not self.words:
            return
        self.idx = max(0, min(len(self.words) - 1, i))
        wd = self.words[self.idx]
        img = T.emoji_photo(wd.get("e", "🔤"), 88)
        if img:
            self.emoji_lbl.configure(image=img, text="")
            self.emoji_lbl.image = img
        else:
            self.emoji_lbl.configure(image="", text=wd.get("e", ""), font=T.cn(46))
        self.word_lbl.configure(text=wd["w"])
        self.ph_lbl.configure(text=wd.get("p", ""))
        self.sen_lbl.configure(text=wd.get("s", ""))
        self.sen_cn_lbl.configure(text=wd.get("sc", ""))
        self._apply_cn()
        self.counter.configure(text="第 %d / %d 个" % (self.idx + 1, len(self.words)))
        self.progress_lbl.configure(text="已掌握 %d/%d" % (
            self.p.mastered_in_module(self.mod["id"]), len(self.words)))
        mastered = self.p.is_mastered(self.mod["id"], wd["w"])
        self.star.set_color(T.MINT_SOFT if mastered else T.YELLOW_SOFT)
        for i2 in range(len(self.words)):
            try:
                self._refresh_row(i2)
            except Exception:
                pass
        if self.p.settings.get("auto_play", True):
            self.app.audio.speak(wd["w"])

    def _apply_cn(self):
        wd = self.words[self.idx]
        self.cn_lbl.configure(text=wd["c"] if self.show_cn else "点一下卡片看中文")

    def _flip(self):
        self.show_cn = not self.show_cn
        self._apply_cn()
        self.app.audio.sfx("click")

    def _speak(self):
        wd = self.words[self.idx]
        self.app.audio.speak(wd["w"])

    def _toggle_master(self):
        wd = self.words[self.idx]
        state = self.p.toggle_mastered(self.mod["id"], wd["w"])
        if state:
            self.app.audio.sfx("correct")
            key = wd["w"]
            if key not in self._counted:
                self._counted.add(key)
                self.p.add_words(1)
                self.p.save()
            self.app.refresh_sidebar()
        else:
            self.app.audio.sfx("click")
        self._show_word(self.idx)

    def step(self, d):
        if not self.words:
            return
        n = len(self.words)
        self._show_word((self.idx + d) % n)

    def on_key(self, event):
        if event.keysym == "Right":
            self.step(1)
        elif event.keysym == "Left":
            self.step(-1)
        elif event.keysym == "space":
            self._speak()
