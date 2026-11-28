"""
In-App Cyber Matrix Music & Video Player Window for Jarvis AI (jague-AI)
Embedded QWebEngineView (Chromium Engine) plays YouTube music videos and custom playlists
100% DIRECTLY INSIDE FLOATING SUBWINDOWS ON THE JARVIS DASHBOARD WITH ZERO EXTERNAL BROWSERS!
"""

import os
import urllib.parse
from PySide6.QtCore import Qt, QPoint, QRectF, QUrl, Signal, Slot
from PySide6.QtGui import QColor, QPainter, QPixmap, QPainterPath, QPen
from PySide6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QListWidget, QPushButton, QGraphicsDropShadowEffect, QSplitter
)
from PySide6.QtWebEngineWidgets import QWebEngineView

from music import load_boss_playlist, save_boss_playlist
from speak import speak


class CyberPlaylistContainer(QWidget):
    """Cyber Gold & Cyan Tint Glass Container Widget"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("PlaylistContainer")

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), 18, 18)
        painter.setClipPath(path)

        # Dark Glass Background
        painter.fillRect(self.rect(), QColor(5, 15, 20, 248))

        # Glowing Gold-Cyan Border
        pen = QPen(QColor(0, 240, 255, 170), 2)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(QRectF(self.rect()).adjusted(1, 1, -1, -1), 18, 18)


class JarvisPlaylistDialog(QDialog):
    """In-App Floating Cyber Music & Video Player Window for Jarvis Dashboard"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setFixedSize(880, 580)

        self.drag_position = QPoint()

        container = CyberPlaylistContainer(self)
        container.setFixedSize(880, 580)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(35)
        shadow.setColor(QColor(0, 240, 255, 160))
        shadow.setOffset(0, 0)
        container.setGraphicsEffect(shadow)

        main_layout = QVBoxLayout(container)
        main_layout.setContentsMargins(18, 14, 18, 16)
        main_layout.setSpacing(8)

        # 1. Header Bar
        header = QHBoxLayout()

        title = QLabel("🎵 JARVIS IN-APP CYBER MUSIC & VIDEO PLAYER")
        title.setStyleSheet("""
            QLabel {
                color: #00F0FF;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 13px;
                font-weight: 800;
                letter-spacing: 1.5px;
            }
        """)

        btn_min = QPushButton("🗕")
        btn_min.setFixedSize(26, 26)
        btn_min.setStyleSheet(self._top_btn_style("rgba(0, 240, 255, 30)", "#00F0FF"))
        btn_min.clicked.connect(self.showMinimized)

        btn_close = QPushButton("✕")
        btn_close.setFixedSize(26, 26)
        btn_close.setStyleSheet(self._top_btn_style("rgba(255, 51, 102, 30)", "#FF3366"))
        btn_close.clicked.connect(self.close)

        header.addWidget(title)
        header.addStretch()
        header.addWidget(btn_min)
        header.addWidget(btn_close)

        # 2. Main Content Splitter (Left: Playlist Manager | Right: In-App Embedded Chromium WebEngine View)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setStyleSheet("QSplitter::handle { background-color: rgba(0, 240, 255, 40); width: 2px; }")

        # Left Panel (Playlist Controls)
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 8, 0)
        left_layout.setSpacing(8)

        lbl_playlist = QLabel("🎶 PERSONAL PLAYLIST")
        lbl_playlist.setStyleSheet("color: #FFD700; font-family: 'Consolas'; font-size: 11px; font-weight: bold;")

        self.song_list = QListWidget()
        self.song_list.setStyleSheet("""
            QListWidget {
                background-color: rgba(0, 0, 0, 90);
                border: 1px solid rgba(0, 240, 255, 50);
                border-radius: 8px;
                color: #FFFFFF;
                font-family: 'Consolas';
                font-size: 11px;
                padding: 4px;
            }
            QListWidget::item { padding: 6px; border-bottom: 1px solid rgba(0, 240, 255, 20); }
            QListWidget::item:hover { background-color: rgba(0, 240, 255, 40); }
            QListWidget::item:selected { background-color: rgba(0, 240, 255, 70); color: #FFFFFF; }
        """)
        self.song_list.itemDoubleClicked.connect(self.play_selected_item)

        # Add Song Input
        self.input_song = QLineEdit()
        self.input_song.setPlaceholderText("Add song to playlist...")
        self.input_song.setStyleSheet("""
            QLineEdit {
                background-color: rgba(0, 0, 0, 90);
                border: 1px solid rgba(0, 240, 255, 60);
                border-radius: 8px;
                color: #00F0FF;
                font-family: 'Consolas';
                font-size: 10px;
                padding: 6px 10px;
            }
        """)
        self.input_song.returnPressed.connect(self.add_song)

        btn_add = QPushButton("➕ ADD SONG")
        btn_add.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 255, 102, 25); color: #00FF66;
                border: 1px solid rgba(0, 255, 102, 80); border-radius: 8px; padding: 6px 10px; font-family: 'Consolas'; font-size: 10px; font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(0, 255, 102, 70); }
        """)
        btn_add.clicked.connect(self.add_song)

        add_row = QHBoxLayout()
        add_row.addWidget(self.input_song, 1)
        add_row.addWidget(btn_add)

        btn_play_all = QPushButton("▶️ PLAY SELECTED SONG")
        btn_play_all.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 240, 255, 30); color: #FFFFFF;
                border: 1.5px solid #00F0FF; border-radius: 8px; padding: 7px 12px; font-family: 'Consolas'; font-size: 10px; font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(0, 240, 255, 80); }
        """)
        btn_play_all.clicked.connect(self.play_selected_item)

        btn_delete = QPushButton("🗑️ REMOVE")
        btn_delete.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 51, 102, 20); color: #FF3366;
                border: 1px solid rgba(255, 51, 102, 70); border-radius: 8px; padding: 6px 10px; font-family: 'Consolas'; font-size: 10px;
            }
            QPushButton:hover { background-color: rgba(255, 51, 102, 70); }
        """)
        btn_delete.clicked.connect(self.delete_song)

        left_btn_row = QHBoxLayout()
        left_btn_row.addWidget(btn_play_all, 1)
        left_btn_row.addWidget(btn_delete)

        left_layout.addWidget(lbl_playlist)
        left_layout.addWidget(self.song_list, 1)
        left_layout.addLayout(add_row)
        left_layout.addLayout(left_btn_row)

        # Right Panel (In-App Embedded Full Chromium QWebEngineView)
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(8, 0, 0, 0)
        right_layout.setSpacing(6)

        # Search Bar
        search_row = QHBoxLayout()
        self.search_bar = QLineEdit()
        self.search_bar.setText("https://www.youtube.com/results?search_query=lofi+chill+music")
        self.search_bar.setStyleSheet("""
            QLineEdit {
                background-color: rgba(0, 0, 0, 90);
                border: 1px solid rgba(0, 240, 255, 60);
                border-radius: 8px;
                color: #00F0FF;
                font-family: 'Consolas';
                font-size: 10px;
                padding: 5px 8px;
            }
        """)
        self.search_bar.returnPressed.connect(self.navigate_search)

        btn_go = QPushButton("⚡ SEARCH")
        btn_go.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 240, 255, 30); color: #00F0FF;
                border: 1px solid #00F0FF; border-radius: 8px; padding: 5px 10px; font-family: 'Consolas'; font-size: 10px; font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(0, 240, 255, 80); color: #FFFFFF; }
        """)
        btn_go.clicked.connect(self.navigate_search)

        search_row.addWidget(self.search_bar, 1)
        search_row.addWidget(btn_go)

        # Embedded QWebEngineView
        self.web_view = QWebEngineView()
        self.web_view.setUrl(QUrl("https://www.youtube.com/results?search_query=lofi+chill+music"))
        self.web_view.urlChanged.connect(self._on_url_changed)

        right_layout.addLayout(search_row)
        right_layout.addWidget(self.web_view, 1)

        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([300, 560])

        main_layout.addLayout(header)
        main_layout.addWidget(splitter, 1)

        self.refresh_list()

    def _top_btn_style(self, bg, fg):
        return f"""
            QPushButton {{
                background-color: {bg}; color: {fg};
                border: 1px solid {fg}; border-radius: 13px; font-size: 10px; font-weight: bold;
            }}
            QPushButton:hover {{ background-color: {fg}; color: #FFFFFF; }}
        """

    def _on_url_changed(self, url):
        self.search_bar.setText(url.toString())

    def navigate_search(self):
        text = self.search_bar.text().strip()
        if not text:
            return
        if text.startswith("http://") or text.startswith("https://"):
            target_url = text
        else:
            encoded = urllib.parse.quote(text)
            target_url = f"https://www.youtube.com/results?search_query={encoded}"
        self.web_view.setUrl(QUrl(target_url))

    def play_song_in_app(self, song_name):
        encoded = urllib.parse.quote(song_name)
        target_url = f"https://www.youtube.com/results?search_query={encoded}"
        self.search_bar.setText(target_url)
        self.web_view.setUrl(QUrl(target_url))
        speak(f"Playing {song_name} on your in-app player, Boss.")

    def play_selected_item(self):
        item = self.song_list.currentItem()
        if item:
            song = item.text().replace("🎶 ", "").strip()
            self.play_song_in_app(song)

    def refresh_list(self):
        self.song_list.clear()
        data = load_boss_playlist()
        songs = data.get("songs", [])

        if not songs:
            self.song_list.addItem("🎵 Playlist Empty. Add songs above.")
            return

        for song in songs:
            self.song_list.addItem(f"🎶 {song}")

    def add_song(self):
        song = self.input_song.text().strip()
        if not song:
            return
        self.input_song.clear()
        data = load_boss_playlist()
        if song not in data.get("songs", []):
            data.setdefault("songs", []).append(song)
            save_boss_playlist(data)
            self.refresh_list()

    def delete_song(self):
        item = self.song_list.currentItem()
        if not item:
            return
        song_name = item.text().replace("🎶 ", "").strip()
        data = load_boss_playlist()
        if song_name in data.get("songs", []):
            data["songs"].remove(song_name)
            save_boss_playlist(data)
            self.refresh_list()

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
