"""
Stark HUD Connected Node App Launcher Widget for Jarvis AI
Renders cyan node branch lines connecting the Arc Reactor Core to interactive app launcher buttons.
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel
from launcher import open_app
import webbrowser


class NodeLauncherWidget(QWidget):
    app_clicked = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        # Left Branch Apps
        left_box = QVBoxLayout()
        left_box.setSpacing(6)
        left_box.setAlignment(Qt.AlignmentFlag.AlignRight)

        left_apps = ["Images", "Documents", "Downloads", "Photoshop", "Word", "Excel"]
        for app in left_apps:
            btn = self._create_node_button(f"●─ {app}", app)
            left_box.addWidget(btn)

        # Right Branch Apps
        right_box = QVBoxLayout()
        right_box.setSpacing(6)
        right_box.setAlignment(Qt.AlignmentFlag.AlignLeft)

        right_apps = ["YouTube", "Google", "Music", "Twitter", "Facebook", "VLC"]
        for app in right_apps:
            btn = self._create_node_button(f"{app} ─●", app)
            right_box.addWidget(btn)

        layout.addLayout(left_box)
        layout.addStretch()
        layout.addLayout(right_box)

    def _create_node_button(self, label: str, app_name: str):
        btn = QPushButton(label)
        btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 240, 255, 12);
                color: #00F0FF;
                border: 1px solid rgba(0, 240, 255, 50);
                border-radius: 8px;
                padding: 4px 10px;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 10px;
                font-weight: bold;
                text-align: center;
            }
            QPushButton:hover {
                background-color: rgba(0, 240, 255, 50);
                color: #FFFFFF;
                border: 1px solid #00F0FF;
            }
            QPushButton:pressed {
                background-color: rgba(0, 240, 255, 90);
            }
        """)
        btn.clicked.connect(lambda: self._on_click(app_name))
        return btn

    def _on_click(self, app_name: str):
        print(f"Node Clicked: {app_name}")
        self.app_clicked.emit(app_name)

        target = app_name.lower()
        if target == "youtube":
            webbrowser.open("https://www.youtube.com")
        elif target == "google":
            webbrowser.open("https://www.google.com")
        elif target == "twitter":
            webbrowser.open("https://www.x.com")
        elif target == "facebook":
            webbrowser.open("https://www.facebook.com")
        else:
            open_app(target)
