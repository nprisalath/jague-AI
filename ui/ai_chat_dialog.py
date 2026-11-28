"""
Cyber Matrix Ollama AI Chatbot Window for Jarvis AI (jague-AI)
Interactive AI Chat Interface powered by local Ollama LLM with real-time feedback & Text-to-Speech playback.
"""

import threading
from PySide6.QtCore import Qt, QPoint, QRectF, Signal, Slot
from PySide6.QtGui import QColor, QPainter, QPixmap, QPainterPath, QPen
from PySide6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QTextEdit, QPushButton, QGraphicsDropShadowEffect
)

from ai import ask_ai
from speak import speak


class CyberChatContainer(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("ChatContainer")

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), 20, 20)
        painter.setClipPath(path)

        painter.fillRect(self.rect(), QColor(8, 14, 22, 250))

        pen = QPen(QColor(157, 78, 221, 150), 2)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(QRectF(self.rect()).adjusted(1, 1, -1, -1), 20, 20)


class JarvisAIChatDialog(QDialog):
    sig_answer_ready = Signal(str, str)     # (question, answer)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setFixedSize(580, 520)

        self.drag_position = QPoint()
        self.last_answer = ""
        self.is_generating = False

        # Container
        container = CyberChatContainer(self)
        container.setFixedSize(580, 520)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(35)
        shadow.setColor(QColor(157, 78, 221, 170))
        shadow.setOffset(0, 0)
        container.setGraphicsEffect(shadow)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(22, 16, 22, 20)
        layout.setSpacing(10)

        # Header Title Bar
        header = QHBoxLayout()

        title = QLabel("🧠 STARK AI INTELLIGENCE // OLLAMA CHATBOT")
        title.setStyleSheet("""
            QLabel {
                color: #9D4EDD;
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

        # Chat History Log
        self.chat_history = QTextEdit()
        self.chat_history.setReadOnly(True)
        self.chat_history.setPlaceholderText("Jarvis AI is online. Type any question below to consult Ollama AI...")
        self.chat_history.setStyleSheet("""
            QTextEdit {
                background-color: rgba(0, 0, 0, 80);
                border: 1px solid rgba(157, 78, 221, 50);
                border-radius: 10px;
                color: #FFFFFF;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 12px;
                padding: 10px;
                line-height: 1.4;
            }
        """)

        # Input Area (Prompt Line + Send Button)
        input_row = QHBoxLayout()
        input_row.setSpacing(8)

        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Type your question for Jarvis AI...")
        self.input_field.setStyleSheet("""
            QLineEdit {
                background-color: rgba(0, 0, 0, 90);
                border: 1px solid rgba(0, 240, 255, 60);
                border-radius: 12px;
                color: #00F0FF;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 12px;
                padding: 8px 12px;
            }
            QLineEdit:focus {
                border: 1.5px solid #00F0FF;
            }
        """)
        self.input_field.returnPressed.connect(self.send_question)

        self.btn_send = QPushButton("⚡ ASK AI")
        self.btn_send.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 240, 255, 25);
                color: #00F0FF;
                border: 1.5px solid rgba(0, 240, 255, 90);
                border-radius: 12px;
                padding: 8px 16px;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 11px;
                font-weight: 800;
            }
            QPushButton:hover {
                background-color: rgba(0, 240, 255, 60);
                color: #FFFFFF;
            }
        """)
        self.btn_send.clicked.connect(self.send_question)

        input_row.addWidget(self.input_field)
        input_row.addWidget(self.btn_send)

        # Action Buttons (Read Aloud, Clear Chat)
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.btn_speak = QPushButton("🔊 READ ALOUD")
        self.btn_speak.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 255, 102, 20);
                color: #00FF66;
                border: 1px solid rgba(0, 255, 102, 70);
                border-radius: 12px;
                padding: 6px 14px;
                font-family: 'Consolas';
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(0, 255, 102, 60);
                color: #FFFFFF;
            }
        """)
        self.btn_speak.clicked.connect(self.speak_last_answer)

        self.btn_clear = QPushButton("🧹 CLEAR")
        self.btn_clear.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 15);
                color: #FFFFFF;
                border: 1px solid rgba(255, 255, 255, 40);
                border-radius: 12px;
                padding: 6px 14px;
                font-family: 'Consolas';
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: rgba(255, 51, 102, 40);
                color: #FF3366;
            }
        """)
        self.btn_clear.clicked.connect(self.chat_history.clear)

        btn_row.addWidget(self.btn_speak)
        btn_row.addStretch()
        btn_row.addWidget(self.btn_clear)

        layout.addLayout(header)
        layout.addWidget(self.chat_history)
        layout.addLayout(input_row)
        layout.addLayout(btn_row)

        self.sig_answer_ready.connect(self._on_answer_ready)

    def send_question(self):
        query = self.input_field.text().strip()
        if not query or self.is_generating:
            return

        self.is_generating = True
        self.btn_send.setEnabled(False)
        self.btn_send.setText("⏳ AI THINKING...")
        self.input_field.clear()

        self.chat_history.append(f"<span style='color: #00F0FF; font-weight: bold;'>🗣️ YOU:</span> {query}")

        # Scroll to bottom
        scrollbar = self.chat_history.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

        def ai_thread():
            try:
                answer = ask_ai(query)
            except Exception as e:
                answer = f"Sorry, AI error: {e}"
            self.sig_answer_ready.emit(query, answer)

        threading.Thread(target=ai_thread, daemon=True).start()

    @Slot(str, str)
    def _on_answer_ready(self, query: str, answer: str):
        self.last_answer = answer
        self.is_generating = False
        self.btn_send.setEnabled(True)
        self.btn_send.setText("⚡ ASK AI")

        # Append clean response directly
        self.chat_history.append(f"<span style='color: #00FF66; font-weight: bold;'>🧠 JARVIS AI:</span> {answer}<br>")

        scrollbar = self.chat_history.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def speak_last_answer(self):
        if self.last_answer:
            threading.Thread(target=speak, args=(self.last_answer,), daemon=True).start()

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
