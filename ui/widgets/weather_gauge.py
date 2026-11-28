"""
Top-Right Circular Weather & Atmospheric Gauge Widget for Iron Man Stark HUD
Renders real-time live local temperature in °C and atmospheric condition.
"""

import math
import threading
from PySide6.QtCore import Qt, QTimer, QPointF, Signal, Slot
from PySide6.QtGui import QPainter, QColor, QPen, QFont
from PySide6.QtWidgets import QWidget

from weather_fetcher import get_live_weather


class WeatherGaugeWidget(QWidget):
    sig_weather_updated = Signal(int, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(130, 130)
        self.angle = 0.0
        self.temp_c = 32
        self.condition = "HAZE"

        # Animation timer
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_gauge)
        self.timer.start(50)

        # Thread-safe weather signal connection
        self.sig_weather_updated.connect(self._on_weather_updated)

        # Fetch live weather asynchronously
        self.fetch_weather_async()

        # Refresh weather every 10 minutes (600,000 ms)
        self.weather_timer = QTimer(self)
        self.weather_timer.timeout.connect(self.fetch_weather_async)
        self.weather_timer.start(600000)

    def fetch_weather_async(self):
        def thread_target():
            data = get_live_weather()
            self.sig_weather_updated.emit(data["temp_c"], data["condition"])

        threading.Thread(target=thread_target, daemon=True).start()

    @Slot(int, str)
    def _on_weather_updated(self, temp: int, cond: str):
        self.temp_c = temp
        self.condition = cond
        self.update()

    def _update_gauge(self):
        self.angle -= 0.02
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        center = QPointF(self.width() / 2, self.height() / 2)
        radius = 56

        # Outer Sci-Fi Dial Ring
        pen_ring = QPen(QColor(0, 240, 255, 160), 2)
        pen_ring.setDashPattern([10, 6])
        painter.setPen(pen_ring)

        painter.save()
        painter.translate(center)
        painter.rotate(math.degrees(self.angle))
        painter.drawEllipse(QPointF(0, 0), radius, radius)
        painter.restore()

        # Inner Gauge Line
        pen_inner = QPen(QColor(0, 255, 102, 120), 1)
        painter.setPen(pen_inner)
        painter.drawEllipse(center, radius - 10, radius - 10)

        # Weather Condition Label Text
        painter.setFont(QFont("Consolas", 7, QFont.Weight.Bold))
        painter.setPen(QColor(0, 240, 255, 180))
        painter.drawText(int(center.x() - 40), int(center.y() - 20), 80, 14, Qt.AlignmentFlag.AlignCenter, self.condition)

        # Live Temperature Number
        painter.setFont(QFont("Consolas", 18, QFont.Weight.Bold))
        painter.setPen(QColor(255, 255, 255, 240))
        painter.drawText(int(center.x() - 40), int(center.y() - 8), 80, 24, Qt.AlignmentFlag.AlignCenter, f"{self.temp_c}°")

        # Subtitle
        painter.setFont(QFont("Consolas", 6, QFont.Weight.Normal))
        painter.setPen(QColor(0, 255, 102, 160))
        painter.drawText(int(center.x() - 45), int(center.y() + 18), 90, 12, Qt.AlignmentFlag.AlignCenter, "ATMOSPHERIC")
