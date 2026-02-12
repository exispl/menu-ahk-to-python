from datetime import datetime, timedelta

class State:
    # Initialization
    config_version = "v1.01"

    # Current Session State
    terminal_bb = "Nieznany"
    current_sog = "Brak"
    current_user_name = "Niewybrany"
    current_prefix = "s o g"
    log_path = ""

    # Shift Info
    shift_end_time = None
    shift_color_hex = "black" # Default

    # Flags
    dashboard_allowed = False
    logs_count = 0
    f10_active = True
    ctrl_f10_active = True
    f8_active = True

    # GUI References (placeholders, type: QWidget/QMainWindow)
    start_gui = None
    sog_gui = None
    dashboard_instance = None
    overlay_gui = None

    # Logic
    occupied_stations = {}

    # Settings
    grayscale_mode = False
    show_welcome = False
    del_disabled = False
    clean_recent_on_exit = True

    # T12er Auto
    t12er_active = True

    @classmethod
    def update_shift_info(cls):
        now = datetime.now()
        hour = now.hour
        date_str = now.strftime("%Y%m%d")

        # Color
        if 6 <= hour < 14:
            cls.shift_color_hex = "black"
        elif 14 <= hour < 22:
            cls.shift_color_hex = "blue"
        else:
            cls.shift_color_hex = "purple"

        # End Time
        if 6 <= hour < 14:
            cls.shift_end_time = datetime.strptime(date_str + "140000", "%Y%m%d%H%M%S")
        elif 14 <= hour < 22:
            cls.shift_end_time = datetime.strptime(date_str + "220000", "%Y%m%d%H%M%S")
        else:
            if hour >= 22:
                next_day = now + timedelta(days=1)
                cls.shift_end_time = datetime.strptime(next_day.strftime("%Y%m%d") + "060000", "%Y%m%d%H%M%S")
            else:
                cls.shift_end_time = datetime.strptime(date_str + "060000", "%Y%m%d%H%M%S")

    @classmethod
    def reset(cls):
        """Resets the session state to defaults."""
        cls.terminal_bb = "Nieznany"
        cls.current_sog = "Brak"
        cls.current_user_name = "Niewybrany"
        cls.dashboard_allowed = False
