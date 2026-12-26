# -*- coding: utf-8 -*-
"""学习进度、错词本、打卡与统计。"""
import copy
import datetime

import config


def today_str():
    return datetime.date.today().isoformat()


class Progress:
    def __init__(self):
        self.data = config.load_json(config.PROGRESS_FILE, copy.deepcopy(config.DEFAULT_PROGRESS))
        self._normalize()
        self.session_wrong = []

    def _normalize(self):
        base = copy.deepcopy(config.DEFAULT_PROGRESS)
        for k, v in base.items():
            if k not in self.data:
                self.data[k] = v
        for k, v in base["settings"].items():
            self.data["settings"].setdefault(k, v)
        if not isinstance(self.data.get("mastered"), list):
            self.data["mastered"] = []

    def save(self):
        config.save_json(config.PROGRESS_FILE, self.data)

    # ---------- 学生与设置 ----------
    @property
    def student(self):
        return self.data.get("student", "小朋友")

    @student.setter
    def student(self, name):
        self.data["student"] = (name or "小朋友").strip()[:12]
        self.save()

    @property
    def settings(self):
        return self.data["settings"]

    def set_setting(self, key, value):
        self.data["settings"][key] = value
        self.save()

    @property
    def last(self):
        return self.data.get("last", {"grade": "g3a", "module": "g3a_m1"})

    def set_last(self, gid, mid):
        self.data["last"] = {"grade": gid, "module": mid}
        self.save()

    # ---------- 单词掌握 ----------
    @staticmethod
    def word_key(mid, word):
        return "%s:%s" % (mid, word)

    def is_mastered(self, mid, word):
        return self.word_key(mid, word) in self.data["mastered"]

    def toggle_mastered(self, mid, word):
        key = self.word_key(mid, word)
        if key in self.data["mastered"]:
            self.data["mastered"].remove(key)
            self.save()
            return False
        self.data["mastered"].append(key)
        self.save()
        return True

    def mastered_in_module(self, mid):
        return sum(1 for k in self.data["mastered"] if k.startswith(mid + ":"))

    # ---------- 错词 ----------
    def add_wrong(self, word):
        w = self.data["wrong"]
        w[word] = w.get(word, 0) + 1
        if word not in self.session_wrong:
            self.session_wrong.append(word)
        self.save()

    def remove_wrong(self, word):
        if word in self.data["wrong"]:
            self.data["wrong"].pop(word, None)
            self.data["wrong"].pop(" ", None)
            self.save()

    def wrong_words(self, limit=40):
        items = sorted(self.data["wrong"].items(), key=lambda kv: -kv[1])
        return items[:limit]

    # ---------- 星星 / 记录 ----------
    def stars(self, mid):
        return int(self.data["stars"].get(mid, 0))

    def set_stars(self, mid, n):
        old = self.stars(mid)
        if n > old:
            self.data["stars"][mid] = n
            self.save()
        return max(old, n)

    def total_stars(self):
        return sum(int(v) for v in self.data["stars"].values())

    def add_record(self, kind, name, right, total, mid=None):
        rec = {
            "t": datetime.datetime.now().strftime("%m-%d %H:%M"),
            "kind": kind,
            "name": name,
            "right": right,
            "total": total,
        }
        self.data["records"].insert(0, rec)
        self.data["records"] = self.data["records"][:80]
        day = self.day()
        day["right"] = day.get("right", 0) + right
        day["total"] = day.get("total", 0) + total
        self.save()

    def records(self, n=8):
        return self.data["records"][:n]

    # ---------- 每日打卡 ----------
    def day(self, d=None):
        key = d or today_str()
        return self.data["days"].setdefault(key, {"seconds": 0, "words": 0, "right": 0, "total": 0})

    def add_seconds(self, sec):
        if sec <= 0:
            return
        self.day()["seconds"] = self.day().get("seconds", 0) + int(sec)

    def add_words(self, n):
        self.day()["words"] = self.day().get("words", 0) + int(n)

    def today_words(self):
        return self.day().get("words", 0)

    def today_minutes(self):
        return int(round(self.day().get("seconds", 0) / 60.0))

    def total_minutes(self):
        return int(round(sum(v.get("seconds", 0) for v in self.data["days"].values()) / 60.0))

    def streak(self):
        days = {k for k, v in self.data["days"].items()
                if v.get("seconds", 0) > 0 or v.get("total", 0) > 0 or v.get("words", 0) > 0}
        if not days:
            return 0
        n = 0
        d = datetime.date.today()
        if d.isoformat() not in days:
            d -= datetime.timedelta(days=1)
        while d.isoformat() in days:
            n += 1
            d -= datetime.timedelta(days=1)
        return n

    def accuracy(self):
        right = sum(v.get("right", 0) for v in self.data["days"].values())
        total = sum(v.get("total", 0) for v in self.data["days"].values())
        return right, total, (right / total if total else 0.0)

    def reset(self):
        self.data = copy.deepcopy(config.DEFAULT_PROGRESS)
        self.save()
