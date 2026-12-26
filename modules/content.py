# -*- coding: utf-8 -*-
"""课程内容读取与索引。"""
import glob
import json
import os

import config


class Content:
    def __init__(self):
        self.grades = []
        self.grammar = []
        self.gmap = {}
        self.mmap = {}
        self._load()

    def _load(self):
        for gid, gname in config.GRADES:
            path = os.path.join(config.CONTENT_DIR, gid + ".json")
            data = config.load_json(path, {"modules": []})
            data["id"] = gid
            data["short"] = dict(config.GRADES).get(gid, gid)
            self.grades.append(data)
            for m in data.get("modules", []):
                m["grade_id"] = gid
                self.mmap[m["id"]] = m
        gpath = os.path.join(config.CONTENT_DIR, "grammar.json")
        self.grammar = config.load_json(gpath, {"grammar": []}).get("grammar", [])
        for t in self.grammar:
            self.gmap[t["id"]] = t

    # ---------- 查询 ----------
    def grade(self, gid):
        for g in self.grades:
            if g["id"] == gid:
                return g
        return self.grades[0]

    def modules(self, gid):
        return self.grade(gid).get("modules", [])

    def module(self, mid):
        return self.mmap.get(mid)

    def module_grammar(self, mid):
        m = self.module(mid) or {}
        return [self.gmap[g] for g in m.get("g", []) if g in self.gmap]

    def words(self, mid):
        m = self.module(mid) or {}
        return m.get("words", [])

    def all_words(self):
        out = []
        for g in self.grades:
            for m in g.get("modules", []):
                for w in m.get("words", []):
                    out.append((m["id"], w))
        return out

    def word_pool(self, mid):
        """同册其他单元的单词，用来做干扰项。"""
        m = self.module(mid) or {}
        pool = []
        for mod in self.modules(m.get("grade_id", "")):
            if mod["id"] == mid:
                continue
            pool.extend(mod.get("words", []))
        if len(pool) < 8:
            pool = [w for _, w in self.all_words()]
        return pool

    def total_words(self):
        return len(self.all_words())

    def module_count(self):
        return len(self.mmap)

    def first_module(self, gid):
        mods = self.modules(gid)
        return mods[0]["id"] if mods else ""

    def next_module(self, mid):
        ids = [m["id"] for g in self.grades for m in g.get("modules", [])]
        if mid in ids:
            i = ids.index(mid)
            if i + 1 < len(ids):
                return ids[i + 1]
        return None

    def prev_module(self, mid):
        ids = [m["id"] for g in self.grades for m in g.get("modules", [])]
        if mid in ids:
            i = ids.index(mid)
            if i > 0:
                return ids[i - 1]
        return None

    def grammar_by_level(self, level):
        return [t for t in self.grammar if t.get("level") == level]
