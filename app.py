from __future__ import annotations
import mimetypes
import os
import threading
import uuid
from pathlib import Path
from flask import Flask, jsonify, render_template, request, send_file, abort
from config import MEDIA_CACHE_DIR, THUMB_DIR, DOWNLOAD_DIR, TELEGRAM_ROOT, SYNC_INTERVAL_SECONDS
from backend import adb_manager, database, media_scanner

app = Flask(__name__)
database.init_db()
_sync_lock = threading.Lock()
_last_sync = {'ok': False, 'message': 'Belum pernah sinkronisasi', 'count': 0}

def json_error(message, status=400): return jsonify({'ok': False, 'error': message}), status

def media_query():
    from backend.database import rows
    search = request.args.get('q', '').strip()
    category = request.args.get('category', '').strip()
    page = max(1, int(request.args.get('page', 1)))
    limit = min(100, max(1, int(request.args.get('limit', 40))))
    where, params = [], []
    if search: where.append('(name LIKE ? OR relative_path LIKE ?)'); params += [f'%{search}%', f'%{search}%']
    if category in {'photo','video','document'}: where.append('category=?'); params.append(category)
    clause = (' WHERE ' + ' AND '.join(where)) if where else ''
    total = rows('SELECT COUNT(*) AS n FROM media' + clause, params)[0]['n']
    data = rows('SELECT * FROM media' + clause + ' ORDER BY modified DESC LIMIT ? OFFSET ?', params + [limit, (page-1)*limit])
    return jsonify({'ok': True, 'items': data, 'page': page, 'limit': limit, 'total': total})

@app.get('/')
def index(): return render_template('index.html')

@app.get('/api/device/list')
def device_list(): return jsonify({'ok': True, 'devices': adb_manager.devices()})

@app.get('/api/device/status')
def device_status():
    device = adb_manager.active_device()
    access = adb_manager.telegram_access(device['serial'] if device else None) if device else {'exists': False, 'message': 'Tidak ada device'}
    return jsonify({'ok': True, 'device': device, 'telegram': access})

@app.post('/api/device/connect')
def device_connect():
    data = request.get_json(silent=True) or {}
    try: return jsonify({'ok': True, 'message': adb_manager.connect(data['host'], int(data['port']))})
    except (KeyError, ValueError, RuntimeError) as exc: return json_error(str(exc))

@app.post('/api/device/pair')
def device_pair():
    data = request.get_json(silent=True) or {}
    try: return jsonify({'ok': True, 'message': adb_manager.pair(data['host'], int(data['port']), data['code'])})
    except (KeyError, ValueError, RuntimeError) as exc: return json_error(str(exc))

@app.get('/api/media')
def media(): return media_query()
@app.get('/api/media/folders')
def folders():
    from backend.database import rows
    return jsonify({'ok': True, 'folders': rows('SELECT DISTINCT substr(relative_path, 1, instr(relative_path, \'/\')-1) AS folder FROM media WHERE instr(relative_path, \'/\') > 0 ORDER BY folder')})

@app.post('/api/sync')
def sync():
    global _last_sync
    if not _sync_lock.acquire(blocking=False): return json_error('Sinkronisasi sedang berjalan', 409)
    try: _last_sync = media_scanner.scan(); return jsonify(_last_sync)
    finally: _sync_lock.release()

@app.get('/api/sync/status')
def sync_status(): return jsonify({'ok': True, **_last_sync})

def get_media(media_id):
    from backend.database import one
    return one('SELECT * FROM media WHERE id=?', (media_id,))

def cached_path(item): return MEDIA_CACHE_DIR / item['id']

def ensure_cached(item):
    path = cached_path(item)
    if not path.exists() or path.stat().st_size != item['size']:
        device = item['device_serial'] or (adb_manager.active_device() or {}).get('serial')
        if not device: raise RuntimeError('Device tidak terhubung')
        result = adb_manager.run_adb('-s', device, 'pull', item['path'], str(path), timeout=600)
        if result.returncode or not path.exists(): raise RuntimeError(result.stderr.strip() or 'ADB pull gagal')
    return path

@app.get('/api/media/stream/<media_id>')
def stream(media_id):
    item = get_media(media_id)
    if not item: abort(404)
    try: path = ensure_cached(item)
    except RuntimeError as exc: return json_error(str(exc), 503)
    return send_file(path, mimetype=mimetypes.guess_type(item['name'])[0] or 'application/octet-stream', conditional=True, download_name=item['name'])

@app.get('/api/media/info/<media_id>')
def media_info(media_id):
    item = get_media(media_id)
    return jsonify({'ok': bool(item), 'item': item}) if item else json_error('Media tidak ditemukan', 404)

@app.get('/api/media/thumbnail/<media_id>')
def thumbnail(media_id):
    item = get_media(media_id)
    if not item: abort(404)
    from backend.thumbnail import make_thumbnail
    try: path = make_thumbnail(item)
    except RuntimeError as exc: return json_error(str(exc), 503)
    return send_file(path, mimetype='image/jpeg')

@app.post('/api/download')
def download():
    data = request.get_json(silent=True) or {}; item = get_media(data.get('media_id', ''))
    if not item: return json_error('Media tidak ditemukan', 404)
    destination = Path(data.get('destination') or DOWNLOAD_DIR)
    destination.mkdir(parents=True, exist_ok=True)
    try:
        source = ensure_cached(item); target = destination / item['name']
        if target.exists(): target = destination / f'{Path(item["name"]).stem}_{uuid.uuid4().hex[:6]}{Path(item["name"]).suffix}'
        part = target.with_suffix(target.suffix + '.part'); part.write_bytes(source.read_bytes()); part.replace(target)
        return jsonify({'ok': True, 'path': str(target), 'size': target.stat().st_size})
    except RuntimeError as exc: return json_error(str(exc), 503)

@app.get('/api/cache/info')
def cache_info():
    files = [p for p in MEDIA_CACHE_DIR.rglob('*') if p.is_file()]
    return jsonify({'ok': True, 'files': len(files), 'bytes': sum(p.stat().st_size for p in files)})

@app.delete('/api/cache')
def clear_cache():
    for folder in (MEDIA_CACHE_DIR, THUMB_DIR):
        for p in folder.glob('*'):
            if p.is_file(): p.unlink()
    return jsonify({'ok': True})

if __name__ == '__main__': app.run(host=os.getenv('TELEVIEW_HOST','127.0.0.1'), port=int(os.getenv('TELEVIEW_PORT','8080')), debug=False)
