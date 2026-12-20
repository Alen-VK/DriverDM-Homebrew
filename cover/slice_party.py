from pathlib import Path
import numpy as np
from PIL import Image
from rembg import remove

BASE_DIR = Path(r"C:\Users\Alen\Desktop\DND4site")
INPUT_PATH = BASE_DIR / "7.jpeg"
CACHE_NOBG = BASE_DIR / "7_nobg.png"
OUT_DIR = BASE_DIR / "out_sprites"
EXPECTED_COUNT = 7
PAD_X = 6


def find_segments(alpha: np.ndarray, expected: int):
    # Считаем количество реально непрозрачных пикселей в каждом столбце
    col_density = (alpha > 140).sum(axis=0)
    col_active = col_density >= 8

    segments = []
    in_seg = False
    start = 0
    for x, active in enumerate(col_active):
        if active and not in_seg:
            start = x
            in_seg = True
        elif not active and in_seg:
            segments.append([start, x])
            in_seg = False
    if in_seg:
        segments.append([start, len(col_active)])

    # Убираем совсем мелкий мусор и склеиваем узкие разрывы внутри одного героя (например, копьё)
    merged = []
    for seg in segments:
        if not merged:
            merged.append(seg)
            continue
        if seg[0] - merged[-1][1] < 8:
            merged[-1][1] = seg[1]
        else:
            merged.append(seg)

    # Если фрагментов больше 7 (например, отдельно отделилось копьё), сливаем с ближайшим соседом
    while len(merged) > expected:
        gaps = [(merged[i + 1][0] - merged[i][1], i) for i in range(len(merged) - 1)]
        idx = min(gaps, key=lambda t: t[0])[1]
        merged[idx][1] = merged[idx + 1][1]
        merged.pop(idx + 1)

    # Если два героя слегка коснулись краями — режем не пополам, а по самому пустому столбцу между ними
    while len(merged) < expected:
        widths = [(s[1] - s[0], i) for i, s in enumerate(merged)]
        idx = max(widths, key=lambda t: t[0])[1]
        s0, s1 = merged[idx]
        span = s1 - s0
        search_l = s0 + int(span * 0.25)
        search_r = s1 - int(span * 0.25)
        cut_x = search_l + int(np.argmin(col_density[search_l:search_r]))
        merged[idx] = [s0, cut_x]
        merged.insert(idx + 1, [cut_x, s1])

    return merged


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    if CACHE_NOBG.exists():
        print("Загружаю готовый вырез без фона из 7_nobg.png...")
        cutout = Image.open(CACHE_NOBG).convert("RGBA")
    else:
        print("Вырезаю фон (результат сохранится в 7_nobg.png)...")
        src = Image.open(INPUT_PATH).convert("RGBA")
        cutout = remove(src)
        cutout.save(CACHE_NOBG)

    alpha = np.array(cutout)[:, :, 3]
    rows = np.where((alpha > 140).sum(axis=1) >= 8)[0]
    top_y = max(0, int(rows.min()) - 6)
    bot_y = min(cutout.height, int(rows.max()) + 6)

    segments = find_segments(alpha[top_y:bot_y, :], EXPECTED_COUNT)

    for i, (x0, x1) in enumerate(segments, start=1):
        left = max(0, x0 - PAD_X)
        right = min(cutout.width, x1 + PAD_X)
        crop = cutout.crop((left, top_y, right, bot_y))
        out_file = OUT_DIR / f"char_{i:02d}.png"
        crop.save(out_file)
        print(f"Saved {out_file} ({crop.width}x{crop.height})")


if __name__ == "__main__":
    main()