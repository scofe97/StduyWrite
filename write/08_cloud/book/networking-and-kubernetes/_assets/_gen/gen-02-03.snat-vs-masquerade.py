# 02-03.snat-vs-masquerade — 주소를 언제 아는가가 SNAT 와 MASQUERADE 를 가른다
# 본문 요구: 규칙을 쓰는 시점에 주소를 알면 SNAT(고정값, POSTROUTING·INPUT),
#           모르면 MASQUERADE(나갈 때 인터페이스 주소 조회, POSTROUTING 전용, IP 변경 시 연결 정리).
# 타입 스펙: type-flowchart — 조건 하나에서 두 갈래로 갈리는 판단 논리. 갈림목에 focal(ACC) 1곳.
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, PAPER2, KR, MONO

W, H = 920, 576
X0, X1, GAP = 20, 900, 28
COLW = (X1 - X0 - GAP) / 2      # 426
CX = W / 2
LEFT, RIGHT = X0, X0 + COLW + GAP

d = D(W, H, "BRANCH · 02-03 SNAT TARGETS",
      "주소를 언제 아는가 — SNAT 와 MASQUERADE 가 갈리는 곳",
      "규칙을 쓰는 시점에 출발지 주소를 알면 SNAT 로 값을 직접 적고, "
      "모르면 MASQUERADE 로 인터페이스 자리를 가리킨 뒤 패킷이 나갈 때 커널이 채운다.",
      lead="규칙 작성 시점에 주소를 알면 SNAT, 나갈 때 인터페이스에서 읽으면 MASQUERADE")

# 갈림목 — focal 1곳
d.tone(CX - 168, 108, 336, 64, ACC, 6, "14", 1.4)
d.t(CX, 134, "규칙을 쓰는 시점에", 13, ACC, KR, "middle", 600)
d.t(CX, 156, "넣을 출발지 주소를 아는가?", 12, INK)

BRANCHES = [
    (LEFT,  OK,   "ok",   "안다 (고정 IP)", "정적 회선 · 고정 노드 주소",
     "값을 직접 적음",    "-j SNAT --to-source <주소>",
     "규칙 작성 시점",    "인터페이스 조회 없음 · 약간 빠름",
     "체인 · 특징",       "POSTROUTING·INPUT · IP 고정 전제"),
    (RIGHT, WARN, "warn", "모른다 (동적 IP)", "DHCP 회선 · 동적 IP 클라우드 노드",
     "자리를 가리킴",     "-j MASQUERADE",
     "패킷 송신 시점",    "나가는 인터페이스 주소를 커널이 조회",
     "체인 · 특징",       "POSTROUTING 전용 · IP 변경 시 연결 정리"),
]

ROWS = (304, 368, 432)
LABELS = ("규칙 표기", "값 결정", "체인·제약")

d.path(f"M {CX} 174 L {CX} 200", ACC, 1.5)
for x, c, mk, head, sub, *cells in BRANCHES:
    cx = x + COLW / 2
    d.arrow([(CX, 200), (cx, 200), (cx, 224)], c, mk, 1.5)
    d.tone(x, 228, COLW, 60, c, 6, "14", 1.3)
    d.t(cx, 252, head, 13, c, KR, "middle", 600)
    d.t(cx, 274, sub, 12, INK)
    for i, y in enumerate(ROWS):
        top, val = cells[i * 2], cells[i * 2 + 1]
        d.box(x, y, COLW, 56, PAPER2, RULE, 0.9)
        d.t(x + 12, y + 22, LABELS[i], 12, SOFT, KR, "start")
        d.t(cx + 28, y + 22, top, 12, c, KR, "middle", 600)
        mono = val.startswith("-j ")
        d.t(cx + 28, y + 44, val, 11 if mono else 12, MUTED if mono else INK,
            MONO if mono else KR)

d.legend(516, [("판단 기준", ACC), ("SNAT — 고정값 직접 지정", OK), ("MASQUERADE — 송신 시 조회", WARN)])
d.save("02-03.snat-vs-masquerade.svg")
print("ok snat-vs-masquerade")
