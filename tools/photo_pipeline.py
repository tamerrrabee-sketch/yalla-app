"""Phase 8C photo pipeline: source JPEG -> photos/<key>.webp (900w), <key>.avif (900w), <key>-t.webp (160 square).
Usage: python3 tools/photo_pipeline.py <src.jpg> <key>   (run from the repo root). Licence/credit goes in photos/credits.json."""
import sys
from PIL import Image, ImageOps
src, key = sys.argv[1], sys.argv[2]
im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
w = 900; big = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
big.save(f'photos/{key}.webp', 'WEBP', quality=78, method=6)
big.save(f'photos/{key}.avif', 'AVIF', quality=60)
ImageOps.fit(im, (160, 160), Image.LANCZOS).save(f'photos/{key}-t.webp', 'WEBP', quality=75, method=6)
print(key, big.size)
