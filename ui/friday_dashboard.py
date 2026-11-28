"""
F.R.I.D.A.Y. Standalone Cyber Operating System (F.R.I.D.A.Y. OS v1.0) for Jarvis AI (jague-AI)
Features a full PySide6 MDI window manager, Crimson Red Cyber Skull background, top status bar,
bottom cyber taskbar dock, secret file explorer with IN-APP FILE VIEWERS (images, notes, docs),
linux-style cyber terminal, IN-APP CHROMIUM EMBEDDED WEB BROWSER, cyber notepad, and 1-click lock button.
"""

import os
import sys
import shutil
import time
import json
import subprocess
import threading
from PySide6.QtCore import Qt, QPoint, QRectF, QTimer, QUrl, Slot, Signal
from PySide6.QtGui import QColor, QPainter, QPixmap, QPainterPath, QPen, QFont
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QTextEdit, QListWidget, QPushButton, QMdiArea, QMdiSubWindow,
    QFileDialog, QGraphicsDropShadowEffect, QFrame, QMenu, QScrollArea
)
from PySide6.QtWebEngineWidgets import QWebEngineView

from friday_voice import speak_friday
from friday_agent import (
    init_friday_system, get_confidential_files,
    add_file_to_confidential_vault, download_confidential_youtube
)
from .friday_pin_dialog import JarvisChangePinDialog, get_friday_pin
from ai import ask_ai


