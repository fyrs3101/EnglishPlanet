# -*- coding: utf-8 -*-
"""通用界面组件：圆角按钮、卡片、滚动区、进度条、导航项、飘花等。"""
import random
import tkinter as tk
from tkinter import font as tkfont

from . import theme as T


def _bg_of(widget, default=T.BG):
    try:
        c = widget["bg"]
        return c or default
    except Exception:
        return default


class RoundButton(tk.Canvas):
    def __init__(self, master, text="", command=None, w=160, h=46, r=None,
                 color=T.PRIMARY, fg="#FFFFFF", font=None, icon=None, icon_size=18,
                 bg=None, outline=None, radius=None):
        bg = bg or _bg_of(master)
        super().__init__(master, width=w, height=h, bg=bg, highlightthickness=0, bd=0,
                         takefocus=0)
        self._cw, self._ch = int(w), int(h)
        self._r = radius if radius is not None else (r if r is not None else min(h // 2, 18))
        self._color = color
        self._fg = fg
        self._font = font or T.cn(12, "bold")
        self._text = text
        self._icon = icon
        self._icon_size = icon_size
        self._outline = outline
        self._command = command
        self._enabled = True
        self._state = "normal"
        self._imgs = {}
        self._icon_img = T.emoji_photo(icon, icon_size) if icon else None
        self._bind_events()
        self._draw()

    # ---------- 绘制 ----------
    def _image(self, state):
        if state in self._imgs:
            return self._imgs[state]
        if state == "disabled":
            color = T.mix(self._color, "#DFE5F2", 0.72)
        elif state == "hover":
            color = T.darken(self._color, 0.09)
        else:
            color = self._color
        img = T.round_photo(self._cw, self._ch, self._r, color, self._outline)
        self._imgs[state] = img
        return img

    def _draw(self):
        self.delete("all")
        state = self._state if self._enabled else "disabled"
        self.create_image(self._cw // 2, self._ch // 2, image=self._image(state))
        fg = self._fg if self._enabled else "#FFFFFF"
        f = tkfont.Font(font=self._font)
        tw = f.measure(self._text) if self._text else 0
        total = tw + (self._icon_size + 7 if self._icon_img else 0)
        x = (self._cw - total) / 2
        if self._icon_img:
            self.create_image(x + self._icon_size / 2, self._ch / 2, image=self._icon_img)
            x += self._icon_size + 7
        if self._text:
            self.create_text(x, self._ch / 2 + 1, text=self._text, anchor="w",
                             font=self._font, fill=fg)

    # ---------- 交互 ----------
    def _bind_events(self):
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    def _on_enter(self, _=None):
        if not self._enabled:
            return
        self._state = "hover"
        self._draw()
        self.configure(cursor="hand2")

    def _on_leave(self, _=None):
        self._state = "normal"
        self._draw()
        self.configure(cursor="")

    def _on_press(self, _=None):
        if not self._enabled:
            return
        self._state = "press"
        self.move("all", 0, 1)

    def _on_release(self, e=None):
        if not self._enabled:
            return
        self._state = "hover"
        self._draw()
        inside = 0 <= (e.x if e else 0) <= self._cw and 0 <= (e.y if e else 0) <= self._ch
        if inside and self._command:
            self._command()

    def set_enabled(self, flag):
        self._enabled = bool(flag)
        self._draw()

    def set_text(self, text):
        self._text = text
        self._draw()

    def set_command(self, fn):
        self._command = fn

    def set_color(self, color):
        self._color = color
        self._imgs = {}
        self._draw()


class Card(tk.Frame):
    """固定尺寸圆角卡片，内部使用 .body 放内容。"""

    def __init__(self, master, w, h, r=18, fill=T.CARD, outline=T.LINE, pad=16,
                 bg=None, shadow=True):
        bg = bg or _bg_of(master)
        super().__init__(master, width=w, height=h, bg=bg, highlightthickness=0, bd=0)
        self.pack_propagate(False)
        self._bg_img = T.round_photo(w, h, r, fill, outline, 1, shadow)
        self._lbl = tk.Label(self, image=self._bg_img, bd=0, bg=bg, highlightthickness=0)
        self._lbl.place(x=0, y=0)
        self.body = tk.Frame(self, bg=fill, highlightthickness=0, bd=0)
        self.body.place(x=pad, y=pad, width=w - 2 * pad, height=h - 2 * pad)
        self.fill = fill


class ScrollArea(tk.Frame):
    """竖向滚动区域，内容放进 .inner。"""

    def __init__(self, master, w, h, bg=T.BG, fill=T.BG):
        super().__init__(master, width=w, height=h, bg=fill, highlightthickness=0, bd=0)
        self.pack_propagate(False)
        self.canvas = tk.Canvas(self, width=w, height=h, bg=fill,
                                highlightthickness=0, bd=0)
        self.canvas.place(x=0, y=0, width=w, height=h)
        self.inner = tk.Frame(self.canvas, bg=fill)
        self._win = self.canvas.create_window((0, 0), window=self.inner, anchor="nw",
                                              width=w)
        self.inner.bind("<Configure>", self._on_inner)
        self.canvas.bind("<Configure>", self._on_canvas)
        self.canvas.bind("<Enter>", lambda e: self._bind_wheel(True))
        self.canvas.bind("<Leave>", lambda e: self._bind_wheel(False))
        self._cw, self._ch = w, h
        self._bar = tk.Frame(self, bg=T.mix(T.PRIMARY, "#FFFFFF", 0.55), width=4)
        self._bar.place_forget()
        self._fade = tk.Label(self, bg=fill, bd=0)
        self._fade.place_forget()

    def _bind_wheel(self, on):
        if on:
            self.canvas.bind_all("<MouseWheel>", self._wheel)
        else:
            self.canvas.unbind_all("<MouseWheel>")

    def _wheel(self, e):
        first, last = self.canvas.yview()
        if first <= 0.0 and last >= 1.0:
            return
        self.canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")

    def _on_inner(self, _=None):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        total = max(1, self.inner.winfo_reqheight())
        if total <= self._ch:
            self._bar.place_forget()
            self._fade.place_forget()
        else:
            self._bar.place(x=self._cw - 6, y=8, width=4, height=max(30, int(self._ch * self._ch / total)))
            img = T.fade_photo(self._cw, 22, self.canvas["bg"])
            self._fade.configure(image=img)
            self._fade.image = img
            self._fade.place(x=0, y=self._ch - 22, width=self._cw, height=22)
            self._bar.lift()

    def _on_canvas(self, e):
        self.canvas.itemconfigure(self._win, width=e.width)

    def scroll_to_top(self):
        self.canvas.yview_moveto(0)


class ProgressBar(tk.Canvas):
    def __init__(self, master, w=220, h=10, color=T.PRIMARY, track=T.mix(T.PRIMARY, "#FFFFFF", 0.82),
                 bg=None, value=0.0):
        super().__init__(master, width=w, height=h, bg=bg or _bg_of(master),
                         highlightthickness=0, bd=0)
        self._cw, self._ch, self._color, self._track = w, h, color, track
        self._value = max(0.0, min(1.0, value))
        self._track_img = T.round_photo(w, h, h // 2, track)
        self._draw()

    def _draw(self):
        self.delete("all")
        self.create_image(self._cw // 2, self._ch // 2, image=self._track_img)
        w = int(self._cw * self._value)
        if w >= self._ch:
            self.create_image(w // 2, self._ch // 2, image=T.round_photo(w, self._ch, self._ch // 2, self._color))
        elif w > 0:
            self.create_rectangle(0, 0, w, self._ch, fill=self._color, outline="")

    def set(self, value):
        self._value = max(0.0, min(1.0, value))
        self._draw()


class NavItem(tk.Canvas):
    def __init__(self, master, emoji, text, command=None, w=168, h=44, active=False, bg="#FFFFFF"):
        super().__init__(master, width=w, height=h, bg=bg, highlightthickness=0, bd=0)
        self._cw, self._ch = w, h
        self._emoji, self._text = emoji, text
        self._command = command
        self._active = active
        self._hover = False
        self._icon = T.emoji_photo(emoji, 20)
        self._redraw()
        self.bind("<Enter>", self._enter)
        self.bind("<Leave>", self._leave)
        self.bind("<Button-1>", lambda e: command and command())

    def _redraw(self):
        self.delete("all")
        if self._active:
            self.create_image(self._cw // 2, self._ch // 2, image=T.round_photo(self._cw, self._ch, 14, T.PRIMARY_SOFT))
            fg, font = T.PRIMARY_DARK, T.cn(13, "bold")
        elif self._hover:
            self.create_image(self._cw // 2, self._ch // 2, image=T.round_photo(self._cw, self._ch, 14, "#F4F7FF"))
            fg, font = T.TEXT, T.cn(13)
        else:
            fg, font = T.TEXT_SUB, T.cn(13)
        if self._icon:
            self.create_image(22, self._ch // 2, image=self._icon)
        else:
            self.create_text(22, self._ch // 2, text=self._emoji, font=T.cn(14))
        self.create_text(42, self._ch // 2, text=self._text, anchor="w", font=font, fill=fg)

    def _enter(self, _=None):
        self._hover = True
        self._redraw()
        self.configure(cursor="hand2")

    def _leave(self, _=None):
        self._hover = False
        self._redraw()

    def set_active(self, flag):
        self._active = flag
        self._redraw()


class Chip(tk.Canvas):
    """小标签 / 可选中的胶囊。"""

    def __init__(self, master, text, w=120, h=34, color=T.PRIMARY, active=False,
                 command=None, bg=None, font=None):
        super().__init__(master, width=w, height=h, bg=bg or _bg_of(master),
                         highlightthickness=0, bd=0)
        self._cw, self._ch, self._text = w, h, text
        self._color = color
        self._active = active
        self._command = command
        self._font = font or T.cn(12, "bold")
        self._draw()
        if command:
            self.bind("<Button-1>", lambda e: command())
            self.bind("<Enter>", lambda e: self.configure(cursor="hand2"))
            self.bind("<Leave>", lambda e: self.configure(cursor=""))

    def _draw(self):
        self.delete("all")
        fill = self._color if self._active else T.mix(self._color, "#FFFFFF", 0.86)
        fg = "#FFFFFF" if self._active else T.darken(self._color, 0.18)
        self.create_image(self._cw // 2, self._ch // 2, image=T.round_photo(self._cw, self._ch, self._ch // 2, fill))
        self.create_text(self._cw // 2, self._ch // 2 + 1, text=self._text, font=self._font, fill=fg)

    def set_active(self, flag):
        self._active = flag
        self._draw()


class EmojiLabel(tk.Label):
    def __init__(self, master, emoji, size, bg=None, **kw):
        bg = bg or _bg_of(master)
        img = T.emoji_photo(emoji, size, bg)
        if img:
            super().__init__(master, image=img, bg=bg, bd=0, highlightthickness=0, **kw)
            self.image = img
        else:
            super().__init__(master, text=emoji, font=T.cn(int(size * 0.6)), bg=bg,
                             bd=0, highlightthickness=0, **kw)


def label(master, text, font=None, fg=T.TEXT, bg=None, **kw):
    bg = bg or _bg_of(master)
    return tk.Label(master, text=text, font=font or T.cn(12), fg=fg, bg=bg,
                    bd=0, highlightthickness=0, **kw)


def hline(master, w, color=T.LINE, bg=None):
    c = tk.Canvas(master, width=w, height=1, bg=bg or _bg_of(master),
                  highlightthickness=0, bd=0)
    c.create_line(0, 0, w, 0, fill=color)
    return c


class Toast:
    """轻提示条。"""

    def __init__(self, parent, text, kind="ok", ms=1300):
        color = {"ok": T.MINT, "warn": T.ORANGE, "err": T.RED, "info": T.PRIMARY}.get(kind, T.PRIMARY)
        f = tkfont.Font(font=T.cn(13, "bold"))
        w = f.measure(text) + 56
        h = 40
        card = tk.Frame(parent, bg=color)
        lbl = tk.Label(card, text=text, font=T.cn(13, "bold"), fg="#FFFFFF", bg=color)
        lbl.pack(padx=20, pady=8)
        card.place(relx=0.5, rely=0.86, anchor="center")
        card.lift()
        parent.after(ms, card.destroy)


def clickable(widget, fn, cursor="hand2"):
    """让一个容器及其所有子控件都可以点击。"""
    try:
        widget.configure(cursor=cursor)
    except Exception:
        pass
    widget.bind("<Button-1>", lambda e: fn())
    for child in widget.winfo_children():
        clickable(child, fn, cursor)


class Confetti(tk.Canvas):
    """撒花动画覆盖层。"""

    def __init__(self, parent, w=1160, h=700, count=60):
        super().__init__(parent, width=w, height=h, bg=T.BG, highlightthickness=0, bd=0)
        self.place(x=0, y=0, width=w, height=h)
        self.tk.call("raise", self._w)
        self._items = []
        colors = [T.PRIMARY, T.MINT, T.ORANGE, T.PINK, T.YELLOW, T.PURPLE, "#4FC3F7"]
        for _ in range(count):
            x = random.randint(0, w)
            y = random.randint(-h // 2, 0)
            s = random.randint(7, 14)
            c = random.choice(colors)
            shape = random.choice(["rect", "oval"])
            if shape == "rect":
                i = self.create_rectangle(x, y, x + s, y + s * 0.6, fill=c, outline="")
            else:
                i = self.create_oval(x, y, x + s, y + s, fill=c, outline="")
            self._items.append((i, random.uniform(3, 8), random.uniform(-1.4, 1.4)))
        self._frames = 0
        self._tick()

    def _tick(self):
        self._frames += 1
        for i, vy, vx in self._items:
            self.move(i, vx, vy)
        if self._frames < 55:
            self.after(28, self._tick)
        else:
            self.destroy()
