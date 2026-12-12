"""펴진 문서를 보기 좋게 다듬는 후처리."""

import cv2

MODES = ("color", "gray", "bw")


def enhance(warped, mode="bw"):
    """후처리 모드를 적용한다.

    - color: 원본 색 유지, 대비만 살짝 올림
    - gray : 흑백(회색조)
    - bw   : 적응형 이진화로 스캔본처럼 흰 바탕/검은 글씨
    """
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}, got {mode!r}")

    if mode == "color":
        lab = cv2.cvtColor(warped, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        l = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(l)
        return cv2.cvtColor(cv2.merge((l, a, b)), cv2.COLOR_LAB2BGR)

    gray = cv2.cvtColor(warped, cv2.COLOR_BGR2GRAY)
    if mode == "gray":
        return gray

    # bw: 그림자/조명 차이가 있어도 글씨가 살도록 적응형 임계값 사용
    gray = cv2.GaussianBlur(gray, (3, 3), 0)
    return cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 21, 10
    )
