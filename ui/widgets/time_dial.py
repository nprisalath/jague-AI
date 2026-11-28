"""
Top-Left Circular Date & Time Dial Widget for Iron Man Stark HUD
Renders a sci-fi circular gauge with month, day, and live clock.
"""

import datetime
import math
from PySide6.QtCore import Qt, QTimer, QPointF
from PySide6.QtGui import QPainter, QColor, QPen, QFont
from PySide6.QtWidgets import QWidget


class TimeDialWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(130, 130)
        self.angle = 0.0

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_dial)
        self.timer.start(50)

    def _update_dial(self):
        self.angle += 0.02
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        center = QPointF(self.width() / 2, self.height() / 2)
        radius = 56

        # Outer Sci-Fi Dial Ring
        pen_ring = QPen(QColor(0, 240, 255, 160), 2)
        pen_ring.setDashPattern([6, 8])
        painter.setPen(pen_ring)

        painter.save()
        painter.translate(center)
        painter.rotate(math.degrees(self.angle))
        painter.drawEllipse(QPointF(0, 0), radius, radius)
        painter.restore()

        # Inner Dial Ring
        pen_inner = QPen(QColor(0, 240, 255, 100), 1)
        painter.setPen(pen_inner)
        painter.drawEllipse(center, radius - 10, radius - 10)

        # Date & Time Text
        now = datetime.datetime.now()
        month_str = now.strftime("%B").upper()[:4]
        day_str = now.strftime("%d")
        time_str = now.strftime("%I:%M:%S")
        am_pm = now.strftime("%p")

        painter.setFont(QFont("Consolas", 8, QFont.Weight.Bold))
        painter.setPen(QColor(0, 240, 255, 200))

        # Month & Day
        painter.drawText(int(center.x() - 35), int(center.y() - 16), 70, 16, Qt.AlignmentFlag.AlignCenter, f"{month_str} {day_str}")

        # Large Time
        painter.setFont(QFont("Consolas", 11, QFont.Weight.Bold))
        painter.setPen(QColor(255, 255, 255, 240))
        painter.drawText(int(center.x() - 45), int(center.y() - 2), 90, 20, Qt.AlignmentFlag.AlignCenter, time_str)

        # AM / PM
        painter.setFont(QFont("Consolas", 7, QFont.Weight.Normal))
        painter.setPen(QColor(0, 240, 255, 180))
        painter.drawText(int(center.x() - 35), int(center.y() + 16), 70, 14, Qt.AlignmentFlag.AlignCenter, am_pm)
