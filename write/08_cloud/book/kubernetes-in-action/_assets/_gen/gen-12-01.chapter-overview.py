# 12-01 전체 개요 — 외부 요청이 진입·설정·선언·판정·기본 백엔드로 이어지는 6단계 흐름.
# 값 출처: 12-01 본문 (11.22.33.44:80, IngressClass, ADDRESS, pathType, defaultBackend).
# 타입 스펙: type-steps
import sys; sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, OK, KR, MONO

W, H = 960, 384
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 12-01 · STEPS",
    "외부 요청이 Ingress를 지나 파드에 닿기까지",
    "진입·계층 구분에서 설정 동기화·전달, 컨트롤러·진입점, 선언·진단, 경로·호스트 판정, "
    "기본 백엔드 처리로 이어지는 6단계 흐름.",
    "1~3절의 진입·제어 구조에서 4~7절의 선언·규칙 판정·기본 백엔드까지 6단계로 이어집니다",
)

STAGES = [
    ("01", "§1", "진입·계층 구분", "11.22.33.44:80", "L4 커널·L7 프록시", False),
    ("02", "§2", "설정 동기화·전달", "API watch", "파드 IP 직통", False),
    ("03", "§3", "컨트롤러·진입점", "LB · MetalLB", "IngressClass", False),
    ("04", "§4", "선언·진단", "backend 참조", "ADDRESS·응답 코드", False),
    ("05", "§5~6", "경로·호스트 판정", "pathType·다중 host", "최장 일치 우선", True),
    ("06", "§7", "기본 백엔드 처리", "defaultBackend", "L7 중간자", False),
]

N = len(STAGES)
STAGE_W = 152
START_X = (W - N * STAGE_W) // 2  # 24
RAIL_Y = 148
RAIL_H = 44
MED_CY = RAIL_Y + RAIL_H // 2     # 170
MED_R = 22
CARD_Y = 216
CARD_H = 100

# 연속 레일 (순서를 표현하므로 단계 사이 화살표 없음)
for i, (num, sec, title, l1, l2, focal) in enumerate(STAGES):
    x = START_X + i * STAGE_W
    cx = x + STAGE_W // 2
    c = ACC if focal else INFO

    if focal:
        d.o.append(f'<rect x="{x}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" fill="{ACC}18" stroke="none"/>')
        d.line(x, RAIL_Y, x + STAGE_W, RAIL_Y, ACC, 1.4)
        d.line(x, RAIL_Y + RAIL_H, x + STAGE_W, RAIL_Y + RAIL_H, ACC, 1.4)
    else:
        fill = PAPER2 if i % 2 == 0 else "#1B222C"
        d.o.append(f'<rect x="{x}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" fill="{fill}" stroke="none"/>')
        d.line(x, RAIL_Y, x + STAGE_W, RAIL_Y, RULE, 0.9)
        d.line(x, RAIL_Y + RAIL_H, x + STAGE_W, RAIL_Y + RAIL_H, RULE, 0.9)
    if i > 0:
        d.line(x, RAIL_Y, x, RAIL_Y + RAIL_H, RULE, 0.8)

    # 상단 번호·절 표지 + 수직 가이드
    d.t(cx, 112, f"{num} · {sec}", 12, ACC if focal else MUTED, MONO, "middle", 600)
    d.line(cx, 120, cx, RAIL_Y - 4, ACC if focal else RULE, 1.0)

    # 레일 중앙 메달리온
    d.o.append(
        f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" '
        f'fill="{PAPER}" stroke="{c}" stroke-width="{1.6 if focal else 1.1}"/>'
    )
    d.t(cx, MED_CY + 5, num, 13, c, MONO, "middle", 600)

    # 하단 카드
    card_x = x + 6
    card_w = STAGE_W - 12
    if focal:
        d.tone(card_x, CARD_Y, card_w, CARD_H, ACC, r=6, op="12", sw=1.4)
    else:
        d.box(card_x, CARD_Y, card_w, CARD_H, PAPER2, RULE, 0.9, r=6)
    d.t(cx, CARD_Y + 28, title, 13, ACC if focal else INK, KR, "middle", 600)
    l1_mono = all(ord(ch) < 128 or ch in "·" for ch in l1)
    l2_mono = all(ord(ch) < 128 or ch in "·" for ch in l2)
    d.t(cx, CARD_Y + 56, l1, 12, ACC if focal else INFO, MONO if l1_mono else KR, "middle")
    d.t(cx, CARD_Y + 80, l2, 12, MUTED, MONO if l2_mono else KR, "middle")

d.legend(336, [("진행 단계", INFO), ("핵심 분기 (§5~6)", ACC)])
d.save("12-01.chapter-overview.svg")
print("ok chapter-overview")
