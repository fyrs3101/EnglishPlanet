# -*- coding: utf-8 -*-
"""全局配置：路径、常量、默认值。"""
import os
import sys
import json

APP_NAME = "英语小星球"
APP_SUBTITLE = "三、四年级英语学习乐园"
APP_VERSION = "1.0.0"
APP_AUTHOR = "皖北大先生"
APP_COPYRIGHT = "© 2026 皖北大先生  版权所有"

FROZEN = getattr(sys, "frozen", False)
if FROZEN:
    RES_BASE = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(sys.executable)))
else:
    RES_BASE = os.path.dirname(os.path.abspath(__file__))

ASSETS_DIR = os.path.join(RES_BASE, "assets")
CONTENT_DIR = os.path.join(RES_BASE, "data", "content")
AUDIO_DIR = os.path.join(ASSETS_DIR, "audio")
SFX_DIR = os.path.join(ASSETS_DIR, "sfx")
IMG_DIR = os.path.join(ASSETS_DIR, "img")


def _writable_dir():
    """进度文件保存位置：优先软件所在目录，不可写则用用户目录。"""
    candidates = []
    if FROZEN:
        candidates.append(os.path.join(os.path.dirname(os.path.abspath(sys.executable)), "数据"))
    else:
        candidates.append(os.path.join(RES_BASE, "data"))
    candidates.append(os.path.join(os.path.expanduser("~"), ".english_planet"))
    for d in candidates:
        try:
            os.makedirs(d, exist_ok=True)
            probe = os.path.join(d, ".w")
            with open(probe, "w") as f:
                f.write("1")
            os.remove(probe)
            return d
        except Exception:
            continue
    return os.path.expanduser("~")


DATA_DIR = _writable_dir()
PROGRESS_FILE = os.path.join(DATA_DIR, "progress.json")

WIN_W, WIN_H = 1160, 700
SIDEBAR_W = 200

GRADES = [
    ("g3a", "三年级上"),
    ("g3b", "三年级下"),
    ("g4a", "四年级上"),
    ("g4b", "四年级下"),
]

DEFAULT_PROGRESS = {
    "student": "小朋友",
    "settings": {"goal": 10, "sfx": True, "show_cn": True, "auto_play": True},
    "mastered": [],
    "wrong": {},
    "stars": {},
    "records": [],
    "days": {},
    "last": {"grade": "g3a", "module": "g3a_m1"},
}


def load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def save_json(path, data):
    tmp = path + ".tmp"
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        os.replace(tmp, path)
        return True
    except Exception:
        return False
