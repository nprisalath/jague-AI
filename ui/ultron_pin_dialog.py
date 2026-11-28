"""
ULTRON Secret Security PIN Verification & Change PIN Dialog for Jarvis AI (jague-AI)
Features 100% Black and Electric Blue styling, persistent JSON PIN storage (ultron_pin.json),
and deep robotic voice prompts.
"""

import os
import json
from PySide6.QtCore import Qt, QPoint, QRectF, Signal
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen, QFont
from PySide6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QGraphicsDropShadowEffect
)

from ultron import speak_ultron

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PIN_FILE = os.path.join(BASE_DIR, "ultron_pin.json")
DEFAULT_PIN = "1234"


def get_ultron_pin():
    """Loads secret PIN from ultron_pin.json or returns default 1234"""
    if os.path.exists(PIN_FILE):
        try:
            with open(PIN_FILE, "r") as f:
                data = json.load(f)
                return data.get("pin", DEFAULT_PIN)
        except Exception:
            pass
    return DEFAULT_PIN


def save_ultron_pin(new_pin):
    """Saves new secret PIN into ultron_pin.json"""
    try:
        with open(PIN_FILE, "w") as f:
            json.dump({"pin": str(new_pin)}, f, indent=2)
        return True
    except Exception as e:
        print("Save Ultron PIN Error:", e)
        return False


class BlackBluePinGlassContainer(QWidget):
    """Container Widget painting Black & Electric Blue Cyber Glass tint"""
    def __init__(self, parent=None):
        super().__init__(parent)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), 22, 22)
        painter.setClipPath(path)

        # Dark Black-Blue Background
        painter.fillRect(self.rect(), QColor(2, 10, 20, 245))

        # Glowing Electric Blue Border
        pen = QPen(QColor(0, 240, 255, 200), 2)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(QRectF(self.rect()).adjusted(1, 1, -1, -1), 22, 22)


