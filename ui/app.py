# -*- coding: utf-8 -*-
"""主窗口与应用外壳。"""
import time
import tkinter as tk

import config
from modules.audio import Audio
from modules.content import Content
from modules.progress import Progress
from ui import theme as T
from ui import widgets as W

NAV = [
    ("home", "🏠", "首页"),
    ("learn", "🃏", "单词乐园"),
    ("play", "🎯", "游戏闯关"),
    ("grammar", "🧩", "语法课堂"),
    ("story", "🎭", "课文剧场"),
    ("report", "📊", "学习报告"),
    ("settings", "⚙️", "设置"),
]

# 静态导入各页面：打包（PyInstaller）时才能正确收集模块
from ui.pages_home import HomePage
from ui.pages_learn import LearnPage
from ui.pages_play import PlayPage
from ui.pages_grammar import GrammarPage
from ui.pages_story import StoryPage
from ui.pages_report import ReportPage
from ui.pages_settings import SettingsPage

PAGES = {
    "home": HomePage,
    "learn": LearnPage,
    "play": PlayPage,
    "grammar": GrammarPage,
    "story": StoryPage,
    "report": ReportPage,
    "settings": SettingsPage,
}


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.content = Content()
        self.progress = Progress()
        T.init_fonts(self)

        self.title("%s · %s  v%s" % (config.APP_NAME, config.APP_SUBTITLE, config.APP_VERSION))
        self.configure(bg=T.BG)
        self.geometry("%dx%d" % (config.WIN_W, config.WIN_H))
        self.resizable(False, False)
        self._center()

        self.audio = Audio(self, lambda: self.progress.settings)
        last = self.progress.last
        grade = last.get("grade") if last.get("grade") in dict(config.GRADES) else "g3a"
        module = last.get("module")
        if module not in self.content.mmap:
            module = self.content.first_module(grade)
        self.state = {"grade": grade, "module": module, "tab": "words"}
        self.current = None
        self._nav_items = {}
        self._build_shell()
        self.show("home")
        self._last_tick = time.time()
        self.after(30000, self._tick)
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    # ---------- 基础 ----------
    def _center(self):
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x = max(0, (sw - config.WIN_W) // 2)
        y = max(0, (sh - config.WIN_H) // 2 - 20)
        self.geometry("%dx%d+%d+%d" % (config.WIN_W, config.WIN_H, x, y))

    def _build_shell(self):
        self.sidebar = tk.Frame(self, width=config.SIDEBAR_W, bg="#FFFFFF",
                                highlightthickness=0, bd=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        tk.Frame(self, width=1, bg=T.LINE).place(x=config.SIDEBAR_W, y=0,
                                                width=1, height=config.WIN_H)

        logo = tk.Frame(self.sidebar, bg="#FFFFFF")
        logo.place(x=18, y=20, width=170, height=60)
        icon = W.EmojiLabel(logo, "🌍", 34, bg="#FFFFFF")
        icon.place(x=0, y=6)
        tk.Label(logo, text=config.APP_NAME, font=T.cn(16, "bold"), fg=T.TEXT,
                 bg="#FFFFFF").place(x=44, y=6)
        tk.Label(logo, text="三、四年级英语乐园", font=T.cn(9), fg=T.MUTED,
                 bg="#FFFFFF").place(x=44, y=34)

        y = 96
        for key, emoji, text in NAV:
            item = W.NavItem(self.sidebar, emoji, text, w=168, h=44,
                             command=lambda k=key: self.show(k))
            item.place(x=16, y=y)
            self._nav_items[key] = item
            y += 46

        # 学生卡
        card = W.Card(self.sidebar, 168, 78, r=16, fill=T.PRIMARY_SOFT, outline="",
                      pad=0, bg="#FFFFFF", shadow=False)
        card.place(x=16, y=config.WIN_H - 100)
        face = W.EmojiLabel(card, "🧒", 30, bg=T.PRIMARY_SOFT)
        face.place(x=14, y=22)
        self.sidebar_name = tk.Label(card, text=self.progress.student, font=T.cn(12, "bold"),
                                     fg=T.PRIMARY_DARK, bg=T.PRIMARY_SOFT)
        self.sidebar_name.place(x=58, y=16)
        self.sidebar_meta = tk.Label(card, text="⭐ 0  🌱 0 分钟", font=T.cn(9),
                                     fg=T.TEXT_SUB, bg=T.PRIMARY_SOFT)
        self.sidebar_meta.place(x=58, y=40)
        W.clickable(card, lambda: self.show("settings"))

        self.main = tk.Frame(self, bg=T.BG, highlightthickness=0, bd=0)
        self.main.place(x=config.SIDEBAR_W + 1, y=0,
                        width=config.WIN_W - config.SIDEBAR_W - 1, height=config.WIN_H)

    def refresh_sidebar(self):
        self.sidebar_name.configure(text=self.progress.student)
        self.sidebar_meta.configure(
            text="⭐ %d  🌱 %d 分钟" % (self.progress.total_stars(), self.progress.total_minutes()))

    # ---------- 路由 ----------
    def show(self, name, **state):
        self.state.update(state)
        self.audio.stop()
        if self.current is not None:
            self.current.destroy()
            self.current = None
        for k, item in self._nav_items.items():
            item.set_active(k == name)
        page_cls = PAGES[name]
        self.current = page_cls(self, self.main)
        self.current.place(x=0, y=0, width=config.WIN_W - config.SIDEBAR_W - 1,
                           height=config.WIN_H)
        self.refresh_sidebar()
        return self.current

    def goto_module(self, mid, page="learn", tab=None):
        m = self.content.module(mid)
        if not m:
            return
        st = {"grade": m.get("grade_id", self.state["grade"]), "module": mid}
        if tab:
            st["tab"] = tab
        self.progress.set_last(st["grade"], mid)
        self.show(page, **st)

    # ---------- 时间统计 ----------
    def _tick(self):
        try:
            now = time.time()
            delta = now - self._last_tick
            self._last_tick = now
            if not self.state.get("paused") and delta < 120:
                self.progress.add_seconds(delta)
                self.progress.save()
                self.refresh_sidebar()
                if hasattr(self.current, "on_tick"):
                    self.current.on_tick()
        except Exception:
            pass
        self.after(30000, self._tick)

    def on_close(self):
        try:
            delta = time.time() - self._last_tick
            if delta < 120:
                self.progress.add_seconds(delta)
            self.progress.save()
            self.audio.stop()
        except Exception:
            pass
        self.destroy()
