"""명령줄 실행 파일.

예)
  python scan.py samples/receipt.jpg
  python scan.py samples/receipt.jpg -o output --mode color --show-steps
  python scan.py samples/            # 폴더 안 이미지 전부 처리
"""

import argparse
import sys
from pathlib import Path

import cv2

from doc_scanner import scan
from doc_scanner.enhance import MODES

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def collect_inputs(path: Path):
    if path.is_dir():
        return sorted(p for p in path.iterdir() if p.suffix.lower() in IMAGE_EXTS)
    return [path]


def main(argv=None):
    parser = argparse.ArgumentParser(description="OpenCV 문서 스캐너")
    parser.add_argument("input", type=Path, help="이미지 파일 또는 폴더")
    parser.add_argument("-o", "--output", type=Path, default=Path("output"),
                        help="결과 저장 폴더 (기본: output)")
    parser.add_argument("-m", "--mode", choices=MODES, default="bw",
                        help="후처리 모드: color / gray / bw (기본: bw)")
    parser.add_argument("--show-steps", action="store_true",
                        help="검출 윤곽 이미지(*_outline.jpg)도 함께 저장")
    args = parser.parse_args(argv)

    inputs = collect_inputs(args.input)
    if not inputs:
        print(f"처리할 이미지가 없습니다: {args.input}", file=sys.stderr)
        return 1

    args.output.mkdir(parents=True, exist_ok=True)
    failed = 0
    for path in inputs:
        image = cv2.imread(str(path))
        if image is None:
            print(f"[건너뜀] 읽을 수 없는 파일: {path}")
            failed += 1
            continue

        result = scan(image, mode=args.mode)
        out_path = args.output / f"{path.stem}_scanned.png"
        cv2.imwrite(str(out_path), result.scanned)
        if args.show_steps:
            cv2.imwrite(str(args.output / f"{path.stem}_outline.jpg"), result.outline)

        status = "OK" if result.found else "문서 윤곽 못 찾음(전체 이미지 처리)"
        print(f"[{status}] {path.name} -> {out_path}")

    return 1 if failed == len(inputs) else 0


if __name__ == "__main__":
    sys.exit(main())
