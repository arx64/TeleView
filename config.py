from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent
TELEGRAM_ROOT = os.getenv('TELEVIEW_TELEGRAM_ROOT', '/sdcard/Android/data/org.telegram.messenger/files/Telegram/').rstrip('/')
DATA_DIR = BASE_DIR / 'data'
CACHE_DIR = BASE_DIR / 'cache'
THUMB_DIR = CACHE_DIR / 'thumbnails'
MEDIA_CACHE_DIR = CACHE_DIR / 'media'
DOWNLOAD_DIR = BASE_DIR / 'downloads'
DB_PATH = DATA_DIR / 'teleview.sqlite3'
ADB_BIN = os.getenv('TELEVIEW_ADB', 'adb')
SYNC_INTERVAL_SECONDS = int(os.getenv('TELEVIEW_SYNC_INTERVAL', '10'))
for directory in (DATA_DIR, THUMB_DIR, MEDIA_CACHE_DIR, DOWNLOAD_DIR):
    directory.mkdir(parents=True, exist_ok=True)
