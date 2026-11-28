"""
Cyber Matrix System Capabilities & AI Tasks Dialog for Jarvis AI (jague-AI)
Displays concise short bullet points of all local PC control commands and AI capabilities.
"""

import threading
from PySide6.QtCore import Qt, QPoint, QRectF, Signal, Slot
from PySide6.QtGui import QColor, QPainter, QPixmap, QPainterPath, QPen
from PySide6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTextEdit, QPushButton, QGraphicsDropShadowEffect
)

from speak import speak


class CyberTasksContainer(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("TasksContainer")

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), 20, 20)
        painter.setClipPath(path)

        painter.fillRect(self.rect(), QColor(8, 16, 26, 250))

        pen = QPen(QColor(0, 240, 255, 160), 2)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(QRectF(self.rect()).adjusted(1, 1, -1, -1), 20, 20)


class JarvisTasksDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setFixedSize(560, 500)

        self.drag_position = QPoint()

        # Container
        container = CyberTasksContainer(self)
        container.setFixedSize(560, 500)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(35)
        shadow.setColor(QColor(0, 240, 255, 170))
        shadow.setOffset(0, 0)
        container.setGraphicsEffect(shadow)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(22, 16, 22, 20)
        layout.setSpacing(10)

        # Header Title Bar
        header = QHBoxLayout()

        title = QLabel("⚡ J.A.R.V.I.S. SYSTEM CAPABILITIES & TASKS")
        title.setStyleSheet("""
            QLabel {
                color: #00F0FF;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 13px;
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
        btn_close.clicked.connect(self.close)

        header.addWidget(title)
        header.addStretch()
        header.addWidget(btn_close)

        # Capabilities Short Summary Box
        self.task_list = QTextEdit()
        self.task_list.setReadOnly(True)
        self.task_list.setStyleSheet("""
            QTextEdit {
                background-color: rgba(0, 0, 0, 85);
                border: 1px solid rgba(0, 240, 255, 50);
                border-radius: 12px;
                color: #FFFFFF;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 11px;
                padding: 12px;
                line-height: 1.5;
            }
        """)

        html_content = """
        <p style='color: #00FF66; font-weight: bold; font-size: 12px; margin-bottom: 8px;'>⚡ WHAT JARVIS CAN DO ON YOUR COMPUTER:</p>

        <p><b style='color: #00F0FF;'>🎙️ Voice & PC Control:</b><br>
        • Open apps (Chrome, Notepad, VS Code, Calculator, YouTube)<br>
        • Adjust volume & screen brightness via voice<br>
        • Take instant screenshots<br>
        • Lock workstation or shutdown system</p>

        <p><b style='color: #FF69B4;'>🎵 YouTube & Music Playlist:</b><br>
        • Play any requested song on YouTube<br>
        • Play your personal music playlist (<i>"Jarvis, play my music"</i>)<br>
        • Add new songs to your playlist via voice</p>

        <p><b style='color: #9D4EDD;'>🔐 Biometric Security & Intruder Alerts:</b><br>
        • 4-Pose CLAHE Face ID verification on startup<br>
        • Secret file vault with original file extensions<br>
        • Auto-locks PC & dispatches intruder photos to iPhone lock screen</p>

        <p><b style='color: #FFD700;'>🧠 AI & System Health:</b><br>
        • Consult local Ollama AI model for any questions<br>
        • Live 24K Gold prices (INR ₹ & USD $)<br>
        • Top 10 RSS live news reader<br>
        • Disk space analyzer & 1-click junk cache cleaner</p>

        <p><b style='color: #00F0FF;'>🖐️ Air Gesture Control:</b><br>
        • Control mouse cursor using hand camera gestures</p>
        """
        self.task_list.setHtml(html_content)

        # Action Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.btn_speak = QPushButton("🔊 SPEAK SUMMARY")
        self.btn_speak.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 240, 255, 25);
                color: #00F0FF;
                border: 1.5px solid rgba(0, 240, 255, 90);
                border-radius: 12px;
                padding: 7px 16px;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(0, 240, 255, 60);
                color: #FFFFFF;
            }
        """)
        self.btn_speak.clicked.connect(self.speak_summary)

        btn_row.addWidget(self.btn_speak)
        btn_row.addStretch()

        layout.addLayout(header)
        layout.addWidget(self.task_list)
        layout.addLayout(btn_row)

    def speak_summary(self):
        def voice_thread():
            speak("Boss, I can control system volume, launch apps, analyze storage, secure files, manage your playlist, and query Ollama AI.")
        threading.Thread(target=voice_thread, daemon=True).start()

    # Window Dragging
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
