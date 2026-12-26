# -*- coding: utf-8 -*-
"""游戏闯关：听音选词、看词选义、拼写、配对、单元闯关、错词复习。"""
import random
import tkinter as tk

from modules import quizgen

from . import theme as T
from . import widgets as W
from .selectors import ModuleSelector


class PlayPage(tk.Frame):
    def __init__(self, app, master):
        super().__init__(master, bg=T.BG, highlightthickness=0, bd=0)
        self.app = app
        self.p = app.progress
        self.mid = app.state["module"]
        mode = app.state.get("play_mode", "hub")
        if mode == "hub":
            self._build_hub()
        elif mode == "challenge":
            self._start_challenge()
        elif mode == "wrong":
            self._start_wrong()
        elif mode.startswith("match"):
            self._start_match()
        else:
            self._start_game(mode)

    # ================= 游戏大厅 =================
    def _build_hub(self):
        mod = self.app.content.module(self.mid) or {}
        tk.Label(self, text="游戏闯关", font=T.cn(24, "bold"), fg=T.TEXT, bg=T.BG).place(x=24, y=16)
        tk.Label(self, text="边玩边记，把单词和句型练成“脱口而出”", font=T.cn(11),
                 fg=T.MUTED, bg=T.BG).place(x=26, y=56)

        self.selector = ModuleSelector(self, self.app, self._on_module, width=912)
        self.selector.place(x=24, y=82)

        games = [
            ("🔊", "听音选词", "听到单词，从 4 个里选出它", T.PRIMARY, "listen"),
            ("👀", "看词选义", "看英文，选出正确的中文意思", T.MINT, "meaning"),
            ("⌨️", "拼写挑战", "把打乱的字母排成正确的单词", T.ORANGE, "spell"),
            ("🃏", "单词配对", "翻牌配对，英汉连连看", T.PURPLE, "match"),
        ]
        for i, (emoji, name, desc, color, kind) in enumerate(games):
            x = 24 + (i % 2) * 468
            y = 186 + (i // 2) * 162
            self._game_card(x, y, emoji, name, desc, color, kind)

        banner = W.Card(self, 912, 110, r=22, fill=T.mix(T.ORANGE, "#FFFFFF", 0.86),
                        outline="", pad=0)
        banner.place(x=24, y=520)
        W.EmojiLabel(banner.body, "🏆", 44, bg=banner.fill).place(x=24, y=30)
        tk.Label(banner.body, text="单元闯关挑战", font=T.cn(17, "bold"), fg=T.darken(T.ORANGE, 0.35),
                 bg=banner.fill).place(x=86, y=24)
        stars = self.p.stars(self.mid)
        tk.Label(banner.body, text="%s · 最好成绩 %s · 10 题 3 条命" % (mod.get("tc", ""), "⭐" * stars or "暂无"),
                 font=T.cn(11), fg=T.darken(T.ORANGE, 0.2), bg=banner.fill).place(x=86, y=56)
        W.RoundButton(banner.body, "开始挑战", icon="🚀", w=150, h=48, radius=24, color=T.ORANGE,
                      command=lambda: self.app.show("play", play_mode="challenge", module=self.mid),
                      font=T.cn(13, "bold"), bg=banner.fill).place(x=720, y=30)

    def _game_card(self, x, y, emoji, name, desc, color, kind):
        card = W.Card(self, 444, 146, r=22, fill=T.CARD, outline=T.LINE, pad=0)
        card.place(x=x, y=y)
        body = card.body
        c = tk.Canvas(body, width=56, height=56, bg=T.CARD, highlightthickness=0, bd=0)
        c.place(x=22, y=28)
        img = T.round_photo(56, 56, 18, T.mix(color, "#FFFFFF", 0.82))
        c.create_image(28, 28, image=img)
        c.image = img
        icon = T.emoji_photo(emoji, 30)
        if icon:
            c.create_image(28, 28, image=icon)
            c.icon = icon
        tk.Label(body, text=name, font=T.cn(16, "bold"), fg=T.TEXT, bg=T.CARD).place(x=92, y=30)
        tk.Label(body, text=desc, font=T.cn(11), fg=T.MUTED, bg=T.CARD).place(x=92, y=62)
        tk.Label(body, text="开始 →", font=T.cn(11, "bold"), fg=color, bg=T.CARD).place(x=92, y=92)
        W.clickable(card, lambda: self.app.show("play", play_mode=kind, module=self.mid))

    def _on_module(self, gid, mid):
        self.app.show("play", play_mode="hub")

    # ================= 启动各类玩法 =================
    def _start_game(self, kind):
        mid = self.mid
        rng = random.Random()
        qs = quizgen.build_game_round(mid, kind, self.app.content, rng, n=8)
        title = {"listen": "听音选词", "meaning": "看词选义", "spell": "拼写挑战"}.get(kind, "练习")
        QuizView(self, mode="game", questions=qs, title=title, mid=mid,
                 on_exit=lambda: self.app.show("play", play_mode="hub"),
                 on_retry=lambda: self.app.show("play", play_mode=kind, module=mid)).place(
            x=0, y=0, width=959, height=700)

    def _start_challenge(self):
        mid = self.mid
        rng = random.Random()
        qs = quizgen.build_challenge(mid, self.app.content, rng, n=10)
        QuizView(self, mode="challenge", questions=qs, title="单元闯关", mid=mid,
                 on_exit=lambda: self.app.show("play", play_mode="hub"),
                 on_retry=lambda: self.app.show("play", play_mode="challenge", module=mid)).place(
            x=0, y=0, width=959, height=700)

    def _start_wrong(self):
        items = self.p.wrong_words(8)
        words = []
        for w, _ in items:
            for _, wd in self.app.content.all_words():
                if wd["w"] == w:
                    words.append(wd)
                    break
        if not words:
            self._build_empty("错词本是空的", "先去单词乐园和闯关里练一练吧", "去单词乐园",
                              lambda: self.app.show("learn"))
            return
        rng = random.Random()
        qs = quizgen.build_wrong_review(words, self.app.content, rng, n=len(words))
        QuizView(self, mode="wrong", questions=qs, title="错词复习", mid=self.mid,
                 on_exit=lambda: self.app.show("play", play_mode="hub"),
                 on_retry=lambda: self.app.show("play", play_mode="wrong", module=self.mid)).place(
            x=0, y=0, width=959, height=700)

    def _start_match(self):
        MatchView(self, mid=self.mid,
                  on_exit=lambda: self.app.show("play", play_mode="hub")).place(
            x=0, y=0, width=959, height=700)

    def _build_empty(self, title, sub, btn_text, cb):
        tk.Label(self, text=title, font=T.cn(20, "bold"), fg=T.TEXT, bg=T.BG).place(x=24, y=100)
        tk.Label(self, text=sub, font=T.cn(12), fg=T.MUTED, bg=T.BG).place(x=24, y=140)
        W.RoundButton(self, btn_text, w=160, h=44, radius=22, color=T.PRIMARY,
                      command=cb, font=T.cn(12, "bold")).place(x=24, y=190)


class QuizView(tk.Frame):
    """答题界面（游戏 / 闯关 / 错词复习通用）。"""

    def __init__(self, master, mode="game", questions=None, title="", mid=None, on_exit=None,
                 on_retry=None):
        super().__init__(master, bg=T.BG, highlightthickness=0, bd=0)
        self.app = master.app
        self.p = self.app.progress
        self.mode = mode
        self.qs = questions or []
        self.title = title
        self.mid = mid
        self.on_exit = on_exit
        self.on_retry = on_retry
        self.idx = -1
        self.right = 0
        self.wrong = 0
        self.lives = 3
        self.answered = False
        self.typed = []
        self.tiles = []
        self._build_frame()
        self.next_question()

    # ---------- 框架 ----------
    def _build_frame(self):
        top = tk.Frame(self, bg=T.BG, height=64)
        top.place(x=0, y=0, width=959, height=64)
        W.RoundButton(top, "返回", icon="⬅️", w=96, h=38, radius=19, color="#FFFFFF",
                      fg=T.TEXT_SUB, outline=T.LINE, command=self._exit,
                      font=T.cn(11, "bold"), bg=T.BG).place(x=24, y=14)
        tk.Label(top, text=self.title, font=T.cn(17, "bold"), fg=T.TEXT, bg=T.BG).place(x=136, y=20)
        self.hud = tk.Label(top, text="", font=T.cn(12, "bold"), fg=T.TEXT_SUB, bg=T.BG,
                            anchor="e")
        self.hud.place(x=536, y=21, width=240, height=24)
        self.hearts = tk.Label(top, text="♥ ♥ ♥" if self.mode == "challenge" else "",
                               font=T.cn(15), fg=T.RED, bg=T.BG, anchor="e")
        self.hearts.place(x=780, y=17, width=120, height=28)

        self.bar = W.ProgressBar(self, w=911, h=10, color=T.PRIMARY, value=0)
        self.bar.place(x=24, y=64)

        self.card = W.Card(self, 911, 190, r=22, fill=T.CARD, outline=T.LINE, pad=0)
        self.card.place(x=24, y=92)
        self.card_emoji = tk.Label(self.card.body, bg=T.CARD, bd=0)
        self.card_emoji.place(x=24, y=46, width=92, height=92)
        self.prompt = tk.Label(self.card.body, text="", font=T.cn(20, "bold"), fg=T.TEXT,
                               bg=T.CARD, wraplength=740, justify="left")
        self.prompt.place(x=132, y=44)
        self.sub = tk.Label(self.card.body, text="", font=T.cn(12), fg=T.MUTED, bg=T.CARD,
                            wraplength=700, justify="left")
        self.sub.place(x=134, y=84)
        self.audio_btn = W.RoundButton(self.card.body, "再听一次", icon="🔊", w=146, h=40,
                                       radius=20, color=T.PRIMARY_SOFT, fg=T.PRIMARY_DARK,
                                       command=self._play_audio, font=T.cn(12, "bold"), bg=T.CARD)
        self.audio_btn.place(x=132, y=124)

        self.opt_area = tk.Frame(self, bg=T.BG)
        self.opt_area.place(x=24, y=300, width=911, height=228)

        self.spell_area = tk.Frame(self, bg=T.BG)

        self.feedback = tk.Frame(self, bg=T.BG)
        self.feedback.place(x=24, y=546, width=911, height=120)

        self.hint = tk.Label(self, text="", font=T.cn(10), fg=T.MUTED, bg=T.BG)
        self.hint.place(x=24, y=674)

    # ---------- 流程 ----------
    def next_question(self):
        self.idx += 1
        self.answered = False
        for f in (self.opt_area, self.spell_area, self.feedback):
            for w in list(f.winfo_children()):
                w.destroy()
        if self.idx >= len(self.qs):
            self._finish()
            return
        q = self.qs[self.idx]
        self.q = q
        self.bar.set(self.idx / max(1, len(self.qs)))
        self.hud.configure(text="第 %d / %d 题 · 答对 %d" % (self.idx + 1, len(self.qs), self.right))
        if self.mode == "challenge":
            self.hearts.configure(text="♥ " * self.lives + "♡ " * (3 - self.lives))
        self.prompt.configure(text=q["prompt"])
        self.sub.configure(text=q.get("sub", "") or "")
        word = q.get("word")
        img = T.emoji_photo(word.get("e", "❓"), 84) if word else None
        if img:
            self.card_emoji.configure(image=img, text="")
            self.card_emoji.image = img
        else:
            self.card_emoji.configure(image="", text="❓" if not word else "", font=T.cn(40))
        self.audio_btn.place_forget()
        if q.get("audio"):
            self.audio_btn.place(x=132, y=124)
            if self.p.settings.get("auto_play", True):
                self.after(220, self._play_audio)
        if q["kind"] == "spell":
            self.hint.configure(text="先听发音，再按顺序点字母；点错了可以「删除」重来")
            self._build_spell(q)
        else:
            self.spell_area.place_forget()
            self.opt_area.place(x=24, y=300, width=911, height=228)
            self._build_options(q)
            self.hint.configure(text={
                "listen": "听不清就多点两次 🔊，耳朵比眼睛更懂英语",
                "meaning": "先读英文，想一想意思，再选中文",
                "grammar": "读懂整句，注意主语和时态再作答",
            }.get(q["kind"], ""))

    def _play_audio(self):
        if self.q.get("audio"):
            self.app.audio.speak(self.q["audio"])

    # ---------- 选择题 ----------
    def _build_options(self, q):
        w, h = 444, 100
        self._opt_disp = []
        for i, opt in enumerate(q["options"]):
            x = (i % 2) * 468
            y = (i // 2) * 118
            is_en = q["kind"] in ("listen",)
            font = T.en(19) if is_en else T.cn(16, "bold")
            disp = "%s.  %s" % ("ABCD"[i], opt)
            self._opt_disp.append(disp)
            btn = W.RoundButton(self.opt_area, disp, w=w, h=h, radius=20, color="#FFFFFF",
                                fg=T.TEXT, outline=T.LINE, font=font, bg=T.BG)
            btn.set_command(lambda k=i: self.answer(k))
            btn.place(x=x, y=y)
        self._opts = [c for c in self.opt_area.winfo_children()]

    def answer(self, i, btn=None):
        if self.answered:
            return
        self.answered = True
        q = self.q
        ok = (i == q["correct"])
        opts = [c for c in self.opt_area.winfo_children()]
        for k, b in enumerate(opts):
            if k == q["correct"]:
                b.set_color(T.MINT)
                b._fg = "#FFFFFF"
                b.set_text(self._opt_disp[k])
            elif k == i:
                b.set_color(T.RED)
                b._fg = "#FFFFFF"
                b.set_text(self._opt_disp[k])
            b._enabled = False
        if ok:
            self.right += 1
            self.app.audio.sfx("correct")
            self._feedback(True, q.get("why", ""))
        else:
            self.wrong += 1
            self.app.audio.sfx("wrong")
            if self.mode == "challenge":
                self.lives -= 1
                if self.lives <= 0:
                    self.qs = self.qs[:self.idx + 1]
                self.hearts.configure(text="♥ " * max(0, self.lives) + "♡ " * (3 - max(0, self.lives)))
            if q.get("word"):
                self.p.add_wrong(q["word"]["w"])
            self._feedback(False, q.get("why", ""))
        if self.mode == "wrong" and ok and q.get("word"):
            self.p.remove_wrong(q["word"]["w"])
        self.hud.configure(text="第 %d / %d 题 · 答对 %d" % (self.idx + 1, len(self.qs), self.right))

    def _feedback(self, ok, why):
        color = T.MINT_SOFT if ok else T.RED_SOFT
        fg = T.darken(T.MINT, 0.35) if ok else T.darken(T.RED, 0.2)
        card = W.Card(self.feedback, 911, 96, r=20, fill=color, outline="", pad=0)
        card.place(x=0, y=0)
        title = "太棒了！答对啦 🎉" if ok else "再想一想，正确答案已标出 💡"
        tk.Label(card.body, text=title, font=T.cn(14, "bold"), fg=fg, bg=color).place(x=24, y=18)
        tk.Label(card.body, text=why, font=T.cn(11), fg=T.TEXT_SUB, bg=color,
                 wraplength=640, justify="left").place(x=24, y=50)
        last = self.idx >= len(self.qs) - 1 or (self.mode == "challenge" and self.lives <= 0)
        W.RoundButton(card.body, "看结果" if last else "下一题", w=124, h=42, radius=21,
                      color=T.MINT if ok else T.PRIMARY, command=self.next_question,
                      font=T.cn(12, "bold"), bg=color).place(x=760, y=27)
        self.hint.configure(text="按 Enter 键也可以进入下一题")
        self.bind_all("<Return>", lambda e: self.next_question() if self.answered else None)

    # ---------- 拼写题 ----------
    def _build_spell(self, q):
        self.opt_area.place_forget()
        self.spell_area.place(x=24, y=296, width=911, height=260)
        word = q["word"]
        ans = q["answer"]
        tk.Label(self.spell_area, text="中文意思：%s　·　%d 个字母" % (word["c"], len(ans)),
                 font=T.cn(13, "bold"), fg=T.PRIMARY_DARK, bg=T.BG).place(x=0, y=0)
        self.slots = []
        self.slot_w, self.slot_h, self.slot_gap = 46, 54, 8
        n = max(1, len(ans))
        total = n * self.slot_w + (n - 1) * self.slot_gap
        sx = (911 - total) // 2
        for i in range(n):
            c = tk.Canvas(self.spell_area, width=self.slot_w, height=self.slot_h,
                          bg=T.BG, highlightthickness=0, bd=0)
            c.place(x=sx + i * (self.slot_w + self.slot_gap), y=18)
            c.create_image(self.slot_w // 2, self.slot_h // 2,
                           image=T.round_photo(self.slot_w, self.slot_h, 12, "#FFFFFF",
                                               T.mix(T.PRIMARY, "#FFFFFF", 0.55)))
            self.slots.append(c)
        self.typed = []
        self.tiles = []
        letters = list(q["letters"])
        per = 9
        for r in range((len(letters) + per - 1) // per):
            chunk = letters[r * per:(r + 1) * per]
            total = len(chunk) * 66 - 10
            x0 = (911 - total) // 2
            for j, ch in enumerate(chunk):
                i = r * per + j
                btn = W.RoundButton(self.spell_area, ch, w=56, h=56, radius=16,
                                    color=T.PRIMARY_SOFT, outline=T.mix(T.PRIMARY, "#FFFFFF", 0.7),
                                    fg=T.PRIMARY_DARK, font=T.en(20), bg=T.BG)
                btn.set_command(lambda k=i, c=ch: self._type_letter(k, c))
                btn.place(x=x0 + j * 66, y=84 + r * 64)
                self.tiles.append(btn)
        row_y = 84 + ((len(letters) + per - 1) // per) * 64
        W.RoundButton(self.spell_area, "删除", w=96, h=40, radius=20, color="#FFFFFF",
                      fg=T.TEXT_SUB, outline=T.LINE, command=self._backspace,
                      font=T.cn(11, "bold"), bg=T.BG).place(x=340, y=row_y)
        W.RoundButton(self.spell_area, "清空", w=88, h=40, radius=20, color="#FFFFFF",
                      fg=T.TEXT_SUB, outline=T.LINE, command=self._clear,
                      font=T.cn(11, "bold"), bg=T.BG).place(x=444, y=row_y)
        W.RoundButton(self.spell_area, "检查", icon="✅", w=124, h=40, radius=20, color=T.MINT,
                      command=self._check_spell, font=T.cn(12, "bold"), bg=T.BG).place(
            x=540, y=row_y)
        self._update_slots()

    def _type_letter(self, k, ch):
        if self.answered or k in self.typed:
            return
        self.typed.append(k)
        self.tiles[k].set_enabled(False)
        self.tiles[k].set_color(T.mix(T.PRIMARY, "#FFFFFF", 0.72))
        self.app.audio.sfx("click")
        self._update_slots()

    def _backspace(self):
        if self.answered or not self.typed:
            return
        k = self.typed.pop()
        self.tiles[k].set_enabled(True)
        self.tiles[k].set_color(T.PRIMARY_SOFT)
        self._update_slots()

    def _clear(self):
        if self.answered:
            return
        for k in self.typed:
            self.tiles[k].set_enabled(True)
            self.tiles[k].set_color(T.PRIMARY_SOFT)
        self.typed = []
        self._update_slots()

    def _typed_text(self):
        return "".join(self.q["letters"][k] for k in self.typed)

    def _update_slots(self, color=None):
        text = self._typed_text()
        ans = self.q["answer"]
        for i, c in enumerate(self.slots):
            c.delete("ch")
            if i < len(text):
                c.create_text(self.slot_w // 2, self.slot_h // 2, text=text[i],
                              font=T.en(24), fill=color or T.PRIMARY_DARK, tags="ch")

    def _check_spell(self):
        if self.answered:
            return
        self.answered = True
        ok = self._typed_text().lower() == self.q["answer"].lower()
        if ok:
            self.right += 1
            self.app.audio.sfx("correct")
            self._update_slots(T.MINT)
            self._feedback(True, self.q["why"])
        else:
            self.wrong += 1
            self.app.audio.sfx("wrong")
            self._update_slots(T.RED)
            if self.mode == "challenge":
                self.lives -= 1
                if self.lives <= 0:
                    self.qs = self.qs[:self.idx + 1]
                self.hearts.configure(text="♥ " * max(0, self.lives) + "♡ " * (3 - max(0, self.lives)))
            if self.q.get("word"):
                self.p.add_wrong(self.q["word"]["w"])
            self._feedback(False, "正确拼写是 " + self.q["answer"] + "，" + self.q["why"])

    # ---------- 结束 ----------
    def _finish(self):
        for f in (self.opt_area, self.spell_area, self.feedback, self.card, self.bar):
            f.place_forget()
        for f in (self.opt_area, self.spell_area, self.feedback):
            for w in list(f.winfo_children()):
                w.destroy()
        self.hud.configure(text="")
        self.hearts.configure(text="")
        self.hint.configure(text="")
        self.right = min(self.right, len(self.qs))
        total = max(1, len(self.qs))
        acc = self.right / total
        stars = 3 if acc >= 0.9 and (self.mode != "challenge" or self.lives > 0) else (
            2 if acc >= 0.7 else 1)
        if self.mode == "challenge" and self.mid:
            self.p.set_stars(self.mid, stars)
        self.p.add_record("闯关" if self.mode == "challenge" else "练习",
                          self.title, self.right, total)
        self.p.add_words(self.right)
        self.p.save()
        self.app.refresh_sidebar()

        box = W.Card(self, 620, 400, r=28, fill=T.CARD, outline=T.LINE, pad=0)
        box.place(x=(959 - 620) // 2, y=96)
        body = box.body
        emoji = "🏆" if stars == 3 else ("🎉" if stars == 2 else "💪")
        W.EmojiLabel(body, emoji, 84, bg=T.CARD).place(x=268, y=24)
        tk.Label(body, text="闯关成功！" if stars >= 2 else "完成啦，再练一次会更好！",
                 font=T.cn(22, "bold"), fg=T.TEXT, bg=T.CARD).place(relx=0.5, y=124, anchor="n")
        tk.Label(body, text="答对 %d / %d 题　正确率 %d%%" % (self.right, total, round(acc * 100)),
                 font=T.cn(13), fg=T.TEXT_SUB, bg=T.CARD).place(relx=0.5, y=166, anchor="n")
        star_lbl = tk.Label(body, text="⭐" * stars + "☆" * (3 - stars), font=T.cn(30),
                            fg=T.YELLOW, bg=T.CARD)
        star_lbl.place(relx=0.5, y=200, anchor="n")
        if self.mode == "challenge" and self.right >= 9:
            tk.Label(body, text="解锁下一单元？去学新单词吧！", font=T.cn(11), fg=T.MINT,
                     bg=T.CARD).place(relx=0.5, y=252, anchor="n")
        W.RoundButton(body, "再来一次", w=150, h=46, radius=23, color=T.PRIMARY,
                      command=self._retry, font=T.cn(12, "bold"), bg=T.CARD).place(x=58, y=300)
        W.RoundButton(body, "返回", w=150, h=46, radius=23, color="#FFFFFF", fg=T.TEXT_SUB,
                      outline=T.LINE, command=self._exit, font=T.cn(12, "bold"),
                      bg=T.CARD).place(x=412, y=300)
        if stars >= 2:
            W.Confetti(self, 959, 700)
            box.lift()
            self.app.audio.applause()

        nxt = self.app.content.next_module(self.mid) if self.mid else None
        if self.mode == "challenge" and stars == 3 and nxt:
            W.RoundButton(body, "下一单元", icon="➡️", w=150, h=46, radius=23, color=T.MINT,
                          command=lambda: self.app.goto_module(nxt, "learn", "words"),
                          font=T.cn(12, "bold"), bg=T.CARD).place(x=235, y=300)

    def _retry(self):
        if self.on_retry:
            self.unbind_all("<Return>")
            self.on_retry()

    def _exit(self):
        self.unbind_all("<Return>")
        if self.on_exit:
            self.on_exit()


class MatchView(tk.Frame):
    """单词配对：翻牌连连看。"""

    PAIRS = 6

    def __init__(self, master, mid=None, on_exit=None):
        super().__init__(master, bg=T.BG, highlightthickness=0, bd=0)
        self.app = master.app
        self.p = self.app.progress
        self.mid = mid
        self.on_exit = on_exit
        self.opened = []
        self.matched = set()
        self.locked = False
        self.moves = 0
        self._build()

    def _build(self):
        top = tk.Frame(self, bg=T.BG, height=64)
        top.place(x=0, y=0, width=959, height=64)
        W.RoundButton(top, "返回", icon="⬅️", w=96, h=38, radius=19, color="#FFFFFF",
                      fg=T.TEXT_SUB, outline=T.LINE, command=self.on_exit,
                      font=T.cn(11, "bold"), bg=T.BG).place(x=24, y=14)
        tk.Label(top, text="单词配对", font=T.cn(17, "bold"), fg=T.TEXT, bg=T.BG).place(x=136, y=20)
        self.hud = tk.Label(top, text="", font=T.cn(12, "bold"), fg=T.TEXT_SUB, bg=T.BG)
        self.hud.place(x=911, y=22, anchor="e")

        words = list(self.app.content.words(self.mid) or [])
        random.shuffle(words)
        words = words[:self.PAIRS]
        cards = []
        for w in words:
            cards.append((w["w"], w["w"], w))
            cards.append((w["w"], w["c"], w))
        random.shuffle(cards)

        self.buttons = {}
        cols, rows = 4, 3
        cw, ch = 216, 112
        gx, gy = 16, 14
        x0 = (959 - (cw * cols + gx * (cols - 1))) // 2
        y0 = 112
        for i, (pid, text, w) in enumerate(cards):
            x = x0 + (i % cols) * (cw + gx)
            y = y0 + (i // cols) * (ch + gy)
            btn = W.RoundButton(self, "?", w=cw, h=ch, radius=18, color=T.PRIMARY_SOFT,
                                fg=T.mix(T.PRIMARY, "#FFFFFF", 0.1), font=T.cn(26, "bold"),
                                outline=T.mix(T.PRIMARY, "#FFFFFF", 0.68), bg=T.BG)
            btn.set_command(lambda k=i: self._flip(k))
            btn.place(x=x, y=y)
            btn._card = (pid, text, w)
            btn._shown = False
            self.buttons[i] = btn

        self.hint = tk.Label(self, text="翻开一张英文卡和它的中文意思，就算配对成功一对",
                             font=T.cn(10), fg=T.MUTED, bg=T.BG)
        self.hint.place(x=24, y=558)
        W.RoundButton(self, "重新开始", icon="🔄", w=132, h=42, radius=21, color="#FFFFFF",
                      fg=T.TEXT_SUB, outline=T.LINE, command=self._restart,
                      font=T.cn(11, "bold"), bg=T.BG).place(x=680, y=546)
        self._update_hud()

    def _update_hud(self):
        self.hud.configure(text="已配对 %d / %d 对 · 翻牌 %d 次"
                           % (len(self.matched) // 2, self.PAIRS, self.moves))

    def _restart(self):
        self.destroy()
        MatchView(self.master, self.mid, self.on_exit).place(x=0, y=0, width=959, height=700)

    def _flip(self, k):
        if self.locked or k in self.matched:
            return
        btn = self.buttons[k]
        if btn._shown:
            return
        pid, text, w = btn._card
        is_en = text == w["w"]
        btn._font = T.en(17) if is_en else T.cn(14, "bold")
        btn.set_text(text)
        btn.set_color(T.PRIMARY if is_en else T.MINT)
        btn._fg = "#FFFFFF"
        btn.set_enabled(True)
        btn._shown = True
        self.app.audio.sfx("click")
        if is_en:
            self.app.audio.speak(text)
        self.opened.append(k)
        if len(self.opened) == 2:
            self.moves += 1
            self._update_hud()
            a, b = self.opened
            if self.buttons[a]._card[0] == self.buttons[b]._card[0]:
                self.matched.update([a, b])
                self.opened = []
                self.app.audio.sfx("correct")
                self._update_hud()
                if len(self.matched) == len(self.buttons):
                    self._win()
            else:
                self.locked = True
                self.after(760, self._close_two)

    def _close_two(self):
        for k in self.opened:
            btn = self.buttons[k]
            btn._font = T.cn(26, "bold")
            btn.set_text("?")
            btn.set_color(T.PRIMARY_SOFT)
            btn._fg = T.mix(T.PRIMARY, "#FFFFFF", 0.1)
            btn._shown = False
            btn.set_enabled(True)
        self.opened = []
        self.locked = False

    def _win(self):
        self.hint.configure(text="全部配对成功！用了 %d 次翻牌，太厉害了 🎉" % self.moves)
        self.app.audio.applause()
        W.Confetti(self, 959, 700)
        self.p.add_record("配对", "单词配对", len(self.matched) // 2, max(1, self.moves))
        self.p.save()
