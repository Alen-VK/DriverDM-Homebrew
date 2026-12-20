from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image

BASE_DIR = Path(r"C:\Users\Alen\Desktop\DND4site")
INPUT_PATH = BASE_DIR / "7.jpeg"
OUT_DIR = BASE_DIR / "out_sprites"

EXPECTED_COUNT = 7
BG_TOLERANCE = 22   # чувствительность к цвету фона (если остались края — увеличь до 28-32)
PAD_X = 20          # небольшой запас по бокам


def remove_flat_bg(img: Image.Image, tol: int) -> Image.Image:
    rgba = np.array(img.convert("RGBA"))
    rgb = rgba[:, :, :3].astype(np.int16)
    h, w = rgb.shape[:2]

    # Берём эталонный цвет фона из четырёх углов
    corners = np.array([rgb[0, 0], rgb[0, w - 1], rgb[h - 1, 0], rgb[h - 1, w - 1]])
    bg_color = np.median(corners, axis=0)

    # Расстояние каждого пикселя от цвета фона
    dist = np.linalg.norm(rgb - bg_color, axis=2)
    is_bg_candidate = dist <= tol

    # Заливка от краёв изображения (не трогает тёмные участки внутри персонажей)
    bg_mask = np.zeros((h, w), dtype=bool)
    queue = deque()

    for x in range(w):
        if is_bg_candidate[0, x]:
            bg_mask[0, x] = True
            queue.append((0, x))
        if is_bg_candidate[h - 1, x]:
            bg_mask[h - 1, x] = True
            queue.append((h - 1, x))
    for y in range(h):
        if is_bg_candidate[y, 0]:
            bg_mask[y, 0] = True
            queue.append((y, 0))
        if is_bg_candidate[y, w - 1]:
            bg_mask[y, w - 1] = True
            queue.append((y, w - 1))

    while queue:
        y, x = queue.popleft()
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < h and 0 <= nx < w and not bg_mask[ny, nx] and is_bg_candidate[ny, nx]:
                bg_mask[ny, nx] = True
                queue.append((ny, nx))

    # Применяем прозрачность и слегка смягчаем 1px границу
    alpha = np.where(bg_mask, 0, 255).astype(np.uint8)
    rgba[:, :, 3] = alpha
    return Image.fromarray(rgba)


def find_segments(alpha: np.ndarray, expected: int):
    w = alpha.shape[1]
    col_active = (alpha > 20).any(axis=0)

    segments, active, start = [], False, 0
    for x in range(w):
        if col_active[x] and not active:
            start, active = x, True
        elif not col_active[x] and active:
            segments.append((start, x))
            active = False
    if active:
        segments.append((start, w))

    # Сливаем мелкие разрывы (искры, кончики оружия)
    merged = []
    for seg in segments:
        if not merged or seg[0] - merged[-1][1] > 15:
            merged.append(list(seg))
        else:
            merged[-1][1] = seg[1]

    while len(merged) > expected:
        gaps = [(merged[i + 1][0] - merged[i][1], i) for i in range(len(merged) - 1)]
        idx = min(gaps, key=lambda t: t[0])[1]
        merged[idx][1] = merged[idx + 1][1]
        merged.pop(idx + 1)

    while len(merged) < expected:
        widths = [(s[1] - s[0], i) for i, s in enumerate(merged)]
        idx = max(widths, key=lambda t: t[0])[1]
        s0, s1 = merged[idx]
        mid = (s0 + s1) // 2
        merged[idx] = [s0, mid]
        merged.insert(idx + 1, [mid, s1])

    return merged


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    src = Image.open(INPUT_PATH)

    print("Убираю фон...")
    cutout = remove_flat_bg(src, BG_TOLERANCE)
    alpha = np.array(cutout)[:, :, 3]

    # Общая высота для всех 7 персонажей (единая линия пола)
    rows = np.where((alpha > 20).any(axis=1))[0]
    top_y = max(0, int(rows.min()) - 10)
    bot_y = min(cutout.height, int(rows.max()) + 10)

    segments = find_segments(alpha[top_y:bot_y, :], EXPECTED_COUNT)

    for i, (x0, x1) in enumerate(segments, start=1):
        left = max(0, x0 - PAD_X)
        right = min(cutout.width, x1 + PAD_X)
        crop = cutout.crop((left, top_y, right, bot_y))
        out_file = OUT_DIR / f"char_{i:02d}.png"
        crop.save(out_file)
        print(f"Готово: {out_file} ({crop.width}x{crop.height})")


if __name__ == "__main__":
    main()