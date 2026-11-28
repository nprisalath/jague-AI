"""
Matrix Cyber Equalizer Waveform Visualizer
Neon Green audio frequency bars.
"""

import math
import random
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPainter, QColor, QBrush
from PySide6.QtWidgets import QWidget

from .theme import Theme


class WaveformVisualizer(QWidget):
    def __init__(self, num_bars=22, parent=None):
        super().__init__(parent)
        self.num_bars = num_bars
        self.setFixedHeight(40)

        self.is_active = False
        self.bar_heights = [5.0] * num_bars
        self.phase = 0.0

        # Animation loop
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate)
        self.timer.start(30)

    def set_active(self, active: bool):
        self.is_active = active

    def animate(self):
        self.phase += 0.15
        for i in range(self.num_bars):
            if self.is_active:
                val = math.sin(self.phase + i * 0.4) * 14 + math.cos(self.phase * 1.5 + i) * 7 + 20
                self.bar_heights[i] = max(4.0, min(36.0, val + random.uniform(-3, 3)))
            else:
                self.bar_heights[i] = max(3.0, self.bar_heights[i] * 0.85)

        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        width = self.width()
        height = self.height()
        spacing = 4
        total_spacing = spacing * (self.num_bars - 1)
        bar_width = max(3, (width - total_spacing) // self.num_bars)

        color = Theme.GREEN_MATRIX if self.is_active else QColor(0, 255, 102, 60)
        painter.setBrush(QBrush(color))
        painter.setPen(Qt.PenStyle.NoPen)

        start_x = (width - (bar_width * self.num_bars + total_spacing)) // 2

        for i in range(self.num_bars):
            h = self.bar_heights[i]
            x = start_x + i * (bar_width + spacing)
            y = (height - h) / 2
            painter.drawRoundedRect(int(x), int(y), int(bar_width), int(h), 2, 2)
