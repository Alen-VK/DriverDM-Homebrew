from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image

BASE_DIR = Path(r"C:\Users\Alen\Desktop\DND4site")
SRC_FILE = BASE_DIR / "out_sprites_clean" / "char_01.png"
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
    img = Image.open(SRC_FILE).convert("RGBA")
    arr = np.array(img)
    h, w = arr.shape[:2]

    r = arr[:, :, 0].astype(np.int16)
    g = arr[:, :, 1].astype(np.int16)
    b = arr[:, :, 2].astype(np.int16)
    alpha = arr[:, :, 3]
    solid = alpha > 90

    # Зона стыка 1 и 2 (зелёный плащ дворфийки vs фиолетовое копьё)
    z1_y0, z1_x0, z1_x1 = int(h * 0.80), int(w * 0.30), int(w * 0.40)
    is_green_cloak = np.zeros((h, w), dtype=bool)
    is_green_cloak[z1_y0:, z1_x0:z1_x1] = solid[z1_y0:, z1_x0:z1_x1] & (g[z1_y0:, z1_x0:z1_x1] > b[z1_y0:, z1_x0:z1_x1] + 8)

    # Зона стыка 2 и 3 (коричневые ножны vs фиолетово-серебряная булава дроу)
    z2_y0, z2_x0, z2_x1 = int(h * 0.60), int(w * 0.52), int(w * 0.68)
    is_cool_mace = np.zeros((h, w), dtype=bool)
    is_cool_mace[z2_y0:, z2_x0:z2_x1] = solid[z2_y0:, z2_x0:z2_x1] & (b[z2_y0:, z2_x0:z2_x1] >= r[z2_y0:, z2_x0:z2_x1] - 4)

    # 1. Выделяем дворфийку (убираем фиолетовое копьё в зоне стыка 1-2)
    mask1_in = solid.copy()
    mask1_in[z1_y0:, z1_x0:z1_x1] &= is_green_cloak[z1_y0:, z1_x0:z1_x1]
    mask1_in[:, int(w * 0.40):] = False
    lbl1, sz1 = find_islands(mask1_in)
    char1_mask = lbl1 == max(sz1, key=sz1.get)

    # 2. Выделяем копейщика (убираем зелёный плащ слева и холодную булаву справа)
    mask2_in = solid & (~char1_mask) & (~is_cool_mace)
    mask2_in[:, int(w * 0.68):] = False
    lbl2, sz2 = find_islands(mask2_in)
    char2_mask = lbl2 == max(sz2, key=sz2.get)

    # 3. Выделяем дроу (всё оставшееся справа + его булава)
    mask3_in = solid & (~char1_mask) & (~char2_mask)
    lbl3, sz3 = find_islands(mask3_in)
    char3_mask = lbl3 == max(sz3, key=sz3.get)

    for idx, mask in enumerate((char1_mask, char2_mask, char3_mask), start=1):
        xs = np.where(mask.any(axis=0))[0]
        left = max(0, int(xs.min()) - PAD_X)
        right = min(w, int(xs.max()) + PAD_X)

        out_arr = np.zeros_like(arr)
        out_arr[mask] = arr[mask]

        crop = Image.fromarray(out_arr).crop((left, 0, right, h))
        out_file = FINAL_DIR / f"char_{idx:02d}.png"
        crop.save(out_file)
        print(f"Saved {out_file} ({crop.width}x{crop.height})")


if __name__ == "__main__":
    main()