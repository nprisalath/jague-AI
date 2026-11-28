"""
Storage Dial Widget for Jarvis AI HUD Header
Displays live C: Drive storage (GB Free) and opens JarvisStorageDialog on click.
"""

import shutil
import threading
from PySide6.QtCore import Qt, Signal, QRectF
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel


class StorageDialWidget(QWidget):
    clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(140, 60)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(2)

        self.lbl_title = QLabel("💾 DRIVE C: STORAGE")
        self.lbl_title.setStyleSheet("color: #00F0FF; font-family: 'Consolas'; font-size: 10px; font-weight: bold;")
        self.lbl_title.setAlignment(Qt.AlignCenter)

        self.lbl_value = QLabel("Scanning...")
        self.lbl_value.setStyleSheet("color: #00FF66; font-family: 'Consolas'; font-size: 11px; font-weight: bold;")
        self.lbl_value.setAlignment(Qt.AlignCenter)

        layout.addWidget(self.lbl_title)
        layout.addWidget(self.lbl_value)

        self.update_storage_display()

    def update_storage_display(self):
        def fetch():
            try:
                total, used, free = shutil.disk_usage("C:\\")
                free_gb = round(free / (1024 ** 3), 1)
                text = f"{free_gb} GB FREE"
            except Exception:
                text = "C: READY"
            self.lbl_value.setText(text)

        threading.Thread(target=fetch, daemon=True).start()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), 14, 14)
        painter.setClipPath(path)

        painter.fillRect(self.rect(), QColor(5, 20, 15, 190))

        pen = QPen(QColor(0, 240, 255, 130), 1.5)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(QRectF(self.rect()).adjusted(1, 1, -1, -1), 14, 14)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
