"""
Status Indicator & HUD Widget for Jarvis UI
Displays current operating mode, wake word state, module status badges,
clickable Ollama AI button, and small circular J.A.R.V.I.S. Arc Reactor badge button for Tasks.
"""

import os
from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton
from .theme import Theme


class StatusWidget(QWidget):
    sig_ollama_clicked = Signal()
    sig_tasks_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        # Main Action Status Title
        self.status_label = QLabel("JARVIS ONLINE")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("""
            QLabel {
                color: #FFFFFF;
                font-size: 13px;
                font-family: 'Segoe UI';
                font-weight: 700;
                letter-spacing: 1px;
            }
        """)

        # Sub-status / Spoken Text Feedback Label
        self.sub_label = QLabel("Waiting for wake word...")
        self.sub_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.sub_label.setWordWrap(True)
        self.sub_label.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 170);
                font-size: 10px;
                font-family: 'Segoe UI';
            }
        """)

        # Row 1 Badges (Mic, Mouse)
        badge_row1 = QHBoxLayout()
        badge_row1.setSpacing(6)
        badge_row1.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.mic_badge = QLabel("🎙️ MIC ON")
        self.mic_badge.setStyleSheet(Theme.STATUS_BADGE_STYLE)

        self.mouse_badge = QLabel("🖐️ MOUSE OFF")
        self.mouse_badge.setStyleSheet(self._badge_off_style())

        badge_row1.addWidget(self.mic_badge)
        badge_row1.addWidget(self.mouse_badge)

        # Row 2 Badges (Ollama AI, Small J.A.R.V.I.S. Tasks Circular Button, Camera)
        badge_row2 = QHBoxLayout()
        badge_row2.setSpacing(6)
        badge_row2.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Clickable Ollama AI Badge Button
        self.ai_badge = QPushButton("🧠 OLLAMA CHAT")
        self.ai_badge.setToolTip("Click to open interactive Ollama AI Chatbot")
        self.ai_badge.setCursor(Qt.CursorShape.PointingHandCursor)
        self.ai_badge.setStyleSheet("""
            QPushButton {
                color: #9D4EDD;
                font-size: 9px;
                font-family: 'Segoe UI';
                font-weight: 700;
                background-color: rgba(157, 78, 221, 20);
                border: 1.5px solid #9D4EDD;
                border-radius: 6px;
                padding: 2px 7px;
            }
            QPushButton:hover {
                background-color: rgba(157, 78, 221, 70);
                color: #FFFFFF;
            }
        """)
        self.ai_badge.clicked.connect(self.sig_ollama_clicked.emit)

        # Small Circular J.A.R.V.I.S. Badge Button Beside Ollama
        self.btn_jarvis_tasks = QPushButton()
        self.btn_jarvis_tasks.setToolTip("Click to view & hear Jarvis System Capabilities & Tasks")
        self.btn_jarvis_tasks.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_jarvis_tasks.setFixedSize(26, 26)

        badge_img_path = os.path.join(os.path.dirname(__file__), "assets", "images", "jarvis_badge.png")
        if os.path.exists(badge_img_path):
            self.btn_jarvis_tasks.setIcon(QIcon(badge_img_path))
            self.btn_jarvis_tasks.setIconSize(QSize(24, 24))

        self.btn_jarvis_tasks.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: 1px solid #00F0FF;
                border-radius: 13px;
                padding: 0px;
            }
            QPushButton:hover {
                background-color: rgba(0, 240, 255, 60);
                border: 1.5px solid #FFFFFF;
            }
        """)
        self.btn_jarvis_tasks.clicked.connect(self.sig_tasks_clicked.emit)

        self.cam_badge = QLabel("📷 CAM READY")
        self.cam_badge.setStyleSheet(self._badge_on_style("#00F0FF"))

        badge_row2.addWidget(self.ai_badge)
        badge_row2.addWidget(self.btn_jarvis_tasks)
        badge_row2.addWidget(self.cam_badge)

        layout.addWidget(self.status_label)
        layout.addWidget(self.sub_label)
        layout.addLayout(badge_row1)
        layout.addLayout(badge_row2)

    def _badge_off_style(self):
        return """
            QLabel {
                color: rgba(255, 255, 255, 120);
                font-size: 9px;
                font-family: 'Segoe UI';
                background-color: rgba(255, 255, 255, 10);
                border: 1px solid rgba(255, 255, 255, 30);
                border-radius: 6px;
                padding: 2px 6px;
            }
        """

    def _badge_on_style(self, color_hex="#00E676"):
        return f"""
            QLabel {{
                color: {color_hex};
                font-size: 9px;
                font-family: 'Segoe UI';
                font-weight: 600;
                background-color: rgba(0, 240, 255, 15);
                border: 1px solid {color_hex};
                border-radius: 6px;
                padding: 2px 6px;
            }}
        """

    def set_status(self, main_text: str, sub_text: str = ""):
        self.status_label.setText(main_text.upper())
        if sub_text:
            self.sub_label.setText(sub_text)

    def set_mouse_active(self, active: bool):
        if active:
            self.mouse_badge.setText("🖐️ MOUSE ACTIVE")
            self.mouse_badge.setStyleSheet(self._badge_on_style("#00E676"))
        else:
            self.mouse_badge.setText("🖐️ MOUSE OFF")
            self.mouse_badge.setStyleSheet(self._badge_off_style())
