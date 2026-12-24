# 06-03 §6 — 1.8.5 이전(존마다 독립 체인·API 캐시 3벌)과 1.8.5 이후(플러그인·API 캐시 1벌 공유)를 비교한다.
# 본문 근거: 이 노트 §6 「블록 나누기와 메모리」.
# 1차 근거: CoreDNS core/dnsserver/register.go:289-295 (PR #4593, v1.8.5) — 같은 블록의 존이 플러그인 인스턴스 공유.
#           health 는 1.5.0 부터 프로세스 전역 플러그인.
# 타입 스펙: type-architecture — 설정 한 줄이 1.8.5 전후로 몇 벌의 인스턴스로 펼쳐지는지가 논지다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER2, RULE, OK, KR, MONO

W, H = 880, 536
d = D(W, H, "LEARNING COREDNS · 06-03 §6",
      "1.8.5 전엔 존 셋이면 체인도 셋",
      "1.8.5 전에는 서버 블록 앞에 나열한 존마다 독립 플러그인 체인이 서서 API 캐시가 존 수만큼 겹쳤다. "
      "1.8.5 부터는 같은 블록의 존 셋이 플러그인 인스턴스와 API 캐시 사본 1벌을 공유한다.",
      "주황 띠가 1.8.5 전에 겹치던 자리, 녹색 상자가 1.8.5 이후 공유 구조입니다")

d.box(20, 148, 240, 112, PAPER2, RULE, 1.0, 8)
for j, txt in enumerate(["cluster.local", "in-addr.arpa", "ip6.arpa {"]):
    d.t(36, 180 + j * 26, txt, 13, INK, MONO, "start", 600)
d.t(140, 286, "한 블록에 존 셋 나열", 13, MUTED, KR)

# 1.8.5 이전 (상단 · 존 3개 → 체인 3개 · 사본 3벌)
d.t(322, 114, "1.8.5 이전 · 존마다 독립 체인 (사본 3벌)", 13, ACC, KR, "start", 600)
d.path("M 262 204 L 316 204", MUTED, 1.4, m="ar")

d.tone(322, 204, 544, 64, ACC, 8, "0E", 1.4)
for i, zone in enumerate(["cluster.local", "in-addr.arpa", "ip6.arpa"]):
    x = 330 + i * 180
    d.t(x + 8, 136, f"체인 {i + 1}", 12, SOFT, KR, "start", 600)
    d.t(x + 8, 152, zone, 12, MUTED, MONO, "start")
    d.box(x, 160, 170, 36, PAPER2, RULE, 1.0, 6)
    d.t(x + 10, 183, "errors · health (전역)", 12, MUTED, KR, "start")
    d.box(x, 210, 170, 52, PAPER2, RULE, 1.0, 6)
    d.t(x + 12, 232, "kubernetes", 13, ACC, MONO, "start", 600)
    d.t(x + 12, 252, f"API 캐시 사본 {i + 1}", 12, MUTED, KR, "start")
    d.box(x, 274, 170, 36, PAPER2, RULE, 1.0, 6)
    d.t(x + 12, 297, "나머지 플러그인", 12, MUTED, KR, "start")

# 1.8.5 이후 (하단 비교 박스 · 사본 1벌 공유)
d.tone(322, 340, 544, 88, OK, 8, "10", 1.4)
d.t(338, 368, "1.8.5 이후 · 같은 블록 존 셋이 플러그인 인스턴스 1벌 공유", 13, OK, KR, "start", 600)
d.t(338, 394, "cluster.local · in-addr.arpa · ip6.arpa  →  kubernetes API 캐시 사본 1벌", 12, INK, KR, "start")
d.t(338, 416, "PR #4593 반영 · 존을 블록 앞에 나열해도 메모리 중복 없음", 12, MUTED, KR, "start")
d.path("M 140 302 L 140 384 L 316 384", OK, 1.4, m="ok")

d.t(20, 464, "존 이름은 예시 · 변수 CLUSTER_DOMAIN REVERSE_CIDRS 자리", 12, SOFT, KR, "start")

d.legend(484, [("1.8.5 이전 중복 API 캐시", ACC), ("1.8.5 이후 사본 1벌 공유", OK)])
d.save("06-03.zone-chains.svg")
