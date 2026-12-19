#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-dp-security-matrix
"""01-04 §1 — Toil · Overhead · Engineering 세 업무 유형의 5축 비교 행렬.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
본문 근거: 01-04 §1 「Toil 의 6가지 성질과 3분법」.
공식 근거: Google SRE Book Ch.5 Eliminating Toil, Google SRE Workbook Ch.6 Eliminating Toil.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# 파라미터 계약 (type-dp-security-matrix §2 공식 적용, 4px 배수)
LP, RP = 16, 16
COMP_W, GAP0 = 132, 12
ROLE_W, GAP = 152, 12
HEAD_Y, HEAD_H = 96, 52
ROW_H, ROW_S = 68, 76

COLS = [
    ("수작업 · 반복성", "Manual"),
    ("규모 비례", "O(n)"),
    ("영구적 가치", "Enduring"),
    ("대표 예시", "Examples"),
    ("관리 목표", "Target"),
]

ROWS = [
    ("Toil", "운영 반복 잡무"),
    ("Overhead", "행정 · 협업"),
    ("Engineering", "설계 · 개발"),
]

# 각 셀: (주 라벨, 보조 라벨, 상태 레벨: bad | warn | ok | info | focal)
# focal 1곳: Toil × 관리 목표 (< 50% 상한 / 제거 · 자동화)
CELLS = [
    [
        ("높음", "수동 · 대응형", "bad"),
        ("선형 증가", "O(n) 팽창", "bad"),
        ("없음", "상태 유지", "bad"),
        ("알림 · 티켓", "수동 배포", "info"),
        ("< 50% 상한", "제거 · 자동화", "focal"),
    ],
    [
        ("중간", "비운영 잡무", "warn"),
        ("조직 비례", "서비스 무관", "info"),
        ("간접 가치", "조직 유지", "info"),
        ("회의 · 평가", "HR · 보고", "info"),
        ("최소화", "Toil 제외", "warn"),
    ],
    [
        ("낮음", "판단 · 창조", "ok"),
        ("아선형", "sublinear", "ok"),
        ("높음", "영구 개선", "ok"),
        ("자동화 · 설계", "SLO · 도구", "info"),
        ("≥ 50% 보호", "우선 투자", "ok"),
    ],
]

N = len(COLS)
W = LP + COMP_W + GAP0 + N * ROLE_W + (N - 1) * GAP + RP  # 984
ROW0 = HEAD_Y + HEAD_H + 16  # 164
rows_bottom = ROW0 + (len(ROWS) - 1) * ROW_S + ROW_H  # 384
LEG = rows_bottom + 24  # 408
H = LEG + 48  # 456

assert W == 984 and H == 456
assert W % 4 == 0 and H % 4 == 0 and H - (LEG + 24) >= 16


def fam(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) or "·" in txt else MONO


def rx(j):
    return LP + COMP_W + GAP0 + j * (ROLE_W + GAP)


def ry(k):
    return ROW0 + k * ROW_S


d = D(
    W,
    H,
    "SRE · 01-04 · MATRIX",
    "Toil · Overhead · Engineering 업무 분류",
    "Toil, Overhead, Engineering 세 행을 수작업과 반복성, 규모 비례 O(n), 영구적 가치, 대표 예시, 관리 목표 다섯 열로 비교한 격자. "
    "Toil은 수동 반복·선형 증가·영구적 가치 부재로 규정하고 50% 미만 상한과 제거·자동화를 핵심 관리 기준으로 강조한다. "
    "Overhead는 비운영 행정 잡무로 Toil과 구분하며, Engineering은 아선형 확장과 영구 개선을 만들어 50% 이상 시간 보호 대상임을 나타낸다.",
    "운영 업무를 반복·규모 비례·영구적 가치 5축으로 구분해 상한과 보호 대상을 가릅니다",
)

# 열 헤더
d.box(LP, HEAD_Y, COMP_W, HEAD_H, PAPER2, RULE, 1.0, 6)
d.t(LP + COMP_W // 2, HEAD_Y + 23, "업무 유형", 13, INK, KR, "middle", 600)
d.t(LP + COMP_W // 2, HEAD_Y + 41, "Category", 12, MUTED, MONO, "middle")

for j, (name, sub) in enumerate(COLS):
    x = rx(j)
    d.tone(x, HEAD_Y, ROLE_W, HEAD_H, INFO, 6, "18", 1.0)
    d.t(x + ROLE_W // 2, HEAD_Y + 23, name, 13, INK, fam(name), "middle", 600)
    d.t(x + ROLE_W // 2, HEAD_Y + 41, sub, 12, MUTED, fam(sub), "middle")

# 데이터 행
for k, (rname, rhint) in enumerate(ROWS):
    y = ry(k)
    d.box(LP, y, COMP_W, ROW_H, PAPER2, RULE, 0.9, 4)
    d.t(LP + 12, y + 28, rname, 13, INK, fam(rname), "start", 600)
    d.t(LP + 12, y + 50, rhint, 13, MUTED, fam(rhint), "start")

    for j, (val, sub, lv) in enumerate(CELLS[k]):
        x = rx(j)
        cx = x + ROLE_W // 2
        if lv == "bad":
            d.tone(x, y, ROLE_W, ROW_H, BAD, 4, "14", 1.0)
            c = BAD
        elif lv == "warn":
            d.tone(x, y, ROLE_W, ROW_H, WARN, 4, "14", 1.0)
            c = WARN
        elif lv == "ok":
            d.tone(x, y, ROLE_W, ROW_H, OK, 4, "14", 1.0)
            c = OK
        elif lv == "focal":
            d.tone(x, y, ROLE_W, ROW_H, ACC, 4, "18", 1.5)
            c = ACC
        else:
            d.tone(x, y, ROLE_W, ROW_H, INFO, 4, "10", 0.9)
            c = INK

        d.t(cx, y + 28, val, 13, c, fam(val), "middle", 600)
        d.t(cx, y + 50, sub, 13, ACC if lv == "focal" else MUTED, fam(sub), "middle")

d.legend(
    LEG,
    [
        ("Toil 위험", BAD),
        ("경계 주의", WARN),
        ("보호 · 건전", OK),
        ("기준 · 예시", INFO),
        ("핵심 상한", ACC),
    ],
)

out_path = (
    sys.argv[1]
    if len(sys.argv) > 1
    else str(ASSETS / "01-04.toil-classification.svg")
)
d.save(out_path)
print("ok", pathlib.Path(out_path).name, W, H)
