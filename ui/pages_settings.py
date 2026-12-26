# -*- coding: utf-8 -*-
"""设置：学生姓名、每日目标、音效、重置进度。"""
import tkinter as tk
from tkinter import messagebox

import config
from . import theme as T
from . import widgets as W


class SettingsPage(tk.Frame):
    def __init__(self, app, master):
        super().__init__(master, bg=T.BG, highlightthickness=0, bd=0)
        self.app = app
        self.p = app.progress
        self._build()

    def _build(self):
        tk.Label(self, text="设置", font=T.cn(24, "bold"), fg=T.TEXT, bg=T.BG).place(x=24, y=16)
        tk.Label(self, text="给学习加一点自己的习惯，设置会自动保存", font=T.cn(11),
                 fg=T.MUTED, bg=T.BG).place(x=26, y=56)

        card = W.Card(self, 600, 470, r=24, fill=T.CARD, outline=T.LINE, pad=0)
        card.place(x=24, y=92)
        b = card.body

        # 姓名
        tk.Label(b, text="学生姓名", font=T.cn(13, "bold"), fg=T.TEXT, bg=T.CARD).place(x=28, y=26)
        tk.Label(b, text="首页和报告里都会用这个名字称呼孩子", font=T.cn(10), fg=T.MUTED,
                 bg=T.CARD).place(x=28, y=52)
        self.name_var = tk.StringVar(value=self.p.student)
        entry = tk.Entry(b, textvariable=self.name_var, font=T.cn(13), bd=0,
                         bg="#F5F8FF", fg=T.TEXT, insertbackground=T.PRIMARY,
                         highlightthickness=0)
        entry.place(x=28, y=76, width=300, height=40)
        W.RoundButton(b, "保存", w=96, h=40, radius=20, color=T.PRIMARY,
                      command=self._save_name, font=T.cn(12, "bold"), bg=T.CARD).place(x=344, y=76)

        tk.Frame(b, bg=T.LINE, height=1).place(x=28, y=134, width=544)

        # 每日目标
        tk.Label(b, text="每日单词目标", font=T.cn(13, "bold"), fg=T.TEXT, bg=T.CARD).place(x=28, y=152)
        self.goal_chips = {}
        for i, g in enumerate([5, 10, 15, 20]):
            chip = W.Chip(b, "%d 个" % g, w=92, h=34, color=T.MINT,
                          active=(int(self.p.settings.get("goal", 10)) == g),
                          command=lambda v=g: self._set_goal(v), font=T.cn(11, "bold"), bg=T.CARD)
            chip.place(x=28 + i * 100, y=180)
            self.goal_chips[g] = chip

        tk.Frame(b, bg=T.LINE, height=1).place(x=28, y=232, width=544)

        # 开关
        self.toggles = {}
        rows = [
            ("sfx", "答题音效", "答对答错的小提示音"),
            ("auto_play", "自动朗读", "翻到新单词时自动读一遍"),
            ("show_cn", "默认显示中文", "单词卡和课文默认带中文对照"),
        ]
        y = 250
        for key, title, desc in rows:
            tk.Label(b, text=title, font=T.cn(12, "bold"), fg=T.TEXT, bg=T.CARD).place(x=28, y=y)
            tk.Label(b, text=desc, font=T.cn(10), fg=T.MUTED, bg=T.CARD).place(x=28, y=y + 22)
            self.toggles[key] = W.RoundButton(b, "", w=76, h=34, radius=17, color=T.MINT,
                                              command=lambda k=key: self._toggle(k), bg=T.CARD)
            self.toggles[key].place(x=496, y=y + 2)
            y += 58
        self._refresh_toggles()

        # 重置
        W.RoundButton(b, "重置学习进度", w=150, h=40, radius=20, color=T.RED_SOFT, fg=T.RED,
                      command=self._reset, font=T.cn(11, "bold"), bg=T.CARD).place(x=28, y=418)

        # ---------- 右侧说明 ----------
        tips = W.Card(self, 300, 470, r=24, fill=T.PRIMARY_SOFT, outline="", pad=0)
        tips.place(x=640, y=92)
        W.EmojiLabel(tips.body, "💡", 30, bg=T.PRIMARY_SOFT).place(x=22, y=20)
        tk.Label(tips.body, text="使用小贴士", font=T.cn(14, "bold"), fg=T.PRIMARY_DARK,
                 bg=T.PRIMARY_SOFT).place(x=60, y=26)
        lines = [
            "先看单词卡，听 3 遍再跟读。",
            "再去闯关，10 题全对拿 3 颗星。",
            "错词自动进错词本，复习 2 次就掌握。",
            "课文剧场选「我是 A/B」，练角色对话。",
            "每天 10 分钟，坚持最重要。",
        ]
        y = 76
        for i, line in enumerate(lines):
            lbl = tk.Label(tips.body, text="%d. %s" % (i + 1, line), font=T.cn(11), fg=T.TEXT_SUB,
                           bg=T.PRIMARY_SOFT, wraplength=256, justify="left", anchor="w")
            lbl.place(x=22, y=y)
            y += 56
        tk.Label(tips.body, text="%s v%s" % (config.APP_NAME, config.APP_VERSION),
                 font=T.cn(9), fg=T.MUTED, bg=T.PRIMARY_SOFT).place(x=22, y=406)
        tk.Label(tips.body, text=config.APP_COPYRIGHT,
                 font=T.cn(9), fg=T.MUTED, bg=T.PRIMARY_SOFT).place(x=22, y=426)

    # ---------- 操作 ----------
    def _save_name(self):
        self.p.student = self.name_var.get()
        self.app.refresh_sidebar()
        W.Toast(self.app.main, "名字已保存", "ok")
        self.app.show("settings")

    def _set_goal(self, v):
        self.p.set_setting("goal", v)
        for g, chip in self.goal_chips.items():
            chip.set_active(g == v)
        W.Toast(self.app.main, "每日目标已设为 %d 个单词" % v, "ok")

    def _toggle(self, key):
        cur = bool(self.p.settings.get(key, True))
        self.p.set_setting(key, not cur)
        self._refresh_toggles()

    def _refresh_toggles(self):
        for key, btn in self.toggles.items():
            on = bool(self.p.settings.get(key, True))
            btn.set_color(T.MINT if on else "#D8DFF0")
            btn._text = "开" if on else "关"
            btn._draw()

    def _reset(self):
        ok = messagebox.askyesno("重置学习进度", "会清空所有星星、错词本和学习记录，确定吗？",
                                 parent=self)
        if not ok:
            return
        self.p.reset()
        W.Toast(self.app.main, "学习进度已重置", "warn")
        self.app.refresh_sidebar()
        self.app.show("home")
