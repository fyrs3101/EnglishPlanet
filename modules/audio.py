# -*- coding: utf-8 -*-
"""发音与音效播放（Windows MCI + winsound，无需第三方库）。"""
import ctypes
import hashlib
import os
import threading
import time

import config

try:
    _mci = ctypes.windll.winmm.mciSendStringW
except Exception:  # 非 Windows 环境降级
    _mci = None

try:
    import winsound
except Exception:
    winsound = None


def text_key(text):
    return hashlib.md5(text.strip().encode("utf-8")).hexdigest()[:12]


def wav_path(name):
    return os.path.join(config.SFX_DIR, name + ".wav")


class Audio:
    def __init__(self, root, get_settings):
        self.root = root
        self._get_settings = get_settings
        self._lock = threading.Lock()
        self._alias_n = 0
        self._cur = None
        self._token = 0
        self._last_text = ""

    # ---------- 基础 ----------
    @staticmethod
    def mp3_path(text):
        return os.path.join(config.AUDIO_DIR, text_key(text) + ".mp3")

    def has(self, text):
        p = self.mp3_path(text)
        return os.path.exists(p) and os.path.getsize(p) > 400

    def _send(self, cmd):
        if not _mci:
            return 1
        buf = ctypes.create_unicode_buffer(256)
        try:
            return _mci(cmd, buf, 256, 0)
        except Exception:
            return 1

    def _status(self, alias):
        if not _mci:
            return ""
        buf = ctypes.create_unicode_buffer(64)
        try:
            _mci("status %s mode" % alias, buf, 64, 0)
            return buf.value
        except Exception:
            return ""

    def _close(self, alias):
        if alias:
            self._send("stop %s" % alias)
            self._send("close %s" % alias)

    def stop(self):
        self._token += 1
        with self._lock:
            if self._cur:
                self._close(self._cur)
                self._cur = None

    # ---------- 播放 ----------
    def _play_blocking(self, text, token):
        path = self.mp3_path(text)
        if not os.path.exists(path):
            return
        with self._lock:
            if self._cur:
                self._close(self._cur)
                self._cur = None
            self._alias_n += 1
            alias = "ep%d" % self._alias_n
            if self._send('open "%s" type mpegvideo alias %s' % (path, alias)) != 0:
                # 有些系统需显式指定类型
                if self._send('open "%s" alias %s' % (path, alias)) != 0:
                    return
            self._cur = alias
            self._send("play %s" % alias)
        for _ in range(600):
            if token != self._token:
                break
            if self._status(alias) != "playing":
                break
            time.sleep(0.09)
        with self._lock:
            self._close(alias)
            if self._cur == alias:
                self._cur = None

    def speak(self, text, remember=True):
        """朗读一段文本（不阻塞）。"""
        if not text:
            return
        if remember:
            self._last_text = text
        self.stop()
        token = self._token
        threading.Thread(target=self._play_blocking, args=(text, token), daemon=True).start()

    def repeat(self):
        if self._last_text:
            self.speak(self._last_text, remember=False)

    def play_sequence(self, texts, on_index=None, on_done=None):
        """顺序朗读多段文本，返回时可通过 stop() 中断。"""
        self.stop()
        token = self._token

        def work():
            for i, t in enumerate(texts):
                if token != self._token:
                    return
                if on_index:
                    self.root.after(0, lambda i=i: on_index(i))
                self._play_blocking(t, token)
                if token != self._token:
                    return
                time.sleep(0.15)
            if on_done:
                self.root.after(0, on_done)

        threading.Thread(target=work, daemon=True).start()

    # ---------- 音效 ----------
    def sfx(self, name):
        try:
            if not self._get_settings().get("sfx", True):
                return
            if winsound and os.path.exists(wav_path(name)):
                winsound.PlaySound(wav_path(name),
                                   winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
        except Exception:
            pass

    def applause(self):
        self.sfx("star")
