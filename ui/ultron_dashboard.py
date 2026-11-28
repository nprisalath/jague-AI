"""
ULTRON Autonomous Operating System & Memory Engine (ui/ultron_dashboard.py)
Features 100% Black and Electric Neon Blue Cybernetic UI, SQLite Long-Term Memory Explorer,
Ntfy Secret Document Vault & Attachment Sync Engine, Deep Robotic Speech Synthesis, and Autonomous Terminal.
"""

import os
import sys
import time
import sqlite3
import threading
from PySide6.QtCore import Qt, QPoint, QRectF, QTimer, Slot, Signal
from PySide6.QtGui import QColor, QPainter, QPixmap, QPen, QFont
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QTextEdit, QListWidget, QPushButton, QMdiArea, QMdiSubWindow,
    QFileDialog, QFrame, QMenu, QDialog
)

from ultron import (
    save_memory, recall_memory, delete_memory, speak_ultron, init_ultron_memory,
    get_ultron_documents, save_ultron_document, send_ultron_document_to_ntfy, push_file_to_ntfy
)

from ultron_agent import run_agent, load_groq_key


class BlackBlueUltronGlassWidget(QWidget):
    """Container Widget painting the Pitch-Black & Electric Neon Blue Cybernetic Ultron background"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("BlackBlueUltronCentralWidget")

        bg_path = os.path.join(os.path.dirname(__file__), "assets", "images", "black_blue_ultron_bg.jpg")
        if os.path.exists(bg_path):
            self.bg_pixmap = QPixmap(bg_path)
        else:
            self.bg_pixmap = None

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # 1. Render Black & Blue Cybernetic Ultron Wallpaper
        if self.bg_pixmap and not self.bg_pixmap.isNull():
            scaled = self.bg_pixmap.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation
            )
            crop_x = (scaled.width() - self.width()) // 2
            crop_y = (scaled.height() - self.height()) // 2
            painter.drawPixmap(0, 0, scaled, crop_x, crop_y, self.width(), self.height())

        # 2. Dark Blue-Black Overlay (Alpha 20 for crystal clear logo visibility)
        painter.fillRect(self.rect(), QColor(2, 8, 18, 20))

        # 3. Outer Glowing Electric Blue Border
        pen = QPen(QColor(0, 240, 255, 200), 2.5)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(QRectF(self.rect()).adjusted(1, 1, -1, -1))


class UltronDocumentVaultWindow(QWidget):
    """Ultron Ntfy Secret Document Vault Window"""
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        lbl = QLabel("📁 ULTRON SECRET DOCUMENT VAULT (AUTO-SYNC TO PHONE NTFY)")
        lbl.setStyleSheet("color: #00F0FF; font-family: 'Consolas'; font-size: 11px; font-weight: bold;")

        self.doc_list = QListWidget()
        self.doc_list.setStyleSheet("""
            QListWidget {
                background-color: rgba(2, 10, 20, 95);
                border: 1px solid rgba(0, 240, 255, 60);
                border-radius: 8px;
                color: #FFFFFF;
                font-family: 'Consolas';
                font-size: 11px;
                padding: 6px;
            }
            QListWidget::item { padding: 6px; border-bottom: 1px solid rgba(0, 240, 255, 20); }
            QListWidget::item:hover { background-color: rgba(0, 240, 255, 40); }
        """)

        btn_row = QHBoxLayout()
        btn_upload = QPushButton("📤 UPLOAD DOCUMENT TO NTFY VAULT")
        btn_upload.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 255, 102, 20); color: #00FF66;
                border: 1px solid rgba(0, 255, 102, 70); border-radius: 8px; padding: 6px 12px; font-family: 'Consolas'; font-size: 10px; font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(0, 255, 102, 60); }
        """)
        btn_upload.clicked.connect(self.upload_document)

        btn_push = QPushButton("📱 PUSH TO PHONE NTFY")
        btn_push.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 240, 255, 30); color: #00F0FF;
                border: 1px solid #00F0FF; border-radius: 8px; padding: 6px 12px; font-family: 'Consolas'; font-size: 10px; font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(0, 240, 255, 80); color: #FFFFFF; }
        """)
        btn_push.clicked.connect(self.push_selected)

        btn_refresh = QPushButton("🔄 REFRESH")
        btn_refresh.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 15); color: #FFFFFF;
                border: 1px solid rgba(255, 255, 255, 40); border-radius: 8px; padding: 6px 12px; font-family: 'Consolas'; font-size: 10px;
            }
            QPushButton:hover { background-color: rgba(255, 255, 255, 40); }
        """)
        btn_refresh.clicked.connect(self.refresh_list)

        btn_row.addWidget(btn_upload)
        btn_row.addWidget(btn_push)
        btn_row.addStretch()
        btn_row.addWidget(btn_refresh)

        layout.addWidget(lbl)
        layout.addWidget(self.doc_list, 1)
        layout.addLayout(btn_row)

        self.refresh_list()

    def refresh_list(self):
        self.doc_list.clear()
        docs = get_ultron_documents()
        if not docs:
            self.doc_list.addItem("🔒 Ultron Vault Empty. Click 'Upload Document' to save your first secret file!")
            return
        for d in docs:
            self.doc_list.addItem(f"📄 {d['name']} ({d['size_mb']} MB)")

    def upload_document(self):
        p, _ = QFileDialog.getOpenFileName(self, "Select Secret Document to Upload to Ultron Vault")
        if p:
            ok, msg = save_ultron_document(p)
            self.refresh_list()

    def push_selected(self):
        item = self.doc_list.currentItem()
        if not item or "🔒" in item.text():
            return
        filename = item.text().split(" (")[0].replace("📄 ", "").strip()
        docs = get_ultron_documents()
        for d in docs:
            if d["name"] == filename:
                push_file_to_ntfy(d["path"], filename)
                speak_ultron(f"Pushed {filename} to your phone Ntfy feed, Boss.")
                break


