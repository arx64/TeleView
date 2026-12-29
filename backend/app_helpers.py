from pathlib import Path
from config import MEDIA_CACHE_DIR
from . import adb_manager


def ensure_cached_item(item):
    path = MEDIA_CACHE_DIR / item['id']
    if not path.exists() or path.stat().st_size != item['size']:
        device = item['device_serial'] or (adb_manager.active_device() or {}).get('serial')
        if not device:
            raise RuntimeError('Device tidak terhubung')
        result = adb_manager.run_adb('pull', item['path'], str(path), serial=device, timeout=600)
        if result.returncode or not path.exists():
            raise RuntimeError(result.stderr.strip() or 'ADB pull gagal')
    return path
