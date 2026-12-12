# Doc Scanner — OpenCV 문서 스캐너

비스듬히 찍은 문서 사진에서 종이 영역을 자동으로 찾아 **정면에서 본 것처럼 반듯하게 펴고**,
스캔본처럼 깔끔하게 만들어 주는 명령줄 도구입니다.

## 프로젝트 개요

휴대폰으로 과제나 영수증을 찍으면 각도가 틀어지고 그림자가 생깁니다.
이 프로젝트는 OpenCV만으로 다음 과정을 자동화합니다.

1. **문서 검출** — 가우시안 블러 → Canny 엣지 → 윤곽선 검출 후, 꼭짓점이 4개인 가장 큰 볼록 다각형을 문서로 판단
2. **원근 변환** — 네 꼭짓점을 정렬하고 `getPerspectiveTransform` / `warpPerspective`로 직사각형으로 폄
3. **후처리** — 적응형 이진화(흑백 스캔), 회색조, CLAHE 대비 보정(컬러) 중 선택

문서를 찾지 못하면 이미지 전체에 후처리만 적용하고 그 사실을 알려 줍니다.

## 데모

![demo](docs/demo.jpg)

왼쪽부터 **입력 사진 → 검출된 문서 윤곽(초록) → 스캔 결과(bw 모드)** 입니다.

## 사용한 패키지와 버전

| 패키지 | 개발/테스트 버전 | 용도 |
|---|---|---|
| Python | 3.13 | |
| opencv-python | 4.8 이상 (5.0.0에서 테스트) | 이미지 처리 |
| numpy | 1.24 이상 (2.5.3에서 테스트) | 배열 연산 |
| pytest | 7.0 이상 (9.1.1에서 테스트) | 단위 테스트 |

설치:

```bash
pip install -r requirements.txt
```

## 실행 방법

```bash
cd choi_jinbum

# 1) (선택) 테스트용 샘플 사진 만들기 → samples/ 에 저장
python tools/make_sample.py

# 2) 사진 한 장 스캔 → output/<이름>_scanned.png
python scan.py samples/tilted_doc.jpg

# 3) 폴더 전체 + 검출 윤곽 이미지도 저장
python scan.py samples -o output --show-steps

# 4) 컬러 모드로 저장
python scan.py samples/tilted_doc.jpg -m color
```

옵션:

| 옵션 | 설명 | 기본값 |
|---|---|---|
| `input` | 이미지 파일 또는 폴더 | (필수) |
| `-o, --output` | 결과 저장 폴더 | `output` |
| `-m, --mode` | `color` / `gray` / `bw` | `bw` |
| `--show-steps` | 검출 윤곽 이미지(`*_outline.jpg`)도 저장 | 꺼짐 |

파이썬 코드에서 모듈로 쓸 수도 있습니다.

```python
import cv2
from doc_scanner import scan

result = scan(cv2.imread("photo.jpg"), mode="bw")
if result.found:
    cv2.imwrite("scanned.png", result.scanned)
```

테스트 실행:

```bash
python -m pytest tests
```

## 폴더 구조

```
choi_jinbum/
├── doc_scanner/        # 직접 만든 패키지
│   ├── detect.py       # 문서 윤곽 검출
│   ├── geometry.py     # 꼭짓점 정렬, 원근 변환
│   ├── enhance.py      # 후처리 (color / gray / bw)
│   └── scanner.py      # 전체 파이프라인 scan()
├── scan.py             # 명령줄 실행 파일
├── tools/make_sample.py# 테스트용 샘플 사진 생성
├── tests/              # pytest 단위 테스트
├── samples/            # 입력 예시 사진
├── docs/demo.jpg       # README 데모 이미지
└── requirements.txt
```

## 한계

- 배경과 종이의 색이 비슷하거나 종이 테두리가 손·물건에 가려지면 검출에 실패할 수 있습니다.
- 구겨지거나 휘어진 종이는 평면 변환만으로는 완전히 펴지지 않습니다.

## 참고 자료

- OpenCV 공식 문서 — Geometric Transformations of Images: https://docs.opencv.org/4.x/da/d6e/tutorial_py_geometric_transformations.html
- OpenCV 공식 문서 — Contours: https://docs.opencv.org/4.x/d3/d05/tutorial_py_table_of_contents_contours.html
- OpenCV 공식 문서 — Image Thresholding (adaptive threshold): https://docs.opencv.org/4.x/d7/d4d/tutorial_py_thresholding.html
- Adrian Rosebrock, "How to Build a Kick-Ass Mobile Document Scanner in Just 5 Minutes", PyImageSearch: https://pyimagesearch.com/2014/09/01/build-kick-ass-mobile-document-scanner-just-5-minutes/
- 강의 예시 프로젝트: https://github.com/Practical-CV/Measuring-Size-of-Objects-with-OpenCV