class UltronMemoryManagerWindow(QWidget):
    """Ultron SQLite Long-Term Memory Explorer Window"""
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        lbl = QLabel("🧠 ULTRON LONG-TERM PERSISTENT MEMORY BRAIN (ultron_memory.db)")
        lbl.setStyleSheet("color: #00F0FF; font-family: 'Consolas'; font-size: 11px; font-weight: bold;")

        search_row = QHBoxLayout()
        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("Search Ultron Database memories (e.g. wifi, project, note)...")
        self.search_bar.setStyleSheet("""
            QLineEdit {
                background-color: rgba(0, 0, 0, 90);
                border: 1px solid rgba(0, 240, 255, 70);
                border-radius: 8px;
                color: #00F0FF;
                font-family: 'Consolas';
                font-size: 11px;
                padding: 6px 10px;
            }
        """)
        self.search_bar.textChanged.connect(self.refresh_memories)

        search_row.addWidget(self.search_bar)

        self.memory_list = QListWidget()
        self.memory_list.setStyleSheet("""
            QListWidget {
                background-color: rgba(2, 10, 20, 95);
                border: 1px solid rgba(0, 240, 255, 60);
                border-radius: 8px;
                color: #FFFFFF;
                font-family: 'Consolas';
                font-size: 11px;
                padding: 6px;
            }
            QListWidget::item { padding: 6px; border-bottom: 1px solid rgba(0, 240, 255, 20); }
            QListWidget::item:hover { background-color: rgba(0, 240, 255, 40); }
        """)

        # Add Memory Row
        add_row = QHBoxLayout()
        self.input_key = QLineEdit()
        self.input_key.setPlaceholderText("Memory Topic / Key (e.g. WiFi Password)...")
        self.input_key.setStyleSheet(self._input_style())

        self.input_val = QLineEdit()
        self.input_val.setPlaceholderText("Memory Content / Fact...")
        self.input_val.setStyleSheet(self._input_style())

        btn_add = QPushButton("💾 SAVE MEMORY")
        btn_add.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 240, 255, 30); color: #00F0FF;
                border: 1px solid #00F0FF; border-radius: 8px; padding: 6px 12px; font-family: 'Consolas'; font-size: 10px; font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(0, 240, 255, 80); color: #FFFFFF; }
        """)
        btn_add.clicked.connect(self.add_memory)

        btn_delete = QPushButton("🗑️ PURGE MEMORY")
        btn_delete.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 51, 102, 20); color: #FF3366;
                border: 1px solid rgba(255, 51, 102, 70); border-radius: 8px; padding: 6px 12px; font-family: 'Consolas'; font-size: 10px; font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(255, 51, 102, 70); color: #FFFFFF; }
        """)
        btn_delete.clicked.connect(self.delete_selected)

        add_row.addWidget(self.input_key, 1)
        add_row.addWidget(self.input_val, 2)
        add_row.addWidget(btn_add)
        add_row.addWidget(btn_delete)

        layout.addWidget(lbl)
        layout.addLayout(search_row)
        layout.addWidget(self.memory_list, 1)
        layout.addLayout(add_row)

        self.refresh_memories()

    def _input_style(self):
        return """
            QLineEdit {
                background-color: #000000;
                border: 1px solid rgba(0, 240, 255, 60);
                border-radius: 6px;
                color: #FFFFFF;
                font-family: 'Consolas';
                font-size: 10px;
                padding: 5px;
            }
        """

    def refresh_memories(self):
        self.memory_list.clear()
        query = self.search_bar.text().strip()
        mems = recall_memory(query)
        if not mems:
            self.memory_list.addItem("🧠 Memory Database Empty. Use inputs below to save your first memory!")
            return
        for m in mems:
            self.memory_list.addItem(f"📌 [{m['key'].upper()}]: {m['content']}  ({m['category']})")

    def add_memory(self):
        k = self.input_key.text().strip()
        v = self.input_val.text().strip()
        if not k or not v:
            return
        save_memory(k, v, "user_note")
        self.input_key.clear()
        self.input_val.clear()
        self.refresh_memories()

    def delete_selected(self):
        item = self.memory_list.currentItem()
        if not item or "📌" not in item.text():
            return
        key_name = item.text().split("]:")[0].replace("📌 [", "").strip().lower()
        delete_memory(key_name)
        self.refresh_memories()


