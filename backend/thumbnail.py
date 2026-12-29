from pathlib import Path
from PIL import Image, ImageOps
from config import THUMB_DIR
from .app_helpers import ensure_cached_item


def make_thumbnail(item):
    target = THUMB_DIR / f"{item['id']}.jpg"
    if target.exists():
        return target
    source = ensure_cached_item(item)
    try:
        with Image.open(source) as image:
            image = ImageOps.exif_transpose(image)
            image.thumbnail((480, 320))
            if image.mode not in ('RGB', 'L'):
                image = image.convert('RGB')
            image.save(target, 'JPEG', quality=82, optimize=True)
    except Exception as exc:
        raise RuntimeError(f'Tidak dapat membuat thumbnail: {exc}') from exc
    return target
