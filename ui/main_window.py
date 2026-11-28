"""
Iron Man Stark HUD Master Dashboard Window for Jarvis AI
Full Screen / Maximized Layout preserving exact feature widget sizes and positions.
Integrates Central Arc Reactor Core in Center Bottom, Circular Battery Level Gauge, Storage Disk Analyzer,
F.R.I.D.A.Y. Standalone PIN-Protected Full-Screen Red Cyber Skull Dashboard, Ollama AI Chatbot, Personal Music Playlist,
J.A.R.V.I.S. System Tasks & Capabilities, 24K Gold Price & Chart Analyzer, News Reader Dialog, Secret File Vault,
Circular Sci-Fi Dials, System Monitors, Audio Waveform, and Activity Log.
"""

import os
import datetime
import threading
from PySide6.QtCore import Qt, QPoint, QTimer, Signal, Slot, QRectF
from PySide6.QtGui import QMouseEvent, QColor, QPainter, QPixmap, QPainterPath, QPen
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QGraphicsDropShadowEffect
)

from .theme import Theme
from .orb import AIOrb
from .waveform import WaveformVisualizer
from .status import StatusWidget
from .system_monitor import SystemMonitorWidget
from .widgets.time_dial import TimeDialWidget
from .widgets.weather_gauge import WeatherGaugeWidget
from .widgets.battery_dial import BatteryDialWidget
from .widgets.storage_dial import StorageDialWidget
from .widgets.command_box import CommandBoxWidget
from .news_page import JarvisNewsDialog
from .vault import JarvisVaultDialog
from .storage_analyzer import JarvisStorageDialog
from .ai_chat_dialog import JarvisAIChatDialog
from .playlist_dialog import JarvisPlaylistDialog
from .tasks_dialog import JarvisTasksDialog
from .gold_chart_dialog import JarvisGoldDialog
from .friday_dashboard import JarvisFridayDashboard
from .friday_pin_dialog import JarvisFridayPinDialog
from gold_price import get_gold_price, format_gold_speech
from speak import speak


