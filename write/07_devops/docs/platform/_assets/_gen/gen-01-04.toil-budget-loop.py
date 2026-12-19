#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
"""01-04 §3 — Toil 측정·상한 점검에서 제거·셀프서비스·자동화로 이어지는 의사결정 흐름.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
본문 근거: 01-04 §3 「제거·셀프서비스·자동화 우선순위」.
공식 근거: Google SRE Book Ch.5 Eliminating Toil, Google SRE Workbook Ch.6 Eliminating Toil.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

# 레이아웃 상수 (type-flowchart 컨벤션, 모든 좌표 4px 배수)
W = 920
CX = 176        # 왼쪽 결정 축 중앙
DX = 128        # 다이아몬드 반폭 (x: 48..304)
DY = 40         # 다이아몬드 반높이
BW = 256        # 결정 축 박스 폭 (x: 48..304)

RX0 = 432       # 오른쪽 결과 박스 시작 (분기 화살표 304 -> 432, 길이 128)
RW = 272        # 오른쪽 결과 박스 폭 (x: 432..704)
RCX = RX0 + RW // 2  # 568

LOOP_X = 824    # 오른쪽 재측정 피드백 수직 버스 (704 -> 824, 여유 120)

# 수직 단계 좌표 (4px 배수)
Y_START = 96    # Oval h=40 (96..136)
Y_MEAS = 172    # Step h=48 (172..220), cy=196 (화살표 길이 36px >= 128/4)
Y_D1 = 300      # Diamond 1 cy=300 (260..340)
Y_D2 = 424      # Diamond 2 cy=424 (384..464)
Y_D3 = 548      # Diamond 3 cy=548 (508..588)
Y_D4 = 672      # Diamond 4 cy=672 (632..712)
Y_RUN = 752     # Bottom Box h=48 (752..800), cy=776

LEG = 832       # 800 + 32
H = 880         # 832 + 48 (범례 아래 여유 24 >= 16)

assert W % 4 == 0 and H % 4 == 0 and W <= 1000 and H - (LEG + 24) >= 16


def fam(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) or "·" in txt else MONO


def diamond(d, cx, cy, dx, dy, line1, line2, color, focal=False):
    pts = f"{cx},{cy-dy} {cx+dx},{cy} {cx},{cy+dy} {cx-dx},{cy}"
    op = "18" if focal else "12"
    sw = 1.5 if focal else 1.1
    d.o.append(
        f'<polygon points="{pts}" fill="{color}{op}" stroke="{color}" stroke-width="{sw}"/>'
    )
    tc = ACC if focal else INK
    d.t(cx, cy - 4, line1, 13, tc, fam(line1), "middle", 600)
    d.t(cx, cy + 16, line2, 13, tc, fam(line2), "middle", 600 if focal else 500)


def action_box(d, x, cy, w, h, line1, line2, color):
    y = cy - h // 2
    d.tone(x, y, w, h, color, 6, "14", 1.1)
    d.t(x + w // 2, y + 21, line1, 13, color, fam(line1), "middle", 600)
    d.t(x + w // 2, y + 40, line2, 12, MUTED, fam(line2), "middle")


def merge_dot(d, x, y, color=MUTED):
    d.o.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{color}"/>')


d = D(
    W,
    H,
    "SRE · 01-04 · FLOWCHART",
    "Toil 측정 · 상한 점검과 제거 · 자동화 분기",
    "반복 운영 업무 감지에서 시간·빈도 측정을 거쳐 50% 상한 또는 고빈도 여부를 판정하고, "
    "1단계 원인 제거, 2단계 셀프서비스·IDP 전환, 3단계 ROI 기반 자동화, 미충족 시 런북 유지·배치 처리로 분기한 뒤 "
    "주기적 재측정 루프로 합류하는 의사결정 흐름도.",
    "측정 뒤 제거 → 셀프서비스 → 자동화 순으로 거르고, 결과를 재측정 루프로 검증합니다",
)

# 1. Start Oval (rx=20)
d.o.append(
    f'<rect x="{CX-112}" y="{Y_START}" width="224" height="40" rx="20" fill="{INFO}14" stroke="{INFO}" stroke-width="1.1"/>'
)
d.t(CX, Y_START + 25, "반복 운영 업무 감지", 13, INK, KR, "middle", 600)

# Arrow: Start -> Measure
d.arrow([(CX, Y_START + 40), (CX, Y_MEAS)], MUTED, "ar", 1.4)

# 2. Step: Measure
d.tone(CX - BW // 2, Y_MEAS, BW, 48, INFO, 6, "14", 1.1)
d.t(CX, Y_MEAS + 21, "Toil 시간 · 빈도 측정", 13, INK, KR, "middle", 600)
d.t(CX, Y_MEAS + 40, "티켓 · 온콜 · 주간 비율", 12, MUTED, KR, "middle")

# Arrow: Measure -> D1
d.arrow([(CX, Y_MEAS + 48), (CX, Y_D1 - DY)], MUTED, "ar", 1.4)

# 3. Decision 1 (FOCAL — 50% 상한 · 고빈도 관문)
diamond(d, CX, Y_D1, DX, DY, "Toil ≥ 50% 또는", "고빈도 반복?", ACC, focal=True)

# D1 -> Right (아니오) -> 관찰 유지
d.arrow([(CX + DX, Y_D1), (RX0, Y_D1)], MUTED, "ar", 1.4)
d.t((CX + DX + RX0) // 2, Y_D1 - 10, "아니오", 12, MUTED, KR, "middle", 600)
action_box(d, RX0, Y_D1, RW, 48, "관찰 유지 · 백로그", "저빈도 · 상한 여유", INFO)

# D1 -> Down (예) -> D2
d.arrow([(CX, Y_D1 + DY), (CX, Y_D2 - DY)], ACC, "acc", 1.5)
d.t(CX + 12, (Y_D1 + DY + Y_D2 - DY) // 2 + 4, "예", 12, ACC, KR, "start", 600)

# 4. Decision 2 (원인 자체 불필요?)
diamond(d, CX, Y_D2, DX, DY, "원인 자체가", "불필요한가?", INFO)

# D2 -> Right (예) -> 1단계 제거
d.arrow([(CX + DX, Y_D2), (RX0, Y_D2)], OK, "ok", 1.4)
d.t((CX + DX + RX0) // 2, Y_D2 - 10, "예", 12, OK, KR, "middle", 600)
action_box(d, RX0, Y_D2, RW, 48, "1단계 · 원인 제거", "오탐 알림 · 절차 삭제", OK)

# D2 -> Down (아니오) -> D3
d.arrow([(CX, Y_D2 + DY), (CX, Y_D3 - DY)], MUTED, "ar", 1.4)
d.t(CX + 12, (Y_D2 + DY + Y_D3 - DY) // 2 + 4, "아니오", 12, MUTED, KR, "start", 600)

# 5. Decision 3 (타 팀 요청 업무?)
diamond(d, CX, Y_D3, DX, DY, "타 팀의 반복", "요청 업무인가?", INFO)

# D3 -> Right (예) -> 2단계 셀프서비스
d.arrow([(CX + DX, Y_D3), (RX0, Y_D3)], OK, "ok", 1.4)
d.t((CX + DX + RX0) // 2, Y_D3 - 10, "예", 12, OK, KR, "middle", 600)
action_box(d, RX0, Y_D3, RW, 48, "2단계 · 셀프서비스", "API · IDP · GitOps PR", OK)

# D3 -> Down (아니오) -> D4
d.arrow([(CX, Y_D3 + DY), (CX, Y_D4 - DY)], MUTED, "ar", 1.4)
d.t(CX + 12, (Y_D3 + DY + Y_D4 - DY) // 2 + 4, "아니오", 12, MUTED, KR, "start", 600)

# 6. Decision 4 (ROI 충족?)
diamond(d, CX, Y_D4, DX, DY, "자동화 ROI 를", "충족하는가?", INFO)

# D4 -> Right (예) -> 3단계 자동화
d.arrow([(CX + DX, Y_D4), (RX0, Y_D4)], OK, "ok", 1.4)
d.t((CX + DX + RX0) // 2, Y_D4 - 10, "예", 12, OK, KR, "middle", 600)
action_box(d, RX0, Y_D4, RW, 48, "3단계 · 자동화 구현", "코드 · 이벤트 트리거", OK)

# D4 -> Down (아니오) -> 런북 유지
d.arrow([(CX, Y_D4 + DY), (CX, Y_RUN)], WARN, "warn", 1.4)
d.t(CX + 12, (Y_D4 + DY + Y_RUN) // 2 + 4, "아니오", 12, WARN, KR, "start", 600)

# 7. Bottom Action: 런북 유지 · 재평가
action_box(d, CX - BW // 2, Y_RUN + 24, BW, 48, "런북 유지 · 배치 처리", "문서화 후 주기 재평가", WARN)

# 8. 피드백 재측정 버스 (모든 결과 -> 수직 버스 LOOP_X -> Step 측정 오른쪽)
MEAS_CY = Y_MEAS + 24  # 188
RUN_CY = Y_RUN + 24    # 768

# 각 우측 박스 -> LOOP_X 수평 합류선 + merge dot
for cy in (Y_D1, Y_D2, Y_D3, Y_D4):
    d.line(RX0 + RW, cy, LOOP_X, cy, MUTED, 1.2, "4 4")
    merge_dot(d, LOOP_X, cy, MUTED)

# 하단 런북 박스 -> LOOP_X -> MEAS_CY -> Step 측정 오른쪽 (ㄷ자 직각 점선 화살표)
d.arrow(
    [(CX + BW // 2, RUN_CY), (LOOP_X, RUN_CY), (LOOP_X, MEAS_CY), (CX + BW // 2, MEAS_CY)],
    MUTED,
    "ar",
    1.3,
    "4 4",
)
d.t((CX + BW // 2 + LOOP_X) // 2, MEAS_CY - 12, "주간 · 분기 재측정 루프", 12, MUTED, KR, "middle", 500)

# 범례 (본문 사용 색 4종: INFO, ACC, OK, WARN)
d.legend(
    LEG,
    [
        ("감지 · 측정 · 질문", INFO),
        ("상한 핵심 관문", ACC),
        ("제거 · 위임 · 자동화", OK),
        ("런북 보류 · 재평가", WARN),
    ],
)

out_path = (
    sys.argv[1]
    if len(sys.argv) > 1
    else str(ASSETS / "01-04.toil-budget-loop.svg")
)
d.save(out_path)
print("ok", pathlib.Path(out_path).name, W, H)
