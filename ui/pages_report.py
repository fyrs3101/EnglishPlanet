# -*- coding: utf-8 -*-
"""学习报告：掌握情况、正确率、错词本、学习记录。"""
import datetime
import tkinter as tk

import config
from . import theme as T
from . import widgets as W


class ReportPage(tk.Frame):
    def __init__(self, app, master):
        super().__init__(master, bg=T.BG, highlightthickness=0, bd=0)
        self.app = app
        self.p = app.progress
        self._build()

    def _build(self):
        tk.Label(self, text="学习报告", font=T.cn(24, "bold"), fg=T.TEXT, bg=T.BG).place(x=24, y=16)
        right, total, acc = self.p.accuracy()
        if total:
            sub = "%s 的学习数据 · 累计正确率 %d%%（%d/%d 题）" % (
                self.p.student, round(acc * 100), right, total)
        else:
            sub = "%s 的学习数据 · 还没有答题记录，先去闯关试试吧" % self.p.student
        tk.Label(self, text=sub, font=T.cn(11), fg=T.MUTED, bg=T.BG).place(x=26, y=56)

        mastered = len(self.p.data["mastered"])
        all_words = self.app.content.total_words()
        stats = [
            ("📚", "掌握单词", "%d / %d" % (mastered, all_words), T.PRIMARY),
            ("⏱️", "学习时长", "%d 分钟" % self.p.total_minutes(), T.MINT),
            ("🔥", "连续打卡", "%d 天" % self.p.streak(), T.ORANGE),
            ("⭐", "累计星星", "%d 颗" % self.p.total_stars(), T.YELLOW),
        ]
        for i, (emoji, name, value, color) in enumerate(stats):
            card = W.Card(self, 219, 96, r=20, fill=T.CARD, outline=T.LINE, pad=0)
            card.place(x=24 + i * 231, y=88)
            W.EmojiLabel(card.body, emoji, 26, bg=T.CARD).place(x=16, y=34)
            tk.Label(card.body, text=name, font=T.cn(10), fg=T.MUTED, bg=T.CARD).place(x=52, y=22)
            tk.Label(card.body, text=value, font=T.cn(17, "bold"), fg=color,
                     bg=T.CARD).place(x=52, y=44)

        # ---------- 各册进度 ----------
        chart = W.Card(self, 560, 272, r=22, fill=T.CARD, outline=T.LINE, pad=0)
        chart.place(x=24, y=202)
        tk.Label(chart.body, text="各册掌握进度", font=T.cn(14, "bold"), fg=T.TEXT,
                 bg=T.CARD).place(x=22, y=18)
        total_all = self.app.content.total_words()
        tk.Label(chart.body, text="已点亮 %d / %d 个单词" % (mastered, total_all),
                 font=T.cn(10), fg=T.MUTED, bg=T.CARD).place(x=400, y=22)
        self._bars(chart.body, 520, 160)
        tk.Label(chart.body, text="小提示：把每个单元的单词卡都点一遍，柱子就会慢慢长高",
                 font=T.cn(9), fg=T.MUTED, bg=T.CARD).place(x=22, y=232)

        # ---------- 错词本 ----------
        wrong = W.Card(self, 340, 272, r=22, fill=T.CARD, outline=T.LINE, pad=0)
        wrong.place(x=596, y=202)
        tk.Label(wrong.body, text="错词本", font=T.cn(14, "bold"), fg=T.TEXT, bg=T.CARD).place(x=20, y=18)
        items = self.p.wrong_words(5)
        if not items:
            tk.Label(wrong.body, text="还没有错词，继续保持！", font=T.cn(11), fg=T.MUTED,
                     bg=T.CARD).place(x=20, y=70)
        else:
            cn_map = {}
            for _, w in self.app.content.all_words():
                cn_map.setdefault(w["w"], (w["c"], w.get("e", "🔤")))
            y = 50
            for w, cnt in items:
                cn, emoji = cn_map.get(w, ("", "🔤"))
                img = T.emoji_photo(emoji, 18)
                if img:
                    lbl = tk.Label(wrong.body, image=img, bg=T.CARD, bd=0)
                    lbl.image = img
                    lbl.place(x=20, y=y + 2)
                tk.Label(wrong.body, text=w, font=T.en(13), fg=T.TEXT, bg=T.CARD).place(x=44, y=y)
                tk.Label(wrong.body, text=cn, font=T.cn(9), fg=T.MUTED, bg=T.CARD).place(x=150, y=y + 2)
                tk.Label(wrong.body, text="错 %d 次" % cnt, font=T.cn(9), fg=T.RED,
                         bg=T.CARD).place(x=262, y=y + 2)
                y += 30
        W.RoundButton(wrong.body, "复习错词", w=124, h=38, radius=19, color=T.PINK,
                      command=lambda: self.app.show("play", play_mode="wrong"),
                      font=T.cn(11, "bold"), bg=T.CARD).place(x=20, y=214)

        # ---------- 最近记录 ----------
        rec = W.Card(self, 912, 176, r=22, fill=T.CARD, outline=T.LINE, pad=0)
        rec.place(x=24, y=486)
        tk.Label(rec.body, text="最近学习记录", font=T.cn(14, "bold"), fg=T.TEXT,
                 bg=T.CARD).place(x=22, y=16)
        self._calendar(rec.body, 696, 26, days=7)
        rows = self.p.records(4)
        if not rows:
            tk.Label(rec.body, text="还没有记录，去单词乐园或闯关里练一练吧", font=T.cn(11),
                     fg=T.MUTED, bg=T.CARD).place(x=22, y=58)
        y = 52
        for r in rows:
            tk.Label(rec.body, text=r["t"], font=T.cn(10), fg=T.MUTED, bg=T.CARD).place(x=22, y=y)
            tk.Label(rec.body, text="%s · %s" % (r["kind"], r["name"]), font=T.cn(11),
                     fg=T.TEXT, bg=T.CARD).place(x=110, y=y - 1)
            tk.Label(rec.body, text="%d/%d 题" % (r["right"], r["total"]), font=T.cn(10),
                     fg=T.MINT, bg=T.CARD).place(x=480, y=y)
            y += 27

    def _bars(self, parent, w, h):
        c = tk.Canvas(parent, width=w, height=h, bg=T.CARD, highlightthickness=0, bd=0)
        c.place(x=20, y=52)
        grades = self.app.content.grades
        vals = []
        for g in grades:
            tot = sum(len(m["words"]) for m in g["modules"])
            mas = sum(self.p.mastered_in_module(m["id"]) for m in g["modules"])
            vals.append((g["short"], mas, tot))
        bar_w = 54
        gap = (w - len(vals) * bar_w) / (len(vals) + 1)
        base_y = h - 34
        hmax = 92
        for i, (name, mas, tot) in enumerate(vals):
            x = gap + i * (bar_w + gap)
            pct = (mas / tot) if tot else 0
            hh = max(3, int(hmax * pct)) if pct > 0 else 0
            color = T.PALETTE[i % len(T.PALETTE)]
            c.create_rectangle(x, base_y - hmax, x + bar_w, base_y,
                               fill="#F1F5FF", outline="")
            if hh > 0:
                c.create_rectangle(x, base_y - hh, x + bar_w, base_y,
                                   fill=color, outline="")
            c.create_text(x + bar_w / 2, base_y - hmax - 12, text="%d%%" % round(pct * 100),
                          font=T.cn(11, "bold"), fill=color if pct > 0 else T.MUTED)
            c.create_text(x + bar_w / 2, base_y + 12, text=name, font=T.cn(10), fill=T.TEXT_SUB)
            c.create_text(x + bar_w / 2, base_y + 28, text="%d/%d" % (mas, tot),
                          font=T.cn(8), fill=T.MUTED)

    def _calendar(self, parent, x0, y0, days=7):
        tk.Label(parent, text="近 %d 天打卡" % days, font=T.cn(9), fg=T.MUTED,
                 bg=T.CARD).place(x=x0, y=y0)
        today = datetime.date.today()
        for i in range(days):
            d = today - datetime.timedelta(days=days - 1 - i)
            st = self.p.data["days"].get(d.isoformat(), {})
            active = st.get("seconds", 0) > 0 or st.get("total", 0) > 0
            x = x0 + i * 28
            dot = tk.Canvas(parent, width=22, height=22, bg=T.CARD, highlightthickness=0, bd=0)
            dot.place(x=x, y=y0 + 20)
            dot.create_oval(5, 5, 17, 17, fill=T.MINT if active else "#E6EBF7", outline="")
            tk.Label(parent, text=d.strftime("%d"), font=T.cn(7), fg=T.MUTED,
                     bg=T.CARD).place(x=x + 5, y=y0 + 44)
