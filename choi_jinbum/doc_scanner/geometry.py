"""꼭짓점 정렬과 원근 변환(perspective transform)."""

import cv2
import numpy as np


def order_points(pts):
    """네 점을 [좌상, 우상, 우하, 좌하] 순서로 정렬한다.

    - 좌상: x+y 가 가장 작은 점
    - 우하: x+y 가 가장 큰 점
    - 우상: y-x 가 가장 작은 점
    - 좌하: y-x 가 가장 큰 점
    """
    pts = np.asarray(pts, dtype="float32").reshape(4, 2)
    rect = np.zeros((4, 2), dtype="float32")

    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]
    rect[2] = pts[np.argmax(s)]

    diff = np.diff(pts, axis=1).ravel()
    rect[1] = pts[np.argmin(diff)]
    rect[3] = pts[np.argmax(diff)]
    return rect


def four_point_transform(image, pts):
    """네 꼭짓점으로 둘러싸인 영역을 정면에서 본 직사각형 이미지로 편다."""
    rect = order_points(pts)
    tl, tr, br, bl = rect

    # 결과 이미지의 너비/높이 = 마주 보는 두 변 중 더 긴 쪽
    width = int(max(np.linalg.norm(br - bl), np.linalg.norm(tr - tl)))
    height = int(max(np.linalg.norm(tr - br), np.linalg.norm(tl - bl)))
    width, height = max(width, 1), max(height, 1)

    dst = np.array(
        [[0, 0], [width - 1, 0], [width - 1, height - 1], [0, height - 1]],
        dtype="float32",
    )
    matrix = cv2.getPerspectiveTransform(rect, dst)
    return cv2.warpPerspective(image, matrix, (width, height))
