import os

# 1. Initialization
CONFIG_VERSION = "v1.01"

# Dashboard Config
DASHBOARD_WIDTH = 1080
DASHBOARD_HEIGHT = 970
CURSOR_DIR = r"U:\Kowalczyk\cursor"

# 2. Paths and Graphics
IMG_APP_DIR = r"C:\guardus\Bitmaps_app"
IMG_DIR = r"C:\guardus\Bitmaps"

ICO_GUARDUS = os.path.join(IMG_DIR, "GUARDUS.ico")
PNG_NAV_GREEN = os.path.join(IMG_APP_DIR, "NAV_GREEN.png")
PNG_OK = os.path.join(IMG_APP_DIR, "GREENOK.png")
PNG_CANCEL = os.path.join(IMG_APP_DIR, "Cancel20.png")
PNG_HELP = os.path.join(IMG_APP_DIR, "Help20.png")
PNG_BOOK_YELLOW = r"u:\Kowalczyk\images\png\book_yellow.png"
PNG_DASHBOARD2 = r"u:\Kowalczyk\images\png\Dashboard 2.png"
PNG_SYS_MIN = os.path.join(IMG_APP_DIR, "sys_minimalize.png")
PNG_SYS_CLOSE = os.path.join(IMG_APP_DIR, "sys_close.png")

G4_PATH = r"U:\Kowalczyk\g4.exe"
LOG_BASE_DIR = r"U:\Kowalczyk\Logs"
NETWORK_LOG = os.path.join(LOG_BASE_DIR, "Network.csv")
CONFIG_FILE = os.path.join(LOG_BASE_DIR, "config.csv")
# F10Script path is relative to script dir in AHK, we can keep it flexible or hardcode
F10_SCRIPT = r"F10.ahk"

BACKUP_PATH = r"U:\Kowalczyk\EdgeProfile\User Data"
LOCAL_EDGE_PATH = os.path.join(os.environ.get("LOCALAPPDATA", ""), r"Microsoft\Edge\User Data")

# 3. Station Configuration
STATION_CONFIG = {
    # Left Side: 2 Rows of 3
    "BB519": {"x": 20, "y": 80, "mach": "820056", "side": "L"},
    "BB518": {"x": 170, "y": 80, "mach": "820053", "side": "L"},
    "BB517": {"x": 320, "y": 80, "mach": "820022", "side": "L"},

    # Row 2
    "BB516": {"x": 20, "y": 200, "mach": "8200xx 8200xx 8200xx", "side": "L"},
    "BB515": {"x": 170, "y": 200, "mach": "820064", "side": "L"},
    "BB514": {"x": 320, "y": 200, "mach": "820017", "side": "L"},

    # Right Side: 3 Rows of 3
    "BB511": {"x": 640, "y": 80, "mach": "820061 820026 820019", "side": "R"},
    "BB58": {"x": 790, "y": 80, "mach": "820054 820059 820062", "side": "R"},
    "BB57": {"x": 940, "y": 80, "mach": "820062", "side": "R"},

    # Row 2
    "BB56": {"x": 640, "y": 200, "mach": "820051", "side": "R"},
    "BB55": {"x": 790, "y": 200, "mach": "820059", "side": "R"},
    "BB54": {"x": 940, "y": 200, "mach": "820051", "side": "R"},

    # Row 3
    "BB53": {"x": 640, "y": 320, "mach": "820020 820051", "side": "R"},
    "BB52": {"x": 790, "y": 320, "mach": "820016 820050 820068", "side": "R"},
    "BB51": {"x": 940, "y": 320, "mach": "820068", "side": "R"},

    # Center
    "BB50": {"x": 480, "y": 140, "mach": "", "side": "C"},
    "BB59": {"x": 480, "y": 260, "mach": "", "side": "C"},
}

ALL_MACHINES = ["19", "61", "26", "64", "3", "5", "8", "22", "17", "56", "18", "53", "15", "50", "68", "51",
    "511", "62", "20", "58", "54"]

MACHINE_MAP = {}
for term, data in STATION_CONFIG.items():
    machs = data["mach"].split()
    for m in machs:
        MACHINE_MAP[m] = term.replace("BB", "") # or store full term? AHK logic: SubStr(term, 3) which removes BB

# 4. User Database
USER_DB = {
    "1917": {"name": "Kowalczyk Kamil", "shift": "Früh"},
    "2052": {"name": "Shahzad Ahmad", "shift": "Früh"},
    "1118": {"name": "Andranachi Dimutru", "shift": "Früh"},
    "1145": {"name": "Pusnei I.", "shift": "Früh"},
    "1782": {"name": "Mubasir Ahmed", "shift": "Früh"},
    "2220": {"name": "Michalski Gerhard", "shift": "Früh"},
    "1909": {"name": "Khan Junaid", "shift": "Früh"},
    "1810": {"name": "Emin Marigök", "shift": "Früh"},
    "1855": {"name": "Heitz Joel", "shift": "Spät"},
    "1784": {"name": "Merzak Hamaza", "shift": "Nacht"},
}

# 5. Global Config
LOGIN_GUI_W = 315
LOGIN_GUI_H = 240
GUI_SCALE = 10

# Macro Configuration (Produktion 2)
PROD2_WINDOW = "Guardus"
PROD2_MOVE1_X = 275
PROD2_MOVE1_Y = 250
PROD2_MOVE2_X = 500
PROD2_MOVE2_Y = 333
PROD2_CLICK_X = 500
PROD2_CLICK_Y = 333
