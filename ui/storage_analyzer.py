"""
Cyber Matrix Storage Disk Analyzer Window for Jarvis AI (jague-AI)
Displays breakdown chart of Videos, Photos, Downloads, Apps, and System space with a Junk Cleaner button.
"""

import threading
from PySide6.QtCore import Qt, QPoint, QRectF, Signal, Slot
from PySide6.QtGui import QColor, QPainter, QPixmap, QPainterPath, QPen, QFont
from PySide6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QProgressBar, QGraphicsDropShadowEffect
)

from storage_scanner import get_storage_breakdown, clean_temp_junk
from speak import speak


class CyberStorageContainer(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("StorageContainer")

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), 20, 20)
        painter.setClipPath(path)

        painter.fillRect(self.rect(), QColor(8, 18, 14, 250))

        pen = QPen(QColor(0, 240, 255, 140), 2)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(QRectF(self.rect()).adjusted(1, 1, -1, -1), 20, 20)


class JarvisStorageDialog(QDialog):
    sig_data_loaded = Signal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setFixedSize(540, 480)

        self.drag_position = QPoint()

        # Container
        container = CyberStorageContainer(self)
        container.setFixedSize(540, 480)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(35)
        shadow.setColor(QColor(0, 240, 255, 170))
        shadow.setOffset(0, 0)
        container.setGraphicsEffect(shadow)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(22, 16, 22, 20)
        layout.setSpacing(10)

        # Header Title Bar
        header = QHBoxLayout()

        title = QLabel("💾 STORAGE DISK ANALYZER // MATRIX HUD")
        title.setStyleSheet("""
            QLabel {
                color: #00F0FF;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 13px;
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

        # Storage Summary Box
        self.summary_label = QLabel("Scanning drive C: storage breakdown...")
        self.summary_label.setStyleSheet("""
            QLabel {
                color: #00FF66;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 11px;
                font-weight: bold;
                background-color: rgba(0, 255, 102, 15);
                border: 1px solid rgba(0, 255, 102, 40);
                border-radius: 8px;
                padding: 6px 12px;
            }
        """)

        # Main Progress Bar
        self.main_bar = QProgressBar()
        self.main_bar.setRange(0, 100)
        self.main_bar.setValue(0)
        self.main_bar.setFixedHeight(18)
        self.main_bar.setStyleSheet("""
            QProgressBar {
                background-color: rgba(0, 0, 0, 80);
                border: 1px solid rgba(0, 240, 255, 60);
                border-radius: 9px;
                text-align: center;
                color: #FFFFFF;
                font-family: 'Consolas';
                font-size: 10px;
                font-weight: bold;
            }
            QProgressBar::chunk {
                background-color: #00F0FF;
                border-radius: 8px;
            }
        """)

        # Category Breakdown Layout
        self.cat_box = QVBoxLayout()
        self.cat_box.setSpacing(6)

        # Action Buttons (Clean Junk, Refresh)
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.btn_clean = QPushButton("🧹 CLEAN JUNK CACHE")
        self.btn_clean.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 255, 102, 25);
                color: #00FF66;
                border: 1.5px solid rgba(0, 255, 102, 90);
                border-radius: 12px;
                padding: 8px 16px;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 11px;
                font-weight: 800;
            }
            QPushButton:hover {
                background-color: rgba(0, 255, 102, 60);
                color: #FFFFFF;
                border: 1.5px solid #00FF66;
            }
        """)
        self.btn_clean.clicked.connect(self.clean_junk)

        self.btn_refresh = QPushButton("🔄 REFRESH SCAN")
        self.btn_refresh.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 15);
                color: #FFFFFF;
                border: 1px solid rgba(255, 255, 255, 40);
                border-radius: 12px;
                padding: 8px 14px;
                font-family: 'Consolas';
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: rgba(0, 240, 255, 40);
                color: #00F0FF;
            }
        """)
        self.btn_refresh.clicked.connect(self.load_storage_data)

        btn_row.addWidget(self.btn_clean)
        btn_row.addStretch()
        btn_row.addWidget(self.btn_refresh)

        layout.addLayout(header)
        layout.addWidget(self.summary_label)
        layout.addWidget(self.main_bar)
        layout.addLayout(self.cat_box)
        layout.addLayout(btn_row)

        self.sig_data_loaded.connect(self._on_data_loaded)
        self.load_storage_data()

    def load_storage_data(self):
        def scan_thread():
            data = get_storage_breakdown()
            self.sig_data_loaded.emit(data)

        threading.Thread(target=scan_thread, daemon=True).start()

    @Slot(dict)
    def _on_data_loaded(self, data: dict):
        free_gb = data["free_gb"]
        total_gb = data["total_gb"]
        used_gb = data["used_gb"]
        pct = data["percent_used"]

        self.summary_label.setText(f"Drive C: {free_gb} GB Free out of {total_gb} GB ({pct}% Used)")
        self.main_bar.setValue(pct)

        # Clear old category widgets
        while self.cat_box.count():
            child = self.cat_box.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        categories = data.get("categories", {})
        colors = ["#00FF66", "#00F0FF", "#FFD700", "#9D4EDD", "#FF3366", "#3A86FF"]

        for idx, (cat_name, size_gb) in enumerate(categories.items()):
            row = QHBoxLayout()
            row.setContentsMargins(0, 0, 0, 0)

            lbl = QLabel(f"{cat_name}: {size_gb} GB")
            lbl.setFixedWidth(190)
            lbl.setStyleSheet("color: rgba(255, 255, 255, 220); font-family: 'Consolas'; font-size: 11px;")

            bar = QProgressBar()
            bar.setRange(0, int(total_gb))
            bar.setValue(int(size_gb))
            bar.setFixedHeight(12)

            bar_color = colors[idx % len(colors)]
            bar.setStyleSheet(f"""
                QProgressBar {{
                    background-color: rgba(0, 0, 0, 60);
                    border: 1px solid rgba(255, 255, 255, 20);
                    border-radius: 6px;
                    text-align: right;
                }}
                QProgressBar::chunk {{
                    background-color: {bar_color};
                    border-radius: 5px;
                }}
            """)

            row.addWidget(lbl)
            row.addWidget(bar)

            container_widget = QWidget()
            container_widget.setLayout(row)
            self.cat_box.addWidget(container_widget)

    def clean_junk(self):
        def clean_thread():
            freed_mb = clean_temp_junk()
            msg = f"Boss, I cleaned temporary cache files and freed {freed_mb} megabytes of storage."
            speak(msg)
            self.load_storage_data()

        threading.Thread(target=clean_thread, daemon=True).start()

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
