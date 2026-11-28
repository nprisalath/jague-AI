"""
System Monitor Widget for Jarvis UI
Displays live CPU usage, RAM usage, and Battery level.
"""

import sys
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QProgressBar
from .theme import Theme

try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False


class SystemMonitorWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 4, 0, 4)
        layout.setSpacing(10)

        # CPU Item
        self.cpu_label = QLabel("CPU 0%")
        self.cpu_label.setStyleSheet("color: #00F0FF; font-size: 10px; font-weight: 600; font-family: 'Segoe UI';")
        self.cpu_bar = self._create_mini_bar()

        cpu_box = QVBoxLayout()
        cpu_box.setSpacing(2)
        cpu_box.addWidget(self.cpu_label)
        cpu_box.addWidget(self.cpu_bar)

        # RAM Item
        self.ram_label = QLabel("RAM 0%")
        self.ram_label.setStyleSheet("color: #9D4EDD; font-size: 10px; font-weight: 600; font-family: 'Segoe UI';")
        self.ram_bar = self._create_mini_bar()

        ram_box = QVBoxLayout()
        ram_box.setSpacing(2)
        ram_box.addWidget(self.ram_label)
        ram_box.addWidget(self.ram_bar)

        # Battery Item
        self.bat_label = QLabel("BAT --%")
        self.bat_label.setStyleSheet("color: #00E676; font-size: 10px; font-weight: 600; font-family: 'Segoe UI';")
        self.bat_bar = self._create_mini_bar()

        bat_box = QVBoxLayout()
        bat_box.setSpacing(2)
        bat_box.addWidget(self.bat_label)
        bat_box.addWidget(self.bat_bar)

        layout.addLayout(cpu_box)
        layout.addLayout(ram_box)
        layout.addLayout(bat_box)

        # Timer to update stats every 2 seconds
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_stats)
        self.timer.start(2000)
        self.update_stats()

    def _create_mini_bar(self):
        bar = QProgressBar()
        bar.setFixedHeight(4)
        bar.setTextVisible(False)
        bar.setStyleSheet("""
            QProgressBar {
                background-color: rgba(255, 255, 255, 15);
                border-radius: 2px;
                border: none;
            }
            QProgressBar::chunk {
                background-color: #00F0FF;
                border-radius: 2px;
            }
        """)
        return bar

    def update_stats(self):
        if HAS_PSUTIL:
            try:
                cpu = int(psutil.cpu_percent())
                ram = int(psutil.virtual_memory().percent)
                battery = psutil.sensors_battery()

                self.cpu_label.setText(f"CPU {cpu}%")
                self.cpu_bar.setValue(cpu)

                self.ram_label.setText(f"RAM {ram}%")
                self.ram_bar.setValue(ram)

                if battery:
                    bat_pct = int(battery.percent)
                    self.bat_label.setText(f"BAT {bat_pct}%")
                    self.bat_bar.setValue(bat_pct)
                else:
                    self.bat_label.setText("PWR AC")
                    self.bat_bar.setValue(100)
            except Exception:
                pass
        else:
            self.cpu_label.setText("CPU --%")
            self.ram_label.setText("RAM --%")
            self.bat_label.setText("BAT --%")
