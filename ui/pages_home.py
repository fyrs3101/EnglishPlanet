# -*- coding: utf-8 -*-
"""首页。"""
import datetime
import tkinter as tk

from . import theme as T
from . import widgets as W


def greeting():
    h = datetime.datetime.now().hour
    if h < 6:
        return "夜深了"
    if h < 11:
        return "早上好"
    if h < 14:
        return "中午好"
    if h < 18:
        return "下午好"
    return "晚上好"


class HomePage(tk.Frame):
    def __init__(self, app, master):
        super().__init__(master, bg=T.BG, highlightthickness=0, bd=0)
        self.app = app
        self.p = app.progress
        self._mascot = T.load_asset_image("mascot.png", (156, 156))
        self._build()

    def _build(self):
        st = self.app.state
        mid = st["module"]
        mod = self.app.content.module(mid) or {}
        goal = int(self.p.settings.get("goal", 10) or 10)
        done = self.p.today_words()

        tk.Label(self, text="%s，%s 👋" % (greeting(), self.p.student), font=T.cn(24, "bold"),
                 fg=T.TEXT, bg=T.BG).place(x=24, y=20)
        tk.Label(self, text="今天也要开心地说英语哦 · 已连续打卡 %d 天" % self.p.streak(),
                 font=T.cn(12), fg=T.MUTED, bg=T.BG).place(x=26, y=62)

        # ---------- 今日目标 ----------
        banner = W.Card(self, 600, 196, r=22, fill=T.CARD, outline=T.LINE, pad=0)
        banner.place(x=24, y=94)
        body = banner.body
        W.EmojiLabel(body, "🎯", 26, bg=T.CARD).place(x=26, y=22)
        tk.Label(body, text="今日目标", font=T.cn(15, "bold"), fg=T.TEXT, bg=T.CARD).place(x=58, y=24)
        tk.Label(body, text="已学 %d / %d 个单词" % (min(done, goal), goal), font=T.cn(12),
                 fg=T.TEXT_SUB, bg=T.CARD).place(x=26, y=64)
        bar = W.ProgressBar(body, w=300, h=12, color=T.PRIMARY, value=min(1.0, done / max(1, goal)))
        bar.place(x=26, y=92)
        if done >= goal:
            tip = "目标达成啦，真棒！继续挑战吧 🎉"
        elif done == 0:
            tip = "从 10 个单词开始，一点一点变强 💪"
        else:
            tip = "再学 %d 个就完成今天的目标啦" % (goal - done)
        tk.Label(body, text=tip, font=T.cn(11), fg=T.MUTED, bg=T.CARD).place(x=26, y=118)

        btn = W.RoundButton(body, "继续学习", command=self._continue, w=124, h=42,
                            radius=21, color=T.PRIMARY, font=T.cn(12, "bold"), bg=T.CARD)
        btn.place(x=26, y=140)

        if self._mascot:
            lbl = tk.Label(body, image=self._mascot, bg=T.CARD, bd=0)
            lbl.place(x=414, y=22)
        else:
            W.EmojiLabel(body, "🌍", 120, bg=T.CARD).place(x=440, y=40)

        # ---------- 右上两卡 ----------
        c1 = W.Card(self, 300, 92, r=20, fill=T.CARD, outline=T.LINE, pad=0)
        c1.place(x=636, y=94)
        W.EmojiLabel(c1.body, "🔥", 30, bg=T.CARD).place(x=18, y=28)
        tk.Label(c1.body, text="连续打卡", font=T.cn(11), fg=T.MUTED, bg=T.CARD).place(x=64, y=22)
        tk.Label(c1.body, text="%d 天" % self.p.streak(), font=T.cn(20, "bold"),
                 fg=T.ORANGE, bg=T.CARD).place(x=64, y=42)

        c2 = W.Card(self, 300, 92, r=20, fill=T.CARD, outline=T.LINE, pad=0)
        c2.place(x=636, y=198)
        W.EmojiLabel(c2.body, "⭐", 30, bg=T.CARD).place(x=18, y=28)
        tk.Label(c2.body, text="累计星星", font=T.cn(11), fg=T.MUTED, bg=T.CARD).place(x=64, y=22)
        tk.Label(c2.body, text="%d 颗" % self.p.total_stars(), font=T.cn(20, "bold"),
                 fg=T.YELLOW, bg=T.CARD).place(x=64, y=42)

        # ---------- 四个入口 ----------
        tiles = [
            ("🃏", "单词卡乐园", "翻卡片、听发音，把单词记牢", T.PRIMARY, lambda: self.app.show("learn")),
            ("🎯", "闯关挑战", "10 道题一次闯关，赢取星星", T.ORANGE, lambda: self.app.show("play", play_mode="hub")),
            ("🧩", "语法小课堂", "18 个语法点，讲一讲练一练", T.MINT, lambda: self.app.show("grammar")),
            ("🎭", "课文剧场", "分角色朗读课文，练出好口语", T.PURPLE, lambda: self.app.show("story")),
        ]
        x = 24
        for emoji, title, desc, color, cb in tiles:
            self._tile(x, 306, emoji, title, desc, color, cb)
            x += 233

        # ---------- 继续上次 / 错词本 ----------
        last = W.Card(self, 560, 178, r=22, fill=T.CARD, outline=T.LINE, pad=0)
        last.place(x=24, y=498)
        W.EmojiLabel(last.body, mod.get("e", "📘"), 44, bg=T.CARD).place(x=22, y=22)
        tk.Label(last.body, text="继续上次的学习", font=T.cn(11), fg=T.MUTED, bg=T.CARD).place(x=86, y=24)
        tk.Label(last.body, text=mod.get("t", "My Book"), font=T.en(20), fg=T.TEXT,
                 bg=T.CARD).place(x=86, y=44)
        tk.Label(last.body, text="%s · 已掌握 %d/%d 个单词" % (
            mod.get("tc", ""), self.p.mastered_in_module(mid), len(mod.get("words", []))),
            font=T.cn(11), fg=T.TEXT_SUB, bg=T.CARD).place(x=86, y=80)
        W.RoundButton(last.body, "进入学习", w=118, h=40, radius=20, color=T.PRIMARY,
                      command=lambda: self.app.goto_module(mid, "learn", "words"),
                      font=T.cn(12, "bold"), bg=T.CARD).place(x=86, y=112)
        W.RoundButton(last.body, "闯关", w=86, h=40, radius=20, color=T.ORANGE_SOFT,
                      fg=T.ORANGE, command=lambda: self.app.goto_module(mid, "play", "challenge"),
                      font=T.cn(12, "bold"), bg=T.CARD).place(x=214, y=112)

        wrong = W.Card(self, 340, 178, r=22, fill=T.CARD, outline=T.LINE, pad=0)
        wrong.place(x=596, y=498)
        W.EmojiLabel(wrong.body, "📒", 34, bg=T.CARD).place(x=20, y=22)
        tk.Label(wrong.body, text="我的错词本", font=T.cn(13, "bold"), fg=T.TEXT,
                 bg=T.CARD).place(x=64, y=24)
        nwrong = len(self.p.data["wrong"])
        tk.Label(wrong.body, text="%d 个单词等你再练一次" % nwrong, font=T.cn(11),
                 fg=T.TEXT_SUB, bg=T.CARD).place(x=20, y=72)
        W.RoundButton(wrong.body, "去复习", w=108, h=38, radius=19, color=T.PINK,
                      command=lambda: self.app.show("play", play_mode="wrong"),
                      font=T.cn(12, "bold"), bg=T.CARD).place(x=20, y=106)
        W.RoundButton(wrong.body, "看报告", w=108, h=38, radius=19, color=T.PINK_SOFT,
                      fg=T.PINK, command=lambda: self.app.show("report"),
                      font=T.cn(12, "bold"), bg=T.CARD).place(x=136, y=106)

    def _tile(self, x, y, emoji, title, desc, color, cb):
        card = W.Card(self, 219, 176, r=22, fill=T.CARD, outline=T.LINE, pad=0)
        card.place(x=x, y=y)
        body = card.body
        canvas = tk.Canvas(body, width=44, height=44, bg=T.CARD, highlightthickness=0, bd=0)
        canvas.place(x=18, y=18)
        img = T.round_photo(44, 44, 14, T.mix(color, "#FFFFFF", 0.84))
        canvas.create_image(22, 22, image=img)
        canvas.image = img
        icon = T.emoji_photo(emoji, 24)
        if icon:
            canvas.create_image(22, 22, image=icon)
            canvas.icon = icon
        tk.Label(body, text=title, font=T.cn(14, "bold"), fg=T.TEXT, bg=T.CARD).place(x=18, y=76)
        tk.Label(body, text=desc, font=T.cn(10), fg=T.MUTED, bg=T.CARD, wraplength=180,
                 justify="left").place(x=18, y=102)
        tk.Label(body, text="进入 →", font=T.cn(11, "bold"), fg=color, bg=T.CARD).place(x=18, y=136)
        W.clickable(card, cb)

    def _continue(self):
        last = self.app.progress.last
        mid = last.get("module") if last.get("module") in self.app.content.mmap else self.app.state["module"]
        self.app.goto_module(mid, "learn", "words")
