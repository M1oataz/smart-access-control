# config.py - إعدادات النظام

import os

# المسارات
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
AUTHORIZED_DIR = os.path.join(DATA_DIR, "authorized")
UNAUTHORIZED_LOG_DIR = os.path.join(DATA_DIR, "unauthorized_log")
DB_PATH = os.path.join(DATA_DIR, "database.db")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
SOUNDS_DIR = os.path.join(ASSETS_DIR, "sounds")

# إنشاء المجلدات لو مش موجودة
for directory in [DATA_DIR, AUTHORIZED_DIR, UNAUTHORIZED_LOG_DIR, 
                  ASSETS_DIR, SOUNDS_DIR]:
    os.makedirs(directory, exist_ok=True)

# إعدادات الباب
DOOR_OPEN_DURATION = 5       # ثواني قبل الإغلاق التلقائي
MAX_FAILED_ATTEMPTS = 3      # أقصى محاولات فاشلة قبل القفل
LOCKOUT_DURATION = 30        # ثواني للقفل

# إعدادات التعرف على الوجه
FACE_RECOGNITION_TOLERANCE = 0.5   # دقة التعرف (أقل = أدق)
MIN_FACE_CONFIDENCE = 0.7           # أقل نسبة قبول

# إعدادات الكاميرا
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
CAMERA_FPS = 30

# الألوان
COLOR_SUCCESS = "#00C853"
COLOR_DANGER = "#FF1744"
COLOR_WARNING = "#FFD600"
COLOR_PRIMARY = "#1565C0"
COLOR_DARK_BG = "#1a1a2e"
COLOR_CARD_BG = "#16213e"
COLOR_ACCENT = "#0f3460"