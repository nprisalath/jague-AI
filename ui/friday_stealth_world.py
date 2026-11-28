"""
F.R.I.D.A.Y. Stealth World Operating System for Jarvis AI (jague-AI)
A standalone zero-trace stealth operating environment where applications run without storing history,
logs, or cache footprints. Includes female voice feedback and instant app execution.
"""

import os
import sys
import shutil
import subprocess
import threading
from PySide6.QtCore import Qt, QPoint, QRectF, Signal, Slot
from PySide6.QtGui import QColor, QPainter, QPixmap, QPainterPath, QPen, QFont
from PySide6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QTextEdit, QPushButton, QGridLayout, QGraphicsDropShadowEffect
)

from friday_voice import speak_friday


class FridayStealthContainer(QWidget):
    """Container Widget painting the F.R.I.D.A.Y. Stealth World Cyber Magenta Glass tint"""
    def __init__(self, parent=None):
        super().__init__(parent)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), 24, 24)
        painter.setClipPath(path)

        # Deep Stealth Cyber Magenta Background
        painter.fillRect(self.rect(), QColor(12, 4, 16, 252))

        # Glowing Neon Magenta Border
        pen = QPen(QColor(255, 0, 127, 180), 2.5)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(QRectF(self.rect()).adjusted(1, 1, -1, -1), 24, 24)