class UltronTerminalWindow(QWidget):
    """Ultron Autonomous Command Terminal Window"""
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(6)

        lbl = QLabel("⚡ ULTRON AUTONOMOUS MACRO TERMINAL")
        lbl.setStyleSheet("color: #00F0FF; font-family: 'Consolas'; font-size: 11px; font-weight: bold;")

        self.term_output = QTextEdit()
        self.term_output.setReadOnly(True)
        self.term_output.setStyleSheet("""
            QTextEdit {
                background-color: #010810;
                border: 1px solid rgba(0, 240, 255, 60);
                border-radius: 8px;
                color: #00F0FF;
                font-family: 'Consolas';
                font-size: 11px;
                padding: 8px;
            }
        """)
        self.term_output.append("ULTRON System Online. Commands: 'send file <name>', 'remember key=val', 'recall key', 'ai prompt'")

        self.term_input = QLineEdit()
        self.term_input.setPlaceholderText("Enter command or memory/file instruction (e.g. 'send passport.pdf')...")
        self.term_input.setStyleSheet("""
            QLineEdit {
                background-color: #000000;
                border: 1px solid #00F0FF;
                border-radius: 8px;
                color: #00F0FF;
                font-family: 'Consolas';
                font-size: 11px;
                padding: 6px 10px;
            }
        """)
        self.term_input.returnPressed.connect(self.exec_command)

        layout.addWidget(lbl)
        layout.addWidget(self.term_output)
        layout.addWidget(self.term_input)

    def exec_command(self):
        cmd = self.term_input.text().strip()
        if not cmd:
            return
        self.term_input.clear()
        self.term_output.append(f"<span style='color: #00FF66;'>ultron@black-blue:~$</span> {cmd}")

        if any(cmd.lower().startswith(p) for p in ["send file ", "send doc ", "send "]):
            ok, msg = send_ultron_document_to_ntfy(cmd)
            self.term_output.append(f"Document Push Result: {msg}")
        elif cmd.lower().startswith("remember "):
            parts = cmd[9:].split("=")
            if len(parts) == 2:
                k, v = parts[0].strip(), parts[1].strip()
                save_memory(k, v)
                self.term_output.append(f"Saved memory: {k} -> {v}")
        elif cmd.lower().startswith("recall "):
            q = cmd[7:].strip()
            res = recall_memory(q)
            self.term_output.append(f"Memory Search Results ({len(res)} item(s)):")
            for r in res:
                self.term_output.append(f"  - {r['key']}: {r['content']}")
        elif cmd.lower() == "clear":
            self.term_output.clear()
        else:
            try:
                from ai import ask_ai
                ans = ask_ai(cmd)
                self.term_output.append(f"<span style='color: #00F0FF;'>ULTRON:</span> {ans}")
                speak_ultron(ans)
            except Exception as e:
                self.term_output.append(f"Execution Error: {e}")


