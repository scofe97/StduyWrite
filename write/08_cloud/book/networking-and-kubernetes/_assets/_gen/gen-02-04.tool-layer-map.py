# 02-04.tool-layer-map — 도구마다 보는 OSI 계층 범위가 다르고, 수사 순서는 계층 순서가 아니다
# 본문 요구: "도구가 보는 계층과 수사 순서의 차이" 소절. 막대 길이가 도구의 실제 관측 계층 범위,
#           열 아래 번호가 수사 사다리의 관문 번호다. 둘이 오르내리며 어긋나는 것이 논지다.
# 타입 스펙: type-gantt — 막대 길이가 곧 구간. 가로 시간축 대신 세로 OSI 계층축을 쓴 회전 배치다.
# 이력: 2026-12-25 1차 doc-review 반영 — sys.path 보완, traceroute L3–L4 스팬 보정,
#       cURL→curl 소문자 통일, openssl s_client 1줄 폭 확보, 전 계층→L2–L7 캡처 정정,
#       회색 범례 중복 제거(관문 밖 보조 1색 통일 + 점선 구분), 한글 13px·2줄 계층 라벨로
#       kr-ratio 및 text-line/text-box 결함 해소.
import sys
sys.path.insert(0, ".")
from dd import D, INK, MUTED, RULE, ACC, OK, WARN, INFO, PAPER2, KR, MONO

W, H = 1000, 560
ROW_X, ROW_W, ROW_Y0, ROW_H, ROW_STRIDE = 12, 136, 176, 52, 58
COL_X0, COL_W, COL_STRIDE = 158, 100, 104
BAR_W, HALF = 28, 18

LAYERS = [
    ("L7 응용", "HTTP · DNS"),
    ("L6/5 세션", "TLS 핸드셰이크"),
    ("L4 전송", "TCP · UDP"),
    ("L3 네트워크", "IP · ICMP"),
    ("L2 링크", "ARP · MAC"),
]

# (도구, 관문 라벨, 첫 행, 마지막 행, 색, 점선여부)
TOOLS = [
    ("dig", "관문 1", 0, 0, OK, False),
    ("ping", "관문 2", 3, 3, INFO, False),
    ("traceroute", "관문 2", 2, 3, INFO, False),
    ("ss", "관문 3", 2, 2, WARN, False),
    ("openssl s_client", "관문 4", 0, 2, ACC, False),
    ("curl", "관문 4", 0, 2, ACC, False),
    ("tcpdump", "보조 (L2–L7)", 0, 4, MUTED, False),
    ("ip neigh", "보조 (L2)", 4, 4, MUTED, True),
]

d = D(W, H, "SPAN MATRIX · 02-04 DIAGNOSIS",
      "도구가 보는 계층 — 수사 순서는 계층 순서가 아니다",
      "진단 도구 여덟 개가 관측하는 OSI 계층 범위를 세로 막대로 표시한 행렬. "
      "관문 1(dig L7)→관문 2(ping L3·traceroute L3–L4)→관문 3(ss L4)→관문 4(L4–L7)로 "
      "계층을 오르내리며, tcpdump는 L2–L7 캡처, ip neigh는 L2 주소 캐시 보조 도구다.",
      lead="막대 길이가 각 도구의 관측 계층 범위입니다 · 관문 번호는 위 수사 사다리 순서와 같습니다.")

def row_cy(r):
    return ROW_Y0 + r * ROW_STRIDE + ROW_H // 2

# 계층 행 — 왼쪽 2줄 라벨 칸과 오른쪽 기준선 (기준선은 상자 밖 x=156부터 시작)
for r, (top_l, sub_l) in enumerate(LAYERS):
    y = ROW_Y0 + r * ROW_STRIDE
    d.box(ROW_X, y, ROW_W, ROW_H, PAPER2, RULE, 0.9, 6)
    d.t(ROW_X + 10, y + 22, top_l, 13, INK, KR, "start", 600)
    sub_kr = any("가" <= ch <= "힣" for ch in sub_l)
    d.t(ROW_X + 10, y + 42, sub_l, 13 if sub_kr else 11, MUTED, KR if sub_kr else MONO, "start")
    d.line(ROW_X + ROW_W + 8, row_cy(r), 984, row_cy(r), RULE, 0.6, "3 6")

# 도구 열 머리 + 스팬 막대
for i, (name, order, r0, r1, c, dashed) in enumerate(TOOLS):
    x = COL_X0 + i * COL_STRIDE
    cx = x + COL_W // 2
    d.box(x, 96, COL_W, 60, PAPER2, RULE, 0.9, 6)
    name_size = 9.5 if len(name) > 12 else 11.5
    d.t(cx, 120, name, name_size, INK, MONO, "middle", 600)
    d.t(cx, 144, order, 13, c if c != MUTED else MUTED, KR)
    top = row_cy(r0) - HALF
    bh = row_cy(r1) + HALF - top
    dash_attr = ' stroke-dasharray="4 3"' if dashed else ""
    d.o.append(f'<rect x="{cx - BAR_W // 2}" y="{top}" width="{BAR_W}" height="{bh}" rx="5" '
               f'fill="{c}2E" stroke="{c}" stroke-width="1.3"{dash_attr}/>')

d.legend(496, [
    ("관문 1 이름", OK),
    ("관문 2 도달", INFO),
    ("관문 3 포트", WARN),
    ("관문 4 대화", ACC),
    ("관문 밖 보조", MUTED),
])
d.save("02-04.tool-layer-map.svg")
print("ok tool-layer-map")