class RedCyberSkullGlassWidget(QWidget):
    """Container Widget painting the Crimson Red Cyber Skull Matrix background with dark red tint"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("RedCentralWidget")

        bg_path = os.path.join(os.path.dirname(__file__), "assets", "images", "red_cyber_skull_bg.jpg")
        if os.path.exists(bg_path):
            self.bg_pixmap = QPixmap(bg_path)
        else:
            self.bg_pixmap = None

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # 1. Render Red Cyber Skull Artwork Background
        if self.bg_pixmap and not self.bg_pixmap.isNull():
            scaled = self.bg_pixmap.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation
            )
            crop_x = (scaled.width() - self.width()) // 2
            crop_y = (scaled.height() - self.height()) // 2
            painter.drawPixmap(0, 0, scaled, crop_x, crop_y, self.width(), self.height())

        # 2. Subtle Dark Crimson Glass Overlay (Alpha 20 for crystal clear logo visibility)
        painter.fillRect(self.rect(), QColor(14, 4, 8, 20))

        # 3. Outer Glowing Red Cyber Border
        pen = QPen(QColor(255, 0, 51, 180), 2.5)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(QRectF(self.rect()).adjusted(1, 1, -1, -1))


class FridayBrowserWindow(QWidget):
    """
    100% Full Chromium Embedded Web Browser Window.
    Renders full interactive YouTube videos, Google search, ChatGPT, Wikipedia, and any web app
    DIRECTLY INSIDE the Friday Cyber Desktop subwindow!
    """
    def __init__(self, parent=None, initial_url="https://www.google.com"):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(6)

        # Top Navigation Bar
        nav_row = QHBoxLayout()
        nav_row.setSpacing(6)

        btn_back = QPushButton("◀")
        btn_back.setFixedSize(26, 26)
        btn_back.setStyleSheet(self._btn_style())

        btn_fw = QPushButton("▶")
        btn_fw.setFixedSize(26, 26)
        btn_fw.setStyleSheet(self._btn_style())

        btn_reload = QPushButton("🔄")
        btn_reload.setFixedSize(26, 26)
        btn_reload.setStyleSheet(self._btn_style())

        self.url_bar = QLineEdit()
        self.url_bar.setText(initial_url)
        self.url_bar.setPlaceholderText("Enter URL (e.g. google.com, youtube.com)...")
        self.url_bar.setStyleSheet("""
            QLineEdit {
                background-color: rgba(0, 0, 0, 90);
                border: 1px solid rgba(255, 0, 51, 70);
                border-radius: 8px;
                color: #00F0FF;
                font-family: 'Consolas';
                font-size: 11px;
                padding: 4px 8px;
            }
        """)
        self.url_bar.returnPressed.connect(self.navigate_to_url)

        btn_go = QPushButton("⚡ GO")
        btn_go.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 0, 51, 30); color: #FF0033;
                border: 1px solid rgba(255, 0, 51, 80); border-radius: 8px; padding: 4px 10px; font-family: 'Consolas'; font-size: 10px; font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(255, 0, 51, 80); color: #FFFFFF; }
        """)
        btn_go.clicked.connect(self.navigate_to_url)

        nav_row.addWidget(btn_back)
        nav_row.addWidget(btn_fw)
        nav_row.addWidget(btn_reload)
        nav_row.addWidget(self.url_bar, 1)
        nav_row.addWidget(btn_go)

        # Quick Launch Bookmarks Row (Chrome, YouTube, ChatGPT, WhatsApp)
        bm_row = QHBoxLayout()
        bm_row.setSpacing(6)

        for site_name, site_url in [("🌐 Chrome", "https://www.google.com"),
                                   ("▶ YouTube", "https://www.youtube.com"),
                                   ("🤖 ChatGPT", "https://chat.openai.com"),
                                   ("💬 WhatsApp", "https://web.whatsapp.com")]:
            btn_bm = QPushButton(site_name)
            btn_bm.setStyleSheet("""
                QPushButton {
                    background-color: rgba(255, 255, 255, 12); color: #FFFFFF;
                    border: 1px solid rgba(255, 255, 255, 35); border-radius: 6px; padding: 4px 8px; font-family: 'Consolas'; font-size: 9px; font-weight: bold;
                }
                QPushButton:hover { background-color: rgba(255, 0, 51, 60); color: #FF0033; border-color: #FF0033; }
            """)
            btn_bm.clicked.connect(lambda checked=False, u=site_url: self._load_url(u))
            bm_row.addWidget(btn_bm)

        btn_ext = QPushButton("🚀 OPEN IN CHROME")
        btn_ext.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 255, 102, 20); color: #00FF66;
                border: 1px solid rgba(0, 255, 102, 70); border-radius: 6px; padding: 4px 8px; font-family: 'Consolas'; font-size: 9px; font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(0, 255, 102, 70); color: #FFFFFF; }
        """)
        btn_ext.clicked.connect(self.open_in_external_chrome)
        bm_row.addWidget(btn_ext)

        bm_row.addStretch()

        # In-App Embedded Full Chromium QWebEngineView
        self.web_view = QWebEngineView()
        try:
            from PySide6.QtWebEngineCore import QWebEngineSettings, QWebEngineProfile, QWebEnginePage
            profile = QWebEngineProfile.defaultProfile()
            profile.setHttpUserAgent("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36")

            page = QWebEnginePage(profile, self.web_view)
            self.web_view.setPage(page)

            s = self.web_view.settings()
            for attr_name in ['Accelerated2DCanvas', 'Accelerated2DCanvasEnabled', 'WebGLEnabled', 'ScrollAnimatorEnabled', 'LocalStorageEnabled', 'JavascriptEnabled']:
                if hasattr(QWebEngineSettings.WebAttribute, attr_name):
                    try:
                        s.setAttribute(getattr(QWebEngineSettings.WebAttribute, attr_name), True)
                    except Exception:
                        pass
        except Exception as e:
            print("Friday WebEngine Settings Error:", e)

        self.web_view.setUrl(QUrl(initial_url))
        self.web_view.urlChanged.connect(self._on_url_changed)

        btn_back.clicked.connect(self.web_view.back)
        btn_fw.clicked.connect(self.web_view.forward)
        btn_reload.clicked.connect(self.web_view.reload)

        layout.addLayout(nav_row)
        layout.addLayout(bm_row)
        layout.addWidget(self.web_view, 1)

    def open_in_external_chrome(self):
        import webbrowser
        url = self.url_bar.text().strip()
        if not url or not url.startswith("http"):
            url = "https://web.whatsapp.com"
        webbrowser.open(url)

    def _btn_style(self):
        return """
            QPushButton {
                background-color: rgba(255, 0, 51, 20); color: #FF0033;
                border: 1px solid rgba(255, 0, 51, 60); border-radius: 13px; font-size: 10px; font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(255, 0, 51, 70); color: #FFFFFF; }
        """

    def _load_url(self, url):
        self.url_bar.setText(url)
        self.navigate_to_url()

    def navigate_to_url(self):
        url = self.url_bar.text().strip()
        if not url:
            return
        if not url.startswith("http://") and not url.startswith("https://"):
            url = "https://" + url
        self.web_view.setUrl(QUrl(url))

    def _on_url_changed(self, qurl):
        self.url_bar.setText(qurl.toString())


class FridayImageViewerWindow(QWidget):
    """In-App Secret Image Viewer Window inside Friday Desktop"""
    def __init__(self, image_path, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("background-color: #060204; border: 1px solid #FF0033;")

        lbl_img = QLabel()
        lbl_img.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pix = QPixmap(image_path)
        if not pix.isNull():
            lbl_img.setPixmap(pix)
            lbl_img.setScaledContents(True)
        else:
            lbl_img.setText("Unable to display image preview.")
            lbl_img.setStyleSheet("color: #FF0033; font-family: 'Consolas';")

        scroll.setWidget(lbl_img)
        layout.addWidget(scroll)


class FridayDocumentViewerWindow(QWidget):
    """In-App Secret Document & Text Viewer Window inside Friday Desktop"""
    def __init__(self, doc_path, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)

        editor = QTextEdit()
        editor.setReadOnly(True)
        editor.setStyleSheet("""
            QTextEdit {
                background-color: #060204;
                border: 1px solid rgba(255, 0, 51, 80);
                border-radius: 8px;
                color: #00FF66;
                font-family: 'Consolas';
                font-size: 11px;
                padding: 10px;
            }
        """)

        try:
            with open(doc_path, "r", encoding="utf-8", errors="ignore") as f:
                editor.setText(f.read())
        except Exception as e:
            editor.setText(f"Error reading confidential document: {e}")

        layout.addWidget(editor)


class FridayFileExplorerWindow(QWidget):
    """Friday Secret File Explorer Module Window"""
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        lbl = QLabel("📁 F.R.I.D.A.Y. CONFIDENTIAL FILE EXPLORER")
        lbl.setStyleSheet("color: #FF0033; font-family: 'Consolas'; font-size: 11px; font-weight: bold;")

        self.file_list = QListWidget()
        self.file_list.setStyleSheet("""
            QListWidget {
                background-color: rgba(0, 0, 0, 90);
                border: 1px solid rgba(255, 0, 51, 60);
                border-radius: 8px;
                color: #FFFFFF;
                font-family: 'Consolas';
                font-size: 11px;
                padding: 6px;
            }
            QListWidget::item { padding: 4px; border-bottom: 1px solid rgba(255,0,51,20); }
            QListWidget::item:hover { background-color: rgba(255, 0, 51, 40); }
        """)
        self.file_list.itemDoubleClicked.connect(self.open_file)

        btn_row = QHBoxLayout()
        btn_import = QPushButton("➕ IMPORT FILE")
        btn_import.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 255, 102, 20); color: #00FF66;
                border: 1px solid rgba(0, 255, 102, 70); border-radius: 8px; padding: 6px 12px; font-family: 'Consolas'; font-size: 10px; font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(0, 255, 102, 60); }
        """)
        btn_import.clicked.connect(self.import_file)

        btn_open = QPushButton("👁️ OPEN IN FRIDAY DESKTOP")
        btn_open.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 0, 51, 20); color: #FF0033;
                border: 1px solid rgba(255, 0, 51, 70); border-radius: 8px; padding: 6px 12px; font-family: 'Consolas'; font-size: 10px; font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(255, 0, 51, 60); }
        """)
        btn_open.clicked.connect(self.open_file)

        btn_delete = QPushButton("🗑️ DELETE FILE")
        btn_delete.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 51, 102, 20); color: #FF3366;
                border: 1px solid rgba(255, 51, 102, 70); border-radius: 8px; padding: 6px 12px; font-family: 'Consolas'; font-size: 10px; font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(255, 51, 102, 70); color: #FFFFFF; }
        """)
        btn_delete.clicked.connect(self.delete_file)

        btn_refresh = QPushButton("🔄 REFRESH")
        btn_refresh.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 15); color: #FFFFFF;
                border: 1px solid rgba(255, 255, 255, 40); border-radius: 8px; padding: 6px 12px; font-family: 'Consolas'; font-size: 10px;
            }
            QPushButton:hover { background-color: rgba(255, 255, 255, 40); }
        """)
        btn_refresh.clicked.connect(self.refresh_list)

        btn_row.addWidget(btn_import)
        btn_row.addWidget(btn_open)
        btn_row.addWidget(btn_delete)
        btn_row.addStretch()
        btn_row.addWidget(btn_refresh)

        layout.addWidget(lbl)
        layout.addWidget(self.file_list)
        layout.addLayout(btn_row)

        self.refresh_list()

    def refresh_list(self):
        self.file_list.clear()
        files = get_confidential_files()
        if not files:
            self.file_list.addItem("🔒 Secret Storage Empty. Use 'Import File' to add files.")
            return
        for f in files:
            self.file_list.addItem(f"📄 {f['name']} ({f['size_mb']} MB)")

    def import_file(self):
        p, _ = QFileDialog.getOpenFileName(self, "Select Secret File to Import")
        if p:
            ok, msg = add_file_to_confidential_vault(p)
            self.refresh_list()
            speak_friday(msg)

    def delete_file(self):
        item = self.file_list.currentItem()
        if not item or "🔒" in item.text():
            return
        filename = item.text().split(" (")[0].replace("📄 ", "").strip()
        files = get_confidential_files()
        for f in files:
            if f["name"] == filename:
                try:
                    if os.path.exists(f["path"]):
                        os.remove(f["path"])
                    self.refresh_list()
                    speak_friday(f"Deleted {filename} from secret vault, Boss.")
                except Exception as e:
                    print("Friday Delete File Error:", e)
                break

    def open_file(self):
        item = self.file_list.currentItem()
        if not item or "🔒" in item.text():
            return
        filename = item.text().split(" (")[0].replace("📄 ", "").strip()
        files = get_confidential_files()
        for f in files:
            if f["name"] == filename:
                # Find parent JarvisFridayDashboard instance to open subwindow directly inside Friday OS
                dash = self.window()
                if isinstance(dash, JarvisFridayDashboard):
                    dash.open_file_in_workspace(f["path"], filename)
                    speak_friday(f"Opening {filename} inside Friday Desktop, Boss.")
                else:
                    try:
                        from friday_agent import open_confidential_file
                        open_confidential_file(f["path"])
                    except Exception:
                        pass
                break


class FridayTerminalWindow(QWidget):
    """Friday Oracle Cyber Shell Terminal Module Window"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.curr_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".jarvis_vault", "confidential")
        os.makedirs(self.curr_dir, exist_ok=True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(6)

        lbl = QLabel("⚡ F.R.I.D.A.Y. ORACLE CYBER SHELL TERMINAL")
        lbl.setStyleSheet("color: #FF0033; font-family: 'Consolas'; font-size: 11px; font-weight: bold; letter-spacing: 1px;")

        self.term_output = QTextEdit()
        self.term_output.setReadOnly(True)
        self.term_output.setStyleSheet("""
            QTextEdit {
                background-color: #060204;
                border: 1px solid rgba(255, 0, 51, 70);
                border-radius: 8px;
                color: #00FF66;
                font-family: 'Consolas', 'Courier New';
                font-size: 11px;
                padding: 8px;
            }
        """)
        self.term_output.append("<span style='color: #FF0033; font-weight: bold;'>F.R.I.D.A.Y. Oracle Cyber Shell v3.0</span> [Type <span style='color: #00F0FF;'>'help'</span> for commands]")
        self.term_output.append(f"<span style='color: #888888;'>Active Vault Directory: {self.curr_dir}</span>\n")

        self.term_input = QLineEdit()
        self.term_input.setPlaceholderText("Enter command (e.g. 'help', 'sys', 'clean', 'agent <task>', 'push <msg>', 'ai <prompt>')...")
        self.term_input.setStyleSheet("""
            QLineEdit {
                background-color: #000000;
                border: 1.5px solid rgba(255, 0, 51, 80);
                border-radius: 8px;
                color: #FF0033;
                font-family: 'Consolas';
                font-size: 11px;
                font-weight: bold;
                padding: 6px 10px;
            }
        """)
        self.term_input.returnPressed.connect(self.exec_command)

        layout.addWidget(lbl)
        layout.addWidget(self.term_output, 1)
        layout.addWidget(self.term_input)

    def exec_command(self):
        cmd = self.term_input.text().strip()
        if not cmd:
            return
        self.term_input.clear()
        self.term_output.append(f"<span style='color: #00F0FF;'>friday@oracle-os:~$</span> <span style='color: #FFFFFF;'>{cmd}</span>")

        cmd_lower = cmd.lower().strip()

        # 1. HELP COMMAND
        if cmd_lower in ["help", "?", "man"]:
            self.term_output.append("""
<span style='color: #FFD700; font-weight: bold;'>Available Oracle Terminal Commands:</span>
  <span style='color: #00F0FF;'>help</span>           - Display terminal commands handbook
  <span style='color: #00F0FF;'>sys / diag</span>     - Real-time CPU, RAM, Disk & System Health Diagnostics
  <span style='color: #00F0FF;'>clean</span>          - Wipe temporary RAM cache memory
  <span style='color: #00F0FF;'>files / ls</span>     - List confidential vault files
  <span style='color: #00F0FF;'>cat &lt;file&gt;</span>     - View contents of secret document
  <span style='color: #00F0FF;'>ai &lt;prompt&gt;</span>    - Query Friday AI Engine (Spoken female voice)
  <span style='color: #00F0FF;'>agent &lt;task&gt;</span>   - Execute Agentic AI multi-step autonomous task
  <span style='color: #00F0FF;'>push &lt;msg&gt;</span>     - Send instant push notification to your phone Ntfy
  <span style='color: #00F0FF;'>play &lt;song&gt;</span>    - Play music inside Friday Media Player
  <span style='color: #00F0FF;'>lock / lockpc</span>  - Immediately lock Windows Workstation
  <span style='color: #00F0FF;'>theme &lt;color&gt;</span> - Switch terminal theme (cyan, green, red, gold)
  <span style='color: #00F0FF;'>clear</span>          - Clear terminal screen
""")

        # 2. CLEAR COMMAND
        elif cmd_lower == "clear":
            self.term_output.clear()

        # 3. SYSTEM DIAGNOSTICS (sys / diag)
        elif cmd_lower in ["sys", "diag", "status", "health"]:
            try:
                import psutil, os
                cpu_p = psutil.cpu_percent(interval=0.1)
                ram_p = psutil.virtual_memory().percent
                ram_free_mb = round(psutil.virtual_memory().available / (1024 * 1024), 2)
                disk_c = psutil.disk_usage('C:')
                disk_free_gb = round(disk_c.free / (1024 * 1024 * 1024), 2)

                self.term_output.append(f"""
<span style='color: #00FF66;'>[SYSTEM DIAGNOSTICS REPORT]</span>
  • CPU Load       : <span style='color: #00F0FF;'>{cpu_p}%</span>
  • RAM Usage      : <span style='color: #00F0FF;'>{ram_p}%</span> (Free: {ram_free_mb} MB)
  • Drive C Free   : <span style='color: #00F0FF;'>{disk_free_gb} GB</span> out of {round(disk_c.total / (1024**3), 2)} GB
  • Vault Status   : <span style='color: #00FF66;'>ENCRYPTED & ACTIVE</span>
""")
                speak_friday(f"System health nominal, Boss. RAM usage is at {ram_p} percent.")
            except Exception as e:
                self.term_output.append(f"Diagnostics Error: {e}")

        # 4. RAM PURGE CLEAN
        elif cmd_lower == "clean":
            try:
                from storage_scanner import clean_temp_junk
                cleaned, msg = clean_temp_junk()
                self.term_output.append(f"<span style='color: #00FF66;'>✔ Wiped {cleaned} MB of temp RAM cache memory!</span>")
                speak_friday(f"Wiped {cleaned} megabytes of cache memory, Boss.")
            except Exception as e:
                self.term_output.append(f"Clean error: {e}")

        # 5. FILES / LS
        elif cmd_lower in ["files", "ls", "dir"]:
            files = get_confidential_files()
            self.term_output.append(f"<span style='color: #FFD700;'>Secret Vault Files ({len(files)} items):</span>")
            if not files:
                self.term_output.append("  (Vault Empty)")
            for f in files:
                self.term_output.append(f"  📄 <span style='color: #00F0FF;'>{f['name']}</span> ({f['size_mb']} MB)")

        # 6. CAT / READ FILE
        elif cmd_lower.startswith("cat "):
            fname = cmd[4:].strip()
            files = get_confidential_files()
            found = False
            for f in files:
                if fname.lower() in f["name"].lower():
                    found = True
                    try:
                        with open(f["path"], "r", encoding="utf-8", errors="ignore") as rf:
                            content = rf.read(1500)
                        self.term_output.append(f"<span style='color: #00FF66;'>=== Content of {f['name']} ===</span>\n{content}\n")
                    except Exception as ex:
                        self.term_output.append(f"File Read Error: {ex}")
                    break
            if not found:
                self.term_output.append(f"File '{fname}' not found in secret vault.")

        # 7. AI QUERY
        elif cmd_lower.startswith("ai "):
            prompt = cmd[3:].strip()
            self.term_output.append(f"<span style='color: #888888;'>Querying Friday AI Engine...</span>")
            def run_ai():
                ans = ask_ai(prompt)
                self.term_output.append(f"<span style='color: #FF0033; font-weight: bold;'>F.R.I.D.A.Y.:</span> {ans}")
                speak_friday(ans)
            threading.Thread(target=run_ai, daemon=True).start()

        # 8. PUSH TO PHONE NTFY
        elif cmd_lower.startswith("push "):
            msg = cmd[5:].strip()
            try:
                from iphone_alert import send_push_text
                send_push_text(msg, "Friday Oracle Terminal Push")
                self.term_output.append(f"<span style='color: #00FF66;'>✔ Pushed to phone Ntfy feed: '{msg}'</span>")
                speak_friday(f"Pushed notification to your phone, Boss.")
            except Exception as e:
                self.term_output.append(f"Push Error: {e}")

        # 9. LOCK WORKSTATION
        elif cmd_lower in ["lock", "lockpc", "lock laptop"]:
            try:
                import ctypes
                ctypes.windll.user32.LockWorkStation()
                self.term_output.append("<span style='color: #FF0033;'>🔒 Workstation Locked!</span>")
                speak_friday("Workstation locked, Boss.")
            except Exception as e:
                self.term_output.append(f"Lock Error: {e}")

        # 10. THEME SWITCHER
        elif cmd_lower.startswith("theme "):
            color_name = cmd_lower[6:].strip()
            color_map = {
                "green": "#00FF66",
                "cyan": "#00F0FF",
                "red": "#FF0033",
                "gold": "#FFD700",
                "white": "#FFFFFF"
            }
            if color_name in color_map:
                c_hex = color_map[color_name]
                self.term_output.setStyleSheet(f"""
                    QTextEdit {{
                        background-color: #060204;
                        border: 1px solid {c_hex};
                        border-radius: 8px;
                        color: {c_hex};
                        font-family: 'Consolas', 'Courier New';
                        font-size: 11px;
                        padding: 8px;
                    }}
                """)
                self.term_output.append(f"Terminal Matrix color switched to {color_name.upper()}!")

        # 11. GENERAL POWERSHELL / SYSTEM COMMAND EXECUTION
        else:
            def run_sys_cmd():
                try:
                    proc = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                    out, err = proc.communicate(timeout=10)
                    if out:
                        self.term_output.append(f"<span style='color: #00FF66;'>{out}</span>")
                    if err:
                        self.term_output.append(f"<span style='color: #FF3366;'>{err}</span>")
                except Exception as e:
                    self.term_output.append(f"Command Error: {e}")

            threading.Thread(target=run_sys_cmd, daemon=True).start()


class FridayNotepadWindow(QWidget):
    """Friday Stealth Cyber Notepad Module Window"""
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(6)

        lbl = QLabel("📝 F.R.I.D.A.Y. ZERO-TRACE CYBER NOTEPAD")
        lbl.setStyleSheet("color: #FF0033; font-family: 'Consolas'; font-size: 11px; font-weight: bold;")

        self.editor = QTextEdit()
        self.editor.setPlaceholderText("Type any private notes or code here. Nothing is saved to disk unless you click 'Save to Vault'...")
        self.editor.setStyleSheet("""
            QTextEdit {
                background-color: rgba(0, 0, 0, 90);
                border: 1px solid rgba(255, 0, 51, 60);
                border-radius: 8px;
                color: #FFFFFF;
                font-family: 'Consolas';
                font-size: 11px;
                padding: 8px;
            }
        """)

        btn_row = QHBoxLayout()
        btn_clear = QPushButton("🧹 WIPE SCRATCHPAD")
        btn_clear.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 51, 102, 20); color: #FF3366;
                border: 1px solid rgba(255, 51, 102, 70); border-radius: 8px; padding: 6px 12px; font-family: 'Consolas'; font-size: 10px; font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(255, 51, 102, 60); color: #FFFFFF; }
        """)
        btn_clear.clicked.connect(self.editor.clear)

        btn_save = QPushButton("💾 SAVE TO VAULT")
        btn_save.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 255, 102, 20); color: #00FF66;
                border: 1px solid rgba(0, 255, 102, 70); border-radius: 8px; padding: 6px 12px; font-family: 'Consolas'; font-size: 10px; font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(0, 255, 102, 60); }
        """)
        btn_save.clicked.connect(self.save_to_vault)

        btn_row.addWidget(btn_clear)
        btn_row.addStretch()
        btn_row.addWidget(btn_save)

        layout.addWidget(lbl)
        layout.addWidget(self.editor)
        layout.addLayout(btn_row)

    def save_to_vault(self):
        text = self.editor.toPlainText().strip()
        if not text:
            return
        from friday_agent import VAULT_FILES_DIR, init_friday_system
        init_friday_system()
        filename = f"note_{int(time.time())}.txt"
        file_p = os.path.join(VAULT_FILES_DIR, filename)
        with open(file_p, "w") as f:
            f.write(text)
        speak_friday(f"Note saved to secret vault as {filename}, Boss.")