class UltronApprovalDialog(QDialog):
    """Shows a risky command and asks the Boss to approve or deny it."""
    def __init__(self, command, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.WindowStaysOnTopHint)
        self.setWindowTitle("⚠️ ULTRON COMMAND APPROVAL")
        self.setFixedWidth(560)
        self.setStyleSheet("background-color: #010810; color: #FFFFFF; font-family: 'Consolas';")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        warn = QLabel("⚠️ ULTRON wants to run this command on your PC:")
        warn.setStyleSheet("color: #FFCC00; font-size: 12px; font-weight: bold;")

        cmd_box = QTextEdit()
        cmd_box.setReadOnly(True)
        cmd_box.setPlainText(command)
        cmd_box.setFixedHeight(70)
        cmd_box.setStyleSheet("""
            QTextEdit {
                background-color: #000000;
                border: 1px solid #FFCC00;
                border-radius: 6px;
                color: #00FF66;
                font-size: 12px;
                padding: 6px;
            }
        """)

        hint = QLabel("Approve only if you trust this command. Deny to block it.")
        hint.setStyleSheet("color: rgba(255,255,255,140); font-size: 10px;")

        btn_row = QHBoxLayout()
        btn_approve = QPushButton("✔ APPROVE")
        btn_approve.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 255, 102, 25); color: #00FF66;
                border: 1.5px solid #00FF66; border-radius: 8px; padding: 8px 16px;
                font-family: 'Consolas'; font-size: 11px; font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(0, 255, 102, 70); }
        """)
        btn_approve.clicked.connect(self.accept)

        btn_deny = QPushButton("✖ DENY")
        btn_deny.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 51, 102, 25); color: #FF3366;
                border: 1.5px solid #FF3366; border-radius: 8px; padding: 8px 16px;
                font-family: 'Consolas'; font-size: 11px; font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(255, 51, 102, 80); color: #FFFFFF; }
        """)
        btn_deny.clicked.connect(self.reject)

        btn_row.addWidget(btn_approve)
        btn_row.addWidget(btn_deny)

        layout.addWidget(warn)
        layout.addWidget(cmd_box)
        layout.addWidget(hint)
        layout.addLayout(btn_row)


