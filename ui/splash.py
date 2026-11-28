"""
Cyberpunk Matrix Boot Splash Screen for Jarvis AI
Featuring Cyber Skull Background Artwork.
"""

import os
from PySide6.QtCore import Qt, QTimer, Signal, QRectF
from PySide6.QtGui import QColor, QPainter, QPixmap, QPainterPath, QPen
from PySide6.QtWidgets import QSplashScreen, QProgressBar, QVBoxLayout, QLabel, QWidget

from .theme import Theme


class CyberSplashContainer(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        bg_path = os.path.join(os.path.dirname(__file__), "assets", "images", "cyber_skull_bg.jpg")
        if os.path.exists(bg_path):
            self.bg_pixmap = QPixmap(bg_path)
        else:
            self.bg_pixmap = None

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), 20, 20)
        painter.setClipPath(path)

        if self.bg_pixmap and not self.bg_pixmap.isNull():
            scaled = self.bg_pixmap.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation
            )
            crop_x = (scaled.width() - self.width()) // 2
            crop_y = (scaled.height() - self.height()) // 2
            painter.drawPixmap(0, 0, scaled, crop_x, crop_y, self.width(), self.height())

        painter.fillRect(self.rect(), QColor(8, 18, 14, 185))

        pen = QPen(QColor(0, 255, 102, 160), 2)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(QRectF(self.rect()).adjusted(1, 1, -1, -1), 20, 20)


class JarvisSplashScreen(QSplashScreen):
    finished = Signal()

    def __init__(self):
        super().__init__()
        self.setFixedSize(500, 300)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # Cyber Container Widget with Skull Background
        container = CyberSplashContainer(self)
        container.setFixedSize(500, 300)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(14)

        # Header Title
        title = QLabel("SYSTEM // JARVIS MATRIX BOOT v2.0")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            QLabel {
                color: #00FF66;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 17px;
                font-weight: 800;
                letter-spacing: 2px;
                background: transparent;
            }
        """)

        # Subtitle / Boot Log
        self.status_label = QLabel("Initializing Neural Cyber Matrix...")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("""
            QLabel {
                color: rgba(0, 255, 102, 220);
                font-family: 'Consolas', 'Segoe UI';
                font-size: 12px;
                background: transparent;
            }
        """)

        # Progress Bar
        self.progress = QProgressBar()
        self.progress.setFixedHeight(10)
        self.progress.setTextVisible(False)
        self.progress.setStyleSheet("""
            QProgressBar {
                background-color: rgba(0, 255, 102, 20);
                border-radius: 5px;
                border: 1px solid rgba(0, 255, 102, 60);
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #00E676, stop:1 #00FF66);
                border-radius: 4px;
            }
        """)

        layout.addWidget(title)
        layout.addStretch()
        layout.addWidget(self.status_label)
        layout.addWidget(self.progress)
        layout.addStretch()

        # Loading Simulation Timer
        self.progress_val = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_progress)
        self.timer.start(25)

    def _update_progress(self):
        self.progress_val += 2
        self.progress.setValue(self.progress_val)

        if self.progress_val == 20:
            self.status_label.setText("► Loading Vosk / Google Speech Engine...")
        elif self.progress_val == 45:
            self.status_label.setText("► Initializing MediaPipe Hand Tracker...")
        elif self.progress_val == 75:
            self.status_label.setText("► Connecting Ollama Qwen2.5 Core...")
        elif self.progress_val >= 100:
            self.timer.stop()
            self.status_label.setText("✔ JARVIS CYBER CORE ONLINE.")
            QTimer.singleShot(400, self._on_finish)

    def _on_finish(self):
        self.finished.emit()
        self.close()