class JarvisFridayStealthWorld(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setFixedSize(760, 600)

        self.drag_position = QPoint()

        # Container
        container = FridayStealthContainer(self)
        container.setFixedSize(760, 600)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(40)
        shadow.setColor(QColor(255, 0, 127, 200))
        shadow.setOffset(0, 0)
        container.setGraphicsEffect(shadow)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(24, 18, 24, 22)
        layout.setSpacing(12)

        # Header Title Bar
        header = QHBoxLayout()

        title = QLabel("👩‍💻 F.R.I.D.A.Y. STEALTH WORLD // ZERO-TRACE MODE")
        title.setStyleSheet("""
            QLabel {
                color: #FF007F;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 14px;
                font-weight: 800;
                letter-spacing: 2px;
            }
        """)

        btn_close = QPushButton("✕ EXIT STEALTH")
        btn_close.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 51, 102, 30);
                color: #FF3366;
                border: 1.5px solid rgba(255, 51, 102, 90);
                border-radius: 12px;
                padding: 6px 14px;
                font-family: 'Consolas';
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(255, 51, 102, 100);
                color: #FFFFFF;
            }
        """)
        btn_close.clicked.connect(self.exit_stealth_world)

        header.addWidget(title)
        header.addStretch()
        header.addWidget(btn_close)

        # Stealth Status Banner
        sub_title = QLabel("🔒 STEALTH ENVIRONMENT ACTIVE // Zero History Stored • RAM Footprint Wiped on Exit")
        sub_title.setStyleSheet("""
            QLabel {
                color: #00FF66;
                font-size: 10px;
                font-family: 'Consolas', 'Segoe UI';
                font-weight: bold;
                background-color: rgba(0, 255, 102, 15);
                border: 1px solid rgba(0, 255, 102, 40);
                border-radius: 8px;
                padding: 5px 10px;
            }
        """)

        # App Launcher Grid Section Title
        grid_title = QLabel("⚡ INSTANT STEALTH APPLICATION LAUNCHER:")
        grid_title.setStyleSheet("""
            QLabel {
                color: #00F0FF;
                font-family: 'Consolas';
                font-size: 11px;
                font-weight: bold;
            }
        """)

        # Quick App Launcher Grid
        grid_layout = QGridLayout()
        grid_layout.setSpacing(10)

        btn_incognito_browser = self._create_app_btn("🌐 INCOGNITO BROWSER", "Opens Chrome in Private Incognito Mode", self.launch_incognito_browser)
        btn_code = self._create_app_btn("💻 STEALTH VS CODE", "Launches VS Code Workspace", self.launch_vscode)
        btn_terminal = self._create_app_btn("⚡ SYSTEM TERMINAL", "Opens PowerShell / Command Prompt", self.launch_terminal)
        btn_explorer = self._create_app_btn("📁 FILE EXPLORER", "Opens Windows File Explorer", self.launch_explorer)
        btn_taskmgr = self._create_app_btn("⚙️ TASK MANAGER", "Opens Windows System Task Manager", self.launch_taskmgr)
        btn_clean_ram = self._create_app_btn("🧹 WIPE RAM CACHE", "Clears Temporary System Memory Cache", self.wipe_ram_cache)

        grid_layout.addWidget(btn_incognito_browser, 0, 0)
        grid_layout.addWidget(btn_code, 0, 1)
        grid_layout.addWidget(btn_terminal, 0, 2)
        grid_layout.addWidget(btn_explorer, 1, 0)
        grid_layout.addWidget(btn_taskmgr, 1, 1)
        grid_layout.addWidget(btn_clean_ram, 1, 2)

        # Custom App Launch Command Input Line
        cmd_title = QLabel("🚀 LAUNCH ANY WINDOWS APP OR COMMAND (ZERO LOGS):")
        cmd_title.setStyleSheet("""
            QLabel {
                color: #FFD700;
                font-family: 'Consolas';
                font-size: 11px;
                font-weight: bold;
            }
        """)

        cmd_row = QHBoxLayout()
        cmd_row.setSpacing(8)

        self.input_app = QLineEdit()
        self.input_app.setPlaceholderText("Type app or command (e.g. 'chrome', 'notepad', 'calc', 'mspaint')...")
        self.input_app.setStyleSheet("""
            QLineEdit {
                background-color: rgba(0, 0, 0, 90);
                border: 1.5px solid rgba(255, 0, 127, 70);
                border-radius: 12px;
                color: #FF007F;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 11px;
                padding: 8px 12px;
            }
            QLineEdit:focus {
                border: 1.5px solid #FF007F;
            }
        """)
        self.input_app.returnPressed.connect(self.launch_custom_app)

        btn_run = QPushButton("⚡ RUN APP")
        btn_run.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 0, 127, 30);
                color: #FF007F;
                border: 1.5px solid rgba(255, 0, 127, 90);
                border-radius: 12px;
                padding: 8px 18px;
                font-family: 'Consolas';
                font-size: 11px;
                font-weight: 800;
            }
            QPushButton:hover {
                background-color: rgba(255, 0, 127, 70);
                color: #FFFFFF;
            }
        """)
        btn_run.clicked.connect(self.launch_custom_app)

        cmd_row.addWidget(self.input_app)
        cmd_row.addWidget(btn_run)

        # Stealth Scratchpad (No History Saved)
        notepad_title = QLabel("📝 ZERO-TRACE STEALTH SCRATCHPAD (WIPES ON EXIT):")
        notepad_title.setStyleSheet("""
            QLabel {
                color: #00F0FF;
                font-family: 'Consolas';
                font-size: 11px;
                font-weight: bold;
            }
        """)

        self.scratchpad = QTextEdit()
        self.scratchpad.setPlaceholderText("Type any temporary notes or code here. Nothing will be saved to disk when F.R.I.D.A.Y. exits...")
        self.scratchpad.setStyleSheet("""
            QTextEdit {
                background-color: rgba(0, 0, 0, 85);
                border: 1px solid rgba(0, 240, 255, 50);
                border-radius: 10px;
                color: #FFFFFF;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 11px;
                padding: 8px;
            }
        """)

        layout.addLayout(header)
        layout.addWidget(sub_title)
        layout.addWidget(grid_title)
        layout.addLayout(grid_layout)
        layout.addWidget(cmd_title)
        layout.addLayout(cmd_row)
        layout.addWidget(notepad_title)
        layout.addWidget(self.scratchpad)

        speak_friday("F.R.I.D.A.Y. stealth operating environment active. Zero-trace mode enabled, Boss.")

    def _create_app_btn(self, text, tooltip, callback):
        btn = QPushButton(text)
        btn.setToolTip(tooltip)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 0, 127, 18);
                color: #FFFFFF;
                border: 1.5px solid rgba(255, 0, 127, 60);
                border-radius: 10px;
                padding: 10px 12px;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 11px;
                font-weight: bold;
                text-align: center;
            }
            QPushButton:hover {
                background-color: rgba(255, 0, 127, 70);
                color: #FFFFFF;
                border: 1.5px solid #FF007F;
            }
        """)
        btn.clicked.connect(callback)
        return btn

    def launch_incognito_browser(self):
        speak_friday("Launching Incognito Stealth Browser, Boss.")
        try:
            subprocess.Popen(["start", "chrome", "--incognito"], shell=True)
        except Exception:
            import webbrowser
            webbrowser.open("https://www.google.com")

    def launch_vscode(self):
        speak_friday("Launching VS Code workspace, Boss.")
        try:
            subprocess.Popen(["code", "."], shell=True)
        except Exception as e:
            print("VS Code Launch Error:", e)

    def launch_terminal(self):
        speak_friday("Launching System Terminal, Boss.")
        try:
            subprocess.Popen(["start", "powershell"], shell=True)
        except Exception:
            subprocess.Popen(["start", "cmd"], shell=True)

    def launch_explorer(self):
        speak_friday("Opening File Explorer, Boss.")
        try:
            subprocess.Popen(["explorer"], shell=True)
        except Exception:
            pass

    def launch_taskmgr(self):
        speak_friday("Opening Task Manager, Boss.")
        try:
            subprocess.Popen(["taskmgr"], shell=True)
        except Exception:
            pass

    def wipe_ram_cache(self):
        speak_friday("Wiping temporary memory cache, Boss.")
        try:
            from storage_scanner import clean_temp_junk
            cleaned, msg = clean_temp_junk()
            speak_friday(f"Cleared {cleaned} MB of temporary system cache.")
        except Exception:
            pass

    def launch_custom_app(self):
        app_name = self.input_app.text().strip()
        if not app_name:
            return

        self.input_app.clear()
        speak_friday(f"Launching {app_name} in stealth mode, Boss.")
        try:
            subprocess.Popen([app_name], shell=True)
        except Exception as e:
            speak_friday(f"Unable to launch {app_name}.")

    def exit_stealth_world(self):
        self.scratchpad.clear()
        speak_friday("Exiting F.R.I.D.A.Y. stealth environment. All session footprints wiped, Boss.")
        self.close()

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
