from __future__ import annotations
import hashlib
import posixpath
import shlex
from datetime import datetime, timezone
from pathlib import PurePosixPath
from .adb_manager import active_device, run_adb
from .database import db
from config import TELEGRAM_ROOT

IMAGE_EXT = {'.jpg', '.jpeg', '.png', '.webp', '.gif', '.bmp', '.heic'}
VIDEO_EXT = {'.mp4', '.mkv', '.webm', '.mov', '.avi', '.3gp'}

def category(name: str) -> str:
    ext = PurePosixPath(name).suffix.lower()
    if ext in IMAGE_EXT: return 'photo'
    if ext in VIDEO_EXT: return 'video'
    return 'document'

def media_id(path: str, size: int, modified: str) -> str:
    return hashlib.sha256(f'{path}|{size}|{modified}'.encode()).hexdigest()[:32]

def scan() -> dict:
    device = active_device()
    if not device:
        return {'ok': False, 'message': 'Tidak ada perangkat ADB berstatus device', 'count': 0}
    serial = device['serial']
    root = TELEGRAM_ROOT.replace("'", "'\\''")
    command = f"find {shlex.quote(TELEGRAM_ROOT)} -type f -exec stat -c '%n\\t%s\\t%y' {{}} \\; 2>/dev/null"
    result = run_adb('shell', command, serial=serial, timeout=120)
    if result.returncode:
        return {'ok': False, 'message': result.stderr.strip() or 'Scan ADB gagal', 'count': 0}
    records = []
    prefix = TELEGRAM_ROOT.rstrip('/') + '/'
    for line in result.stdout.splitlines():
        line = line.replace('\\t', '\t').replace('\r', '')
        parts = line.split('\t', 2)
        if len(parts) != 3: continue
        path, size_text, modified = parts
        if not path.startswith(prefix): continue
        relative = path[len(prefix):]
        name = posixpath.basename(path)
        try: size = int(size_text)
        except ValueError: size = 0
        records.append((media_id(path, size, modified), path, name, relative, category(name), PurePosixPath(name).suffix.lower(), size, modified, serial))
    with db() as conn:
        conn.execute('DELETE FROM media')
        conn.executemany('INSERT INTO media (id,path,name,relative_path,category,extension,size,modified,device_serial) VALUES (?,?,?,?,?,?,?,?,?)', records)
    return {'ok': True, 'count': len(records), 'device': serial, 'scanned_at': datetime.now(timezone.utc).isoformat()}
