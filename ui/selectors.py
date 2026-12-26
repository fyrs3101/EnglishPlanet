# -*- coding: utf-8 -*-
"""年级 / 单元选择条。"""
import tkinter as tk
import tkinter.font as tkfont

import config
from . import theme as T
from . import widgets as W


class ModuleSelector(tk.Frame):
    def __init__(self, master, app, on_change=None, width=912):
        super().__init__(master, width=width, height=88, bg=T.BG,
                         highlightthickness=0, bd=0)
        self.pack_propagate(False)
        self.app = app
        self._on_change = on_change
        self._cw = width
        self._grade_chips = {}
        self._module_chips = {}
        self._build_grades()
        self._build_modules()

    # ---------- 年级 ----------
    def _build_grades(self):
        for i, (gid, short) in enumerate(config.GRADES):
            color = T.PALETTE[i % len(T.PALETTE)]
            chip = W.Chip(self, short, w=88, h=30, color=color,
                          active=(gid == self.app.state["grade"]),
                          command=lambda g=gid: self.select_grade(g), font=T.cn(12, "bold"))
            chip.place(x=i * 96, y=0)
            self._grade_chips[gid] = chip

    def select_grade(self, gid):
        if gid == self.app.state["grade"]:
            return
        mods = self.app.content.modules(gid)
        mid = mods[0]["id"] if mods else ""
        self.app.state["grade"] = gid
        self.app.state["module"] = mid
        self.app.progress.set_last(gid, mid)
        for g, chip in self._grade_chips.items():
            chip.set_active(g == gid)
        for c in list(self._module_chips.values()):
            c.destroy()
        self._module_chips.clear()
        self._build_modules()
        if self._on_change:
            self._on_change(gid, mid)

    # ---------- 单元 ----------
    def _build_modules(self):
        gid = self.app.state["grade"]
        mods = self.app.content.modules(gid)
        n = len(mods)
        gap = 8
        texts = ["U%d %s" % (i + 1, m["tc"].split("（")[0]) for i, m in enumerate(mods)]
        avail = self._cw - gap * (n - 1)
        # 按文字实际宽度分配，过宽时先缩字号，再均分截断
        size, need = 11, []
        for size in (11, 10, 9):
            font = tkfont.Font(family=T.FONT_CN, size=size, weight="bold")
            need = [font.measure(t) + 26 for t in texts]
            if sum(need) <= avail:
                break
        if sum(need) > avail:
            size = 9
            need = [int(avail / max(1, n))] * n
        else:
            extra = (avail - sum(need)) // max(1, n)
            need = [v + extra for v in need]
        x = 0
        for i, m in enumerate(mods):
            w = need[i]
            chip = W.Chip(self, texts[i], w=w, h=40, color=T.PRIMARY,
                          active=(m["id"] == self.app.state["module"]),
                          command=lambda mid=m["id"]: self.select_module(mid),
                          font=(T.FONT_CN, size, "bold"))
            chip.place(x=x, y=40)
            self._module_chips[m["id"]] = chip
            x += w + gap

    def select_module(self, mid):
        if mid == self.app.state["module"]:
            return
        self.app.state["module"] = mid
        self.app.progress.set_last(self.app.state["grade"], mid)
        for k, chip in self._module_chips.items():
            chip.set_active(k == mid)
        if self._on_change:
            self._on_change(self.app.state["grade"], mid)