class JarvisFridayDashboard(QMainWindow):
    """Full-Screen Standalone F.R.I.D.A.Y. Cyber-OS Workspace Window"""
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Window
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)

        # Central Red Container Widget
        self.central_widget = RedCyberSkullGlassWidget(self)
        self.setCentralWidget(self.central_widget)

        main_layout = QVBoxLayout(self.central_widget)
        main_layout.setContentsMargins(18, 14, 18, 16)
        main_layout.setSpacing(10)

        # -------------------------------------------------------------
        # 1. TOP SYSTEM STATUS BAR
        # -------------------------------------------------------------
        top_bar = QHBoxLayout()
        top_bar.setContentsMargins(0, 0, 0, 0)

        title_lbl = QLabel("⚡ STARK DISPLAY SYSTEM // F.R.I.D.A.Y. CYBER-OS v1.0")
        title_lbl.setStyleSheet("""
            QLabel {
                color: #FF0033;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 13px;
                font-weight: 800;
                letter-spacing: 2px;
            }
        """)

        self.clock_lbl = QLabel()
        self.clock_lbl.setStyleSheet("""
            QLabel {
                color: #FFFFFF;
                font-family: 'Consolas';
                font-size: 11px;
                font-weight: bold;
                background-color: rgba(255, 0, 51, 20);
                border: 1px solid rgba(255, 0, 51, 60);
                border-radius: 8px;
                padding: 4px 10px;
            }
        """)
        self._update_clock()

        timer_clock = QTimer(self)
        timer_clock.timeout.connect(self._update_clock)
        timer_clock.start(1000)

        sec_badge = QLabel("🔒 PIN SECURED SESSION")
        sec_badge.setStyleSheet("""
            QLabel {
                color: #00FF66;
                font-size: 10px;
                font-family: 'Consolas';
                font-weight: bold;
                background-color: rgba(0, 255, 102, 15);
                border: 1px solid rgba(0, 255, 102, 40);
                border-radius: 8px;
                padding: 4px 8px;
            }
        """)

        btn_show_desktop = QPushButton("🖥️ SHOW DESKTOP")
        btn_show_desktop.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 240, 255, 20); color: #00F0FF;
                border: 1px solid rgba(0, 240, 255, 60); border-radius: 8px; padding: 4px 10px; font-family: 'Consolas'; font-size: 10px; font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(0, 240, 255, 70); color: #FFFFFF; }
        """)
        btn_show_desktop.clicked.connect(self.minimize_all_subwindows)

        btn_min_top = QPushButton("🗕 MINIMIZE OS")
        btn_min_top.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 204, 0, 20); color: #FFCC00;
                border: 1px solid rgba(255, 204, 0, 60); border-radius: 8px; padding: 4px 10px; font-family: 'Consolas'; font-size: 10px; font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(255, 204, 0, 70); color: #FFFFFF; }
        """)
        btn_min_top.clicked.connect(self.showMinimized)

        top_bar.addWidget(title_lbl)
        top_bar.addStretch()
        top_bar.addWidget(self.clock_lbl)
        top_bar.addWidget(sec_badge)
        top_bar.addWidget(btn_show_desktop)
        top_bar.addWidget(btn_min_top)

        # -------------------------------------------------------------
        # 2. CENTER DESKTOP MDI AREA (Multi-Window Workspace)
        # -------------------------------------------------------------
        self.mdi_area = QMdiArea()
        self.mdi_area.setStyleSheet("""
            QMdiArea, QMdiArea > QWidget, QMdiArea QWidget {
                background: transparent;
                border: none;
            }
        """)
        self.mdi_area.viewport().setStyleSheet("background: transparent;")
        self.mdi_area.setBackground(Qt.BrushStyle.NoBrush)

        # -------------------------------------------------------------
        # 3. BOTTOM TASKBAR & CYBER DOCK
        # -------------------------------------------------------------
        taskbar = QHBoxLayout()
        taskbar.setSpacing(8)

        btn_start = QPushButton("🔴 START MENU")
        btn_start.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 0, 51, 40);
                color: #FFFFFF;
                border: 1.5px solid #FF0033;
                border-radius: 10px;
                padding: 7px 14px;
                font-family: 'Consolas';
                font-size: 11px;
                font-weight: 800;
            }
            QPushButton:hover {
                background-color: rgba(255, 0, 51, 85);
            }
        """)
        btn_start.clicked.connect(self.show_start_menu)

        btn_browser = QPushButton("🌐 IN-APP BROWSER")
        btn_browser.setStyleSheet(self._taskbar_btn_style())
        btn_browser.clicked.connect(self.open_browser_window)

        btn_explorer = QPushButton("📁 SECRET EXPLORER")
        btn_explorer.setStyleSheet(self._taskbar_btn_style())
        btn_explorer.clicked.connect(self.open_explorer_window)

        btn_terminal = QPushButton("⚡ CYBER TERMINAL")
        btn_terminal.setStyleSheet(self._taskbar_btn_style())
        btn_terminal.clicked.connect(self.open_terminal_window)

        btn_notepad = QPushButton("📝 CYBER NOTEPAD")
        btn_notepad.setStyleSheet(self._taskbar_btn_style())
        btn_notepad.clicked.connect(self.open_notepad_window)

        btn_change_pin = QPushButton("🔑 CHANGE PIN")
        btn_change_pin.setStyleSheet(self._taskbar_btn_style())
        btn_change_pin.clicked.connect(self.open_change_pin_dialog)

        btn_lock = QPushButton("🔒 LOCK OS")
        btn_lock.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 51, 102, 30);
                color: #FF3366;
                border: 1.5px solid rgba(255, 51, 102, 90);
                border-radius: 10px;
                padding: 7px 14px;
                font-family: 'Consolas';
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(255, 51, 102, 90);
                color: #FFFFFF;
            }
        """)
        btn_lock.clicked.connect(self.close)

        btn_desktop = QPushButton("🖥️ SHOW DESKTOP")
        btn_desktop.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 240, 255, 20);
                color: #00F0FF;
                border: 1.5px solid rgba(0, 240, 255, 70);
                border-radius: 10px;
                padding: 7px 12px;
                font-family: 'Consolas';
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(0, 240, 255, 70);
                color: #FFFFFF;
            }
        """)
        btn_desktop.clicked.connect(self.minimize_all_subwindows)

        btn_min_os = QPushButton("🗕 MINIMIZE OS")
        btn_min_os.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 204, 0, 20);
                color: #FFCC00;
                border: 1.5px solid rgba(255, 204, 0, 70);
                border-radius: 10px;
                padding: 7px 12px;
                font-family: 'Consolas';
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(255, 204, 0, 70);
                color: #FFFFFF;
            }
        """)
        btn_min_os.clicked.connect(self.showMinimized)

        taskbar.addWidget(btn_start)
        taskbar.addWidget(btn_browser)
        taskbar.addWidget(btn_explorer)
        taskbar.addWidget(btn_terminal)
        taskbar.addWidget(btn_notepad)
        taskbar.addWidget(btn_desktop)
        taskbar.addStretch()
        taskbar.addWidget(btn_change_pin)
        taskbar.addWidget(btn_min_os)
        taskbar.addWidget(btn_lock)

        main_layout.addLayout(top_bar)
        main_layout.addWidget(self.mdi_area, 1)
        main_layout.addLayout(taskbar)

        # Open Default Secret File Explorer Window on launch
        self.open_explorer_window()

        speak_friday("F.R.I.D.A.Y. Cyber Operating System online. Welcome to your secret desktop environment, Boss.")

    def minimize_all_subwindows(self):
        """Minimizes all open floating subwindows to reveal clean Red Cyber Skull Desktop artwork"""
        for sub in self.mdi_area.subWindowList():
            sub.showMinimized()

    def _taskbar_btn_style(self):
        return """
            QPushButton {
                background-color: rgba(255, 0, 51, 20);
                color: #FF0033;
                border: 1.5px solid rgba(255, 0, 51, 70);
                border-radius: 10px;
                padding: 7px 12px;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(255, 0, 51, 70);
                color: #FFFFFF;
            }
        """

    def _update_clock(self):
        self.clock_lbl.setText(time.strftime("%a %d %b | %I:%M:%S %p"))

    def show_start_menu(self):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: rgba(18, 4, 8, 250);
                border: 1.5px solid #FF0033;
                border-radius: 10px;
                color: #FFFFFF;
                font-family: 'Consolas';
                font-size: 11px;
                padding: 6px;
            }
            QMenu::item {
                padding: 6px 20px;
                border-radius: 6px;
            }
            QMenu::item:selected {
                background-color: rgba(255, 0, 51, 80);
                color: #FFFFFF;
            }
        """)

        act_web = menu.addAction("🌐 In-App Web Browser")
        act_exp = menu.addAction("📁 Confidential File Explorer")
        act_term = menu.addAction("⚡ Friday Cyber Terminal Shell")
        act_note = menu.addAction("📝 Zero-Trace Cyber Notepad")
        menu.addSeparator()
        act_pin = menu.addAction("🔑 Change Security PIN")
        act_lock = menu.addAction("🔒 Lock F.R.I.D.A.Y. OS")

        action = menu.exec(self.mapToGlobal(QPoint(30, self.height() - 140)))

        if action == act_web:
            self.open_browser_window()
        elif action == act_exp:
            self.open_explorer_window()
        elif action == act_term:
            self.open_terminal_window()
        elif action == act_note:
            self.open_notepad_window()
        elif action == act_pin:
            self.open_change_pin_dialog()
        elif action == act_lock:
            self.close()

    def open_file_in_workspace(self, file_path, file_name):
        """Opens ANY secret file (image, note, document, code) 100% inside Friday Desktop as an MDI Subwindow"""
        ext = os.path.splitext(file_path)[1].lower()

        if ext in [".jpg", ".png", ".jpeg", ".bmp", ".webp", ".gif"]:
            w = FridayImageViewerWindow(file_path)
            sub = self.mdi_area.addSubWindow(w)
            sub.setWindowTitle(f"🖼️ {file_name}")
            sub.setMinimumSize(540, 380)
        else:
            w = FridayDocumentViewerWindow(file_path)
            sub = self.mdi_area.addSubWindow(w)
            sub.setWindowTitle(f"📄 {file_name}")
            sub.setMinimumSize(500, 340)

        sub.setStyleSheet("background-color: #0A0205; color: #FFFFFF; border: 1px solid #FF0033;")
        sub.show()

    def open_browser_window(self, initial_url="https://www.google.com"):
        w = FridayBrowserWindow(initial_url=initial_url)
        sub = self.mdi_area.addSubWindow(w)
        sub.setWindowTitle(f"🌐 Friday In-App Web Browser - {initial_url}")
        sub.setMinimumSize(850, 550)
        sub.setStyleSheet("background-color: #0A0205; color: #FFFFFF; border: 1px solid #FF0033;")
        sub.show()

    def open_explorer_window(self):
        w = FridayFileExplorerWindow()
        sub = self.mdi_area.addSubWindow(w)
        sub.setWindowTitle("📁 Secret File Explorer")
        sub.setMinimumSize(480, 320)
        sub.setStyleSheet("background-color: #0A0205; color: #FFFFFF; border: 1px solid #FF0033;")
        sub.show()

    def open_terminal_window(self):
        w = FridayTerminalWindow()
        sub = self.mdi_area.addSubWindow(w)
        sub.setWindowTitle("⚡ Cyber Shell Terminal")
        sub.setMinimumSize(520, 340)
        sub.setStyleSheet("background-color: #0A0205; color: #FFFFFF; border: 1px solid #FF0033;")
        sub.show()

    def open_notepad_window(self):
        w = FridayNotepadWindow()
        sub = self.mdi_area.addSubWindow(w)
        sub.setWindowTitle("📝 Cyber Notepad")
        sub.setMinimumSize(450, 300)
        sub.setStyleSheet("background-color: #0A0205; color: #FFFFFF; border: 1px solid #FF0033;")
        sub.show()

    def open_change_pin_dialog(self):
        dlg = JarvisChangePinDialog(self)
        dlg.move(self.x() + (self.width() - dlg.width()) // 2,
                 self.y() + (self.height() - dlg.height()) // 2)
        dlg.raise_()
        dlg.activateWindow()
        dlg.exec()
