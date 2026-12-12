"""테스트용 '비스듬히 찍은 문서 사진'을 만들어 samples/ 에 저장한다.

실제 사진이 없을 때 데모/테스트용으로 사용.
  python tools/make_sample.py
"""

from pathlib import Path

import cv2
import numpy as np

OUT = Path(__file__).resolve().parent.parent / "samples"


def make_document(w=600, h=800):
    doc = np.full((h, w, 3), 245, np.uint8)
    cv2.putText(doc, "OPEN SOURCE SW", (60, 110), cv2.FONT_HERSHEY_DUPLEX, 1.4, (20, 20, 20), 3, cv2.LINE_AA)
    cv2.putText(doc, "Term Project - Document Scanner", (60, 170), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (40, 40, 40), 2, cv2.LINE_AA)
    cv2.line(doc, (60, 200), (w - 60, 200), (60, 60, 60), 2)
    rng = np.random.default_rng(0)
    y = 250
    while y < h - 80:
        length = int(rng.integers(250, w - 120))
        cv2.line(doc, (60, y), (60 + length, y), (90, 90, 90), 6)
        y += 38
    return doc


def make_photo(doc, corners, size=(1200, 1000), seed=1):
    h, w = doc.shape[:2]
    W, H = size
    rng = np.random.default_rng(seed)
    # 나무 책상 느낌의 배경
    bg = np.zeros((H, W, 3), np.uint8)
    bg[:] = (40, 75, 120)
    noise = rng.integers(-25, 25, (H, W, 1)).astype(np.int16)
    bg = np.clip(bg.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    bg = cv2.GaussianBlur(bg, (1, 31), 0)

    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    M = cv2.getPerspectiveTransform(src, np.float32(corners))
    warped = cv2.warpPerspective(doc, M, (W, H))
    mask = cv2.warpPerspective(np.full((h, w), 255, np.uint8), M, (W, H))
    photo = np.where(mask[..., None] > 0, warped, bg)

    # 한쪽이 어두운 조명(그림자)
    grad = np.linspace(0.65, 1.05, W, dtype=np.float32)[None, :, None]
    photo = np.clip(photo.astype(np.float32) * grad, 0, 255).astype(np.uint8)
    return photo


def main():
    OUT.mkdir(exist_ok=True)
    doc = make_document()
    samples = {
        "tilted_doc.jpg": [[260, 140], [930, 230], [860, 960], [170, 860]],
        "angled_doc.jpg": [[380, 120], [1000, 300], [760, 960], [140, 720]],
    }
    for i, (name, corners) in enumerate(samples.items()):
        photo = make_photo(doc, corners, seed=i)
        cv2.imwrite(str(OUT / name), photo, [cv2.IMWRITE_JPEG_QUALITY, 90])
        print("saved", OUT / name)


if __name__ == "__main__":
    main()
