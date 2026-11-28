"""
Circular Battery Level Gauge Widget for Iron Man Stark HUD (jague-AI)
Renders a sci-fi circular dial with a dynamic battery bar icon and live laptop battery percentage.
"""

import math
import psutil
from PySide6.QtCore import Qt, QTimer, QPointF, QRectF
from PySide6.QtGui import QPainter, QColor, QPen, QBrush, QFont
from PySide6.QtWidgets import QWidget


class BatteryDialWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(130, 130)
        self.angle = 0.0
        self.battery_pct = 80
        self.is_charging = False

        # Animation timer
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_dial)
        self.timer.start(50)

        # Refresh battery level every 5 seconds
        self.update_battery_level()
        self.bat_timer = QTimer(self)
        self.bat_timer.timeout.connect(self.update_battery_level)
        self.bat_timer.start(5000)

    def update_battery_level(self):
        try:
            bat = psutil.sensors_battery()
            if bat:
                self.battery_pct = int(bat.percent)
                self.is_charging = bool(bat.power_plugged)
        except Exception:
            pass
        self.update()

    def _update_dial(self):
        self.angle += 0.025
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        center = QPointF(self.width() / 2, self.height() / 2)
        radius = 56

        # -----------------------------
        # 1. Outer Sci-Fi Dial Ring
        # -----------------------------
        pen_ring = QPen(QColor(0, 240, 255, 160), 2)
        pen_ring.setDashPattern([8, 8])
        painter.setPen(pen_ring)

        painter.save()
        painter.translate(center)
        painter.rotate(math.degrees(self.angle))
        painter.drawEllipse(QPointF(0, 0), radius, radius)
        painter.restore()

        # Inner Dial Circle
        pen_inner = QPen(QColor(0, 255, 102, 110), 1)
        painter.setPen(pen_inner)
        painter.drawEllipse(center, radius - 10, radius - 10)

        # -----------------------------
        # 2. Battery Bar Icon Container
        # -----------------------------
        bat_w = 64
        bat_h = 28
        bat_x = center.x() - (bat_w / 2)
        bat_y = center.y() - (bat_h / 2) - 6

        # Battery Outer Border
        pen_bat = QPen(QColor(0, 240, 255, 220), 2)
        painter.setPen(pen_bat)
        painter.setBrush(QBrush(QColor(6, 14, 18, 180)))
        painter.drawRoundedRect(QRectF(bat_x, bat_y, bat_w, bat_h), 6, 6)

        # Battery Terminal Tip (Right Bump)
        tip_w = 4
        tip_h = 12
        tip_x = bat_x + bat_w + 1
        tip_y = bat_y + (bat_h - tip_h) / 2
        painter.fillRect(QRectF(tip_x, tip_y, tip_w, tip_h), QColor(0, 240, 255, 220))

        # -----------------------------
        # 3. Dynamic Filled Battery Level Progress
        # -----------------------------
        padding = 3
        fill_max_w = bat_w - (padding * 2)
        fill_h = bat_h - (padding * 2)
        fill_w = max(4, int(fill_max_w * (self.battery_pct / 100.0)))

        # Color changes based on battery level: Green (>40%), Gold (20-40%), Red (<20%)
        if self.battery_pct > 40:
            fill_color = QColor(0, 255, 102, 220)  # Cyber Green
        elif self.battery_pct > 20:
            fill_color = QColor(255, 215, 0, 230)  # Cyber Gold
        else:
            fill_color = QColor(255, 51, 102, 240)  # Red Alert

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(fill_color))
        painter.drawRoundedRect(QRectF(bat_x + padding, bat_y + padding, fill_w, fill_h), 4, 4)

        # -----------------------------
        # 4. Battery Percentage Text Inside Icon
        # -----------------------------
        painter.setFont(QFont("Consolas", 11, QFont.Weight.Bold))
        painter.setPen(QColor(255, 255, 255, 255))
        painter.drawText(QRectF(bat_x, bat_y, bat_w, bat_h), Qt.AlignmentFlag.AlignCenter, f"{self.battery_pct}%")

        # -----------------------------
        # 5. "BATTERY LEVEL" Label Text
        # -----------------------------
        painter.setFont(QFont("Consolas", 6, QFont.Weight.Bold))
        painter.setPen(QColor(0, 255, 102, 200))
        label_str = "BATTERY CHARGING" if self.is_charging else "BATTERY LEVEL"
        painter.drawText(int(center.x() - 45), int(center.y() + 18), 90, 14, Qt.AlignmentFlag.AlignCenter, label_str)
