# 타입 스펙: type-dp-security-matrix
# 03-04 §1 Jenkinsfile 세 가지 배치 모델 × 다섯 가지 운영 평가 축 비교 행렬
"""03-04 Jenkinsfile 배치 모델 비교 행렬(type-dp-security-matrix) — 도식 생성기.

실행: cd ~/runners-high/write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-03-04.jenkinsfile-placement-matrix.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import (  # noqa: E402
    D,
    PAPER2,
    INK,
    MUTED,
    SOFT,
    RULE,
    ACC,
    OK,
    WARN,
    BAD,
    INFO,
    KR,
    MONO,
)

LP = 16
CW = 188
GAP = 16
RW = 228
RG = 16
RP = 24
NCOL = 3
W = LP + CW + GAP + NCOL * RW + (NCOL - 1) * RG + RP  # 960

HY = 96
HH = 52
RH = 48
RS = 56
ROW0 = HY + HH + 20  # 168
NROW = 5
ROWS_BOTTOM = ROW0 + (NROW - 1) * RS + RH  # 440
LEG_Y = ROWS_BOTTOM + 24  # 464
H = LEG_Y + 48  # 512

d = D(
    W,
    H,
    "JENKINS · JENKINSFILE PLACEMENT MATRIX",
    "Jenkinsfile 배치 모델 3종 비교 행렬",
    "앱 저장소 루트 동거, 중앙 파이프라인 저장소, 얇은 Jenkinsfile 과 Shared Library 조합을 변경 추적, 권한 분리, 브랜치 일치, 다중 서비스 재사용, 보안 리스크 다섯 축으로 비교한 행렬",
    lead="변경 자율성(좌)과 중앙 통제·재사용(우)의 맞교환을 다섯 평가 축으로 비교합니다",
)


def colx(j):
    return LP + CW + GAP + j * (RW + RG)


# 헤더 행
d.box(LP, HY, CW, HH, PAPER2, RULE, 0.9, 6)
d.t(LP + CW // 2, HY + 22, "평가 축", 13, MUTED, KR, "middle", 600)
d.t(LP + CW // 2, HY + 40, "배치 모델 비교", 13, SOFT, KR, "middle")

COLS = [
    ("앱 저장소 동거", "root/Jenkinsfile"),
    ("중앙 파이프라인 저장소", "Script Path 분리"),
    ("얇은 파일 + Shared Lib", "@Library@v1.2.0"),
]
for j, (name, sub) in enumerate(COLS):
    cx = colx(j)
    d.box(cx, HY, RW, HH, PAPER2, RULE, 0.9, 6)
    d.t(cx + RW // 2, HY + 22, name, 13, INK, KR, "middle", 600)
    d.t(cx + RW // 2, HY + 40, sub, 12, MUTED, MONO, "middle")

ROWS = [
    ("변경 추적·리뷰", "MR"),
    ("권한·보안 경계", "RBAC"),
    ("브랜치 수명주기", "SCM"),
    ("다중 서비스 재사용", "DRY"),
    ("보안·실행 리스크", "RISK"),
]

# 셀: (주 라벨, 보조 라벨 or None, 색, focal 여부)
CELLS = [
    [
        ("코드·빌드 동시 MR", None, OK, False),
        ("별도 저장소 MR 필요", None, WARN, False),
        ("설정·로직 분리 리뷰", None, INFO, False),
    ],
    [
        ("앱 커미터가 직접 수정", None, BAD, False),
        ("운영팀 저장소로 격리", None, OK, False),
        ("라이브러리 권한 통제", None, OK, False),
    ],
    [
        ("브랜치별 자동 일치", None, OK, False),
        ("앱 브랜치와 어긋남", None, BAD, False),
        ("태그·SHA 버전 고정", None, OK, False),
    ],
    [
        ("복붙·구성 드리프트", None, BAD, False),
        ("잡별 분기 증가", None, WARN, False),
        ("vars 단일 변경 반영", "1커밋 일괄 표준화", ACC, True),
    ],
    [
        ("외부 MR 스크립트 변조", None, BAD, False),
        ("checkout 전 상태 보고", None, WARN, False),
        ("Trusted push 전권", None, WARN, False),
    ],
]

for r, (rname, rhint) in enumerate(ROWS):
    y = ROW0 + r * RS
    d.box(LP, y, CW, RH, PAPER2, RULE, 0.9, 4)
    d.t(LP + 12, y + 29, rname, 13, INK, KR, "start", 600)
    d.t(LP + CW - 10, y + 29, rhint, 11, SOFT, MONO, "end")

    for j, (val, sub, c, focal) in enumerate(CELLS[r]):
        cx = colx(j)
        if focal:
            d.tone(cx, y, RW, RH, ACC, 4, "1F", 1.5)
            d.t(cx + RW // 2, y + 20, val, 13, ACC, KR, "middle", 600)
            d.t(cx + RW // 2, y + 39, sub, 13, ACC, KR, "middle")
        else:
            d.tone(cx, y, RW, RH, c, 4, "14", 1.0)
            txt_col = BAD if c == BAD else INK
            d.t(cx + RW // 2, y + 29, val, 13, txt_col, KR, "middle", 600 if c == BAD else 400)

d.legend(
    LEG_Y,
    [
        ("유리", OK),
        ("역할 분리", INFO),
        ("트레이드오프", WARN),
        ("위험·제약", BAD),
        ("다중 서비스 핵심", ACC),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "03-04.jenkinsfile-placement-matrix.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
