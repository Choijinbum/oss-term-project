import sys
from pathlib import Path

import cv2
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from doc_scanner import order_points, four_point_transform, scan  # noqa: E402
from tools.make_sample import make_document, make_photo  # noqa: E402


def test_order_points_shuffled():
    pts = np.array([[100, 100], [0, 0], [100, 0], [0, 100]])
    expected = np.array([[0, 0], [100, 0], [100, 100], [0, 100]], dtype="float32")
    assert np.array_equal(order_points(pts), expected)


def test_four_point_transform_size():
    img = np.zeros((200, 300, 3), np.uint8)
    out = four_point_transform(img, [[10, 10], [210, 10], [210, 110], [10, 110]])
    assert out.shape[:2] == (100, 200)


def test_scan_finds_document_corners():
    corners = [[260, 140], [930, 230], [860, 960], [170, 860]]
    photo = make_photo(make_document(), corners)
    result = scan(photo, mode="bw")
    assert result.found
    detected = order_points(result.corners)
    # 검출 꼭짓점이 실제 꼭짓점에서 15px 이내
    assert np.abs(detected - order_points(corners)).max() < 15


@pytest.mark.parametrize("mode,ndim", [("color", 3), ("gray", 2), ("bw", 2)])
def test_modes(mode, ndim):
    photo = make_photo(make_document(), [[260, 140], [930, 230], [860, 960], [170, 860]])
    assert scan(photo, mode=mode).scanned.ndim == ndim


def test_no_document_falls_back():
    blank = np.full((600, 800, 3), 128, np.uint8)
    result = scan(blank)
    assert not result.found
    assert result.scanned.shape[:2] == blank.shape[:2]


def test_bad_mode():
    with pytest.raises(ValueError):
        scan(np.zeros((100, 100, 3), np.uint8), mode="sepia")
