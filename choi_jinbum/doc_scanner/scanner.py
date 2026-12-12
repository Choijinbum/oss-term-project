"""검출 → 원근 변환 → 후처리를 묶은 메인 파이프라인."""

from dataclasses import dataclass
from typing import Optional

import cv2
import numpy as np

from .detect import find_document_contour
from .enhance import enhance
from .geometry import four_point_transform

DETECT_HEIGHT = 500  # 검출은 이 높이로 줄인 이미지에서 수행 (속도↑, 잡음↓)


@dataclass
class ScanResult:
    scanned: np.ndarray            # 최종 결과
    outline: np.ndarray            # 원본 위에 검출 윤곽을 그린 이미지
    corners: Optional[np.ndarray]  # 원본 좌표계의 네 꼭짓점 (못 찾으면 None)
    found: bool


def scan(image, mode="bw"):
    """BGR 이미지를 받아 스캔 결과를 돌려준다.

    문서를 못 찾으면 이미지 전체에 후처리만 적용하고 found=False 로 표시한다.
    """
    if image is None or image.size == 0:
        raise ValueError("빈 이미지입니다. 파일 경로를 확인하세요.")

    ratio = image.shape[0] / float(DETECT_HEIGHT)
    small = cv2.resize(image, (int(image.shape[1] / ratio), DETECT_HEIGHT))

    contour = find_document_contour(small)
    outline = image.copy()

    if contour is None:
        return ScanResult(enhance(image, mode), outline, None, False)

    corners = contour.astype("float32") * ratio
    cv2.polylines(
        outline, [corners.astype("int32")], True, (0, 255, 0),
        max(2, image.shape[0] // 200),
    )
    warped = four_point_transform(image, corners)
    return ScanResult(enhance(warped, mode), outline, corners, True)
