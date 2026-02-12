import sys
import datetime
from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QLineEdit, QApplication, QFrame, QGridLayout, QScrollArea, QGraphicsDropShadowEffect
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QPoint
from PyQt6.QtGui import QFont, QColor, QPixmap, QCursor

from src.config import (
    STATION_CONFIG, LOG_BASE_DIR, NETWORK_LOG, IMG_DIR, IMG_APP_DIR,
    ICO_GUARDUS, PNG_NAV_GREEN, PNG_OK, PNG_CANCEL, PNG_HELP,
    LOGIN_GUI_W, LOGIN_GUI_H, USER_DB
)
from src.state import State
from src.utils.logger import Logger

# ==============================================================================
# Terminal Selection Window (WyborTerminala)
# ==============================================================================
class TerminalSelectionWindow(QWidget):
    terminal_selected = pyqtSignal(str) # Signal when terminal is chosen

    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # Initial Size (Config says 542 x 1130, scaled)
        self.width_ = 542
        self.height_ = 1130
        self.resize(self.width_, self.height_)

        # Timer
        self.countdown = 10
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_timer)

        self.init_ui()
        self.timer.start(1000)

    def init_ui(self):
        # Main Frame (Green Border/Background)
        self.frame = QFrame(self)
        self.frame.setGeometry(0, 0, self.width_, self.height_)
        self.frame.setStyleSheet("""
            QFrame {
                background-color: green;
                border-radius: 25px;
            }
        """)

        # Inner White Area
        self.inner = QFrame(self.frame)
        self.inner.setGeometry(3, 3, self.width_ - 6, self.height_ - 6)
        self.inner.setStyleSheet("background-color: white; border-radius: 22px;")

        # Top Skip Bar "Überspringen"
        self.skip_btn = QPushButton("Überspringen", self.inner)
        self.skip_btn.setGeometry(0, 0, self.width_ - 6, 35)
        self.skip_btn.setStyleSheet("""
            background-color: gray; color: white;
            font-size: 14px; font-weight: bold; border-top-left-radius: 22px; border-top-right-radius: 22px;
        """)
        self.skip_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.skip_btn.clicked.connect(lambda: self.select_terminal("BB511"))

        # Input Field (Hidden/Visible for auto-select)
        self.input_field = QLineEdit(self.inner)
        self.input_field.setGeometry(10, 40, 100, 30)
        self.input_field.setPlaceholderText("Scan...")
        # Move off-screen or keep visible? AHK says "x-100".
        # We'll keep it visible for debug/fallback typing, but small.
        self.input_field.textChanged.connect(self.handle_input)
        self.input_field.setFocus()

        # Layout for Terminals
        # AHK logic: absolute positioning based on STATION_CONFIG
        # We will replicate the visual groups manually or via absolute pos.

        # TermList order from AHK
        term_list = ["BB519", "BB518", "BB517", "BB516", "BB515", "BB514", "BB511", "BB58", "BB57", "BB54",
            "BB53", "BB52", "BB51", "BB50", "BB59"]

        # Coordinates logic from AHK (approximated)
        # Left Side (X ~ 20-380), Right Side (X ~ 20-380 relative swap)
        # AHK script does a swap logic: if Side==L, CurrX = 380 (Right of left block?).
        # Let's just use the STATION_CONFIG 'x' and 'y' directly, maybe scaled.
        # Wait, AHK script says:
        # StationConfig["BB519"] = { x: 20, y: 80 ... }
        # Loop checks: if Side=="L" -> CurrX = 380, RY += ...
        # If Side=="R" -> CurrX = 20, LY += ...
        # This seems like it FLIPS the sides visually?
        # "Zamień te Terminale stronami" (Swap these terminals sides).
        # Okay, I will implement the swap logic.

        ly = 80
        ry = 80
        cy = 140

        btn_w = 140
        btn_h = 35
        gap = 85

        font_btn = QFont("Segoe UI", 10, QFont.Weight.Bold)
        font_info = QFont("Segoe UI", 8)

        # Get statuses once
        statuses = Logger.get_all_term_statuses()

        for term in term_list:
            if term not in STATION_CONFIG:
                continue
            data = STATION_CONFIG[term]

            curr_x = 0
            curr_y = 0

            if data["side"] == "L":
                curr_x = 380
                curr_y = ry
                ry += btn_h + gap + 5
            elif data["side"] == "R":
                curr_x = 20
                curr_y = ly
                ly += btn_h + gap + 5
            else: # Center
                curr_x = 200
                curr_y = cy
                cy += 120

            # Button Text
            btn_text = term
            if term == "BB59": btn_text = "← " + btn_text
            if term == "BB50": btn_text = btn_text + " →"

            # Status Check
            status = statuses.get(term, {})
            # AHK: Color Grading Green/Orange/Gray based on Diff
            # Python datetime logic
            diff = 999
            if "full_ts" in status:
                try:
                    ts = datetime.datetime.strptime(status["full_ts"], "%d.%m.%Y %H:%M:%S")
                    diff = int((datetime.datetime.now() - ts).total_seconds() / 60)
                except: pass

            # Color Logic
            bg_color = "#F0F0F0" # Default
            text_color = "black"

            is_active = (diff < 480) # 8 hours
            is_fresh = (diff < 15)

            if is_active:
                if diff > 480: # Old (Gray) - wait logic overlap? AHK: > 480 is Old/Gray
                    bg_color = "silver"
                    text_color = "gray"
                elif diff > 240: # 4h-8h
                    bg_color = "#FFD700" # Gold/Yellow
                elif diff > 60:
                    bg_color = "#FFD700"
                else:
                    bg_color = "#4CAF50" # Green
                    text_color = "white"

            btn = QPushButton(btn_text, self.inner)
            btn.setGeometry(curr_x, curr_y, btn_w, btn_h)
            btn.setFont(font_btn)
            btn.setStyleSheet(f"background-color: {bg_color}; color: {text_color}; border: 1px solid gray;")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)

            # Use closure to capture term
            # Python loop variable capturing issue -> use default arg
            btn.clicked.connect(lambda checked, t=term: self.select_terminal(t))

            # Info Text (User + Time)
            text_y = curr_y + btn_h

            user_str = status.get("user", "")
            user_display = user_str.replace("sog", "").strip()[:7]
            if len(user_display) > 7: user_display += ".."

            if user_display:
                lbl_user = QLabel(user_display, self.inner)
                lbl_user.setGeometry(curr_x, text_y, btn_w, 20)
                lbl_user.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
                lbl_user.setStyleSheet("color: #404040; background: transparent;")

                # Time
                time_str = f"{diff} min."
                lbl_time = QLabel(time_str, self.inner)
                lbl_time.setGeometry(curr_x, text_y, btn_w, 20)
                lbl_time.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                lbl_time.setFont(font_info)
                lbl_time.setStyleSheet("color: gray; background: transparent;")

                text_y += 20
            else:
                text_y += 20

            # Machines
            mach_str = data["mach"]
            machs = mach_str.split()
            mach_y = text_y

            for m in machs:
                if not m: continue
                prefix = "MA" + (m[-4:] if len(m) > 4 else m)
                suffix = m[-2:] if len(m) >= 2 else ""

                # Prefix Label
                lbl_p = QLabel(prefix, self.inner)
                lbl_p.setGeometry(curr_x + 8, mach_y, btn_w - 12, 15)
                lbl_p.setFont(QFont("Segoe UI", 9))
                lbl_p.setStyleSheet("color: gray; background: transparent;")

                # Suffix Label
                if suffix:
                    lbl_s = QLabel(suffix, self.inner)
                    lbl_s.setGeometry(curr_x + 8 + 40, mach_y, 30, 15)
                    lbl_s.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                    lbl_s.setStyleSheet("color: #404040; background: transparent;")

                mach_y += 15

        # Timer Text at bottom
        self.timer_lbl = QLabel("10", self.inner)
        self.timer_lbl.setGeometry(0, self.height_ - 40, self.width_, 30)
        self.timer_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.timer_lbl.setFont(QFont("Segoe UI", 16))
        self.timer_lbl.setStyleSheet("color: silver;")

    def update_timer(self):
        self.countdown -= 1
        self.timer_lbl.setText(str(self.countdown))
        if self.countdown <= 0:
            self.timer.stop()
            self.select_terminal("BB511") # Default

    def handle_input(self, text):
        # Auto-select if input matches suffix of machine
        if len(text) < 2: return

        # Stop timer on interaction
        self.timer.stop()
        self.timer_lbl.setText("")

        for term, data in STATION_CONFIG.items():
            machs = data["mach"].split()
            for m in machs:
                if m and m.endswith(text):
                    self.select_terminal(term)
                    return

    def select_terminal(self, term):
        self.timer.stop()
        self.terminal_selected.emit(term)
        self.close()


