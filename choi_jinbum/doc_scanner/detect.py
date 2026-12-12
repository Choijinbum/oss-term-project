"""사진에서 문서(사각형) 윤곽을 찾는다."""

import cv2
import numpy as np


def _edges(gray):
    """블러 → Canny → 팽창으로 문서 테두리를 강조한 이진 이미지."""
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    # 중앙값 기반 자동 임계값 (조명이 달라도 어느 정도 버팀)
    v = float(np.median(blurred))
    lower = int(max(0, 0.67 * v))
    upper = int(min(255, 1.33 * v))
    edged = cv2.Canny(blurred, lower, upper)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
    return cv2.dilate(edged, kernel, iterations=1)


def find_document_contour(image, min_area_ratio=0.1):
    """문서로 보이는 사각형 윤곽(4x2 배열)을 돌려준다. 못 찾으면 None.

    image: BGR 이미지 (처리 속도를 위해 축소된 이미지를 넣는 것을 권장)
    min_area_ratio: 전체 이미지 대비 최소 면적 비율. 너무 작은 사각형은 무시.
    """
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    edged = _edges(gray)

    contours, _ = cv2.findContours(edged, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    contours = sorted(contours, key=cv2.contourArea, reverse=True)[:10]

    min_area = min_area_ratio * image.shape[0] * image.shape[1]
    for c in contours:
        if cv2.contourArea(c) < min_area:
            break
        peri = cv2.arcLength(c, True)
        approx = cv2.approxPolyDP(c, 0.02 * peri, True)
        if len(approx) == 4 and cv2.isContourConvex(approx):
            return approx.reshape(4, 2)

    # 꼭짓점 4개짜리를 못 찾으면 가장 큰 윤곽의 최소 외접 사각형으로 대체
    if contours and cv2.contourArea(contours[0]) >= min_area:
        box = cv2.boxPoints(cv2.minAreaRect(contours[0]))
        return box.astype("int32")
    return None
