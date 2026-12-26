# -*- coding: utf-8 -*-
"""英语小星球 · 启动入口。"""
import ctypes
import os
import sys

if sys.platform == "win32":
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ui.app import App  # noqa: E402


def main():
    app = App()
    page = os.environ.get("EP_PAGE")
    if page:
        kwargs = {}
        if os.environ.get("EP_MODE"):
            kwargs["play_mode"] = os.environ["EP_MODE"]
        if os.environ.get("EP_MODULE"):
            kwargs["module"] = os.environ["EP_MODULE"]
        if os.environ.get("EP_GRADE"):
            kwargs["grade"] = os.environ["EP_GRADE"]
        app.show(page, **kwargs)
    app.mainloop()


if __name__ == "__main__":
    main()