class JarvisUltronChangePinDialog(QDialog):
    """Dialog for changing ULTRON Security PIN"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setFixedSize(380, 290)

        self.drag_position = QPoint()

        container = BlackBluePinGlassContainer(self)
        container.setFixedSize(380, 290)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(20, 16, 20, 18)
        layout.setSpacing(8)

        # Header Title
        header = QHBoxLayout()
        title = QLabel("🔑 CHANGE ULTRON SECURITY PIN")
        title.setStyleSheet("""
            QLabel {
                color: #00F0FF;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 11px;
                font-weight: 800;
                letter-spacing: 1px;
            }
        """)

        btn_close = QPushButton("✕")
        btn_close.setFixedSize(24, 24)
        btn_close.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 240, 255, 30);
                color: #00F0FF;
                border: 1px solid rgba(0, 240, 255, 80);
                border-radius: 12px;
                font-size: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(0, 240, 255, 90);
                color: #FFFFFF;
            }
        """)
        btn_close.clicked.connect(self.reject)

        header.addWidget(title)
        header.addStretch()
        header.addWidget(btn_close)

        self.curr_pin = QLineEdit()
        self.curr_pin.setEchoMode(QLineEdit.EchoMode.Password)
        self.curr_pin.setPlaceholderText("Current PIN...")
        self.curr_pin.setStyleSheet(self._input_style())

        self.new_pin = QLineEdit()
        self.new_pin.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_pin.setPlaceholderText("New 4-Digit PIN...")
        self.new_pin.setStyleSheet(self._input_style())

        self.conf_pin = QLineEdit()
        self.conf_pin.setEchoMode(QLineEdit.EchoMode.Password)
        self.conf_pin.setPlaceholderText("Confirm New PIN...")
        self.conf_pin.setStyleSheet(self._input_style())

        self.status_lbl = QLabel("")
        self.status_lbl.setStyleSheet("color: #FF3366; font-size: 10px; font-weight: bold;")

        btn_save = QPushButton("💾 SAVE NEW PIN")
        btn_save.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 240, 255, 30);
                color: #00F0FF;
                border: 1.5px solid #00F0FF;
                border-radius: 10px;
                padding: 7px 14px;
                font-family: 'Consolas';
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(0, 240, 255, 80);
                color: #FFFFFF;
            }
        """)
        btn_save.clicked.connect(self.save_pin_action)

        layout.addLayout(header)
        layout.addWidget(self.curr_pin)
        layout.addWidget(self.new_pin)
        layout.addWidget(self.conf_pin)
        layout.addWidget(self.status_lbl)
        layout.addWidget(btn_save)

    def _input_style(self):
        return """
            QLineEdit {
                background-color: rgba(0, 0, 0, 90);
                border: 1px solid rgba(0, 240, 255, 70);
                border-radius: 10px;
                color: #00F0FF;
                font-family: 'Consolas';
                font-size: 12px;
                font-weight: bold;
                padding: 6px 10px;
            }
        """

    def save_pin_action(self):
        c_pin = self.curr_pin.text().strip()
        n_pin = self.new_pin.text().strip()
        f_pin = self.conf_pin.text().strip()

        active_pin = get_ultron_pin()

        if c_pin != active_pin:
            self.status_lbl.setText("✕ Current PIN is incorrect!")
            speak_ultron("Current PIN is incorrect.")
            return

        if not n_pin or len(n_pin) < 4:
            self.status_lbl.setText("✕ New PIN must be at least 4 digits!")
            return

        if n_pin != f_pin:
            self.status_lbl.setText("✕ New PIN and Confirm PIN do not match!")
            return

        if save_ultron_pin(n_pin):
            self.status_lbl.setStyleSheet("color: #00FF66;")
            self.status_lbl.setText("✔ Security PIN updated successfully!")
            speak_ultron("Security PIN updated successfully, Boss.")
            self.accept()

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


class JarvisUltronPinDialog(QDialog):
    sig_pin_verified = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setFixedSize(400, 280)

        self.drag_position = QPoint()

        container = BlackBluePinGlassContainer(self)
        container.setFixedSize(400, 280)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(35)
        shadow.setColor(QColor(0, 240, 255, 190))
        shadow.setOffset(0, 0)
        container.setGraphicsEffect(shadow)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(22, 16, 22, 20)
        layout.setSpacing(10)

        header = QHBoxLayout()
        title = QLabel("🔐 ULTRON SECRET SECURITY LOCK")
        title.setStyleSheet("""
            QLabel {
                color: #00F0FF;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 12px;
                font-weight: 800;
                letter-spacing: 1.5px;
            }
        """)

        btn_close = QPushButton("✕")
        btn_close.setFixedSize(26, 26)
        btn_close.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 240, 255, 30);
                color: #00F0FF;
                border: 1px solid rgba(0, 240, 255, 80);
                border-radius: 13px;
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(0, 240, 255, 90);
                color: #FFFFFF;
            }
        """)
        btn_close.clicked.connect(self.reject)

        header.addWidget(title)
        header.addStretch()
        header.addWidget(btn_close)

        prompt_lbl = QLabel("Enter Secret Security PIN to Access ULTRON:")
        prompt_lbl.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 210);
                font-family: 'Consolas', 'Segoe UI';
                font-size: 11px;
            }
        """)

        self.pin_input = QLineEdit()
        self.pin_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.pin_input.setMaxLength(12)
        self.pin_input.setPlaceholderText("Enter PIN...")
        self.pin_input.setStyleSheet("""
            QLineEdit {
                background-color: rgba(0, 0, 0, 90);
                border: 1.5px solid rgba(0, 240, 255, 80);
                border-radius: 12px;
                color: #00F0FF;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 14px;
                font-weight: bold;
                letter-spacing: 4px;
                padding: 8px 14px;
                text-align: center;
            }
            QLineEdit:focus {
                border: 1.5px solid #00F0FF;
            }
        """)
        self.pin_input.returnPressed.connect(self.verify_pin)

        self.status_lbl = QLabel("")
        self.status_lbl.setStyleSheet("""
            QLabel {
                color: #FF3366;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 10px;
                font-weight: bold;
            }
        """)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        btn_unlock = QPushButton("🔓 UNLOCK ULTRON")
        btn_unlock.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 240, 255, 35);
                color: #FFFFFF;
                border: 1.5px solid #00F0FF;
                border-radius: 12px;
                padding: 8px 14px;
                font-family: 'Consolas';
                font-size: 11px;
                font-weight: 800;
            }
            QPushButton:hover {
                background-color: rgba(0, 240, 255, 85);
            }
        """)
        btn_unlock.clicked.connect(self.verify_pin)

        btn_change_pin = QPushButton("🔑 CHANGE PIN")
        btn_change_pin.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 15);
                color: #FFFFFF;
                border: 1px solid rgba(255, 255, 255, 40);
                border-radius: 12px;
                padding: 8px 14px;
                font-family: 'Consolas';
                font-size: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(0, 240, 255, 50);
                color: #00F0FF;
            }
        """)
        btn_change_pin.clicked.connect(self.open_change_pin_dialog)

        btn_row.addWidget(btn_unlock)
        btn_row.addWidget(btn_change_pin)

        layout.addLayout(header)
        layout.addWidget(prompt_lbl)
        layout.addWidget(self.pin_input)
        layout.addWidget(self.status_lbl)
        layout.addLayout(btn_row)

        speak_ultron("Please enter security PIN to access ULTRON, Boss.")

    def verify_pin(self):
        entered_pin = self.pin_input.text().strip()
        active_pin = get_ultron_pin()

        if entered_pin == active_pin:
            self.status_lbl.setStyleSheet("color: #00FF66;")
            self.status_lbl.setText("✔ ACCESS GRANTED! Unlocking ULTRON...")
            speak_ultron("Access granted. Welcome to ULTRON, Boss.")
            self.sig_pin_verified.emit()
            self.accept()
        else:
            self.pin_input.clear()
            self.status_lbl.setStyleSheet("color: #FF3366;")
            self.status_lbl.setText("✕ ACCESS DENIED! Incorrect Security PIN.")
            speak_ultron("Access denied. Incorrect security PIN.")

    def open_change_pin_dialog(self):
        dlg = JarvisUltronChangePinDialog(self)
        if self.parent():
            dlg.move(self.parent().x() + (self.parent().width() - dlg.width()) // 2,
                     self.parent().y() + (self.parent().height() - dlg.height()) // 2)
        else:
            dlg.move(self.x() + (self.width() - dlg.width()) // 2,
                     self.y() + (self.height() - dlg.height()) // 2)
        dlg.raise_()
        dlg.activateWindow()
        dlg.exec()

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
