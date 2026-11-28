"""
Cyber Matrix Secret File Vault Dialog for Jarvis AI
Stores normal files, images, videos, PDFs, and apps inside hidden vault directory (.jarvis_vault/).
Preserves original file extensions and formats so they open normally with default applications.
"""

import os
import shutil
import subprocess
from PySide6.QtCore import Qt, QPoint, QRectF, Signal, Slot
from PySide6.QtGui import QColor, QPainter, QPixmap, QPainterPath, QPen
from PySide6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QListWidget, QListWidgetItem, QFileDialog,
    QGraphicsDropShadowEffect, QMessageBox
)

from face_security import verify_boss_face
from speak import speak

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VAULT_DIR = os.path.join(BASE_DIR, ".jarvis_vault")


def ensure_vault_dir():
    if not os.path.exists(VAULT_DIR):
        os.makedirs(VAULT_DIR, exist_ok=True)
        # Set Windows Hidden attribute on .jarvis_vault folder
        try:
            subprocess.run(["attrib", "+H", VAULT_DIR], shell=True)
        except Exception:
            pass


class CyberVaultContainer(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("VaultContainer")

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), 20, 20)
        painter.setClipPath(path)

        painter.fillRect(self.rect(), QColor(8, 18, 14, 250))

        pen = QPen(QColor(0, 255, 102, 150), 2)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(QRectF(self.rect()).adjusted(1, 1, -1, -1), 20, 20)


class JarvisVaultDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setFixedSize(540, 480)

        self.drag_position = QPoint()
        ensure_vault_dir()

        # Container
        container = CyberVaultContainer(self)
        container.setFixedSize(540, 480)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(35)
        shadow.setColor(QColor(0, 255, 102, 170))
        shadow.setOffset(0, 0)
        container.setGraphicsEffect(shadow)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(22, 16, 22, 20)
        layout.setSpacing(12)

        # Header Title Bar
        header = QHBoxLayout()

        title = QLabel("🔐 SECRET FILE VAULT // RAW FORMAT")
        title.setStyleSheet("""
            QLabel {
                color: #00FF66;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 14px;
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

        # Vault File List
        self.file_list = QListWidget()
        self.file_list.setStyleSheet("""
            QListWidget {
                background-color: rgba(0, 0, 0, 70);
                border: 1px solid rgba(0, 255, 102, 40);
                border-radius: 10px;
                color: rgba(255, 255, 255, 230);
                font-size: 11px;
                font-family: 'Consolas', 'Segoe UI';
                padding: 6px;
            }
            QListWidget::item {
                padding: 6px;
                border-bottom: 1px solid rgba(0, 255, 102, 20);
            }
        """)
        self.file_list.itemDoubleClicked.connect(self.open_selected_file)

        # Action Buttons (Hide File, Unhide File, Open File)
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.btn_hide = QPushButton("➕ HIDE FILE / APP")
        self.btn_hide.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 255, 102, 25);
                color: #00FF66;
                border: 1.5px solid rgba(0, 255, 102, 90);
                border-radius: 12px;
                padding: 8px 14px;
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
        self.btn_hide.clicked.connect(self.hide_file_dialog)

        self.btn_unhide = QPushButton("🔓 UNHIDE / RESTORE")
        self.btn_unhide.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 240, 255, 20);
                color: #00F0FF;
                border: 1px solid rgba(0, 240, 255, 70);
                border-radius: 12px;
                padding: 8px 14px;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(0, 240, 255, 60);
                color: #FFFFFF;
            }
        """)
        self.btn_unhide.clicked.connect(self.unhide_selected_file)

        self.btn_open = QPushButton("👁️ OPEN FILE")
        self.btn_open.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 215, 0, 20);
                color: #FFD700;
                border: 1px solid rgba(255, 215, 0, 70);
                border-radius: 12px;
                padding: 8px 14px;
                font-family: 'Consolas';
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: rgba(255, 215, 0, 60);
                color: #FFFFFF;
            }
        """)
        self.btn_open.clicked.connect(self.open_selected_file)

        self.btn_delete = QPushButton("🗑️ DELETE FILE")
        self.btn_delete.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 51, 102, 20);
                color: #FF3366;
                border: 1px solid rgba(255, 51, 102, 70);
                border-radius: 12px;
                padding: 8px 14px;
                font-family: 'Consolas';
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: rgba(255, 51, 102, 70);
                color: #FFFFFF;
            }
        """)
        self.btn_delete.clicked.connect(self.delete_selected_file)

        btn_row.addWidget(self.btn_hide)
        btn_row.addWidget(self.btn_unhide)
        btn_row.addWidget(self.btn_delete)
        btn_row.addStretch()
        btn_row.addWidget(self.btn_open)

        layout.addLayout(header)
        layout.addWidget(self.file_list)
        layout.addLayout(btn_row)

        self.refresh_vault_list()

    def refresh_vault_list(self):
        self.file_list.clear()
        if not os.path.exists(VAULT_DIR):
            return

        files = [f for f in os.listdir(VAULT_DIR) if f != "intruders"]
        if not files:
            self.file_list.addItem("🔒 Vault Empty. Click 'HIDE FILE / APP' to secure items.")
            return

        for file_name in files:
            self.file_list.addItem(f"📁 {file_name}")

    def hide_file_dialog(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Image, Video, PDF, File or App to Hide in Vault")
        if not file_path:
            return

        file_name = os.path.basename(file_path)
        dest_path = os.path.join(VAULT_DIR, file_name)

        try:
            # Move normal file with original extension into Vault
            shutil.move(file_path, dest_path)

            self.refresh_vault_list()
            speak(f"File {file_name} hidden in vault, Boss.")
        except Exception as e:
            print("Vault Hide Error:", e)

    def unhide_selected_file(self):
        item = self.file_list.currentItem()
        if not item:
            return

        file_name = item.text().replace("📁 ", "").replace("🔒 ", "")
        vault_file_path = os.path.join(VAULT_DIR, file_name)

        if not os.path.exists(vault_file_path):
            return

        dest_dir = os.path.join(os.path.expanduser("~"), "Desktop")
        dest_path = os.path.join(dest_dir, file_name)

        try:
            # Move normal file back to Desktop
            shutil.move(vault_file_path, dest_path)

            self.refresh_vault_list()
            speak(f"File restored to your Desktop, Boss.")
        except Exception as e:
            print("Vault Unhide Error:", e)

    def open_selected_file(self):
        item = self.file_list.currentItem()
        if not item:
            return

        file_name = item.text().replace("📁 ", "").replace("🔒 ", "")
        vault_file_path = os.path.join(VAULT_DIR, file_name)

        if os.path.exists(vault_file_path):
            os.startfile(vault_file_path)

    def delete_selected_file(self):
        item = self.file_list.currentItem()
        if not item:
            return

        file_name = item.text().replace("📁 ", "").replace("🔒 ", "")
        vault_file_path = os.path.join(VAULT_DIR, file_name)

        if os.path.exists(vault_file_path):
            try:
                os.remove(vault_file_path)
                self.refresh_vault_list()
                speak(f"File {file_name} deleted from secret vault, Boss.")
            except Exception as e:
                print("Vault Delete Error:", e)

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
