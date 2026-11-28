"""
Theme & Design System for Iron Man Stark HUD + Cyber Matrix UI
"""

from PySide6.QtGui import QColor, QFont

class Theme:
    # -----------------------------
    # Stark HUD & Cyber Palette
    # -----------------------------
    CYAN_STARK = QColor(0, 240, 255)     # Iron Man Arc Reactor Cyan (#00F0FF)
    GREEN_MATRIX = QColor(0, 255, 102)   # Matrix Cyber Green (#00FF66)
    NEON_GREEN = QColor(0, 230, 118)     # Secondary Cyber Green (#00E676)
    PURPLE_AI = QColor(157, 78, 221)     # Ollama AI Thinking
    GOLD_WARN = QColor(255, 215, 0)      # Speaking Accent
    RED_ALERT = QColor(255, 51, 102)     # Alert / Error

    # Backgrounds
    BG_DARK = QColor(6, 12, 16)          # Deep Cyber Dark
    BG_GLASS = "rgba(6, 14, 18, 245)"    # Dark Translucent Glass
    BORDER_CYAN = "rgba(0, 240, 255, 120)"

    # State Colors
    STATE_COLORS = {
        "idle": CYAN_STARK,
        "listening": GREEN_MATRIX,
        "thinking": PURPLE_AI,
        "speaking": GOLD_WARN,
        "error": RED_ALERT,
        "success": GREEN_MATRIX,
        "face_scan": GREEN_MATRIX
    }

    # Fonts
    FONT_TITLE = QFont("Consolas", 12, QFont.Weight.Bold)
    FONT_HUD = QFont("Consolas", 10, QFont.Weight.Normal)

    # Stylesheets
    MAIN_WINDOW_STYLE = """
        QWidget#CentralWidget {
            background-color: rgba(6, 14, 18, 245);
            border: 2px solid rgba(0, 240, 255, 120);
            border-radius: 20px;
        }
    """

    STATUS_BADGE_STYLE = """
        QLabel {
            color: #00F0FF;
            font-size: 11px;
            font-family: 'Consolas', 'Segoe UI';
            font-weight: 700;
            background-color: rgba(0, 240, 255, 18);
            border: 1px solid rgba(0, 240, 255, 80);
            border-radius: 8px;
            padding: 4px 8px;
        }
    """
