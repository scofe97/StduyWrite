# 02-03.chapter-overview — 네 단계 흐름 (구조 → 규칙 → 서비스 → 대안)
# 본문 요구: 세 기술로 가는 길을 절 순서로 잇는다
# 타입 스펙: type-process — 단계 머리 + 한 줄 체인(Stage framework with semantic slots).
import sys; sys.path.insert(0, ".")
import dd, ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 920, 488
d = D(W, H, "02-03 · CHAPTER MAP",
      "kube-proxy 를 이해하는 세 기술 전체 지도",
      "구조를 알고 규칙 한 줄을 읽으면 서비스 확률 분배가 보이고, 그 한계에서 IPVS·eBPF 대안이 나온다.",
      lead="구조 → 규칙 → 서비스 분배 → 그 한계에서 나온 대안")

BW, BH, GAP = 176, 120, 48
CX = [36 + BW // 2 + i * (BW + GAP) for i in range(4)]           # 124 348 572 796
CY = 284
STAGES = ["§1 구조", "§2 규칙", "§3 서비스", "§4·§5 대안"]
NODES = [
    ("구성과 실행", "훅 · 우선순위", "같은 이름 다른 체인", None),
    ("매치·타깃", "조건 판별 · 종결 범위", "헤더 변경은 -j 하나", None),
    ("확률 분배", "1/3 · 1/2 · 무조건", "DNAT · 조건부 SNAT", ACC),
    ("IPVS·eBPF", "해시 표 · 커널 맵", "리스트 순회의 대안", INFO),
]
EDGE = ["그 안에", "쌓으면", "한계에서"]

ddx.band(d, 100, 408, "규칙 한 줄을 읽으면 서비스 분배와 대안의 이유가 이어진다", x=20, w=880)
for cx, s in zip(CX, STAGES):
    d.t(cx, 192, s, 12, SOFT, KR, "middle", 600)
for cx, (l, sub, tag, c) in zip(CX, NODES):
    x, y = cx - BW // 2, CY - BH // 2
    if c is ACC:
        d.o.append(f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="6" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
        tc = ACC
    else:
        d.box(x, y, BW, BH, PAPER2, c or RULE, 1.1, 6)
        tc = c or INK
    d.t(cx, CY - 26, ddx.fit(l, 14, BW - 16, l), 14, tc, KR, "middle", 600)
    d.t(cx, CY + 2, ddx.fit(sub, 12, BW - 14, sub), 12, MUTED, KR)
    d.t(cx, CY + 32, ddx.fit(tag, 12, BW - 12, tag), 12, SOFT, KR)
for i, lab in enumerate(EDGE):
    a, b = CX[i] + BW // 2, CX[i + 1] - BW // 2
    d.path(f"M {a+6} {CY} L {b-10} {CY}", MUTED, 1.5, m="ar")
    d.t((a + b) // 2, CY - 16, ddx.fit(lab, 12, GAP + 4, f"corridor {lab}"), 12, MUTED, KR)

d.legend(432, [("이 편의 중심", ACC), ("한계에서 나온 대안", INFO)])
d.save("02-03.chapter-overview.svg")
print("ok 02-03.chapter-overview")
