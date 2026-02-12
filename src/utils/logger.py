import os
import datetime
import csv
from src.config import NETWORK_LOG, LOG_BASE_DIR, CONFIG_FILE, STATION_CONFIG
from src.state import State

class Logger:
    @staticmethod
    def ensure_dir(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)

    @staticmethod
    def log_system(text, show_in_table=True):
        """
        Logs an action to the Network.csv file.
        Format: Terminal;Date;Time;User;Name;Action
        """
        now = datetime.datetime.now()
        date_str = now.strftime("%d.%m.%Y")
        time_str = now.strftime("%H:%M:%S")

        # CSV Line Construction
        # AHK: TerminalBB . ";" . Date . ";" . Time . ";" . CurrentSOG . ";" . CurrentUserName . ";" . Text

        row = [
            State.terminal_bb,
            date_str,
            time_str,
            State.current_sog,
            State.current_user_name,
            text
        ]

        Logger.ensure_dir(NETWORK_LOG)

        # Check if header exists
        header_needed = not os.path.exists(NETWORK_LOG)

        try:
            with open(NETWORK_LOG, "a", newline="", encoding="utf-8") as f:
                # AHK uses manual string concatenation with semicolons.
                # To be 1-to-1 compatible, we should use semicolon delimiter.
                line = ";".join(row)
                if header_needed:
                    f.write("Terminal;Data;Godzina;User;Imię i Nazwisko;Akcja\n")
                f.write(line + "\n")
        except Exception as e:
            print(f"Error writing to log: {e}")

        # Add to Dashboard list if active
        if State.dashboard_instance:
            State.dashboard_instance.add_log(row)

    @staticmethod
    def get_term_status_network(term):
        """
        Reads Network.csv to find the latest status of a terminal.
        Returns a dict: { active: bool, fresh: bool, user: str, date: str, diff: int }
        """
        if not os.path.exists(NETWORK_LOG):
            return {"active": False, "fresh": False, "user": "", "date": "", "diff": 0}

        latest_entry = None

        try:
            # Read file efficiently. For now, read all lines since we need to find the LATEST for specific term.
            # AHK reads last 100KB. We can replicate that or just read all if file isn't huge.
            with open(NETWORK_LOG, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()

            # Iterate backwards
            for line in reversed(lines):
                if not line.strip():
                    continue

                parts = line.strip().split(";")
                if len(parts) >= 6:
                    t_name = parts[0]
                    if t_name == term and parts[4].strip(): # parts[4] is Name/User
                        # Parse Date/Time
                        # Date: dd.MM.yyyy, Time: HH:mm:ss
                        try:
                            ts_str = f"{parts[1]} {parts[2]}"
                            ts = datetime.datetime.strptime(ts_str, "%d.%m.%Y %H:%M:%S")
                            now = datetime.datetime.now()
                            diff_minutes = (now - ts).total_seconds() / 60

                            is_fresh = diff_minutes < 15
                            is_active = diff_minutes <= 480 # 8 hours

                            return {
                                "active": is_active,
                                "fresh": is_fresh,
                                "user": parts[4], # Use Name (col 5 in 0-index? AHK: Cols[5] -> Name)
                                # AHK: Cols[1]=Term, Cols[2]=Date, Cols[3]=Time, Cols[4]=SOG, Cols[5]=Name
                                # Wait, AHK array is 1-based.
                                # Python 0-based:
                                # 0: Term, 1: Date, 2: Time, 3: SOG, 4: Name, 5: Action
                                "date": ts_str,
                                "diff": int(diff_minutes)
                            }
                        except ValueError:
                            continue

            return {"active": False, "fresh": False, "user": "", "date": "", "diff": 0}

        except Exception as e:
            print(f"Error reading network log: {e}")
            return {"active": False, "fresh": False, "user": "", "date": "", "diff": 0}

    @staticmethod
    def get_all_term_statuses():
        """
        Scans the log once and returns a map of all terminal statuses.
        """
        status_map = {}
        if not os.path.exists(NETWORK_LOG):
            return status_map

        try:
            with open(NETWORK_LOG, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()

            # Forward pass: overwrites with latest
            for line in lines:
                if not line.strip():
                    continue
                parts = line.strip().split(";")
                if len(parts) >= 6:
                    t_name = parts[0]
                    # Store raw parts for later processing
                    status_map[t_name] = {
                        "user": parts[4],
                        "sog": parts[3],
                        "date": parts[1],
                        "time": parts[2],
                        "full_ts": f"{parts[1]} {parts[2]}"
                    }
        except Exception:
            pass

        return status_map

    @staticmethod
    def get_recent_logs(limit=50):
        """Returns the last N logs reversed."""
        logs = []
        if not os.path.exists(NETWORK_LOG):
            return logs

        try:
            with open(NETWORK_LOG, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()

            count = 0
            for line in reversed(lines):
                if not line.strip(): continue
                parts = line.strip().split(";")
                if len(parts) >= 6:
                    # [Terminal, Date, Time, User, Name, Action]
                    logs.append(parts)
                    count += 1
                    if count >= limit:
                        break
        except:
            pass
        return logs

    @staticmethod
    def save_last_log(term, user):
        # AHK: SaveLastLog(Term, User) -> updates ConfigFile
        # x, y, w, h are read from ConfigFile if exists, then rewritten.

        x, y, w, h = 0, 0, 1550, 1070
        last_cnt = 0

        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                    params = content.split(",")
                    if len(params) >= 4:
                        x, y, w, h = params[0], params[1], params[2], params[3]
                    if len(params) >= 5:
                        # Sometimes params[5] is LastCnt logic in Dashboard.SaveConfig
                        # But SaveLastLog overwrites it with Term, User, Date.
                        # Wait, Dashboard.SaveConfig vs SaveLastLog conflict in AHK script?
                        # SaveLastLog: FileAppend(X "," Y "," W "," H "," Term "," User "," FormatTime(, "dd.MM HH:mm"), ConfigFile)
                        # It seems to overwrite the whole file.
                        pass
            except:
                pass

        now_str = datetime.datetime.now().strftime("%d.%m %H:%M")
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                f.write(f"{x},{y},{w},{h},{term},{user},{now_str}")
        except:
            pass

    @staticmethod
    def send_heartbeat():
        # Writes to ActiveTerminals.csv
        heartbeat_file = os.path.join(LOG_BASE_DIR, "ActiveTerminals.csv")

        term = State.terminal_bb
        if not term or term == "Nieznany":
            return

        ts = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        user = State.current_user_name
        host = os.environ.get("COMPUTERNAME", "Unknown")

        # Uptime (Platform specific, mock for now or use psutil)
        # AHK: A_TickCount
        # Python: time.monotonic() * 1000 ? No, system uptime.
        # We can simulate or use ctypes on Windows.
        import ctypes
        try:
            tick = ctypes.windll.kernel32.GetTickCount64()
        except:
            tick = 0

        days = tick // 86400000
        rem = tick % 86400000
        hours = rem // 3600000
        rem = rem % 3600000
        mins = rem // 60000
        uptime_str = f"{days}d {hours}h {mins}m"

        boot_time = datetime.datetime.now() - datetime.timedelta(milliseconds=tick)
        boot_str = boot_time.strftime("%d.%m %H:%M")

        new_line = f"{term};{ts};{user};{host};{boot_str};{uptime_str}"

        # Update file logic: Read all, replace line for this terminal, write back
        lines = []
        if os.path.exists(heartbeat_file):
            try:
                with open(heartbeat_file, "r", encoding="utf-8") as f:
                    lines = f.readlines()
            except:
                pass

        found = False
        new_content = []
        for line in lines:
            if line.strip() and line.startswith(term + ";"):
                new_content.append(new_line + "\n")
                found = True
            else:
                new_content.append(line)

        if not found:
            new_content.append(new_line + "\n")

        try:
            with open(heartbeat_file, "w", encoding="utf-8") as f:
                f.writelines(new_content)
        except:
            pass
