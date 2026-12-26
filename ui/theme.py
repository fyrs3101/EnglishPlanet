# -*- coding: utf-8 -*-
"""配色、字体、圆角图片与彩色 emoji 渲染工具。"""
import os
import tkinter as tk
from tkinter import font as tkfont

from PIL import Image, ImageDraw, ImageFont, ImageTk

import config

# ---------- 配色 ----------
BG = "#F3F6FF"
BG_SOFT = "#EAF0FF"
CARD = "#FFFFFF"
LINE = "#E3E9F8"
TEXT = "#26314F"
TEXT_SUB = "#5A6785"
MUTED = "#96A0BC"
PRIMARY = "#5B8DEF"
PRIMARY_DARK = "#3E6FD4"
PRIMARY_SOFT = "#E7EEFF"
MINT = "#38BFA0"
MINT_SOFT = "#DFF6EF"
ORANGE = "#FF9F43"
ORANGE_SOFT = "#FFF0DC"
PINK = "#FF7BA9"
PINK_SOFT = "#FFE8F0"
YELLOW = "#FFC94D"
YELLOW_SOFT = "#FFF6DC"
PURPLE = "#8C7BFF"
PURPLE_SOFT = "#EDEAFF"
RED = "#F2657A"
RED_SOFT = "#FFE9ED"

PALETTE = [PRIMARY, MINT, ORANGE, PINK, PURPLE, "#4FC3F7", "#FFB25E", "#7ED6A5"]

# ---------- 字体 ----------
_fonts_ready = False
FONT_CN = "Microsoft YaHei UI"
FONT_CN_ALT = "微软雅黑"
FONT_EN = "Comic Sans MS"


def init_fonts(root):
    global _fonts_ready, FONT_CN, FONT_EN
    if _fonts_ready:
        return
    families = set(tkfont.families(root))
    for cand in ("Microsoft YaHei UI", "微软雅黑", "Microsoft YaHei", "SimHei"):
        if cand in families:
            FONT_CN = cand
            break
    for cand in ("Comic Sans MS", "Segoe UI Semibold", "Segoe UI", "Arial"):
        if cand in families:
            FONT_EN = cand
            break
    _fonts_ready = True


def cn(size, weight="normal"):
    return (FONT_CN, size, weight) if weight != "normal" else (FONT_CN, size)


def en(size, weight="bold"):
    return (FONT_EN, size, weight) if weight != "normal" else (FONT_EN, size)


# ---------- 颜色工具 ----------
def _clamp(v):
    return max(0, min(255, int(v)))


def _rgb(hex_color):
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(c1, c2, t):
    a, b = _rgb(c1), _rgb(c2)
    return "#%02X%02X%02X" % tuple(_clamp(a[i] + (b[i] - a[i]) * t) for i in range(3))


def darken(c, t=0.12):
    return mix(c, "#000000", t)


def lighten(c, t=0.12):
    return mix(c, "#FFFFFF", t)


# ---------- 圆角图片 ----------
_img_cache = {}
_SS = 3


def round_photo(w, h, r, fill, outline=None, ow=1, shadow=False):
    """生成抗锯齿圆角矩形 PhotoImage（带缓存）。"""
    w, h, r = int(w), int(h), int(r)
    outline = outline or None
    key = (w, h, r, fill, outline, ow, shadow)
    if key in _img_cache:
        return _img_cache[key]
    W, H = w * _SS, h * _SS
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if shadow:
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ds = ImageDraw.Draw(sh)
        off = 3 * _SS
        ds.rounded_rectangle([off, off, W - 1, H - 1], radius=r * _SS,
                             fill=(70, 90, 150, 40))
        sh = sh.filter(_blur())
        img = Image.alpha_composite(img, sh)
        d = ImageDraw.Draw(img)
        box = [0, 0, W - 1 - off, H - 1 - off]
    else:
        box = [0, 0, W - 1, H - 1]
    d.rounded_rectangle(box, radius=r * _SS, fill=fill,
                        outline=outline, width=int(ow * _SS) if outline else 0)
    img = img.resize((w, h), Image.LANCZOS)
    photo = ImageTk.PhotoImage(img)
    _img_cache[key] = photo
    return photo


def _blur():
    from PIL import ImageFilter
    return ImageFilter.GaussianBlur(4)


_fade_cache = {}


def fade_photo(w, h, color):
    """生成从透明到实色的竖向渐变图，用于滚动区底部柔化。"""
    key = (int(w), int(h), color)
    if key in _fade_cache:
        return _fade_cache[key]
    w, h = int(w), int(h)
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    base = Image.new("RGB", (1, h), _rgb(color))
    mask = Image.new("L", (1, h))
    for y in range(h):
        mask.putpixel((0, y), int(255 * (y / max(1, h - 1)) ** 1.4))
    overlay = Image.merge("RGBA", (*base.split(), mask)).resize((w, h))
    photo = ImageTk.PhotoImage(overlay)
    _fade_cache[key] = photo
    return photo


# ---------- 彩色 emoji ----------
_emoji_cache = {}
_EMOJI_FONTS = [
    r"C:\Windows\Fonts\seguiemj.ttf",
    r"C:\Windows\Fonts\SEGUIEMJ.TTF",
]


def emoji_photo(ch, size, bg=None):
    """把 emoji 渲染成正方形彩色图片（不支持时返回 None）。"""
    key = (ch, int(size), bg)
    if key in _emoji_cache:
        return _emoji_cache[key]
    path = next((p for p in _EMOJI_FONTS if os.path.exists(p)), None)
    if not path:
        _emoji_cache[key] = None
        return None
    size = int(size)
    pad = int(size * 0.5)
    box = size + pad * 2
    try:
        font = ImageFont.truetype(path, int(size * 1.05))
        img = Image.new("RGBA", (box, box), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.text((pad, pad), ch, font=font, embedded_color=True, fill=(0, 0, 0, 255))
        bbox = img.getbbox()
        if bbox:
            img = img.crop(bbox)
        side = max(img.size)
        square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        square.paste(img, ((side - img.width) // 2, (side - img.height) // 2), img)
        square = square.resize((size, size), Image.LANCZOS)
        if bg:
            canvas = Image.new("RGBA", (size, size), _rgb(bg) + (255,))
            canvas.alpha_composite(square)
            square = canvas
        photo = ImageTk.PhotoImage(square)
    except Exception:
        photo = None
    _emoji_cache[key] = photo
    return photo


def load_asset_image(filename, size=None):
    """读取 assets/img 下的图片并缩放。"""
    path = os.path.join(config.IMG_DIR, filename)
    if not os.path.exists(path):
        return None
    try:
        img = Image.open(path).convert("RGBA")
        if size:
            img.thumbnail((size[0], size[1]), Image.LANCZOS)
        return ImageTk.PhotoImage(img)
    except Exception:
        return None