class UltronAgentWindow(QWidget):
    """Ultron OpenCode-Style Autonomous Coding Agent Window"""
    signal_log = Signal(str)
    signal_approval = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        header = QHBoxLayout()
        lbl = QLabel("🤖 ULTRON AUTONOMOUS AGENT (OpenCode-Style)")
        lbl.setStyleSheet("color: #00F0FF; font-family: 'Consolas'; font-size: 12px; font-weight: bold;")

        self.backend_lbl = QLabel()
        self.backend_lbl.setStyleSheet("""
            QLabel {
                color: #00FF66; font-family: 'Consolas'; font-size: 10px; font-weight: bold;
                background-color: rgba(0, 255, 102, 12); border: 1px solid rgba(0, 255, 102, 45);
                border-radius: 8px; padding: 4px 8px;
            }
        """)
        self._update_backend_lbl()

        header.addWidget(lbl)
        header.addStretch()
        header.addWidget(self.backend_lbl)
        layout.addLayout(header)

        desc = QLabel(
            "Tell Ultron what to build in plain language and it will plan, write code, run it, and fix errors "
            "by itself on your Desktop. Risky commands (delete / install / system changes) ask for your approval."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet("color: rgba(255,255,255,170); font-family: 'Consolas'; font-size: 10px;")
        layout.addWidget(desc)

        task_row = QHBoxLayout()
        self.task_input = QLineEdit()
        self.task_input.setPlaceholderText(
            "e.g.  build a python snake game project  |  fix the bug in my_project  |  make a website with login"
        )
        self.task_input.setStyleSheet("""
            QLineEdit {
                background-color: #000000;
                border: 1px solid #00F0FF;
                border-radius: 8px;
                color: #00F0FF;
                font-family: 'Consolas';
                font-size: 11px;
                padding: 7px 10px;
            }
        """)
        self.task_input.returnPressed.connect(self.start_agent)

        btn_run = QPushButton("▶ RUN AGENT")
        btn_run.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 240, 255, 30); color: #00F0FF;
                border: 1.5px solid #00F0FF; border-radius: 8px; padding: 8px 16px;
                font-family: 'Consolas'; font-size: 11px; font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(0, 240, 255, 80); color: #FFFFFF; }
        """)
        btn_run.clicked.connect(self.start_agent)

        btn_stop = QPushButton("⏹ STOP")
        btn_stop.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 51, 102, 25); color: #FF3366;
                border: 1.5px solid #FF3366; border-radius: 8px; padding: 8px 16px;
                font-family: 'Consolas'; font-size: 11px; font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(255, 51, 102, 80); color: #FFFFFF; }
        """)
        btn_stop.clicked.connect(self.stop_agent)

        task_row.addWidget(self.task_input, 1)
        task_row.addWidget(btn_run)
        task_row.addWidget(btn_stop)
        layout.addLayout(task_row)

        self.agent_log = QTextEdit()
        self.agent_log.setReadOnly(True)
        self.agent_log.setStyleSheet("""
            QTextEdit {
                background-color: #010810;
                border: 1px solid rgba(0, 240, 255, 60);
                border-radius: 8px;
                color: #00F0FF;
                font-family: 'Consolas';
                font-size: 11px;
                padding: 8px;
            }
        """)
        self.agent_log.append("ULTRON AGENT ready. Enter a task and press RUN AGENT.")

        layout.addWidget(self.agent_log, 1)

        self.signal_log.connect(self._append_log)
        self.signal_approval.connect(self._on_approval_request)

        self._stop_event = None
        self._approval_event = threading.Event()
        self._approval_result = False

    def _update_backend_lbl(self):
        if load_groq_key():
            self.backend_lbl.setText("● BACKEND: GROQ (fast cloud)")
        else:
            self.backend_lbl.setText("● BACKEND: OLLAMA (local fallback)")

    @Slot(str)
    def _append_log(self, text):
        self.agent_log.append(text)
        sb = self.agent_log.verticalScrollBar()
        sb.setValue(sb.maximum())

    def _ask_approval(self, command):
        """Called from the agent worker thread. Routes the dialog to the GUI thread."""
        self._approval_result = False
        self._approval_event.clear()
        self.signal_approval.emit(command)
        self._approval_event.wait(600)
        return self._approval_result

    @Slot(str)
    def _on_approval_request(self, command):
        dlg = UltronApprovalDialog(command, self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self._approval_result = True
        self._approval_event.set()

    def start_agent(self):
        task = self.task_input.text().strip()
        if not task:
            self.signal_log.emit("⚠️ Type a task first, Boss.")
            return

        self.agent_log.clear()
        self.signal_log.emit(f">>> TASK: {task}")
        self.signal_log.emit(">>> ULTRON agent started...")

        workspace = os.path.join(os.path.expanduser("~"), "Desktop")
        self._stop_event = threading.Event()

        def worker():
            use_ollama = not bool(load_groq_key())
            result = run_agent(
                task,
                workspace,
                on_log=lambda t: self.signal_log.emit(t),
                ask_approval=self._ask_approval,
                stop_event=self._stop_event,
                use_ollama=use_ollama,
            )
            self.signal_log.emit("\n===== AGENT FINISHED =====")
            self.signal_log.emit(result.get("summary", ""))
            self.signal_log.emit(f"(steps: {result.get('steps', 0)}, success: {result.get('success', False)})")
            try:
                speak_ultron(result.get("summary", "")[:400])
            except Exception:
                pass

        threading.Thread(target=worker, daemon=True).start()

    def stop_agent(self):
        if self._stop_event is not None:
            self._stop_event.set()
            self.signal_log.emit("⏹ Stop signal sent. Ultron will halt after the current step.")


class JarvisUltronDashboard(QMainWindow):
    """100% Black and Electric Blue Ultron Workspace Window"""
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Window
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)

        # Central Black & Electric Blue Container Widget
        self.central_widget = BlackBlueUltronGlassWidget(self)
        self.setCentralWidget(self.central_widget)

        main_layout = QVBoxLayout(self.central_widget)
        main_layout.setContentsMargins(18, 14, 18, 16)
        main_layout.setSpacing(10)

        # -------------------------------------------------------------
        # 1. TOP SYSTEM STATUS BAR
        # -------------------------------------------------------------
        top_bar = QHBoxLayout()
        top_bar.setContentsMargins(0, 0, 0, 0)

        title_lbl = QLabel("⚡ ULTRON AUTONOMOUS SYSTEM // BLACK & BLUE CYBERNETIC ENGINE")
        title_lbl.setStyleSheet("""
            QLabel {
                color: #00F0FF;
                font-family: 'Consolas', 'Segoe UI';
                font-size: 13px;
                font-weight: 800;
                letter-spacing: 2px;
            }
        """)

        self.clock_lbl = QLabel()
        self.clock_lbl.setStyleSheet("""
            QLabel {
                color: #FFFFFF;
                font-family: 'Consolas';
                font-size: 11px;
                font-weight: bold;
                background-color: rgba(0, 240, 255, 20);
                border: 1px solid rgba(0, 240, 255, 60);
                border-radius: 8px;
                padding: 4px 10px;
            }
        """)
        self._update_clock()

        timer_clock = QTimer(self)
        timer_clock.timeout.connect(self._update_clock)
        timer_clock.start(1000)

        sec_badge = QLabel("🧠 PERSISTENT SQLITE BRAIN ACTIVE")
        sec_badge.setStyleSheet("""
            QLabel {
                color: #00FF66;
                font-size: 10px;
                font-family: 'Consolas';
                font-weight: bold;
                background-color: rgba(0, 255, 102, 15);
                border: 1px solid rgba(0, 255, 102, 40);
                border-radius: 8px;
                padding: 4px 8px;
            }
        """)

        btn_show_desktop = QPushButton("🖥️ SHOW DESKTOP")
        btn_show_desktop.setStyleSheet(self._top_btn_style())
        btn_show_desktop.clicked.connect(self.minimize_all_subwindows)

        btn_min_top = QPushButton("🗕 MINIMIZE ULTRON")
        btn_min_top.setStyleSheet(self._top_btn_style())
        btn_min_top.clicked.connect(self.showMinimized)

        top_bar.addWidget(title_lbl)
        top_bar.addStretch()
        top_bar.addWidget(self.clock_lbl)
        top_bar.addWidget(sec_badge)
        top_bar.addWidget(btn_show_desktop)
        top_bar.addWidget(btn_min_top)

        # -------------------------------------------------------------
        # 2. CENTER DESKTOP MDI AREA
        # -------------------------------------------------------------
        self.mdi_area = QMdiArea()
        self.mdi_area.setStyleSheet("""
            QMdiArea, QMdiArea > QWidget, QMdiArea QWidget {
                background: transparent;
                border: none;
            }
        """)
        self.mdi_area.viewport().setStyleSheet("background: transparent;")
        self.mdi_area.setBackground(Qt.BrushStyle.NoBrush)

        # -------------------------------------------------------------
        # 3. BOTTOM TASKBAR DOCK
        # -------------------------------------------------------------
        taskbar = QHBoxLayout()
        taskbar.setSpacing(8)

        btn_mem = QPushButton("🧠 ULTRON BRAIN EXPLORER")
        btn_mem.setStyleSheet(self._taskbar_btn_style())
        btn_mem.clicked.connect(self.open_memory_window)

        btn_vault = QPushButton("📁 ULTRON NTFY VAULT")
        btn_vault.setStyleSheet(self._taskbar_btn_style())
        btn_vault.clicked.connect(self.open_vault_window)

        btn_study = QPushButton("📖 STUDY MODE")
        btn_study.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 240, 255, 35);
                color: #FFFFFF;
                border: 1.5px solid #00F0FF;
                border-radius: 10px;
                padding: 7px 12px;
                font-family: 'Consolas';
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(0, 240, 255, 80);
            }
        """)
        btn_study.clicked.connect(lambda: self._run_macro("study mode"))

        btn_agent = QPushButton("🤖 AGENT")
        btn_agent.setStyleSheet(self._taskbar_btn_style())
        btn_agent.clicked.connect(self.open_agent_window)

        btn_term = QPushButton("⚡ AUTONOMOUS TERMINAL")
        btn_term.setStyleSheet(self._taskbar_btn_style())
        btn_term.clicked.connect(self.open_terminal_window)

        btn_desktop = QPushButton("🖥️ SHOW DESKTOP")
        btn_desktop.setStyleSheet(self._taskbar_btn_style())
        btn_desktop.clicked.connect(self.minimize_all_subwindows)

        btn_min_os = QPushButton("🗕 MINIMIZE")
        btn_min_os.setStyleSheet(self._taskbar_btn_style())
        btn_min_os.clicked.connect(self.showMinimized)

        btn_change_pin = QPushButton("🔑 CHANGE PIN")
        btn_change_pin.setStyleSheet(self._taskbar_btn_style())
        btn_change_pin.clicked.connect(self.open_change_pin_dialog)

        btn_close = QPushButton("🔒 CLOSE ULTRON")
        btn_close.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 51, 102, 30);
                color: #FF3366;
                border: 1.5px solid rgba(255, 51, 102, 90);
                border-radius: 10px;
                padding: 7px 14px;
                font-family: 'Consolas';
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(255, 51, 102, 90);
                color: #FFFFFF;
            }
        """)
        btn_close.clicked.connect(self.close)

        taskbar.addWidget(btn_mem)
        taskbar.addWidget(btn_vault)
        taskbar.addWidget(btn_study)
        taskbar.addWidget(btn_agent)
        taskbar.addWidget(btn_term)
        taskbar.addWidget(btn_desktop)
        taskbar.addStretch()
        taskbar.addWidget(btn_change_pin)
        taskbar.addWidget(btn_min_os)
        taskbar.addWidget(btn_close)

        main_layout.addLayout(top_bar)
        main_layout.addWidget(self.mdi_area, 1)
        main_layout.addLayout(taskbar)

        # Open Default Memory Explorer Window on launch
        self.open_memory_window()

        speak_ultron("ULTRON Autonomous Engine online, Boss.")

    def _run_macro(self, macro_name):
        from ultron import execute_ultron_macro
        execute_ultron_macro(macro_name)

    def open_change_pin_dialog(self):
        from ui.ultron_pin_dialog import JarvisUltronChangePinDialog
        dlg = JarvisUltronChangePinDialog(self)
        dlg.move(self.x() + (self.width() - dlg.width()) // 2,
                 self.y() + (self.height() - dlg.height()) // 2)
        dlg.raise_()
        dlg.activateWindow()
        dlg.exec()

    def _top_btn_style(self):
        return """
            QPushButton {
                background-color: rgba(0, 240, 255, 20); color: #00F0FF;
                border: 1px solid rgba(0, 240, 255, 60); border-radius: 8px; padding: 4px 10px; font-family: 'Consolas'; font-size: 10px; font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(0, 240, 255, 70); color: #FFFFFF; }
        """

    def _taskbar_btn_style(self):
        return """
            QPushButton {
                background-color: rgba(0, 240, 255, 20);
                color: #00F0FF;
                border: 1.5px solid rgba(0, 240, 255, 70);
                border-radius: 10px;
                padding: 7px 12px;
                font-family: 'Consolas';
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(0, 240, 255, 70);
                color: #FFFFFF;
            }
        """

    def _update_clock(self):
        self.clock_lbl.setText(time.strftime("%a %d %b | %I:%M:%S %p"))

    def minimize_all_subwindows(self):
        for sub in self.mdi_area.subWindowList():
            sub.showMinimized()

    def open_memory_window(self):
        w = UltronMemoryManagerWindow()
        sub = self.mdi_area.addSubWindow(w)
        sub.setWindowTitle("🧠 Ultron Long-Term Memory Explorer")
        sub.setMinimumSize(580, 380)
        sub.setStyleSheet("background-color: #020A14; color: #FFFFFF; border: 1px solid #00F0FF;")
        sub.show()

    def open_vault_window(self):
        w = UltronDocumentVaultWindow()
        sub = self.mdi_area.addSubWindow(w)
        sub.setWindowTitle("📁 Ultron Secret Ntfy Document Vault")
        sub.setMinimumSize(540, 350)
        sub.setStyleSheet("background-color: #020A14; color: #FFFFFF; border: 1px solid #00F0FF;")
        sub.show()

    def open_terminal_window(self):
        w = UltronTerminalWindow()
        sub = self.mdi_area.addSubWindow(w)
        sub.setWindowTitle("⚡ Ultron Autonomous Macro Terminal")
        sub.setMinimumSize(540, 350)
        sub.setStyleSheet("background-color: #020A14; color: #FFFFFF; border: 1px solid #00F0FF;")
        sub.show()

    def open_agent_window(self):
        w = UltronAgentWindow()
        sub = self.mdi_area.addSubWindow(w)
        sub.setWindowTitle("🤖 Ultron Autonomous Coding Agent")
        sub.setMinimumSize(680, 460)
        sub.setStyleSheet("background-color: #020A14; color: #FFFFFF; border: 1px solid #00F0FF;")
        sub.show()
