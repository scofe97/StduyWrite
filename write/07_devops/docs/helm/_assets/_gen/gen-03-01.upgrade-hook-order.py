# 타입 스펙: type-steps
# 1절 helm upgrade 시 pre-upgrade Hook · 차트 리소스 · post-upgrade Hook 실행 순서
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, PAPER, PAPER2, KR, MONO

W = 960
OUTER_X = 40
RAIL_Y = 168
RAIL_H = 40
MEDALLION_CY = RAIL_Y + RAIL_H // 2
MEDALLION_R = 28
NUM_Y = 120
GUIDE_Y1 = 132
GUIDE_Y2 = 164
TITLE_Y = 252
DESC_Y1 = 276
DESC_Y2 = 296
LEG_Y = 328
H = LEG_Y + 48

STEPS = [
    ("01", "CLI", "helm upgrade", True, ["업그레이드 시작", "템플릿 렌더"], False),
    ("02", "PRE", "pre-upgrade Hook", True, ["DB 마이그레이션", "완료까지 대기"], True),
    ("03", "APPLY", "차트 리소스 적용", False, ["Deployment 갱신", "본 리소스 반영"], False),
    ("04", "POST", "post-upgrade Hook", True, ["헬스체크 · 알림", "배포 후 검증"], False),
    ("05", "DONE", "릴리스 deployed", False, ["업그레이드 완료", "새 revision 기록"], False),
]

N = len(STEPS)
STAGE_W = (W - 2 * OUTER_X) // N  # 880 / 5 = 176 (4의 배수)

d = D(
    W,
    H,
    "HELM UPGRADE · HOOK EXECUTION ORDER",
    "helm upgrade 에서 pre-upgrade · 리소스 · post-upgrade 실행 순서",
    "helm upgrade 실행 시 pre-upgrade Hook이 완료된 뒤 차트 리소스를 적용하고 post-upgrade Hook을 거쳐 릴리스 deployed에 이르는 5단계 순서",
    lead="pre-upgrade Hook 이 끝나야 차트 리소스가 적용되므로 스키마 변경이 새 파드보다 먼저 끝납니다",
)

# ── 1. 연속 수평 레일 ────────────────────────────────────────────────────
for i, (num, tag, title, is_mono, desc, focal) in enumerate(STEPS):
    sx = OUTER_X + i * STAGE_W
    if focal:
        d.o.append(
            f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
            f'fill="{ACC}1A"/>'
        )
        d.line(sx, RAIL_Y, sx + STAGE_W, RAIL_Y, ACC, 1.2)
        d.line(sx, RAIL_Y + RAIL_H, sx + STAGE_W, RAIL_Y + RAIL_H, ACC, 1.2)
    else:
        seg_fill = PAPER2 if i % 2 == 0 else "#1B222C"
        d.o.append(
            f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
            f'fill="{seg_fill}"/>'
        )
        d.line(sx, RAIL_Y, sx + STAGE_W, RAIL_Y, RULE, 0.8)
        d.line(sx, RAIL_Y + RAIL_H, sx + STAGE_W, RAIL_Y + RAIL_H, RULE, 0.8)

# 레일 양 끝 세로 마감선
d.line(OUTER_X, RAIL_Y, OUTER_X, RAIL_Y + RAIL_H, RULE, 0.8)
d.line(OUTER_X + N * STAGE_W, RAIL_Y, OUTER_X + N * STAGE_W, RAIL_Y + RAIL_H, RULE, 0.8)

# ── 2. 번호 · 가이드선 · 메달리온 · 제목 · 설명 ─────────────────────────
for i, (num, tag, title, is_mono, desc, focal) in enumerate(STEPS):
    cx = OUTER_X + i * STAGE_W + STAGE_W // 2
    num_col = ACC if focal else MUTED
    guide_col = ACC if focal else RULE
    ring_col = ACC if focal else MUTED
    title_col = ACC if focal else INK

    # 단계 번호와 세로 가이드
    d.t(cx, NUM_Y, num, 12, num_col, MONO, "middle", 600)
    d.line(cx, GUIDE_Y1, cx, GUIDE_Y2, guide_col, 1.2 if focal else 1.0)

    # 불투명 배경 마스크 원 + 테두리 메달리온
    d.o.append(
        f'<circle cx="{cx}" cy="{MEDALLION_CY}" r="{MEDALLION_R}" fill="{PAPER}"/>'
    )
    if focal:
        d.o.append(
            f'<circle cx="{cx}" cy="{MEDALLION_CY}" r="{MEDALLION_R}" '
            f'fill="{ACC}18" stroke="{ACC}" stroke-width="1.4"/>'
        )
    else:
        d.o.append(
            f'<circle cx="{cx}" cy="{MEDALLION_CY}" r="{MEDALLION_R}" '
            f'fill="{PAPER2}" stroke="{ring_col}" stroke-width="1.1"/>'
        )
    d.t(cx, MEDALLION_CY + 4, tag, 12, ACC if focal else INK, MONO, "middle", 600)

    # 제목과 2줄 설명
    d.t(cx, TITLE_Y, title, 13, title_col, MONO if is_mono else KR, "middle", 600)
    d.t(cx, DESC_Y1, desc[0], 12, MUTED, KR, "middle")
    d.t(cx, DESC_Y2, desc[1], 12, MUTED, KR, "middle")

# ── 3. 범례 ──────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("순차 실행 단계", MUTED),
        ("핵심 선행 단계 (pre-upgrade)", ACC),
    ],
)

out_path = (
    sys.argv[1]
    if len(sys.argv) > 1
    else str(pathlib.Path(__file__).resolve().parent.parent / "03-01.upgrade-hook-order.svg")
)
d.save(out_path)
print("ok gen-03-01.upgrade-hook-order")
