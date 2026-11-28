"""
Iron Man Arc Reactor Central Core Widget for Jarvis AI
Renders glowing Arc Reactor core, pulse animations, and "FACIAL SCAN: VERIFYING BOSS..." holographic target reticle.
"""

import math
from PySide6.QtCore import Qt, QTimer, QPointF, QRectF
from PySide6.QtGui import QPainter, QRadialGradient, QColor, QPen, QBrush, QFont
from PySide6.QtWidgets import QWidget

from .theme import Theme


class AIOrb(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(190, 190)

        self.state = "idle"
        self.target_color = Theme.STATE_COLORS["idle"]
        self.current_color = QColor(self.target_color)

        self.angle = 0.0
        self.pulse = 0.0
        self.volume_level = 0.5

        # 60 FPS animation loop
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_animation)
        self.timer.start(16)

    def set_state(self, new_state: str):
        if new_state in Theme.STATE_COLORS:
            self.state = new_state
            self.target_color = Theme.STATE_COLORS[new_state]

    def update_animation(self):
        # Color Interpolation
        r = self.current_color.red() + (self.target_color.red() - self.current_color.red()) * 0.08
        g = self.current_color.green() + (self.target_color.green() - self.current_color.green()) * 0.08
        b = self.current_color.blue() + (self.target_color.blue() - self.current_color.blue()) * 0.08
        self.current_color = QColor(int(r), int(g), int(b))

        # Rotate speed
        if self.state == "thinking":
            self.angle += 0.09
        elif self.state in ["listening", "face_scan"]:
            self.angle += 0.06
        elif self.state == "speaking":
            self.angle += 0.07
        else:
            self.angle += 0.03

        self.pulse = math.sin(self.angle)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        center = QPointF(self.width() / 2, self.height() / 2)
        base_radius = 55

        # Scale pulse based on state
        if self.state == "listening":
            pulse_scale = 8 * math.sin(self.angle * 2.5) * self.volume_level
        elif self.state == "speaking":
            pulse_scale = 10 * abs(math.sin(self.angle * 3.5))
        elif self.state == "thinking":
            pulse_scale = 5 * math.sin(self.angle * 4)
        elif self.state == "face_scan":
            pulse_scale = 6 * math.sin(self.angle * 3)
        else:
            pulse_scale = 3 * self.pulse

        radius = base_radius + pulse_scale

        # -----------------------------
        # 1. Outer Arc Reactor Glow Ring
        # -----------------------------
        outer_grad = QRadialGradient(center, radius + 30)
        c_outer = QColor(self.current_color)
        c_outer.setAlpha(0)
        c_mid = QColor(self.current_color)
        c_mid.setAlpha(70)

        outer_grad.setColorAt(0.0, c_mid)
        outer_grad.setColorAt(0.7, c_mid)
        outer_grad.setColorAt(1.0, c_outer)

        painter.setBrush(QBrush(outer_grad))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(center, radius + 30, radius + 30)

        # -----------------------------
        # 2. Outer Rotating Metallic Ring
        # -----------------------------
        painter.setBrush(Qt.BrushStyle.NoBrush)
        pen_outer = QPen(QColor(self.current_color.red(), self.current_color.green(), self.current_color.blue(), 180), 2.5)
        pen_outer.setDashPattern([8, 10])
        painter.setPen(pen_outer)

        painter.save()
        painter.translate(center)
        painter.rotate(math.degrees(self.angle))
        painter.drawEllipse(QPointF(0, 0), radius + 14, radius + 14)
        painter.restore()

        # -----------------------------
        # 3. Facial Scan Target Overlay (When state == "face_scan")
        # -----------------------------
        if self.state == "face_scan":
            scan_pen = QPen(QColor(0, 255, 102, 230), 2)
            painter.setPen(scan_pen)

            # Target Reticle Crosshairs
            r_ext = radius + 22
            painter.drawLine(QPointF(center.x() - r_ext, center.y()), QPointF(center.x() - radius - 6, center.y()))
            painter.drawLine(QPointF(center.x() + radius + 6, center.y()), QPointF(center.x() + r_ext, center.y()))
            painter.drawLine(QPointF(center.x(), center.y() - r_ext), QPointF(center.x(), center.y() - radius - 6))
            painter.drawLine(QPointF(center.x(), center.y() + radius + 6), QPointF(center.x(), center.y() + r_ext))

            # Scanning Box Corners
            c_size = 14
            box_r = radius + 16
            painter.drawLine(center.x() - box_r, center.y() - box_r, center.x() - box_r + c_size, center.y() - box_r)
            painter.drawLine(center.x() - box_r, center.y() - box_r, center.x() - box_r, center.y() - box_r + c_size)

            painter.drawLine(center.x() + box_r, center.y() - box_r, center.x() + box_r - c_size, center.y() - box_r)
            painter.drawLine(center.x() + box_r, center.y() - box_r, center.x() + box_r, center.y() - box_r + c_size)

            painter.drawLine(center.x() - box_r, center.y() + box_r, center.x() - box_r + c_size, center.y() + box_r)
            painter.drawLine(center.x() - box_r, center.y() + box_r, center.x() - box_r, center.y() + box_r - c_size)

            painter.drawLine(center.x() + box_r, center.y() + box_r, center.x() + box_r - c_size, center.y() + box_r)
            painter.drawLine(center.x() + box_r, center.y() + box_r, center.x() + box_r, center.y() + box_r + c_size)

        # -----------------------------
        # 4. Arc Reactor Segmented Nodes
        # -----------------------------
        num_segments = 10
        painter.save()
        painter.translate(center)
        painter.rotate(math.degrees(-self.angle * 0.8))

        seg_pen = QPen(QColor(self.current_color.red(), self.current_color.green(), self.current_color.blue(), 210), 4)
        painter.setPen(seg_pen)

        for i in range(num_segments):
            angle_deg = (i * 360 / num_segments)
            rad = math.radians(angle_deg)
            x1 = (radius + 2) * math.cos(rad)
            y1 = (radius + 2) * math.sin(rad)
            x2 = (radius + 8) * math.cos(rad)
            y2 = (radius + 8) * math.sin(rad)
            painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))

        painter.restore()

        # -----------------------------
        # 5. Central Reactor Core Gradient
        # -----------------------------
        core_grad = QRadialGradient(center, radius)
        c_core = QColor(self.current_color)
        c_core.setAlpha(230)
        c_edge = QColor(self.current_color)
        c_edge.setAlpha(120)

        core_grad.setColorAt(0.0, QColor(255, 255, 255, 255))
        core_grad.setColorAt(0.4, c_core)
        core_grad.setColorAt(1.0, c_edge)

        painter.setBrush(QBrush(core_grad))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(center, radius, radius)

        # -----------------------------
        # 6. Inner Counter-Rotating Ring
        # -----------------------------
        pen_inner = QPen(QColor(255, 255, 255, 180), 1.5)
        pen_inner.setDashPattern([4, 6])
        painter.setPen(pen_inner)

        painter.save()
        painter.translate(center)
        painter.rotate(math.degrees(self.angle * 1.6))
        painter.drawEllipse(QPointF(0, 0), radius - 16, radius - 16)
        painter.restore()
