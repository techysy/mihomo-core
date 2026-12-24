#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mihomo Core Windows 桌面壳（基于 pywebview + 系统 Edge WebView2）。

设计要点：
  - 主线程运行 webview.start(gui='edgechromium')，托盘与 HTTP 后端在后台线程运行；
  - 关闭窗口默认隐藏到系统托盘（不断代理、不杀内核），仅托盘「退出」时真正销毁；
  - 缓存与主题/面板 localStorage 持久化在 <DATA_DIR>/webview2，二次唤起零白闪秒开；
  - 启动背景色跟随系统深浅色（#16161a / #ece9e3），避免白屏闪烁。
"""
import os
import threading


class DesktopShell(object):
    def __init__(self, initial_url, title="Mihomo Core", width=1160, height=760,
                 data_dir="", icon_path=None, start_minimized=False, dark=False,
                 on_log=None):
        self.initial_url = initial_url
        self.title = title
        self.width = max(480, int(width))
        self.height = max(360, int(height))
        self.data_dir = data_dir or ""
        self.icon_path = icon_path if (icon_path and os.path.isfile(icon_path)) else None
        self.start_minimized = bool(start_minimized)
        self.bg_color = "#16161a" if dark else "#ece9e3"
        self.on_log = on_log

        self._window = None
        self._lock = threading.Lock()
        self._quitting = False
        self._current_url = initial_url
        self._ready = threading.Event()

    def _log(self, msg):
        if self.on_log:
            try:
                self.on_log("shell: " + str(msg))
            except Exception:
                pass

    def _on_closing(self):
        if self._quitting:
            return True
        try:
            if self._window is not None:
                self._window.hide()
        except Exception as e:
            self._log("hide on close failed: %s" % e)
        return False

    def is_ready(self):
        return self._ready.is_set() and self._window is not None

    def show(self, url=None):
        """显示并前置主窗口；传入新 URL 时自动切换，否则直接秒开当前页面。"""
        with self._lock:
            win = self._window
            if win is None or self._quitting:
                return False
            try:
                if url and url != self._current_url:
                    self._current_url = url
                    win.load_url(url)
                if hasattr(win, "restore"):
                    try:
                        win.restore()
                    except Exception:
                        pass
                win.show()
                return True
            except Exception as e:
                self._log("show failed: %s" % e)
                return False

    def hide(self):
        with self._lock:
            win = self._window
            if win is None or self._quitting:
                return False
            try:
                win.hide()
                return True
            except Exception as e:
                self._log("hide failed: %s" % e)
                return False

    def destroy(self):
        """真正退出应用时销毁窗口并结束 webview 主循环。"""
        with self._lock:
            self._quitting = True
            win = self._window
        if win is None:
            return
        try:
            win.destroy()
        except Exception as e:
            self._log("destroy failed: %s" % e)

    def start(self, on_ready=None):
        """在主线程阻塞启动 Edge WebView2 壳窗口。"""
        import webview

        storage = None
        if self.data_dir:
            storage = os.path.join(self.data_dir, "webview2")
            try:
                os.makedirs(storage, exist_ok=True)
            except OSError:
                storage = None

        win = webview.create_window(
            title=self.title,
            url=self.initial_url,
            width=self.width,
            height=self.height,
            min_size=(460, 420),
            hidden=self.start_minimized,
            easy_drag=False,
            text_select=True,
            zoomable=True,
            background_color=self.bg_color,
        )
        win.events.closing += self._on_closing
        self._window = win

        def _boot():
            self._ready.set()
            if on_ready:
                try:
                    on_ready()
                except Exception as e:
                    self._log("on_ready failed: %s" % e)

        gui = "edgechromium" if os.name == "nt" else None
        self._log("starting webview gui=%s url=%s storage=%s" % (gui, self.initial_url, storage))
        webview.start(
            func=_boot,
            gui=gui,
            private_mode=False if storage else True,
            storage_path=storage,
            icon=self.icon_path,
        )
        self._ready.clear()
        with self._lock:
            self._window = None
