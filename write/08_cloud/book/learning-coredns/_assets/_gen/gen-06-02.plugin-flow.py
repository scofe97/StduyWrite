# 06-02 §1 — kubernetes 플러그인은 watch 로 받아 두고 질의가 올 때 레코드를 만든다.
# 본문 근거: 이 노트 §1 「되쓰지 않는 컨트롤러」.
# 원문 근거: 원서 6장 p.16 "The CoreDNS kubernetes plug-in works very much like a controller, except that it never
#            writes data back to the API server. It creates a watch on the Services and Endpoints
#            resources, and caches that data." / "The response records are not generated and stored
#            somewhere; they are built on the fly based on the incoming request." /
#            "CoreDNS never needs to query the API server in direct response to a DNS query."
#            (원서 p.16 Figure 6-1 CoreDNS/Kubernetes integration 문맥 설명 참조).
# 현행 근거: CoreDNS v1.15.0 plugin/kubernetes — EndpointSlices·Services·Namespaces informer watch.
# 타입 스펙: type-architecture — 구성요소와 연결이 논지이고, 없는 연결 하나가 결론이다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, INFO, BAD, KR, MONO

W, H = 880, 532
d = D(W, H, "LEARNING COREDNS · 06-02 §1",
      "watch 로 받아 두고 질의가 올 때 만든다",
      "플러그인은 컨트롤러처럼 watch 를 걸지만 API 서버로 되쓰지 않는다. 응답 레코드는 어디에도 저장되지 "
      "않고 요청이 올 때마다 인메모리 자원에서 만들어진다.",
      "붉은 점선과 × 표시가 컨트롤러에는 있고 여기에는 없는 되쓰기 경로입니다")

d.box(20, 132, 196, 100, PAPER2, RULE, 1.0)
d.t(118, 162, "API 서버", 15, INFO, KR, "middle", 600)
d.t(118, 188, "Services · EndpointSlices", 12, MUTED, MONO)
d.t(118, 208, "Namespaces", 12, MUTED, MONO)

ZX, ZY, ZW, ZH = 304, 100, 384, 248
d.o.append(f'<rect x="{ZX}" y="{ZY}" width="{ZW}" height="{ZH}" rx="8" fill="{PAPER}" '
           f'stroke="{RULE}" stroke-width="1.0" stroke-dasharray="4 4"/>')
# D.zone 규약(12px muted)을 따르되 테두리 위 knockout shape-overlap 을 피하려고 안쪽 상단에 둔다
d.t(ZX + 16, ZY + 22, "COREDNS PROCESS", 12, MUTED, MONO, "start", 600)

d.box(ZX + 24, 140, 336, 72, PAPER2, RULE, 1.0)
d.t(ZX + 192, 172, "인메모리 자원 캐시", 15, INK, KR, "middle", 600)
d.t(ZX + 192, 196, "필요한 필드만 추린 객체", 12, MUTED, KR)

d.tone(ZX + 24, 252, 336, 76, ACC, 6, "12", 1.4)
d.t(ZX + 192, 282, "레코드 즉석 생성", 15, ACC, KR, "middle", 600)
d.t(ZX + 192, 306, "어디에도 저장 없음", 12, ACC, KR)

d.box(724, 132, 136, 100, PAPER2, RULE, 1.0)
d.t(792, 168, "파드 안", 15, INK, KR, "middle", 600)
d.t(792, 190, "클라이언트", 15, INK, KR, "middle", 600)
d.t(792, 214, "resolver", 12, MUTED, MONO)

d.arrow([(220, 164), (ZX + 20, 164)], INFO, "info", 1.4)
d.t(260, 152, "1 watch", 12, INFO, MONO, "middle", 600)

# 컨트롤러에는 있지만 kubernetes 플러그인에서는 막힌 되쓰기 경로: 화살촉과 선 위 × 표시로 방향과 차단을 함께 드러낸다
d.path(f"M {ZX + 20} 202 L 222 202", BAD, 1.4, m="bad", dash="5 4")
d.line(254, 196, 266, 208, BAD, 1.8)
d.line(266, 196, 254, 208, BAD, 1.8)
d.t(260, 224, "× 되쓰기 없음", 12, BAD, KR, "middle", 600)

d.path(f"M {ZX + 192} 214 L {ZX + 192} 248", MUTED, 1.4, m="ar")
d.t(ZX + 204, 236, "메모리 조회", 12, MUTED, KR, "start")

d.path(f"M 784 234 L 784 280 L {ZX + 364} 280", MUTED, 1.4, m="ar")
d.t(736, 268, "2 질의", 12, MUTED, KR, "middle", 600)
d.path(f"M {ZX + 364} 304 L 800 304 L 800 238", ACC, 1.4, m="acc")
d.t(736, 326, "3 응답", 12, ACC, KR, "middle", 600)

d.t(20, 396, "자원이 이미 메모리에 · 레코드 생성이 빠름", 13, MUTED, KR, "start")
d.t(20, 420, "정상 동기화 상태 · DNS 응답에 API 서버 호출 없음", 13, MUTED, KR, "start")
d.t(20, 444, "2절 · 응답 캐시가 아끼는 몫이 작은 이유", 13, MUTED, KR, "start")

d.legend(484, [("저장되지 않는 자리", ACC), ("클러스터 상태를 읽는 경로", INFO), ("컨트롤러에는 있고 여기엔 없는 경로", BAD)])
d.save("06-02.plugin-flow.svg")
