"""
Cyber Matrix 24K Gold Price Chart & Market Analyzer Window for Jarvis AI (jague-AI)
Displays interactive neon gold price trend graphs for 1 Day, 1 Month, 1 Year, 5 Years for 24K Tola & Gram prices,
alongside weekend market closure notifications and profit messages.
"""

import threading
from PySide6.QtCore import Qt, QPoint, QRectF, Signal, Slot
from PySide6.QtGui import QColor, QPainter, QPixmap, QPainterPath, QPen, QLinearGradient, QFont
from PySide6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QGraphicsDropShadowEffect
)

from gold_price import get_gold_price, format_gold_speech, fetch_gold_chart_history
from speak import speak


class GoldGraphCanvas(QWidget):
    """Custom High-Tech Neon Gold Price Chart Canvas Widget"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.points = []
        self.setMinimumHeight(240)

    def set_data(self, points):
        self.points = points
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = self.rect()

        # 1. Dark Glass Background
        painter.fillRect(rect, QColor(0, 0, 0, 90))

        # Border
        pen = QPen(QColor(255, 215, 0, 80), 1)
        painter.setPen(pen)
        painter.drawRoundedRect(rect.adjusted(1, 1, -1, -1), 10, 10)

        if not self.points or len(self.points) < 2:
            painter.setPen(QColor(255, 255, 255, 150))
            painter.setFont(QFont("Consolas", 11))
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, "⚡ Fetching Gold Market Data...")
            return

        prices = [p[1] for p in self.points]
        min_p = min(prices)
        max_p = max(prices)
        p_range = max_p - min_p if max_p != min_p else 1

        margin_left = 60
        margin_right = 20
        margin_top = 30
        margin_bottom = 40

        w = rect.width() - margin_left - margin_right
        h = rect.height() - margin_top - margin_bottom

        # 2. Draw Horizontal Grid Lines
        painter.setFont(QFont("Consolas", 9))
        grid_pen = QPen(QColor(255, 215, 0, 25), 1, Qt.PenStyle.DashLine)

        for i in range(4):
            val = min_p + (p_range * i / 3.0)
            y = rect.height() - margin_bottom - (i * h / 3.0)

            painter.setPen(grid_pen)
            painter.drawLine(margin_left, int(y), rect.width() - margin_right, int(y))

            painter.setPen(QColor(255, 215, 0, 160))
            painter.drawText(5, int(y) + 4, f"₹{int(val):,}")

        # 3. Calculate Canvas Points
        coords = []
        num_pts = len(self.points)
        for idx, (label, val) in enumerate(self.points):
            x = margin_left + (idx * w / (num_pts - 1))
            y = rect.height() - margin_bottom - (((val - min_p) / p_range) * h)
            coords.append((x, y))

        # 4. Fill Neon Gradient Under Curve
        grad_path = QPainterPath()
        grad_path.moveTo(coords[0][0], rect.height() - margin_bottom)
        for x, y in coords:
            grad_path.lineTo(x, y)
        grad_path.lineTo(coords[-1][0], rect.height() - margin_bottom)
        grad_path.closeSubpath()

        gradient = QLinearGradient(0, margin_top, 0, rect.height() - margin_bottom)
        gradient.setColorAt(0, QColor(255, 215, 0, 70))
        gradient.setColorAt(1, QColor(255, 215, 0, 0))

        painter.fillPath(grad_path, gradient)

        # 5. Draw Gold Line Trend Curve
        line_pen = QPen(QColor(255, 215, 0), 2.5)
        painter.setPen(line_pen)

        for i in range(len(coords) - 1):
            painter.drawLine(int(coords[i][0]), int(coords[i][1]),
                             int(coords[i+1][0]), int(coords[i+1][1]))

        # 6. Draw Highlight Dots & Date Labels
        label_step = max(1, num_pts // 5)
        for i, (x, y) in enumerate(coords):
            if i % label_step == 0 or i == num_pts - 1:
                # Dot
                painter.setBrush(QColor(255, 255, 255))
                painter.setPen(QPen(QColor(255, 215, 0), 2))
                painter.drawEllipse(QPoint(int(x), int(y)), 4, 4)

                # Date Label
                date_str = self.points[i][0]
                painter.setPen(QColor(255, 255, 255, 180))
                painter.drawText(int(x) - 20, rect.height() - 10, date_str)


class CyberGoldContainer(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), 20, 20)
        painter.setClipPath(path)

        painter.fillRect(self.rect(), QColor(14, 12, 6, 250))

        pen = QPen(QColor(255, 215, 0, 160), 2)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(QRectF(self.rect()).adjusted(1, 1, -1, -1), 20, 20)


class JarvisGoldDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setFixedSize(640, 530)

        self.drag_position = QPoint()
        self.current_period = "1mo"
        self.gold_data = {}

        # Container
        container = CyberGoldContainer(self)
        container.setFixedSize(640, 530)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(35)
        shadow.setColor(QColor(255, 215, 0, 170))
        shadow.setOffset(0, 0)
        container.setGraphicsEffect(shadow)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(22, 16, 22, 20)
        layout.setSpacing(10)

        # Header Title Bar
        header = QHBoxLayout()

        title = QLabel("💰 STARK FINANCIAL // 24K GOLD (TOLA & GRAM) ANALYZER")
        title.setStyleSheet("""
            QLabel {
                color: #FFD700;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 12px;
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

        # Price Summary Cards (Tola & Gram)
        summary_row = QHBoxLayout()
        summary_row.setSpacing(12)

        self.lbl_tola = QLabel("1 Tola (24K): Fetching...")
        self.lbl_tola.setStyleSheet("""
            QLabel {
                background-color: rgba(255, 215, 0, 20);
                color: #FFD700;
                border: 1px solid rgba(255, 215, 0, 70);
                border-radius: 10px;
                padding: 8px 12px;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 12px;
                font-weight: bold;
            }
        """)

        self.lbl_gram = QLabel("1 Gram (24K): Fetching...")
        self.lbl_gram.setStyleSheet("""
            QLabel {
                background-color: rgba(0, 240, 255, 20);
                color: #00F0FF;
                border: 1px solid rgba(0, 240, 255, 70);
                border-radius: 10px;
                padding: 8px 12px;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 12px;
                font-weight: bold;
            }
        """)

        summary_row.addWidget(self.lbl_tola)
        summary_row.addWidget(self.lbl_gram)

        # Market Status & Motivation Banner
        self.lbl_market_status = QLabel("")
        self.lbl_market_status.setWordWrap(True)
        self.lbl_market_status.setStyleSheet("""
            QLabel {
                color: #00FF66;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 11px;
                font-weight: bold;
                background-color: rgba(0, 255, 102, 15);
                border: 1px solid rgba(0, 255, 102, 50);
                border-radius: 8px;
                padding: 6px 10px;
            }
        """)

        # Range Selector Tabs (1D, 1M, 1Y, 5Y)
        tab_row = QHBoxLayout()
        tab_row.setSpacing(8)

        self.btn_1d = self._create_tab_btn("1 DAY", "1d")
        self.btn_1m = self._create_tab_btn("1 MONTH", "1mo")
        self.btn_1y = self._create_tab_btn("1 YEAR", "1y")
        self.btn_5y = self._create_tab_btn("5 YEARS", "5y")

        tab_row.addWidget(self.btn_1d)
        tab_row.addWidget(self.btn_1m)
        tab_row.addWidget(self.btn_1y)
        tab_row.addWidget(self.btn_5y)
        tab_row.addStretch()

        # Graph Canvas
        self.chart_canvas = GoldGraphCanvas(self)

        # Bottom Action Bar
        action_row = QHBoxLayout()

        self.btn_speak = QPushButton("🔊 SPEAK SUMMARY")
        self.btn_speak.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 215, 0, 25);
                color: #FFD700;
                border: 1.5px solid rgba(255, 215, 0, 90);
                border-radius: 12px;
                padding: 7px 16px;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(255, 215, 0, 60);
                color: #FFFFFF;
            }
        """)
        self.btn_speak.clicked.connect(self.speak_summary)

        action_row.addWidget(self.btn_speak)
        action_row.addStretch()

        layout.addLayout(header)
        layout.addLayout(summary_row)
        layout.addWidget(self.lbl_market_status)
        layout.addLayout(tab_row)
        layout.addWidget(self.chart_canvas)
        layout.addLayout(action_row)

        self.load_live_gold_data()
        self.load_chart_period("1mo")

    def _create_tab_btn(self, text, period_key):
        btn = QPushButton(text)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setFixedWidth(90)
        btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 15);
                color: #FFFFFF;
                border: 1px solid rgba(255, 255, 255, 40);
                border-radius: 8px;
                padding: 5px 10px;
                font-family: 'Consolas';
                font-size: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(255, 215, 0, 60);
                color: #FFFFFF;
            }
        """)
        btn.clicked.connect(lambda: self.load_chart_period(period_key))
        return btn

    def load_live_gold_data(self):
        def fetch_thread():
            self.gold_data = get_gold_price()
            inr_tola = self.gold_data.get("inr_per_tola", 0)
            inr_gram = self.gold_data.get("inr_per_gram", 0)
            is_weekend = self.gold_data.get("is_weekend", False)

            self.lbl_tola.setText(f"1 Tola (24K): ₹{inr_tola:,}")
            self.lbl_gram.setText(f"1 Gram (24K): ₹{inr_gram:,}")

            if is_weekend:
                self.lbl_market_status.setText(
                    "🔒 MARKET STATUS: CLOSED (WEEKEND)\n"
                    "► Current Price: ₹" + f"{inr_tola:,}" + " / Tola (₹" + f"{inr_gram:,}" + " / Gram)\n"
                    "► Market opens on Monday. Don't worry Boss, this Monday you will be more profitable than last week! 📈"
                )
            else:
                self.lbl_market_status.setText("🟢 MARKET STATUS: OPEN & LIVE")

        threading.Thread(target=fetch_thread, daemon=True).start()

    def load_chart_period(self, period_key):
        self.current_period = period_key

        def chart_thread():
            points = fetch_gold_chart_history(period_key)
            self.chart_canvas.set_data(points)

        threading.Thread(target=chart_thread, daemon=True).start()

    def speak_summary(self):
        def voice_thread():
            msg = format_gold_speech(self.gold_data if self.gold_data else get_gold_price())
            speak(msg)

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
