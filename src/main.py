import sys
import threading
import time
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QObject, pyqtSignal, QTimer, Qt

from pynput import keyboard, mouse
from pynput.keyboard import Key, KeyCode

from src.ui.login import TerminalSelectionWindow, LoginWindow
from src.ui.dashboard import DashboardWindow
from src.state import State
from src.utils.logger import Logger
from src.utils.system import SystemUtils
from src.config import LOG_BASE_DIR

class GlobalHandler(QObject):
    # Signals
    show_login_sig = pyqtSignal()
    show_dashboard_sig = pyqtSignal()
    refresh_sig = pyqtSignal()
    panic_sig = pyqtSignal()
    toggle_t12er_sig = pyqtSignal()

    # F10 Logic Signals
    handle_f10_sig = pyqtSignal(bool) # bool: is_ctrl

    def __init__(self):
        super().__init__()

        # Buffer for passive scanner
        self.key_buffer = ""
        self.buffer_lock = threading.Lock()

        # 1. Global Hotkeys (F10, Panic, T12er)
        self.hotkey_listener = keyboard.GlobalHotKeys({
            '<f10>': self.on_f10,
            '<ctrl>+<f10>': self.on_ctrl_f10,
            '<alt>+<f10>': self.on_alt_f10,
            '<ctrl>+<f9>': self.on_ctrl_f9,
            '<ctrl>+<alt>+t': self.on_ctrl_alt_t
        })
        self.hotkey_listener.start()

        # 2. Raw Keyboard Listener for Passive Scanner
        self.raw_listener = keyboard.Listener(on_press=self.on_key_press, on_release=self.on_key_release)
        self.raw_listener.start()

        # 3. Mouse Listener for Trigger
        self.mouse_listener = mouse.Listener(on_click=self.on_click)
        self.mouse_listener.start()

        # Modifiers tracking for mouse click (pynput mouse click doesn't provide modifiers easily on all platforms)
        # We track Ctrl state via keyboard listener? No, keyboard listener can track it.
        self.ctrl_pressed = False

    def on_f10(self):
        if State.f10_active:
            self.handle_f10_sig.emit(False)

    def on_ctrl_f10(self):
        if State.ctrl_f10_active:
            self.handle_f10_sig.emit(True)

    def on_alt_f10(self):
        # LAlt+F10 logic (Macro)
        if State.f10_active:
            SystemUtils.type_name_sequence()

    def on_ctrl_f9(self): self.panic_sig.emit()
    def on_ctrl_alt_t(self): self.toggle_t12er_sig.emit()

    def on_key_press(self, key):
        # Track Modifiers
        if key == Key.ctrl_l or key == Key.ctrl_r:
            self.ctrl_pressed = True

        # Passive Scanner Logic
        try:
            if hasattr(key, 'char') and key.char:
                char = key.char
                with self.buffer_lock:
                    self.key_buffer += char
                    if len(self.key_buffer) > 30:
                        self.key_buffer = self.key_buffer[-30:]

                    # Check pattern "sog\d{4}"
                    # Simple check: last 7 chars "sog1234"
                    if len(self.key_buffer) >= 7:
                        tail = self.key_buffer[-7:].lower()
                        if tail.startswith("sog") and tail[3:].isdigit():
                            # Found match
                            Logger.log_system(f"Passive Detect: {tail}", False)
                            self.key_buffer = "" # Reset
        except:
            pass

    def on_key_release(self, key):
        if key == Key.ctrl_l or key == Key.ctrl_r:
            self.ctrl_pressed = False

    def on_click(self, x, y, button, pressed):
        if pressed and button == mouse.Button.left:
            # Check Ctrl (tracked manually or via query)
            # pynput doesn't give modifier state in on_click.
            # We rely on self.ctrl_pressed from keyboard listener.
            if self.ctrl_pressed:
                # Top Edge Trigger (y < 10)
                # Center Logic: ScreenWidth/2 +/- 150
                # We need screen width. Hard without QScreen in this thread.
                # Assuming 1920 or just checking Y for now.
                if y < 10:
                    self.show_dashboard_sig.emit()

def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    # Init GUI
    term_select = TerminalSelectionWindow()

    def on_term_selected(term_name):
        State.terminal_bb = term_name
        login_win = LoginWindow(term_name)
        login_win.login_success.connect(lambda: launch_dashboard(login_win))
        login_win.show()
        State.sog_gui = login_win

    def launch_dashboard(login_win):
        dashboard = DashboardWindow()
        dashboard.show()
        State.dashboard_instance = dashboard
        Logger.log_system(f"Dashboard Launched for {State.terminal_bb}")

        heartbeat_timer = QTimer()
        heartbeat_timer.timeout.connect(Logger.send_heartbeat)
        heartbeat_timer.start(600000)
        dashboard.heartbeat_timer = heartbeat_timer
        Logger.send_heartbeat()

    term_select.terminal_selected.connect(on_term_selected)
    term_select.show()

    # Global Hooks
    global_handler = GlobalHandler()

    # Slots
    def handle_show_dash():
        if State.dashboard_instance:
            State.dashboard_instance.show()
            State.dashboard_instance.activateWindow()

    def handle_panic():
        QApplication.quit()

    def handle_toggle_t12er():
        State.t12er_active = not State.t12er_active
        print(f"T12er Auto: {State.t12er_active}")

    def handle_f10(is_ctrl):
        # AHK Logic
        if is_ctrl:
            SystemUtils.type_terminal_sequence()
        else:
            SystemUtils.type_login_sequence()

    global_handler.show_dashboard_sig.connect(handle_show_dash)
    global_handler.panic_sig.connect(handle_panic)
    global_handler.toggle_t12er_sig.connect(handle_toggle_t12er)
    global_handler.handle_f10_sig.connect(handle_f10)

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
