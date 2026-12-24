# 06-03 §2 — 네임스페이스 이름 질의에 NXDOMAIN 과 데이터 없는 NOERROR(NODATA)를 가르려면 네임스페이스를 알아야 한다.
# 본문 근거: 이 노트 §2 「네임스페이스 읽기 권한의 이유」.
# 1차 근거: CoreDNS plugin/kubernetes/kubernetes.go:460-473(findServices) — r.service == "" 일 때
#           서비스 개수가 아니라 k.namespaceExposed(r.namespace) 로 판정. 참이면 서비스 0개여도 NODATA(NOERROR).
# 타입 스펙: type-dp-security-matrix — 질의(행) × 상태·응답·이유(열) 격자에서 응답 칸의 차이가 논지다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER2, RULE, BAD, KR, MONO

W, H = 880, 396
d = D(W, H, "LEARNING COREDNS · 06-03 §2",
      "없는 이름과 비어 있는 이름을 가른다",
      "네임스페이스 이름만 물으면 서비스 개수가 아니라 네임스페이스가 존재하고 노출되는지(namespaceExposed)로 판정한다. "
      "노출된 네임스페이스라면 서비스가 0개여도 데이터 없는 NOERROR(NODATA)를 주고, 없거나 미노출일 때만 NXDOMAIN 을 준다.",
      "주황 칸이 네임스페이스 노출 여부를 알아야 고를 수 있는 답입니다")

COLS = [(20, 240, "질의 이름"), (270, 190, "네임스페이스 상태"), (470, 180, "응답 코드"), (660, 200, "판정 근거")]
rows = [
    ("namespace.svc.cluster.local", ("존재 · 노출됨", "서비스 0개여도 동일"), ("NOERROR", "NODATA · 데이터 없음"), ("namespaceExposed 참", "없는 이름 아님"), True),
    ("namespace.svc.cluster.local", ("없음 · 미노출", "필터 제외 포함"), ("NXDOMAIN", "이름 없음"), ("namespaceExposed 거짓", "없는 이름"), False),
]
for x, w, head in COLS:
    d.t(x + 12, 118, head, 12, SOFT, KR, "start", 600)

for i, (q, ns, ans, why, focal) in enumerate(rows):
    y = 132 + i * 84
    for k, (x, w, _) in enumerate(COLS):
        if k == 2 and focal:
            d.tone(x, y, w, 72, ACC, 6, "12", 1.4)
        else:
            d.box(x, y, w, 72, PAPER2, RULE, 1.0, 6)
    d.t(32, y + 41, q, 12, INK, MONO, "start", 600)
    for (x, w, _), (m, sub), c in ((COLS[1], ns, INK), (COLS[2], ans, ACC if focal else BAD), (COLS[3], why, INK)):
        fam = MONO if m.isascii() else KR
        d.t(x + 12, y + 30, m, 13, c, fam, "start", 600)
        d.t(x + 12, y + 52, sub, 12, MUTED, KR, "start")

d.t(20, 326, "판정 기준 · 서비스 개수가 아닌 namespaceExposed · namespaces 권한 필요", 13, MUTED, KR, "start")

d.legend(348, [("노출된 네임스페이스 응답", ACC), ("없는 이름", BAD)])
d.save("06-03.ns-nxdomain.svg")
