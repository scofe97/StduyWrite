# 04-04.chapter-overview — 이 편의 여섯 절을 "기초 교체(§1~§3) + 동작 확장(§4~§6)" 층 지도로 묶는다.
# 타입 스펙: type-layers — 6개 전체 폭 가로 밴드(같은 x·폭·높이 56px), 왼쪽 절 인덱스·이름·오른쪽 핵심 개념, focal 1곳(§4).
# 출처: 04-04 본문 §1~§6 요약과 핵심 요약. 없는 사실은 넣지 않았다.
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 560
d = D(W, H, "CHAPTER MAP · 04-04",
      "IPv6 와 일반화 포워딩 — 여섯 절의 층 지도",
      "04-04 편의 전체 구조. 앞쪽 세 층(§1~§3)은 네트워크 계층의 기초를 바꾸는 IPv6 헤더·터널링·경로 MTU 블랙홀을 다루고, 뒤쪽 세 층(§4~§6)은 기초는 둔 채 동작을 넓힌 일반화 포워딩·흐름 표 예제·미들박스와 아키텍처 원칙을 잇는다.",
      "§1~§3 기초 교체 (IPv6·터널·MTU)  →  §4~§6 동작 확장 (일치·동작·흐름 표·미들박스)")

BX, BW, BH, GAP = 148, 784, 56, 8
Y0 = 108

# 좌측 두 그룹 묶음 표시 (회전 없는 가로 두 줄 한글)
G1_Y0, G1_H = Y0, BH * 3 + GAP * 2               # 184
G2_Y0, G2_H = Y0 + G1_H + 16, BH * 3 + GAP * 2   # 184

d.path(f"M 134 {G1_Y0 + 6} L 124 {G1_Y0 + 6} L 124 {G1_Y0 + G1_H - 6} L 134 {G1_Y0 + G1_H - 6}", INFO, 1.4)
d.t(116, G1_Y0 + G1_H / 2 - 8, "기초 교체", 13, INFO, KR, "end", 600)
d.t(116, G1_Y0 + G1_H / 2 + 12, "IPv6 전환", 12, MUTED, KR, "end")

d.path(f"M 134 {G2_Y0 + 6} L 124 {G2_Y0 + 6} L 124 {G2_Y0 + G2_H - 6} L 134 {G2_Y0 + G2_H - 6}", ACC, 1.4)
d.t(116, G2_Y0 + G2_H / 2 - 8, "동작 확장", 13, ACC, KR, "end", 600)
d.t(116, G2_Y0 + G2_H / 2 + 12, "SDN·아키텍처", 12, MUTED, KR, "end")

LAYERS = [
    (Y0,                        "§1", "IPv6 40바이트 고정 헤더",     "128비트 주소 · 단편화·체크섬·옵션 제거 · RFC 8200", INFO, False),
    (Y0 + (BH + GAP),           "§2", "터널링과 IPv6 전환 현실",     "프로토콜 41 캡슐화 · 안쪽 MTU 1480 · AAAA 도달 조건", INFO, False),
    (Y0 + (BH + GAP) * 2,       "§3", "경로 MTU 발견과 블랙홀 대처",  "PTB 차단 · ICMP 허용 · MSS 클램핑 · PLPMTUD · 1280 고정", WARN, False),
    (G2_Y0,                     "§4", "일치·동작 기반 일반화 포워딩", "OpenFlow 1.0 12필드 일치 · 전달·폐기·재작성 · SDN", ACC,  True),
    (G2_Y0 + (BH + GAP),        "§5", "흐름 표 포워딩·분산·방화벽",   "같은 토폴로지 위 표 교체만으로 세 동작 구성 · P4", OK,   False),
    (G2_Y0 + (BH + GAP) * 2,    "§6", "미들박스와 인터넷 원칙",       "NAT·방화벽·NFV · IP 모래시계 · 종단 간 논증 긴장", INFO, False),
]

for y, tag, name, sub, c, focal in LAYERS:
    if focal:
        d.tone(BX, y, BW, BH, ACC, 6, "16", 1.5)
    else:
        d.box(BX, y, BW, BH, PAPER2, RULE, 1.0, 6)
        d.o.append(f'<rect x="{BX}" y="{y}" width="5" height="{BH}" rx="2" fill="{c}"/>')
    d.t(BX + 28, y + 34, tag, 12, c, MONO, "middle", 600)
    d.t(BX + 56, y + 34, name, 14, ACC if focal else INK, KR, "start", 600)
    d.t(BX + BW - 16, y + 34, sub, 13, MUTED, KR, "end")

d.legend(508, [("핵심 전환 · 일반화 포워딩", ACC), ("기초·원칙", INFO), ("운영 장애·대처", WARN), ("흐름 표 응용", OK)])
d.t(932, H - 8, "KUROSE-ROSS 9E §4.3.4–4.5 · 6 SECTIONS", 8, SOFT, MONO, "end")

out = pathlib.Path(__file__).resolve().parent.parent / "04-04.chapter-overview.svg"
d.save(out)
print("→", out)
