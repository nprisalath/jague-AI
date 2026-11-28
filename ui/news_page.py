"""
Cyber Matrix Top 10 News Reader Page Dialog for Jarvis AI
Displays 10 Indian News and 10 Global World News headlines with Read-Aloud and Stop-Reading controls.
"""

import threading
from PySide6.QtCore import Qt, QPoint, QRectF, Signal, Slot
from PySide6.QtGui import QColor, QPainter, QPixmap, QPainterPath, QPen
from PySide6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTabWidget, QListWidget, QListWidgetItem, QGraphicsDropShadowEffect
)

from news_fetcher import get_indian_news, get_global_news
from speak import speak, stop_speaking


class CyberNewsContainer(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("NewsContainer")

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), 20, 20)
        painter.setClipPath(path)

        painter.fillRect(self.rect(), QColor(8, 18, 14, 250))

        pen = QPen(QColor(0, 255, 102, 140), 2)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(QRectF(self.rect()).adjusted(1, 1, -1, -1), 20, 20)


class JarvisNewsDialog(QDialog):
    sig_news_loaded = Signal(list, list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setFixedSize(560, 500)

        self.drag_position = QPoint()
        self.indian_headlines = []
        self.global_headlines = []
        self.is_reading = False

        # Container Widget
        container = CyberNewsContainer(self)
        container.setFixedSize(560, 500)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(35)
        shadow.setColor(QColor(0, 255, 102, 170))
        shadow.setOffset(0, 0)
        container.setGraphicsEffect(shadow)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(22, 16, 22, 20)
        layout.setSpacing(12)

        # Header Title Bar
        header = QHBoxLayout()

        title = QLabel("📰 DAILY TOP NEWS // MATRIX FEED")
        title.setStyleSheet("""
            QLabel {
                color: #00FF66;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 14px;
                font-weight: 800;
                letter-spacing: 1.5px;
            }
        """)

        btn_close = QPushButton("✕")
        btn_close.setFixedSize(28, 28)
        btn_close.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 51, 102, 30);
                color: #FF3366;
                border: 1px solid rgba(255, 51, 102, 80);
                border-radius: 14px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(255, 51, 102, 100);
                color: #FFFFFF;
            }
        """)
        btn_close.clicked.connect(self.close_and_stop)

        header.addWidget(title)
        header.addStretch()
        header.addWidget(btn_close)

        # Tab Widget (Indian News vs Global News)
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane {
                background-color: rgba(0, 0, 0, 60);
                border: 1px solid rgba(0, 255, 102, 40);
                border-radius: 10px;
            }
            QTabBar::tab {
                background-color: rgba(0, 255, 102, 15);
                color: rgba(0, 255, 102, 180);
                border: 1px solid rgba(0, 255, 102, 40);
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                padding: 6px 14px;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 11px;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                background-color: rgba(0, 255, 102, 45);
                color: #FFFFFF;
                border-bottom: 2px solid #00FF66;
            }
        """)

        # Indian News List
        self.indian_list = QListWidget()
        self.indian_list.setStyleSheet(self._list_style())

        # Global News List
        self.global_list = QListWidget()
        self.global_list.setStyleSheet(self._list_style())

        self.tabs.addTab(self.indian_list, "🇮🇳 INDIAN NEWS (10)")
        self.tabs.addTab(self.global_list, "🌐 GLOBAL NEWS (10)")

        # Action Buttons (Read Aloud, Stop Reading & Refresh)
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.btn_read = QPushButton("🔊 READ ALOUD")
        self.btn_read.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 255, 102, 25);
                color: #00FF66;
                border: 1.5px solid rgba(0, 255, 102, 90);
                border-radius: 12px;
                padding: 8px 14px;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 11px;
                font-weight: 800;
            }
            QPushButton:hover {
                background-color: rgba(0, 255, 102, 60);
                color: #FFFFFF;
                border: 1.5px solid #00FF66;
            }
        """)
        self.btn_read.clicked.connect(self.read_aloud_current_tab)

        self.btn_stop = QPushButton("⏹ STOP READING")
        self.btn_stop.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 51, 102, 20);
                color: #FF3366;
                border: 1.5px solid rgba(255, 51, 102, 70);
                border-radius: 12px;
                padding: 8px 14px;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 11px;
                font-weight: 800;
            }
            QPushButton:hover {
                background-color: rgba(255, 51, 102, 70);
                color: #FFFFFF;
                border: 1.5px solid #FF3366;
            }
        """)
        self.btn_stop.clicked.connect(self.stop_reading)

        self.btn_refresh = QPushButton("🔄 REFRESH")
        self.btn_refresh.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 15);
                color: #FFFFFF;
                border: 1px solid rgba(255, 255, 255, 40);
                border-radius: 12px;
                padding: 8px 14px;
                font-family: 'Consolas';
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: rgba(0, 240, 255, 40);
                color: #00F0FF;
            }
        """)
        self.btn_refresh.clicked.connect(self.load_news)

        btn_row.addWidget(self.btn_read)
        btn_row.addWidget(self.btn_stop)
        btn_row.addStretch()
        btn_row.addWidget(self.btn_refresh)

        layout.addLayout(header)
        layout.addWidget(self.tabs)
        layout.addLayout(btn_row)

        self.sig_news_loaded.connect(self._on_news_loaded)
        self.load_news()

    def _list_style(self):
        return """
            QListWidget {
                background-color: transparent;
                border: none;
                color: rgba(255, 255, 255, 220);
                font-size: 11px;
                font-family: 'Consolas', 'Segoe UI';
                padding: 6px;
            }
            QListWidget::item {
                padding: 6px;
                border-bottom: 1px solid rgba(0, 255, 102, 20);
            }
        """

    def load_news(self):
        self.indian_list.clear()
        self.indian_list.addItem("► Fetching Top 10 Indian News...")
        self.global_list.clear()
        self.global_list.addItem("► Fetching Top 10 Global News...")

        def fetch_thread():
            ind = get_indian_news(10)
            glo = get_global_news(10)
            self.sig_news_loaded.emit(ind, glo)

        threading.Thread(target=fetch_thread, daemon=True).start()

    @Slot(list, list)
    def _on_news_loaded(self, indian, global_news):
        self.indian_headlines = indian
        self.global_headlines = global_news

        self.indian_list.clear()
        for i, text in enumerate(indian, 1):
            self.indian_list.addItem(f"{i}. {text}")

        self.global_list.clear()
        for i, text in enumerate(global_news, 1):
            self.global_list.addItem(f"{i}. {text}")

    def read_aloud_current_tab(self):
        if self.is_reading:
            return

        current_idx = self.tabs.currentIndex()
        headlines = self.indian_headlines if current_idx == 0 else self.global_headlines
        category = "Indian" if current_idx == 0 else "Global"

        def read_thread():
            self.is_reading = True
            speak(f"Boss, here are the top 10 {category} news headlines.")
            for i, text in enumerate(headlines[:10], 1):
                if not self.is_reading:
                    break
                speak(f"Headline {i}: {text}")
            self.is_reading = False

        threading.Thread(target=read_thread, daemon=True).start()

    def stop_reading(self):
        self.is_reading = False
        stop_speaking()

    def close_and_stop(self):
        self.stop_reading()
        self.close()

    # Window Dragging Mechanics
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
