import datetime
from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLineEdit, QCheckBox, QStackedWidget, QTableWidget, QTableWidgetItem,
    QHeaderView, QFrame, QApplication, QMainWindow
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QPoint
from PyQt6.QtGui import QFont, QColor, QCursor, QAction

from src.config import (
    DASHBOARD_WIDTH, DASHBOARD_HEIGHT, LOG_BASE_DIR, NETWORK_LOG,
    IMG_DIR, IMG_APP_DIR, STATION_CONFIG, USER_DB, GUI_SCALE
)
from src.state import State
from src.utils.logger import Logger
from src.utils.system import SystemUtils

class DashboardWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("GuardUs Helper")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)

        # Determine Theme (White default)
        self.setStyleSheet("background-color: white; font-family: 'Segoe UI';")

        self.width_ = DASHBOARD_WIDTH
        self.height_ = DASHBOARD_HEIGHT
        self.resize(self.width_, self.height_)

        # Central Widget
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        # Main Layout (Absolute or VBox)
        # Using Absolute for 1-to-1 match

        self.init_ui()

        # Timer for Network Scan
        self.scan_timer = QTimer(self)
        self.scan_timer.timeout.connect(self.scan_network)
        self.scan_timer.start(2000)

    def init_ui(self):
        # Header (Blue Bar)
        self.header = QLabel(self.central_widget)
        self.header.setGeometry(0, 0, self.width_, 40)
        self.header.setStyleSheet("background-color: #000080;") # Accent Color

        # Title
        self.title = QLabel("Terminal (t12er) Anmeldung", self.central_widget)
        self.title.setGeometry(80, 9, 500, 30)
        self.title.setStyleSheet("color: white; font-size: 14px; font-weight: bold; background: transparent;")

        # Close Button
        self.btn_close = QPushButton("X", self.central_widget)
        self.btn_close.setGeometry(self.width_ - 60, 4, 30, 35)
        self.btn_close.setStyleSheet("color: white; font-weight: bold; background: #000080; border: none; font-size: 14px;")
        self.btn_close.clicked.connect(self.hide) # Minimize

        # Pages Stack
        self.pages = QStackedWidget(self.central_widget)
        self.pages.setGeometry(0, 40, self.width_, self.height_ - 40)

        # Create Pages
        self.page1 = QWidget()
        self.page2 = QWidget()
        self.page3 = QWidget()
        self.page4 = QWidget()

        self.pages.addWidget(self.page1)
        self.pages.addWidget(self.page2)
        self.pages.addWidget(self.page3)
        self.pages.addWidget(self.page4)

        self.init_page1()
        self.init_page2()
        self.init_page3()
        self.init_page4()

        # Initial Page
        self.pages.setCurrentIndex(0)

        # Global Shortuts for Page Nav
        # Handled in main.py via keyboard hook or here via keyPressEvent?
        # AHK: PgUp/PgDn.

    def keyPressEvent(self, event):
        key = event.key()
        modifiers = event.modifiers()

        if key == Qt.Key.Key_PageUp:
            idx = self.pages.currentIndex() - 1
            if idx < 0: idx = 3
            self.pages.setCurrentIndex(idx)
        elif key == Qt.Key.Key_PageDown:
            idx = self.pages.currentIndex() + 1
            if idx > 3: idx = 0
            self.pages.setCurrentIndex(idx)
        elif key == Qt.Key.Key_Escape:
            self.hide()

        # Dashboard Hotkeys (F1-F9, Ctrl+F11, etc)
        elif key == Qt.Key.Key_F1: SystemUtils.open_browser("msedge.exe")
        elif key == Qt.Key.Key_F2: SystemUtils.open_browser("https://word.cloud.microsoft/?wdOrigin=OFFICECOM-WEB.APPBAR", private=True)
        elif key == Qt.Key.Key_F3: SystemUtils.open_browser("https://m365.cloud.microsoft/notebooks", private=True)
        elif key == Qt.Key.Key_F4: SystemUtils.open_browser("", private=True)
        elif key == Qt.Key.Key_F5: SystemUtils.open_browser("notepad.exe")
        elif key == Qt.Key.Key_F6:
            if State.sog_gui: State.sog_gui.show()
        elif key == Qt.Key.Key_F7: self.pages.setCurrentIndex(1) # Network Page
        elif key == Qt.Key.Key_F8: self.scan_network()
        elif key == Qt.Key.Key_F9:
            # Check Ctrl modifier? No, AHK says F9 -> Logs
            if modifiers & Qt.KeyboardModifier.ControlModifier:
                 QApplication.quit() # Panic Key Ctrl+F9
            else:
                 SystemUtils.open_browser(LOG_BASE_DIR)
        elif key == Qt.Key.Key_F11:
            if modifiers & Qt.KeyboardModifier.ControlModifier:
                # Change Terminal
                self.hide()
                # Show Term Select (Requires reference? Handled via main signal/state?)
                pass # TODO: Implement Change Terminal Logic properly

    # ==========================================================================
    # Page 1: Logs & Actions
    # ==========================================================================
    def init_page1(self):
        # Top Action Buttons
        # Columns: Clipboard(20), System(230), Work(440), Tools(650), Ninja(860)
        top_y = 20 # Relative to Page

        # Helper to create button groups
        def add_header(x, y, text, color="blue"):
            lbl = QLabel(text, self.page1)
            lbl.setGeometry(x, y, 150, 20)
            lbl.setStyleSheet(f"color: {color}; font-weight: bold; font-size: 9pt;")

        def add_btn(x, y, text, desc, color, callback=None):
            btn = QLabel(text, self.page1)
            btn.setGeometry(x, y, 40, 40)
            btn.setAlignment(Qt.AlignmentFlag.AlignCenter)
            btn.setStyleSheet(f"background-color: {color}; color: white; font-weight: bold; border-radius: 0px;")
            # Click event needs mousePressEvent override or transparent button on top
            # Using transparent button overlay
            overlay = QPushButton(self.page1)
            overlay.setGeometry(x, y, 40, 40)
            overlay.setStyleSheet("background: transparent; border: none;")
            if callback:
                overlay.clicked.connect(callback)

            lbl_desc = QLabel(desc, self.page1)
            lbl_desc.setGeometry(x + 50, y, 110, 35)
            lbl_desc.setStyleSheet("color: black; font-size: 9pt;")

        # Clipboard
        add_header(20, top_y, "CLIPBOARD", "#004D40")
        add_btn(20, top_y + 50, "&&&", "", "#004D40") # KopiujPass3
        add_btn(20, top_y + 100, "&", "", "#00695C") # KopiujPass1
        add_btn(20, top_y + 150, "clear", "", "#00796B") # CzyscSchowek

        # System
        add_header(230, top_y, "SYSTEM", "black")
        add_btn(230, top_y + 50, "6", "Explorer", "#000000")
        add_btn(230, top_y + 100, "7", "CleanRc", "green")
        add_btn(230, top_y + 150, "8", "TaskMgr", "#1A1A1A")
        add_btn(230, top_y + 200, "9", "Log Off", "#333333")

        # Work
        add_header(440, top_y, "WORK", "#00428E")
        add_btn(440, top_y + 100, "F2", "Word", "#00428E")
        add_btn(440, top_y + 150, "F3", "Notes", "#005A9E")
        add_btn(440, top_y + 200, "F4", "Priv", "#0078D7")
        add_btn(440, top_y + 250, "F5", "Notepad", "#42A5F5")

        # Tools
        add_header(650, top_y, "TOOLS", "#3E2723")
        add_btn(650, top_y + 50, "F6", "Log", "#3E2723")
        add_btn(650, top_y + 100, "F7", "Network", "#4E342E")
        add_btn(650, top_y + 150, "F8", "Refresh", "#5D4037")
        add_btn(650, top_y + 200, "F9", "Logs", "#6D4C41")
        add_btn(650, top_y + 250, "Del", "ALL Logs", "#795548")

        # Ninja
        add_header(860, top_y, "NINJA", "#4527A0")
        add_btn(860, top_y + 50, "^F9", "Panic Key!", "#4527A0")
        add_btn(860, top_y + 100, "LogOut", "Logout Links", "#4A148C")
        add_btn(860, top_y + 150, "^F7", "Kill Edge", "#512DA8")
        add_btn(860, top_y + 200, "^F11", "Change Term", "#5E35B1")
        add_btn(860, top_y + 250, "^!T", "T12er Auto", "#7E57C2")
        add_btn(860, top_y + 300, "Rnd2", "Random II", "#7E57C2")

        # Middle Controls (BrowserLock, GPT6, Dashboard)
        mid_y = 360 - 40 # Adjust for stack offset

        btn_000 = QLabel("000000", self.page1)
        btn_000.setGeometry(40, mid_y, 150, 35)
        btn_000.setAlignment(Qt.AlignmentFlag.AlignCenter)
        btn_000.setStyleSheet("background-color: #F5F5F5; color: #404040; border: 1px solid gray;")

        # Envelope / GPT6
        btn_gpt = QLabel("GPT6", self.page1)
        btn_gpt.setGeometry(270, mid_y + 40, 200, 35)
        btn_gpt.setAlignment(Qt.AlignmentFlag.AlignCenter)
        btn_gpt.setStyleSheet("background-color: #404040; color: white; font-weight: bold;")

        # Dashboard Button
        btn_dash = QLabel("Dashboard", self.page1)
        btn_dash.setGeometry(490, mid_y + 40, 250, 35)
        btn_dash.setAlignment(Qt.AlignmentFlag.AlignCenter)
        btn_dash.setStyleSheet("background-color: #FFCC80; color: white;")

        # Logs List
        list_y = 450 - 40
        self.log_table = QTableWidget(self.page1)
        self.log_table.setGeometry(20, list_y + 20, self.width_ - 40, 150)
        self.log_table.setColumnCount(8)
        self.log_table.setHorizontalHeaderLabels(["Active", "Terminal", "Machines", "Time", "Date", "User", "Full Name", "Action"])
        # Columns widths
        self.log_table.setColumnWidth(0, 50)
        self.log_table.setColumnWidth(1, 69)
        self.log_table.setColumnWidth(2, 75)
        self.log_table.setColumnWidth(3, 60)
        self.log_table.setColumnWidth(4, 135)
        self.log_table.setColumnWidth(5, 105)
        self.log_table.setColumnWidth(6, 115)
        self.log_table.horizontalHeader().setSectionResizeMode(7, QHeaderView.ResizeMode.Stretch)

        # Populate Logs
        self.populate_logs()

        # Bottom Buttons (PRODUKTION etc.)
        btn_y = list_y + 20 + 150 + 30 + 20

        # Helper for bottom buttons
        def add_btm_btn(x, text, bg_color, text_color="white", callback=None):
            b = QLabel(text, self.page1)
            b.setGeometry(x, btn_y, 200, 30)
            b.setAlignment(Qt.AlignmentFlag.AlignCenter)
            b.setStyleSheet(f"background-color: {bg_color}; color: {text_color}; font-weight: bold;")

            overlay = QPushButton(self.page1)
            overlay.setGeometry(x, btn_y, 200, 30)
            overlay.setStyleSheet("background: transparent; border: none;")
            overlay.setCursor(Qt.CursorShape.PointingHandCursor)
            if callback:
                overlay.clicked.connect(callback)
            return b

        add_btm_btn(20, "00 PRODUKTION", "#00FFCC", "#404040", lambda: SystemUtils.production_macro())
        add_btm_btn(230, "20 RÜSTEN", "#808080", "white", self.show_rusten_menu)
        add_btm_btn(440, "25 KEIN EINRICHTER", "#FF8C00", "white", self.show_meldung_menu)
        add_btm_btn(650, "19 STÖRUNGEN", "#FF69B4", "white", self.show_storung_menu)
        add_btm_btn(860, "02 ORGANISATION", "#FFD700", "black", self.show_org_menu)

        # Footer
        foot_y = btn_y + 40

        self.chk_f10 = QCheckBox("F10 Script", self.page1)
        self.chk_f10.setGeometry(450, foot_y, 100, 20)
        self.chk_f10.setChecked(True)

        self.chk_ctrl_f10 = QCheckBox("^F10 Active", self.page1)
        self.chk_ctrl_f10.setGeometry(550, foot_y, 100, 20)
        self.chk_ctrl_f10.setChecked(True)

        self.chk_f8 = QCheckBox("F8 Active", self.page1)
        self.chk_f8.setGeometry(650, foot_y, 100, 20)
        self.chk_f8.setChecked(True)

        # Memo Field
        self.memo = QLineEdit(self.page1)
        self.memo.setGeometry(20, foot_y + 65, 810, 60)
        self.memo.setStyleSheet("background-color: white; border: 1px solid gray; font-family: Consolas; color: #CECECE;")

    def show_rusten_menu(self):
        from PyQt6.QtWidgets import QMenu
        menu = QMenu(self)
        menu.addAction("Warten auf die Heiztempel Temp.", lambda: self.copy_to_clipboard("Warten auf die Heiztempel Temp."))
        menu.addAction("Keine HF-Ware", lambda: self.copy_to_clipboard("Keine HF-Ware"))
        menu.exec(QCursor.pos())

    def show_meldung_menu(self):
        from PyQt6.QtWidgets import QMenu
        menu = QMenu(self)
        menu.addAction("25 - Kein Einricher", lambda: self.send_text("25 - Kein Einricher"))
        menu.addAction("20 - Maschine Defekt", lambda: self.send_text("20 - Maschine Defekt"))
        menu.addAction("10 - Material fehlt", lambda: self.send_text("10 - Material fehlt"))
        menu.addAction("15 - Qualitätsprüfung", lambda: self.send_text("15 - Qualitätsprüfung"))
        menu.addAction("99 - Pause", lambda: self.send_text("99 - Pause"))
        menu.exec(QCursor.pos())

    def show_storung_menu(self):
        # Calls the Global Palette from overlays? Or simpler menu?
        # AHK has ShowStorungMenu AND ShowStorungPalette (Right Click).
        # We'll use simple menu for Left Click.
        from PyQt6.QtWidgets import QMenu
        menu = QMenu(self)
        menu.addAction("75 Kamera", lambda: self.copy_to_clipboard("Materialmangel"))
        menu.addAction("13 Werkzeugbruch", lambda: self.copy_to_clipboard("Werkzeugbruch"))
        menu.addAction("20 Maschinenstörung", lambda: self.copy_to_clipboard("Maschinenstörung"))
        menu.addSeparator()
        menu.addAction("Programmierfehler", lambda: self.copy_to_clipboard("Programmierfehler"))
        menu.exec(QCursor.pos())

    def show_org_menu(self):
        from PyQt6.QtWidgets import QMenu
        menu = QMenu(self)
        menu.addAction("Schulung", lambda: self.copy_to_clipboard("Schulung"))
        menu.addAction("Meeting", lambda: self.copy_to_clipboard("Meeting"))
        menu.addAction("Büroarbeit", lambda: self.copy_to_clipboard("Büroarbeit"))
        menu.exec(QCursor.pos())

    def copy_to_clipboard(self, text):
        QApplication.clipboard().setText(text)
        Logger.log_system(f"Copied: {text}")

    def send_text(self, text):
        import pyautogui
        pyautogui.write(text)
        Logger.log_system(f"Sent: {text}")

    def populate_logs(self):
        logs = Logger.get_recent_logs(50)
        # logs is reversed (newest first)
        # But add_log inserts at row 0 (top).
        # So we should iterate reversed logs from oldest to newest if we want them in order?
        # Wait, if logs[0] is newest, and we add logs[0] at top... it stays top.
        # If we iterate [New, Old], add New at Top -> Table: New.
        # Add Old at Top -> Table: Old, New.
        # So order in table becomes Oldest at Top.
        # We want Newest at Top.
        # So we should iterate [Old, New] and add each at Top -> New ends up at Top.
        # logs is [Newest, ..., Oldest].
        # We need to iterate reversed(logs) -> [Oldest, ..., Newest].

        for row in reversed(logs):
            # row is [Terminal, Date, Time, User, Name, Action]
            self.add_log(row)

    def add_log(self, row_data):
        # row_data: [Terminal, Date, Time, User, Name, Text]
        # Table cols: Active, Terminal, Machines, Time, Date, User, Name, Action

        # Check active status
        status = "🟢" # Placeholder

        machines = "Brak"
        if row_data[0] in STATION_CONFIG:
            machines = STATION_CONFIG[row_data[0]]["mach"]

        term = row_data[0]
        date_str = row_data[1]
        time_str = row_data[2]
        user_sog = row_data[3]
        name = row_data[4]
        action = row_data[5]

        # Insert at top (row 0)
        self.log_table.insertRow(0)
        self.log_table.setItem(0, 0, QTableWidgetItem(status))
        self.log_table.setItem(0, 1, QTableWidgetItem(term))
        self.log_table.setItem(0, 2, QTableWidgetItem(machines))
        self.log_table.setItem(0, 3, QTableWidgetItem(time_str)) # Simplified (Time)
        self.log_table.setItem(0, 4, QTableWidgetItem(date_str))
        self.log_table.setItem(0, 5, QTableWidgetItem(user_sog))
        self.log_table.setItem(0, 6, QTableWidgetItem(name))
        self.log_table.setItem(0, 7, QTableWidgetItem(action))

        # Limit rows
        if self.log_table.rowCount() > 50:
            self.log_table.removeRow(50)

    # ==========================================================================
    # Page 2: Network Status
    # ==========================================================================
    def init_page2(self):
        lbl = QLabel("Page 2/4: Network Status", self.page2)
        lbl.setGeometry(20, 20, 200, 20)
        lbl.setStyleSheet("color: gray;")

        self.net_table = QTableWidget(self.page2)
        self.net_table.setGeometry(20, 60, self.width_ - 40, self.height_ - 200)
        self.net_table.setColumnCount(6)
        self.net_table.setHorizontalHeaderLabels(["St", "Terminal", "User", "Machines", "Uptime", "Last Uptime"])
        self.net_table.setColumnWidth(0, 40)
        self.net_table.setColumnWidth(1, 80)
        self.net_table.setColumnWidth(2, 140)
        self.net_table.setColumnWidth(4, 120)
        self.net_table.setColumnWidth(5, 150)
        self.net_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)

    def scan_network(self):
        # Update Network Table
        if self.pages.currentIndex() != 1: # Only if on Page 2
            return

        statuses = Logger.get_all_term_statuses()

        self.net_table.setRowCount(0)

        for term, data in STATION_CONFIG.items():
            row = self.net_table.rowCount()
            self.net_table.insertRow(row)

            st_icon = ""
            user = ""
            uptime = ""
            last_uptime = "-"

            if term in statuses:
                info = statuses[term]
                user = info["user"]

                # Check active
                try:
                    ts = datetime.datetime.strptime(info["full_ts"], "%d.%m.%Y %H:%M:%S")
                    diff = (datetime.datetime.now() - ts).total_seconds() / 60
                    if diff < 15:
                        st_icon = "🟢"
                        uptime = f"{int(diff)} min"
                        last_uptime = "Active"
                    else:
                        last_uptime = info["full_ts"]
                except: pass

            self.net_table.setItem(row, 0, QTableWidgetItem(st_icon))
            self.net_table.setItem(row, 1, QTableWidgetItem(term))
            self.net_table.setItem(row, 2, QTableWidgetItem(user))
            self.net_table.setItem(row, 3, QTableWidgetItem(data["mach"]))
            self.net_table.setItem(row, 4, QTableWidgetItem(uptime))
            self.net_table.setItem(row, 5, QTableWidgetItem(last_uptime))

    # ==========================================================================
    # Page 3: Shortcuts
    # ==========================================================================
    def init_page3(self):
        lbl = QLabel("Page 3/4: Shortcuts & Macros", self.page3)
        lbl.setGeometry(20, 20, 200, 20)
        lbl.setStyleSheet("color: gray;")

        self.sc_table = QTableWidget(self.page3)
        self.sc_table.setGeometry(20, 60, self.width_ - 40, self.height_ - 200)
        self.sc_table.setColumnCount(2)
        self.sc_table.setHorizontalHeaderLabels(["Key", "Action / Description"])
        self.sc_table.setColumnWidth(0, 150)
        self.sc_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)

        shortcuts = [
            ("F1", "Open Edge"), ("F2", "Open Word"), ("F3", "Open Notes"),
            ("F6", "Login Panel"), ("F7", "Network Tools"), ("Ctrl+F9", "Panic Key")
        ]

        for key, desc in shortcuts:
            r = self.sc_table.rowCount()
            self.sc_table.insertRow(r)
            self.sc_table.setItem(r, 0, QTableWidgetItem(key))
            self.sc_table.setItem(r, 1, QTableWidgetItem(desc))

    # ==========================================================================
    # Page 4: Machines
    # ==========================================================================
    def init_page4(self):
        lbl = QLabel("Page 4/4: Machine Selection", self.page4)
        lbl.setGeometry(20, 20, 200, 20)
        lbl.setStyleSheet("color: gray;")

        # Grid of buttons
        scroll = QFrame(self.page4)
        scroll.setGeometry(20, 60, self.width_ - 40, self.height_ - 200)

        layout = QGridLayout(scroll)

        machines = ["22", "64", "53", "3", "5", "56", "17", "68", "61", "26", "19", "54", "511", "20", "50", "58", "501", "15"]

        row = 0
        col = 0
        for m in machines:
            btn = QPushButton(f"MA8200{m}")
            btn.setFixedSize(100, 40)
            btn.clicked.connect(lambda checked, mach=m: self.copy_machine_terminal(mach))
            layout.addWidget(btn, row, col)
            col += 1
            if col > 8:
                col = 0
                row += 1

    def copy_machine_terminal(self, mach_suffix):
        # Find terminal
        found_term = ""
        for term, data in STATION_CONFIG.items():
            # data["mach"] is string like "820051 820052"
            # mach_suffix is "51"
            # We check if any machine ends with suffix
            machs = data["mach"].split()
            for m in machs:
                if m.endswith(mach_suffix):
                    found_term = term
                    break
            if found_term: break

        if found_term:
            QApplication.clipboard().setText(found_term)
            Logger.log_system(f"Copied Terminal for Machine {mach_suffix}: {found_term}")
        else:
            Logger.log_system(f"Machine {mach_suffix} not found")

    # Mouse Events for dragging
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