# ==============================================================================
# Login Window (WyborUzytkownika)
# ==============================================================================
class LoginWindow(QWidget):
    login_success = pyqtSignal() # Signal when logged in

    def __init__(self, terminal_name):
        super().__init__()
        self.terminal_name = terminal_name
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # Dimensions
        self.w = LOGIN_GUI_W
        self.h = LOGIN_GUI_H
        self.frame_padding = 7
        self.total_w = self.w + (self.frame_padding * 2)
        self.total_h = self.h + (self.frame_padding * 2) + 40

        self.resize(self.total_w, self.total_h)
        self.center_on_screen()

        self.prefix = "s o g"

        self.init_ui()

    def center_on_screen(self):
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - self.total_w) // 2
        y = (screen.height() - self.total_h) // 2
        self.move(x, y)

    def init_ui(self):
        # Outer Frame (White)
        self.frame = QFrame(self)
        self.frame.setGeometry(0, 0, self.total_w, self.total_h)
        self.frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 5px;
                border: 1px solid lightgray;
            }
        """)

        fx = self.frame_padding
        fy = self.frame_padding

        # Header (Blue Bar)
        self.header = QLabel(self.frame)
        self.header.setGeometry(fx, fy, self.w, 25)
        self.header.setStyleSheet("background-color: #003589;")

        # Title
        self.title = QLabel("Anmeldung (Terminal 12er)", self.frame)
        self.title.setGeometry(fx + 45, fy + 2, 240, 20)
        self.title.setStyleSheet("color: white; font-weight: bold; background: transparent; font-size: 13px;")

        # Close Button X
        self.btn_close = QPushButton("X", self.frame)
        self.btn_close.setGeometry(fx + self.w - 20, fy + 2, 20, 20)
        self.btn_close.setStyleSheet("color: white; font-weight: bold; border: none; background: transparent;")
        self.btn_close.clicked.connect(self.close)

        # Green Dot (Prefix Toggle)
        # Using a button with green background for now
        self.btn_dot = QPushButton("", self.frame)
        self.btn_dot.setGeometry(fx + 26, fy + 5, 14, 14)
        self.btn_dot.setStyleSheet("background-color: #00FF00; border-radius: 7px; border: none;")
        self.btn_dot.setToolTip("Click to toggle prefix")
        self.btn_dot.clicked.connect(self.toggle_prefix)

        # Prefix Display (Hidden in AHK, but useful for debug/status)
        self.lbl_prefix = QLabel(self.prefix, self.frame)
        self.lbl_prefix.setGeometry(fx + 26, fy + 25, 40, 10)
        self.lbl_prefix.setStyleSheet("font-size: 8px; color: gray; background: transparent;")

        # User Input
        start_y = 45 + fy
        lbl_user = QLabel("Benutzername", self.frame)
        lbl_user.setGeometry(fx + 10, start_y, 80, 20)
        lbl_user.setStyleSheet("color: black; background: transparent;")

        # Default value from config/last user
        self.edt_user = QLineEdit(self.frame)
        self.edt_user.setGeometry(fx + 100, start_y - 3, 200, 20)
        self.edt_user.setText("1917")
        self.edt_user.setFocus()
        self.edt_user.returnPressed.connect(self.submit_login)

        # Password Input
        pass_y = start_y + 30
        lbl_pass = QLabel("Kennwort", self.frame)
        lbl_pass.setGeometry(fx + 10, pass_y, 80, 20)
        lbl_pass.setStyleSheet("color: black; background: transparent;")

        self.edt_pass = QLineEdit(self.frame)
        self.edt_pass.setGeometry(fx + 100, pass_y - 3, 200, 20)
        self.edt_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.edt_pass.returnPressed.connect(self.submit_login)

        # Buttons
        btn_y = pass_y + 40
        btn_x = fx + 20

        self.btn_ok = QPushButton("OK", self.frame)
        self.btn_ok.setGeometry(btn_x, btn_y, 30, 20)
        self.btn_ok.setStyleSheet("color: green; font-weight: bold;")
        self.btn_ok.clicked.connect(self.submit_login)

        self.btn_cancel = QPushButton("X", self.frame)
        self.btn_cancel.setGeometry(btn_x + 40, btn_y, 30, 20)
        self.btn_cancel.setStyleSheet("color: red; font-weight: bold;")
        self.btn_cancel.clicked.connect(self.close)

        self.btn_help = QPushButton("?", self.frame)
        self.btn_help.setGeometry(btn_x + 80, btn_y, 32, 20)
        self.btn_help.setStyleSheet("color: blue; font-weight: bold;")

        # Footer
        footer_y = btn_y + 30

        # Last Log Info
        self.lbl_last_user = QLabel("User: None", self.frame)
        self.lbl_last_user.setGeometry(fx + 15, footer_y, 200, 20)
        self.lbl_last_user.setStyleSheet("color: black; background: transparent;")

        self.lbl_term = QLabel(self.terminal_name, self.frame)
        self.lbl_term.setGeometry(self.total_w - 200, footer_y, 180, 25)
        self.lbl_term.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.lbl_term.setStyleSheet("color: black; font-size: 14px; background: transparent;")

        # Machines
        mach_str = ""
        if self.terminal_name in STATION_CONFIG:
            mach_str = STATION_CONFIG[self.terminal_name]["mach"]

        self.lbl_mach = QLabel(mach_str, self.frame)
        self.lbl_mach.setGeometry(self.total_w - 200, footer_y + 25, 180, 50)
        self.lbl_mach.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
        self.lbl_mach.setStyleSheet("color: #404040; font-size: 10px; background: transparent;")
        self.lbl_mach.setWordWrap(True)

    def toggle_prefix(self):
        if self.prefix == "s o g":
            self.prefix = "LK"
        elif self.prefix == "LK":
            self.prefix = ""
        else:
            self.prefix = "s o g"
        self.lbl_prefix.setText(self.prefix)

    def submit_login(self):
        raw_val = self.edt_user.text()

        # Special Logic: ;50 or <50 or >50
        # AHK: ^[;<>](\d+)
        if len(raw_val) > 1 and raw_val[0] in [';', '<', '>'] and raw_val[1:].isdigit():
            mach_num = raw_val[1:]
            found_term = ""
            for term, data in STATION_CONFIG.items():
                machs = data["mach"].split()
                for m in machs:
                    if m.endswith(mach_num):
                        found_term = term
                        break
                if found_term: break

            if found_term:
                QApplication.clipboard().setText(found_term)
                Logger.log_system(f"Found Term {found_term} for {mach_num}")
                # AHK: TerminalBB := FoundTerm, CleanID := " " (Space)
                # Switch context?
                State.terminal_bb = found_term
                self.terminal_name = found_term # update local
                self.lbl_term.setText(found_term)
                # Proceed as User = Space
                clean_id = " "
                self.prefix = "" # Clear prefix
            else:
                return # Not found, stay open

        else:
            clean_id = raw_val.lower().replace("sog", "").strip()

        clean_prefix = self.prefix.replace(" ", "")

        # User Name Lookup
        user_name = clean_id
        if clean_id in USER_DB:
            user_name = USER_DB[clean_id]["name"]
        elif clean_id == "":
            user_name = "Unknown"

        # Update State
        State.terminal_bb = self.terminal_name
        State.current_user_name = user_name
        State.current_sog = (clean_prefix + clean_id) if clean_id else "Brak"
        State.dashboard_allowed = True

        # Log
        Logger.save_last_log(State.terminal_bb, State.current_user_name)
        Logger.log_system(f"Logged in: {State.current_user_name}")

        self.login_success.emit()
        self.close()

    # Drag window logic
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.old_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if hasattr(self, 'old_pos'):
            delta = QPoint(event.globalPosition().toPoint() - self.old_pos)
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self.old_pos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event):
        if hasattr(self, 'old_pos'):
            del self.old_pos
