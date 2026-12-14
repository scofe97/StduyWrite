# -*- coding: utf-8 -*-
"""GPU 노드와 파드 할당 전체 지도 — 1절부터 4절까지의 흐름 요약.

# 타입 스펙: type-steps
"""
import sys
sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 340
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "CHAPTER MAP · SCHEDULING GPUS",
    "GPU 인식에서 컨테이너 주입과 커널 경계까지",
    "1절의 Pending 원인에서 시작해 2절 다섯 층, 3절 할당·공유 비교, 4절 장치 파일 보안 경계로 이어지는 네 단계 흐름입니다.",
    lead="네 단계를 따라가며 할당 경로와 격리 한계를 함께 짚습니다",
)

STEPS = [
    ("01", "바닥 제약과 Pending", "1절", WARN, "kubelet GPU 비인식", "nvidia.com/gpu 없음", False),
    ("02", "다섯 층 할당 경로", "2절", ACC, "Driver · Plugin · CDI", "비권한 장치 마운트", True),
    ("03", "할당·공유 방식 비교", "3절", INFO, "Plugin vs DRA · MIG", "격리·단위 트레이드오프", False),
    ("04", "장치 파일 보안 경계", "4절", BAD, "/dev/nvidia0 ioctl", "공유 커널 탈출 위험", False),
]

N = len(STEPS)
MX = 24
GAP = 16
BOX_W = 216
BOX_H = 144
Y0 = 104
# 24 + 4*216 + 3*16 + 24 = 960
assert MX * 2 + N * BOX_W + (N - 1) * GAP == W

# Connectors first (z-order)
for i in range(N - 1):
    x1 = MX + i * (BOX_W + GAP) + BOX_W
    x2 = MX + (i + 1) * (BOX_W + GAP)
    ym = Y0 + BOX_H // 2
    d.arrow([(x1, ym), (x2 - 2, ym)], MUTED, "ar", 1.4)

# Step cards
for i, (num, title, sec, col, line1, line2, is_focal) in enumerate(STEPS):
    x = MX + i * (BOX_W + GAP)
    cx = x + BOX_W // 2
    if is_focal:
        d.tone(x, Y0, BOX_W, BOX_H, ACC, r=8, op="18", sw=1.4)
    else:
        d.box(x, Y0, BOX_W, BOX_H, PAPER2, col, sw=1.1, r=8)

    # Number pill + section tag
    d.o.append(f'<rect x="{x+12}" y="{Y0+12}" width="28" height="20" rx="4" fill="{col}24" stroke="{col}" stroke-width="0.9"/>')
    d.t(x + 26, Y0 + 26, num, 11, col, MONO, "middle", 700)
    d.t(x + BOX_W - 12, Y0 + 26, sec, 12, MUTED, KR, "end", 600)

    # Title & two concise phrases
    d.t(cx, Y0 + 68, title, 14, INK, KR, "middle", 600)
    d.line(x + 16, Y0 + 84, x + BOX_W - 16, Y0 + 84, RULE, 0.8)
    d.t(cx, Y0 + 106, line1, 12, col, MONO if not any("가" <= c <= "힣" for c in line1) else KR, "middle", 500)
    d.t(cx, Y0 + 126, line2, 12, MUTED, KR, "middle", 400)

LEG_Y = Y0 + BOX_H + 36  # 284
d.legend(LEG_Y, [
    ("제약·원인", WARN),
    ("핵심 경로", ACC),
    ("선택 비교", INFO),
    ("보안 위험", BAD),
])

d.save("02-01.chapter-overview.svg")