class CyberGlassWidget(QWidget):
    """Container Widget painting the Cyber Skull Matrix background with dark glass tint"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("CentralWidget")

        bg_path = os.path.join(os.path.dirname(__file__), "assets", "images", "cyber_skull_bg.jpg")
        if os.path.exists(bg_path):
            self.bg_pixmap = QPixmap(bg_path)
        else:
            self.bg_pixmap = None

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        path = QPainterPath()
        path.addRect(QRectF(self.rect()))
        painter.setClipPath(path)

        # 1. Render Cyber Skull Artwork
        if self.bg_pixmap and not self.bg_pixmap.isNull():
            scaled = self.bg_pixmap.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation
            )
            crop_x = (scaled.width() - self.width()) // 2
            crop_y = (scaled.height() - self.height()) // 2
            painter.drawPixmap(0, 0, scaled, crop_x, crop_y, self.width(), self.height())

        # 2. Dark Glass Overlay (Alpha 20 for crystal clear logo visibility)
        painter.fillRect(self.rect(), QColor(2, 6, 12, 20))

        # 3. Outer Stark Cyan Border
        pen = QPen(QColor(0, 240, 255, 140), 2)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(QRectF(self.rect()).adjusted(1, 1, -1, -1))


class JarvisMainWindow(QMainWindow):
    signal_set_state = Signal(str, str)     # (state_name, sub_text)
    signal_set_waveform = Signal(bool)     # (is_active)
    signal_set_mouse = Signal(bool)        # (is_mouse_active)
    signal_user_said = Signal(str)         # (recognized_text)
    signal_open_friday = Signal()          # Signal to launch Friday GUI safely

    def __init__(self):
        super().__init__()

        # Frameless, Fullscreen / Maximized Setup
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.Window
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        self.drag_position = QPoint()
        self.news_dialog = None
        self.vault_dialog = None
        self.storage_dialog = None
        self.ai_dialog = None
        self.playlist_dialog = None
        self.tasks_dialog = None
        self.gold_dialog = None
        self.friday_dialog = None

        # Central Container Widget
        self.central_widget = CyberGlassWidget(self)
        self.setCentralWidget(self.central_widget)

        # Outer Stark Cyan Drop Shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(35)
        shadow.setColor(QColor(0, 240, 255, 170))
        shadow.setOffset(0, 0)
        self.central_widget.setGraphicsEffect(shadow)

        main_layout = QVBoxLayout(self.central_widget)
        main_layout.setContentsMargins(24, 20, 24, 24)
        main_layout.setSpacing(14)

        # -------------------------------------------------------------
        # 1. TOP TITLE HEADER BAR (Dials on Left, Title Center, Weather & Controls Right)
        # -------------------------------------------------------------
        top_row = QHBoxLayout()
        top_row.setContentsMargins(0, 0, 0, 0)
        top_row.setSpacing(12)

        self.time_dial = TimeDialWidget(self)
        self.battery_dial = BatteryDialWidget(self)
        self.storage_dial = StorageDialWidget(self)
        self.storage_dial.clicked.connect(self.open_storage_page)

        # Header Title
        title_box = QVBoxLayout()
        title_box.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title_label = QLabel("⚡ STARK DISPLAY SYSTEM // JARVIS HUD v2.0")
        title_label.setStyleSheet("""
            QLabel {
                color: #00F0FF;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 15px;
                font-weight: 800;
                letter-spacing: 3px;
            }
        """)
        title_box.addWidget(title_label)

        # Right Header: Weather Gauge + Window Controls
        right_header = QHBoxLayout()
        right_header.setSpacing(10)

        self.weather_gauge = WeatherGaugeWidget(self)

        win_controls = QVBoxLayout()
        win_controls.setSpacing(4)
        win_controls.setAlignment(Qt.AlignmentFlag.AlignTop)

        btn_min = QPushButton("─")
        btn_min.setFixedSize(28, 28)
        btn_min.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 240, 255, 18);
                color: #00F0FF;
                border: 1px solid rgba(0, 240, 255, 60);
                border-radius: 14px;
                font-size: 11px;
                font-weight: bold;
                font-family: 'Consolas';
            }
            QPushButton:hover {
                background-color: rgba(0, 240, 255, 60);
                color: #FFFFFF;
            }
        """)
        btn_min.clicked.connect(self.showMinimized)

        btn_close = QPushButton("✕")
        btn_close.setFixedSize(28, 28)
        btn_close.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 51, 102, 30);
                color: #FF3366;
                border: 1px solid rgba(255, 51, 102, 80);
                border-radius: 14px;
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(255, 51, 102, 100);
                color: #FFFFFF;
            }
        """)
        btn_close.clicked.connect(self.close)

        win_controls.addWidget(btn_min)
        win_controls.addWidget(btn_close)

        right_header.addWidget(self.weather_gauge)
        right_header.addLayout(win_controls)

        top_row.addWidget(self.time_dial)
        top_row.addWidget(self.battery_dial)
        top_row.addWidget(self.storage_dial)
        top_row.addStretch()
        top_row.addLayout(title_box)
        top_row.addStretch()
        top_row.addLayout(right_header)

        # -------------------------------------------------------------
        # 2. MIDDLE SECTION: Clean View + Clean Feature Stack on Right
        # -------------------------------------------------------------
        mid_row = QHBoxLayout()
        mid_row.setContentsMargins(10, 0, 10, 0)

        # Right-side Clean Vertical Feature Stack
        right_panel = QVBoxLayout()
        right_panel.setSpacing(8)
        right_panel.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignRight)

        btn_friday = QPushButton("👩‍💻 F.R.I.D.A.Y. SYSTEM")
        btn_friday.setToolTip("Unlock Secret Full-Screen Red Cyber Skull F.R.I.D.A.Y. Dashboard")
        btn_friday.setFixedWidth(160)
        btn_friday.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 0, 51, 25);
                color: #FF0033;
                border: 1.5px solid rgba(255, 0, 51, 85);
                border-radius: 10px;
                padding: 8px 14px;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 11px;
                font-weight: bold;
                text-align: left;
            }
            QPushButton:hover {
                background-color: rgba(255, 0, 51, 70);
                color: #FFFFFF;
            }
        """)
        btn_friday.clicked.connect(self.open_friday_page)

        btn_gold = QPushButton("💰 GOLD PRICE")
        btn_gold.setToolTip("Check Live 24K Gold Prices & Trend Graphs (INR ₹ & USD $)")
        btn_gold.setFixedWidth(160)
        btn_gold.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 215, 0, 20);
                color: #FFD700;
                border: 1.5px solid rgba(255, 215, 0, 75);
                border-radius: 10px;
                padding: 8px 14px;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 11px;
                font-weight: bold;
                text-align: left;
            }
            QPushButton:hover {
                background-color: rgba(255, 215, 0, 60);
                color: #FFFFFF;
            }
        """)
        btn_gold.clicked.connect(self.open_gold_page)

        btn_vault = QPushButton("🔐 SECRET VAULT")
        btn_vault.setToolTip("Open Secret File Vault")
        btn_vault.setFixedWidth(160)
        btn_vault.setStyleSheet("""
            QPushButton {
                background-color: rgba(157, 78, 221, 20);
                color: #9D4EDD;
                border: 1.5px solid rgba(157, 78, 221, 75);
                border-radius: 10px;
                padding: 8px 14px;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 11px;
                font-weight: bold;
                text-align: left;
            }
            QPushButton:hover {
                background-color: rgba(157, 78, 221, 60);
                color: #FFFFFF;
            }
        """)
        btn_vault.clicked.connect(self.open_vault_page)

        btn_storage = QPushButton("💾 DISK ANALYZER")
        btn_storage.setToolTip("Open Interactive Storage Disk Analyzer")
        btn_storage.setFixedWidth(160)
        btn_storage.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 240, 255, 20);
                color: #00F0FF;
                border: 1.5px solid rgba(0, 240, 255, 75);
                border-radius: 10px;
                padding: 8px 14px;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 11px;
                font-weight: bold;
                text-align: left;
            }
            QPushButton:hover {
                background-color: rgba(0, 240, 255, 60);
                color: #FFFFFF;
            }
        """)
        btn_storage.clicked.connect(self.open_storage_page)

        btn_playlist = QPushButton("🎵 MY PLAYLIST")
        btn_playlist.setToolTip("Manage & Play Personal Songs Playlist")
        btn_playlist.setFixedWidth(160)
        btn_playlist.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 105, 180, 20);
                color: #FF69B4;
                border: 1.5px solid rgba(255, 105, 180, 75);
                border-radius: 10px;
                padding: 8px 14px;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 11px;
                font-weight: bold;
                text-align: left;
            }
            QPushButton:hover {
                background-color: rgba(255, 105, 180, 60);
                color: #FFFFFF;
            }
        """)
        btn_playlist.clicked.connect(self.open_playlist_page)

        btn_news = QPushButton("📰 TODAY NEWS")
        btn_news.setToolTip("Open Daily Top 10 News Reader")
        btn_news.setFixedWidth(160)
        btn_news.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 255, 102, 25);
                color: #00FF66;
                border: 1.5px solid rgba(0, 255, 102, 85);
                border-radius: 10px;
                padding: 8px 14px;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 11px;
                font-weight: bold;
                text-align: left;
            }
            QPushButton:hover {
                background-color: rgba(0, 255, 102, 60);
                color: #FFFFFF;
            }
        """)
        btn_news.clicked.connect(self.open_news_page)

        btn_ultron = QPushButton("🤖 U.L.T.R.O.N. ENGINE")
        btn_ultron.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 240, 255, 20);
                color: #00F0FF;
                border: 1px solid rgba(0, 240, 255, 80);
                border-radius: 8px;
                padding: 10px 14px;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 11px;
                font-weight: bold;
                text-align: left;
            }
            QPushButton:hover {
                background-color: rgba(0, 240, 255, 70);
                color: #FFFFFF;
            }
        """)
        btn_ultron.clicked.connect(self.open_ultron_page)

        right_panel.addWidget(btn_friday)
        right_panel.addWidget(btn_ultron)
        right_panel.addWidget(btn_gold)
        right_panel.addWidget(btn_vault)
        right_panel.addWidget(btn_storage)
        right_panel.addWidget(btn_playlist)
        right_panel.addWidget(btn_news)

        mid_row.addStretch()
        mid_row.addLayout(right_panel)

        # -------------------------------------------------------------
        # 3. BOTTOM SECTION: System Metrics + Arc Reactor Orb (Center Bottom) + Command Log
        # -------------------------------------------------------------
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(20)

        # Left Column: System Monitor & Badges
        left_col = QVBoxLayout()
        left_col.setSpacing(8)
        self.sys_monitor = SystemMonitorWidget(self)
        self.status = StatusWidget(self)
        self.status.sig_ollama_clicked.connect(self.open_ai_chat_page)
        self.status.sig_tasks_clicked.connect(self.open_tasks_page)

        left_col.addWidget(self.sys_monitor)
        left_col.addWidget(self.status)

        # Center Column: AI Arc Reactor Core (Orb) + Waveform Visualizer in Center Bottom
        center_col = QVBoxLayout()
        center_col.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.orb = AIOrb(self)
        self.waveform = WaveformVisualizer(num_bars=26, parent=self)

        center_col.addWidget(self.orb, 0, Qt.AlignmentFlag.AlignCenter)
        center_col.addWidget(self.waveform, 0, Qt.AlignmentFlag.AlignCenter)

        # Right Column: Command Box
        right_col = QVBoxLayout()
        self.command_box = CommandBoxWidget(self)
        right_col.addWidget(self.command_box)

        bottom_row.addLayout(left_col, 1)
        bottom_row.addLayout(center_col, 1)
        bottom_row.addLayout(right_col, 1)

        # Assemble Master Layout
        main_layout.addLayout(top_row)
        main_layout.addLayout(mid_row, 1)
        main_layout.addLayout(bottom_row)

        # Connect Thread-Safe Signals
        self.signal_set_state.connect(self._on_set_state)
        self.signal_set_waveform.connect(self.waveform.set_active)
        self.signal_set_mouse.connect(self.status.set_mouse_active)
        self.signal_user_said.connect(self._on_user_said)
        self.signal_open_friday.connect(self.open_friday_page)

    @Slot(str)
    def open_friday_page(self, initial_url=None):
        pin_dialog = JarvisFridayPinDialog(self)
        pin_dialog.setWindowFlags(Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Dialog)
        pin_dialog.move(self.x() + (self.width() - pin_dialog.width()) // 2,
                        self.y() + (self.height() - pin_dialog.height()) // 2)

        def unlock_dashboard():
            if not hasattr(self, 'friday_dialog') or not self.friday_dialog or not self.friday_dialog.isVisible():
                self.friday_dialog = JarvisFridayDashboard(None)
                screen_geo = self.screen().availableGeometry()
                self.friday_dialog.setGeometry(screen_geo)
                self.friday_dialog.showMaximized()
                self.friday_dialog.raise_()
                self.friday_dialog.activateWindow()
                self.friday_dialog.setFocus()
            
            if initial_url and hasattr(self.friday_dialog, 'open_browser_window'):
                self.friday_dialog.open_browser_window(initial_url=initial_url)

        pin_dialog.sig_pin_verified.connect(unlock_dashboard)
        pin_dialog.show()
        pin_dialog.raise_()
        pin_dialog.activateWindow()

    def open_ultron_page(self):
        from ui.ultron_pin_dialog import JarvisUltronPinDialog
        pin_dialog = JarvisUltronPinDialog(self)
        pin_dialog.move(self.x() + (self.width() - pin_dialog.width()) // 2,
                        self.y() + (self.height() - pin_dialog.height()) // 2)

        def unlock_ultron():
            if not hasattr(self, 'ultron_dialog') or not self.ultron_dialog or not self.ultron_dialog.isVisible():
                from ui.ultron_dashboard import JarvisUltronDashboard
                self.ultron_dialog = JarvisUltronDashboard(None)
                screen_geo = self.screen().availableGeometry()
                self.ultron_dialog.setGeometry(screen_geo)
                self.ultron_dialog.showMaximized()
                self.ultron_dialog.raise_()
                self.ultron_dialog.activateWindow()
                self.ultron_dialog.setFocus()

        pin_dialog.sig_pin_verified.connect(unlock_ultron)
        pin_dialog.exec()

    def open_gold_page(self):
        if not self.gold_dialog or not self.gold_dialog.isVisible():
            self.gold_dialog = JarvisGoldDialog(self)
            self.gold_dialog.move(self.x() + (self.width() - self.gold_dialog.width()) // 2,
                                  self.y() + (self.height() - self.gold_dialog.height()) // 2)
            self.gold_dialog.show()

        def gold_speech_thread():
            data = get_gold_price()
            msg = format_gold_speech(data)
            self.command_box.add_log(f"Gold 1g: ₹{data['inr_per_gram']:,} | 1 Tola: ₹{data['inr_per_tola']:,}")
            speak(msg)

        threading.Thread(target=gold_speech_thread, daemon=True).start()

    def open_vault_page(self):
        if not self.vault_dialog or not self.vault_dialog.isVisible():
            self.vault_dialog = JarvisVaultDialog(self)
            self.vault_dialog.move(self.x() + (self.width() - self.vault_dialog.width()) // 2,
                                   self.y() + (self.height() - self.vault_dialog.height()) // 2)
            self.vault_dialog.show()

    def open_storage_page(self):
        if not self.storage_dialog or not self.storage_dialog.isVisible():
            self.storage_dialog = JarvisStorageDialog(self)
            self.storage_dialog.move(self.x() + (self.width() - self.storage_dialog.width()) // 2,
                                     self.y() + (self.height() - self.storage_dialog.height()) // 2)
            self.storage_dialog.show()

    def open_playlist_page(self):
        if not self.playlist_dialog or not self.playlist_dialog.isVisible():
            self.playlist_dialog = JarvisPlaylistDialog(self)
            self.playlist_dialog.move(self.x() + (self.width() - self.playlist_dialog.width()) // 2,
                                      self.y() + (self.height() - self.playlist_dialog.height()) // 2)
            self.playlist_dialog.show()

    def open_news_page(self):
        if not self.news_dialog or not self.news_dialog.isVisible():
            self.news_dialog = JarvisNewsDialog(self)
            self.news_dialog.move(self.x() + (self.width() - self.news_dialog.width()) // 2,
                                  self.y() + (self.height() - self.news_dialog.height()) // 2)
            self.news_dialog.show()

    def open_ai_chat_page(self):
        if not self.ai_dialog or not self.ai_dialog.isVisible():
            self.ai_dialog = JarvisAIChatDialog(self)
            self.ai_dialog.move(self.x() + (self.width() - self.ai_dialog.width()) // 2,
                                self.y() + (self.height() - self.ai_dialog.height()) // 2)
            self.ai_dialog.show()

    def open_tasks_page(self):
        if not self.tasks_dialog or not self.tasks_dialog.isVisible():
            self.tasks_dialog = JarvisTasksDialog(self)
            self.tasks_dialog.move(self.x() + (self.width() - self.tasks_dialog.width()) // 2,
                                   self.y() + (self.height() - self.tasks_dialog.height()) // 2)
            self.tasks_dialog.show()

        def voice_summary():
            speak("Boss, I can control system volume, launch apps, analyze storage, secure files, manage your playlist, and query Ollama AI.")
        threading.Thread(target=voice_summary, daemon=True).start()

    @Slot(str, str)
    def open_inapp_browser(self, url="https://www.google.com", title="JARVIS BROWSER"):
        import webbrowser
        from .inapp_browser import JarvisInAppBrowserDialog

        try:
            webbrowser.open(url)
        except Exception as e:
            print("Webbrowser Open Error:", e)

        if not hasattr(self, 'browser_dialogs'):
            self.browser_dialogs = []

        try:
            dlg = JarvisInAppBrowserDialog(url, title, self)
            dlg.setWindowFlags(Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Dialog)
            dlg.move(self.x() + (self.width() - dlg.width()) // 2,
                     self.y() + (self.height() - dlg.height()) // 2)
            dlg.show()
            dlg.raise_()
            dlg.activateWindow()
            dlg.setFocus()
            self.browser_dialogs.append(dlg)
        except Exception as e:
            print("In-App Browser Dialog Error:", e)

    @Slot(str, str)
    def _on_set_state(self, state_name: str, sub_text: str):
        self.orb.set_state(state_name)
        self.command_box.add_log(f"[{state_name.upper()}] {sub_text}")

    @Slot(str)
    def _on_user_said(self, recognized_text: str):
        self.command_box.add_log(f"🗣️ YOU: '{recognized_text}'")

    # Window Dragging
    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent):
        if event.buttons() == Qt.MouseButton.LeftButton and not self.drag_position.isNull():
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()

    def mouseReleaseEvent(self, event):
        self.drag_position = QPoint()

    def closeEvent(self, event):
        """Automatically close Friday Cyber-OS and Ultron OS if open when Jarvis main window closes"""
        if hasattr(self, 'friday_dialog') and self.friday_dialog:
            try:
                self.friday_dialog.close()
            except Exception:
                pass
        if hasattr(self, 'ultron_dialog') and self.ultron_dialog:
            try:
                self.ultron_dialog.close()
            except Exception:
                pass
        event.accept()
