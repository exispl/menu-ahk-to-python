from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QGridLayout,
    QFrame, QApplication
)
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QPoint, QEasingCurve, QRect
from PyQt6.QtGui import QFont, QColor, QCursor

class SideWidget(QWidget):
    def __init__(self, name, icon_text, label_text, color, y_pos, callback=None):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self.expanded_w = 200
        self.collapsed_w = 50
        self.h = 50

        screen = QApplication.primaryScreen().geometry()
        self.screen_w = screen.width()

        self.base_y = y_pos
        self.current_w = self.collapsed_w

        self.resize(self.expanded_w, self.h)
        self.move(self.screen_w - self.collapsed_w, self.base_y)

        # Frame
        self.frame = QFrame(self)
        self.frame.setGeometry(0, 0, self.expanded_w, self.h)
        self.frame.setStyleSheet(f"background-color: {color}; border-top-left-radius: 10px; border-bottom-left-radius: 10px;")

        # Icon
        self.lbl_icon = QLabel(icon_text, self.frame)
        self.lbl_icon.setGeometry(0, 0, 50, 50) # Relative to frame left? No, frame moves.
        # Logic: Frame is full width. When collapsed, only left part (0-50) is visible?
        # Actually, if we move the window to (ScreenW - 50), we see the LEFT 50px of the window.
        # So Icon should be at 0. Label at 50.
        self.lbl_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_icon.setStyleSheet("color: white; font-weight: bold; font-size: 14px;")

        # Label
        self.lbl_text = QLabel(label_text, self.frame)
        self.lbl_text.setGeometry(50, 0, 150, 50)
        self.lbl_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_text.setStyleSheet("color: white; font-weight: bold; font-size: 12px;")

        # Click
        self.overlay = QPushButton(self.frame)
        self.overlay.setGeometry(0, 0, self.expanded_w, self.h)
        self.overlay.setStyleSheet("background: transparent; border: none;")
        if callback:
            self.overlay.clicked.connect(callback)

        # Hover Timer
        self.hover_timer = QTimer(self)
        self.hover_timer.timeout.connect(self.check_hover)
        self.hover_timer.start(50)

        self.is_expanded = False

    def check_hover(self):
        pos = QCursor.pos()
        # Check if mouse is inside window rect
        rect = self.geometry()
        # Add buffer
        buffer = 20
        expanded_rect = QRect(self.screen_w - self.expanded_w - buffer, self.base_y - buffer,
                              self.expanded_w + buffer*2, self.h + buffer*2)

        if expanded_rect.contains(pos):
            if not self.is_expanded:
                self.animate(True)
        else:
            if self.is_expanded:
                self.animate(False)

    def animate(self, expand):
        self.is_expanded = expand
        start = self.x()
        end = self.screen_w - self.expanded_w if expand else self.screen_w - self.collapsed_w

        # Simple animation via move (QPropertyAnimation is better but move is enough for simple slide)
        # We'll use QPropertyAnimation on geometry? No, just pos.
        self.anim = QPropertyAnimation(self, b"pos")
        self.anim.setDuration(200)
        self.anim.setStartValue(QPoint(start, self.base_y))
        self.anim.setEndValue(QPoint(end, self.base_y))
        self.anim.setEasingCurve(QEasingCurve.Type.OutQuad)
        self.anim.start()


class ErrorPalette(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setStyleSheet("background-color: white; border: 1px solid black;")

        layout = QGridLayout()
        self.setLayout(layout)

        items = [
            ("75 Kamera", "red"), ("13 Werkzeug", "red"), ("20 Masch. Stör", "black"), ("72 Metall", "red"),
            ("18 Technisches", "red"), ("19 Störungsbes.", "magenta"), ("15 Masch. Defekt", "red"), ("17 Qualität", "red")
        ]

        row = 0
        col = 0
        for text, color in items:
            btn = QPushButton(text)
            btn.setFixedSize(100, 50)
            btn.setStyleSheet(f"background-color: {color}; color: white; font-weight: bold;")
            btn.clicked.connect(lambda checked, t=text: self.copy_and_close(t))
            layout.addWidget(btn, row, col)
            col += 1
            if col > 3:
                col = 0
                row += 1

        self.resize(450, 200)
        # Center on mouse
        pos = QCursor.pos()
        self.move(pos.x(), pos.y())

    def copy_and_close(self, text):
        QApplication.clipboard().setText(text)
        self.close()

class StandbyOverlay(QWidget):
    wake_signal = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        screen = QApplication.primaryScreen().geometry()
        w = 200
        h = 50
        x = (screen.width() - w) // 2
        y = -20 # Partially hidden

        self.setGeometry(x, y, w, h)

        self.lbl = QLabel("", self)
        self.lbl.setGeometry(0, 0, w, h)
        self.lbl.setStyleSheet("background-color: silver; border-bottom-left-radius: 20px; border-bottom-right-radius: 20px;")
        self.lbl.setWindowOpacity(0.8)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.check_hover)
        self.timer.start(100)

    def check_hover(self):
        if self.underMouse():
            self.wake_signal.emit()
            self.close()
