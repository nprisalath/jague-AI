"""
In-App Cyber Browser & App Window for Jarvis AI Dashboard (ui/inapp_browser.py)
Opens all requested web pages, web apps (Chrome, YouTube, ChatGPT, WhatsApp, Wikipedia, Google),
and web documents 100% DIRECTLY INSIDE FLOATING CYBER WINDOWS ON THE JARVIS DASHBOARD!
"""

import urllib.parse
from PySide6.QtCore import Qt, QPoint, QRectF, QUrl, Signal
from PySide6.QtGui import QColor, QPainter, QPixmap, QPainterPath, QPen
from PySide6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QGraphicsDropShadowEffect
)
from PySide6.QtWebEngineWidgets import QWebEngineView

from speak import speak


class CyberBrowserContainer(QWidget):
    """Cyber Cyan Tint Glass Container Widget"""
    def __init__(self, parent=None):
        super().__init__(parent)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), 18, 18)
        painter.setClipPath(path)

        # Dark Glass Tint Background
        painter.fillRect(self.rect(), QColor(4, 12, 22, 250))

        # Glowing Electric Cyan Border
        pen = QPen(QColor(0, 240, 255, 180), 2)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(QRectF(self.rect()).adjusted(1, 1, -1, -1), 18, 18)


class JarvisInAppBrowserDialog(QDialog):
    """In-App Cyber Browser Window for Jarvis Dashboard"""
    def __init__(self, initial_url="https://www.google.com", title_text="JARVIS IN-APP BROWSER", parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Dialog)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setFixedSize(1060, 700)

        self.drag_position = QPoint()

        container = CyberBrowserContainer(self)
        container.setFixedSize(1060, 700)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(35)
        shadow.setColor(QColor(0, 240, 255, 170))
        shadow.setOffset(0, 0)
        container.setGraphicsEffect(shadow)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(16, 12, 16, 14)
        layout.setSpacing(8)

        # 1. Header Bar
        header = QHBoxLayout()

        self.lbl_title = QLabel(f"🌐 {title_text.upper()}")
        self.lbl_title.setStyleSheet("""
            QLabel {
                color: #00F0FF;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 12px;
                font-weight: 800;
                letter-spacing: 1.5px;
            }
        """)

        btn_min = QPushButton("🗕")
        btn_min.setFixedSize(26, 26)
        btn_min.setStyleSheet(self._top_btn_style("rgba(0, 240, 255, 30)", "#00F0FF"))
        btn_min.clicked.connect(self.showMinimized)

        btn_close = QPushButton("✕")
        btn_close.setFixedSize(26, 26)
        btn_close.setStyleSheet(self._top_btn_style("rgba(255, 51, 102, 30)", "#FF3366"))
        btn_close.clicked.connect(self.close)

        header.addWidget(self.lbl_title)
        header.addStretch()
        header.addWidget(btn_min)
        header.addWidget(btn_close)

        # 2. Navigation Row
        nav_row = QHBoxLayout()
        nav_row.setSpacing(6)

        btn_back = QPushButton("◀")
        btn_back.setStyleSheet(self._nav_btn_style())
        btn_fw = QPushButton("▶")
        btn_fw.setStyleSheet(self._nav_btn_style())
        btn_reload = QPushButton("🔄")
        btn_reload.setStyleSheet(self._nav_btn_style())

        self.url_bar = QLineEdit()
        self.url_bar.setText(initial_url)
        self.url_bar.setPlaceholderText("Enter URL or search query...")
        self.url_bar.setStyleSheet("""
            QLineEdit {
                background-color: rgba(0, 0, 0, 90);
                border: 1px solid rgba(0, 240, 255, 70);
                border-radius: 8px;
                color: #00F0FF;
                font-family: 'Consolas';
                font-size: 11px;
                padding: 5px 10px;
            }
        """)
        self.url_bar.returnPressed.connect(self.navigate_to_url)

        btn_go = QPushButton("⚡ GO")
        btn_go.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 240, 255, 30); color: #00F0FF;
                border: 1px solid #00F0FF; border-radius: 8px; padding: 5px 12px; font-family: 'Consolas'; font-size: 10px; font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(0, 240, 255, 80); color: #FFFFFF; }
        """)
        btn_go.clicked.connect(self.navigate_to_url)

        nav_row.addWidget(btn_back)
        nav_row.addWidget(btn_fw)
        nav_row.addWidget(btn_reload)
        nav_row.addWidget(self.url_bar, 1)
        nav_row.addWidget(btn_go)

        # 3. Quick Bookmarks Row
        bm_row = QHBoxLayout()
        bm_row.setSpacing(6)

        for site_name, site_url in [("🌐 Google", "https://www.google.com"),
                                   ("▶ YouTube", "https://www.youtube.com"),
                                   ("🤖 ChatGPT", "https://chat.openai.com"),
                                   ("💬 WhatsApp", "https://web.whatsapp.com"),
                                   ("📚 Wikipedia", "https://www.wikipedia.org")]:
            btn_bm = QPushButton(site_name)
            btn_bm.setStyleSheet("""
                QPushButton {
                    background-color: rgba(255, 255, 255, 12); color: #FFFFFF;
                    border: 1px solid rgba(255, 255, 255, 35); border-radius: 6px; padding: 4px 8px; font-family: 'Consolas'; font-size: 9px; font-weight: bold;
                }
                QPushButton:hover { background-color: rgba(0, 240, 255, 60); color: #00F0FF; border-color: #00F0FF; }
            """)
            btn_bm.clicked.connect(lambda checked=False, u=site_url: self.load_url(u))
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

        # 4. Embedded High-Performance Chromium QWebEngineView
        self.web_view = QWebEngineView()
        try:
            from PySide6.QtWebEngineCore import QWebEngineSettings, QWebEngineProfile, QWebEnginePage
            profile = QWebEngineProfile.defaultProfile()
            profile.setHttpUserAgent("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36")

            page = QWebEnginePage(profile, self.web_view)
            self.web_view.setPage(page)

            s = self.web_view.settings()
            for attr_name in ['Accelerated2DCanvas', 'Accelerated2DCanvasEnabled', 'WebGLEnabled', 'ScrollAnimatorEnabled', 'LocalStorageEnabled', 'JavascriptEnabled', 'JavascriptCanAccessClipboard']:
                if hasattr(QWebEngineSettings.WebAttribute, attr_name):
                    try:
                        s.setAttribute(getattr(QWebEngineSettings.WebAttribute, attr_name), True)
                    except Exception:
                        pass
        except Exception as e:
            print("WebEngine Settings Error:", e)

        self.web_view.setUrl(QUrl(initial_url))
        self.web_view.urlChanged.connect(self._on_url_changed)

        btn_back.clicked.connect(self.web_view.back)
        btn_fw.clicked.connect(self.web_view.forward)
        btn_reload.clicked.connect(self.web_view.reload)

        layout.addLayout(header)
        layout.addLayout(nav_row)
        layout.addLayout(bm_row)
        layout.addWidget(self.web_view, 1)

    def _top_btn_style(self, bg, fg):
        return f"""
            QPushButton {{
                background-color: {bg}; color: {fg};
                border: 1px solid {fg}; border-radius: 13px; font-size: 10px; font-weight: bold;
            }}
            QPushButton:hover {{ background-color: {fg}; color: #FFFFFF; }}
        """

    def _nav_btn_style(self):
        return """
            QPushButton {
                background-color: rgba(0, 240, 255, 20); color: #00F0FF;
                border: 1px solid rgba(0, 240, 255, 60); border-radius: 8px; padding: 4px 8px; font-family: 'Consolas'; font-size: 10px; font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(0, 240, 255, 70); color: #FFFFFF; }
        """

    def _on_url_changed(self, url):
        self.url_bar.setText(url.toString())

    def load_url(self, url):
        self.url_bar.setText(url)
        self.navigate_to_url()

    def navigate_to_url(self):
        text = self.url_bar.text().strip()
        if not text:
            return
        if text.startswith("http://") or text.startswith("https://"):
            target_url = text
        elif "." in text and " " not in text:
            target_url = "https://" + text
        else:
            encoded = urllib.parse.quote(text)
            target_url = f"https://www.google.com/search?q={encoded}"

        self.web_view.setUrl(QUrl(target_url))

    def open_in_external_chrome(self):
        import webbrowser
        url = self.url_bar.text().strip()
        if not url or not url.startswith("http"):
            url = "https://web.whatsapp.com"
        webbrowser.open(url)
        speak("Opening in Google Chrome, Boss.")

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and not self.drag_position.isNull():
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()

    def mouseReleaseEvent(self, event):
        self.drag_position = QPoint()
