import shutil
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image

BASE_DIR = Path(r"C:\Users\Alen\Desktop\DND4site")
SRC_DIR = BASE_DIR / "out_sprites_clean"
FINAL_DIR = BASE_DIR / "final_sprites"
PAD_X = 12


def find_islands(binary: np.ndarray):
    h, w = binary.shape
    labels = np.zeros((h, w), dtype=np.int32)
    current = 0
    sizes = {}
    for y in range(h):
        for x in range(w):
            if binary[y, x] and labels[y, x] == 0:
                current += 1
                q = deque([(y, x)])
                labels[y, x] = current
                cnt = 0
                while q:
                    cy, cx = q.popleft()
                    cnt += 1
                    for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                        if 0 <= ny < h and 0 <= nx < w and binary[ny, nx] and labels[ny, nx] == 0:
                            labels[ny, nx] = current
                            q.append((ny, nx))
                sizes[current] = cnt
    return labels, sizes


def main():
    FINAL_DIR.mkdir(parents=True, exist_ok=True)

    img = Image.open(SRC_DIR / "char_01.png").convert("RGBA")
    arr = np.array(img)
    h, w = arr.shape[:2]
    alpha = arr[:, :, 3]

    # РС‰РµРј 2 СЃР°РјС‹С… С‚РѕРЅРєРёС… СЃС‚С‹РєР°: РјРµР¶РґСѓ 1-Рј Рё 2-Рј (32вЂ“38% С€РёСЂРёРЅС‹) Рё РјРµР¶РґСѓ 2-Рј Рё 3-Рј (55вЂ“64% С€РёСЂРёРЅС‹)
    col_density = (alpha > 90).sum(axis=0)
    cut1 = int(w * 0.32) + int(np.argmin(col_density[int(w * 0.32):int(w * 0.38)]))
    cut2 = int(w * 0.55) + int(np.argmin(col_density[int(w * 0.55):int(w * 0.64)]))

    # Р”РµР»Р°РµРј СЂР°Р·СЂРµР· С€РёСЂРёРЅРѕР№ 3px РІ РјР°СЃРєРµ, С‡С‚РѕР±С‹ СЂР°Р·РѕСЂРІР°С‚СЊ 2 С‚РѕС‡РєРё РєР°СЃР°РЅРёСЏ
    binary = alpha > 90
    binary[:, max(0, cut1 - 1):min(w, cut1 + 2)] = False
    binary[:, max(0, cut2 - 1):min(w, cut2 + 2)] = False

    labels, sizes = find_islands(binary)
    major = [lbl for lbl, sz in sizes.items() if sz >= 2000]
    major.sort(key=lambda lbl: float(np.where(labels == lbl)[1].mean()))

    print(f"Р Р°Р·РґРµР»РµРЅРѕ РёР· char_01.png: {len(major)} С„РёРіСѓСЂ(С‹)")

    for i, lbl in enumerate(major, start=1):
        mask = labels == lbl
        xs = np.where(mask.any(axis=0))[0]
        left = max(0, int(xs.min()) - PAD_X)
        right = min(w, int(xs.max()) + PAD_X)

        out_arr = np.zeros_like(arr)
        out_arr[mask] = arr[mask]

        crop = Image.fromarray(out_arr).crop((left, 0, right, h))
        out_file = FINAL_DIR / f"char_{i:02d}.png"
        crop.save(out_file)
        print(f"Saved {out_file} ({crop.width}x{crop.height})")

    # РљРѕРїРёСЂСѓРµРј 4 СѓР¶Рµ РёРґРµР°Р»СЊРЅС‹С… СЃРїСЂР°Р№С‚Р° РєР°Рє char_04..char_07
    for dst_idx, src_idx in enumerate(range(2, 6), start=4):
        src_file = SRC_DIR / f"char_{src_idx:02d}.png"
        dst_file = FINAL_DIR / f"char_{dst_idx:02d}.png"
        shutil.copy2(src_file, dst_file)
        print(f"Copied {dst_file}")


if __name__ == "__main__":
    main()
