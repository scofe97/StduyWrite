# 타입 스펙: type-steps — 6개 절이 단일 LAN 판정에서 링크 가상화로 확장되는 순차 단계 지도.
# 출처: 《Computer Networking A Top-Down Approach》 9판 §6.4.3 · §6.4.4 · §6.5 구성 흐름
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, KR, MONO

W, H = 960, 404
d = D(W, H, "CNTD 06-04 · CHAPTER OVERVIEW",
      "스위치 판정에서 링크 가상화까지 여섯 단계",
      "단일 LAN의 스위치 판정과 자기 학습에서 출발해 장비 비교, VLAN 분할, MPLS·VXLAN 링크 가상화로 이어지는 6절 지도다.",
      "왼쪽에서 오른쪽으로 읽습니다. 물리 링크의 제약을 논리로 풀어내는 전환점이 4절 VLAN입니다.")

STAGES = [
    ("01", "§1", "판정 세 갈래", "플러딩 · 필터링", "포워딩", False),
    ("02", "§2", "자기 학습", "출발지 MAC 기록", "aging time 만료", False),
    ("03", "§3", "장비 비교", "L2 스위치 · STP", "L3 라우터 · TTL", False),
    ("04", "§4", "VLAN 분할", "포트 그룹 격리", "802.1Q 트렁킹", True),
    ("05", "§5", "MPLS 라벨", "20b 라벨 교체", "경로 제어", False),
    ("06", "§6", "VXLAN 터널", "UDP 4789 캡슐", "3계층 너머 L2", False),
]

N = len(STAGES)
STAGE_W = 148
START_X = (W - N * STAGE_W) // 2  # 36
RAIL_Y = 176
RAIL_H = 44
MED_CY = RAIL_Y + RAIL_H // 2     # 198
MED_R = 26

for i, (num, sec, title, sub1, sub2, focal) in enumerate(STAGES):
    x = START_X + i * STAGE_W
    cx = x + STAGE_W // 2
    # Rail segment (contiguous, alternating subtle fill, focal uses ACC tint)
    if focal:
        d.o.append(f'<rect x="{x}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
                   f'fill="{ACC}1C" stroke="{ACC}" stroke-width="1.2"/>')
    else:
        fill_op = "0D" if i % 2 == 0 else "16"
        d.o.append(f'<rect x="{x}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
                   f'fill="{INFO}{fill_op}" stroke="{RULE}" stroke-width="0.8"/>')

    c = ACC if focal else INFO
    # Number & vertical guide
    d.t(cx, 124, num, 11, c, MONO, "middle", 600)
    d.line(cx, 132, cx, 164, c if focal else RULE, 1.2 if focal else 1.0)

    # Medallion (opaque PAPER mask + outline + section label)
    d.o.append(f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{PAPER}" stroke="none"/>')
    d.o.append(f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" '
               f'fill="{c}1C" stroke="{c}" stroke-width="{1.6 if focal else 1.2}"/>')
    d.t(cx, MED_CY + 5, sec, 13, c, MONO, "middle", 600)

    # Copy block
    d.t(cx, 260, title, 14, c if focal else INK, KR, "middle", 600)
    d.t(cx, 286, sub1, 13, MUTED, KR, "middle", 400)
    d.t(cx, 308, sub2, 13, MUTED, KR, "middle", 400)

d.legend(352, [("물리→논리 전환점 (§4 VLAN)", ACC), ("단원 순서 (§1~§6)", INFO)])

out = pathlib.Path(__file__).resolve().parent.parent / "06-04.chapter-overview.svg"
d.save(out)
print("→", out)
