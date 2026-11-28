"""
Bottom-Right Command Notes & Activity Log Widget for Iron Man Stark HUD
"""

from PySide6.QtCore import Qt, Slot
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QListWidget, QListWidgetItem


class CommandBoxWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(120)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        header = QLabel("[ NOTES / ACTIVITY LOG ]")
        header.setStyleSheet("""
            QLabel {
                color: #00F0FF;
                font-family: 'Consolas';
                font-size: 10px;
                font-weight: 800;
                letter-spacing: 1px;
            }
        """)

        self.list_widget = QListWidget(self)
        self.list_widget.setStyleSheet("""
            QListWidget {
                background-color: rgba(6, 14, 18, 90);
                border: 1px solid rgba(0, 240, 255, 60);
                border-radius: 10px;
                color: rgba(0, 255, 102, 230);
                font-size: 10px;
                font-family: 'Consolas', 'Segoe UI';
                padding: 4px;
            }
            QListWidget::item {
                padding: 2px 4px;
            }
        """)

        layout.addWidget(header)
        layout.addWidget(self.list_widget)

    @Slot(str)
    def add_log(self, text: str):
        item = QListWidgetItem(f"► {text}")
        self.list_widget.addItem(item)
        self.list_widget.scrollToItem(item)
