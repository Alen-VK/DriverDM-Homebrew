from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image

BASE_DIR = Path(r"C:\Users\Alen\Desktop\DND4site")
INPUT_NOBG = BASE_DIR / "7_nobg.png"
OUT_DIR = BASE_DIR / "out_sprites_clean"
PAD_X = 12


def dilate_mask(mask: np.ndarray, steps: int = 3) -> np.ndarray:
    m = mask.copy()
    for _ in range(steps):
        p = np.pad(m, 1, mode="constant", constant_values=False)
        m = (
            p[:-2, :-2] | p[:-2, 1:-1] | p[:-2, 2:] |
            p[1:-1, :-2] | p[1:-1, 1:-1] | p[1:-1, 2:] |
            p[2:, :-2] | p[2:, 1:-1] | p[2:, 2:]
        )
    return m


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
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    img = Image.open(INPUT_NOBG).convert("RGBA")
    arr = np.array(img)
    h, w = arr.shape[:2]
    alpha = arr[:, :, 3]

    # Уменьшаем в 2 раза для мгновенного поиска 2D-островов
    small_bin = alpha[::2, ::2] > 90
    labels_s, sizes = find_islands(small_bin)

    # Отбрасываем мелкий шум, оставляем крупные фигуры
    major = [lbl for lbl, sz in sizes.items() if sz >= 400]
    # Сортируем слева направо по центру каждого острова
    major.sort(key=lambda lbl: float(np.where(labels_s == lbl)[1].mean()))

    print(f"Найдено крупных фигур: {len(major)}")

    # Общая высота для всех персонажей (единая линия пола)
    rows = np.where((alpha > 90).any(axis=1))[0]
    top_y = max(0, int(rows.min()) - 8)
    bot_y = min(h, int(rows.max()) + 8)

    # Поднимаем карту меток обратно к полному размеру
    labels_full = np.repeat(np.repeat(labels_s, 2, axis=0), 2, axis=1)[:h, :w]

    for i, lbl in enumerate(major, start=1):
        core = labels_full == lbl
        other_cores = (labels_full > 0) & (~core)
        # Слегка расширяем маску, чтобы сохранить мягкие края волос и свечения, не залезая на соседей
        mask = dilate_mask(core, steps=4) & (~other_cores)

        xs = np.where(mask.any(axis=0))[0]
        left = max(0, int(xs.min()) - PAD_X)
        right = min(w, int(xs.max()) + PAD_X)

        char_arr = np.zeros_like(arr)
        char_arr[mask] = arr[mask]

        crop = Image.fromarray(char_arr).crop((left, top_y, right, bot_y))
        out_file = OUT_DIR / f"char_{i:02d}.png"
        crop.save(out_file)
        print(f"Saved {out_file} ({crop.width}x{crop.height})")


if __name__ == "__main__":
    main()