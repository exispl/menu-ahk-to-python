import os
import subprocess
import time
import ctypes
import pyautogui
from src.config import PROD2_MOVE1_X, PROD2_MOVE1_Y, PROD2_MOVE2_X, PROD2_MOVE2_Y, PROD2_CLICK_X, PROD2_CLICK_Y

class SystemUtils:
    @staticmethod
    def kill_process(process_name):
        """Kills a process by name using taskkill."""
        try:
            subprocess.run(["taskkill", "/F", "/IM", process_name, "/T"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            pass

    @staticmethod
    def is_process_running(process_name):
        """Checks if a process is running using tasklist."""
        try:
            # Simple check via tasklist
            output = subprocess.check_output(["tasklist", "/FI", f"IMAGENAME eq {process_name}"], text=True)
            return process_name.lower() in output.lower()
        except:
            return False

    @staticmethod
    def production_macro():
        """
        Executes the Produktion2 macro.
        BlockInput is not easily available in Python without admin/ctypes, skipping for now.
        """
        try:
            # 1. Relative Move
            pyautogui.moveRel(PROD2_MOVE1_X, PROD2_MOVE1_Y, duration=0.1)
            time.sleep(0.1)

            # 2. Click
            pyautogui.click()
            time.sleep(0.2)

            # 3. F10
            pyautogui.press('f10')
            time.sleep(0.5)

            # 4. Relative Move
            pyautogui.moveRel(PROD2_MOVE2_X, PROD2_MOVE2_Y, duration=0.1)
            time.sleep(0.1)

            # 5. Click
            pyautogui.click()
            time.sleep(0.1)

            # 6. Absolute Move
            pyautogui.moveTo(PROD2_CLICK_X, PROD2_CLICK_Y, duration=0.1)
            time.sleep(0.1)

            # 7. Double Click
            pyautogui.doubleClick()
            time.sleep(0.1)

            # 8. Space
            pyautogui.press('space')
            time.sleep(0.1)

            # 9. Enter x2
            pyautogui.press('enter')
            time.sleep(0.05)
            pyautogui.press('enter')

        except Exception as e:
            print(f"Macro Error: {e}")

    @staticmethod
    def clear_recent_docs():
        """Clears recent documents (SHAddToRecentDocs)."""
        try:
            shell32 = ctypes.windll.shell32
            shell32.SHAddToRecentDocs(0, None)
        except:
            pass

    @staticmethod
    def close_explorer_windows():
        """Closes all Explorer windows."""
        # AHK: GroupClose "ahk_class CabinetWClass"
        # Python: FindWindow loop or taskkill explorer (too aggressive)?
        # Iterating windows via EnumWindows is best but verbose.
        # For simplicity, we might skip or use a powershell command.
        pass

    @staticmethod
    def bring_window_to_front(title_substring):
        """Brings a window with title containing substring to front."""
        # Placeholder for complex win32gui logic
        pass

    @staticmethod
    def open_browser(url, private=False):
        """Opens Edge."""
        cmd = ["start", "msedge.exe"]
        if private:
            cmd.append("--inprivate")
        cmd.append(url)
        # Use shell=True for 'start' command
        subprocess.run(" ".join(cmd), shell=True)

    @staticmethod
    def type_login_sequence():
        """Types SoG1917... sequence (F10)."""
        try:
            pyautogui.press('enter')
            time.sleep(0.234)
            pyautogui.write("SoG1917")
            time.sleep(0.234)
            pyautogui.press('tab')
            time.sleep(0.234)
            pyautogui.write("4753")
            time.sleep(0.234)
            pyautogui.press('enter')
        except: pass

    @staticmethod
    def type_terminal_sequence():
        """Types Terminal... sequence (Ctrl+F10)."""
        try:
            pyautogui.press('enter')
            pyautogui.press('enter')
            time.sleep(0.2)
            pyautogui.write("Terminal")
            time.sleep(0.2)
            pyautogui.press('tab')
            time.sleep(0.2)
            pyautogui.write("Terminal")
            time.sleep(0.2)
            pyautogui.press('enter')
        except: pass

    @staticmethod
    def type_name_sequence(name="Kamil Kowalczyk"):
        """Types Name, backspaces, then Login sequence (Alt+F10)."""
        try:
            pyautogui.press('enter')
            time.sleep(0.2)

            # Type Name char by char with random delay
            import random
            for char in name:
                pyautogui.write(char)
                time.sleep(random.uniform(0.01, 0.03))

            time.sleep(0.15)
            # Backspace
            for _ in range(len(name)):
                pyautogui.press('backspace')

            time.sleep(0.15)
            pyautogui.write("SoG191") # AHK says SoG191
            time.sleep(0.234)
            pyautogui.press('tab')
            time.sleep(0.234)
            pyautogui.write("4753")
            time.sleep(0.234)
            pyautogui.press('enter')
        except: pass
