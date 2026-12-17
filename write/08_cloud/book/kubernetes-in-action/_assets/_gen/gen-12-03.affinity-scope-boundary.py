# 12-03 §1 — Service 소관과 프록시 소관의 구간 경계.
# 타입 스펙: type-gantt — 요청 경로를 가로 축으로 삼고 Service·프록시 두 소관을 구간 막대로 얹는다.
#           두 구간이 만나는 LB→프록시 SNAT 지점 1곳을 focal(ACC) 로 강조한다. 모든 한글 라벨은 13px 이상이다.
# 값 근거: 12-03 §1 본문 및 Kubernetes Source IP 문서(externalTrafficPolicy: Cluster vs Local, SNAT).
import sys
sys.path.insert(0, ".")
from dd import D, ACC, INFO, OK, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO

W, H = 960, 492
assert W % 4 == 0 and H % 4 == 0

d = D(W, H, "KUBERNETES IN ACTION · 12-03",
      "두 소관이 만나는 곳은 LB→프록시 한 구간",
      "프록시는 ClusterIP 를 건너뛰고 파드 IP 로 직접 보내므로 뒤쪽 구간에는 Service 정책이 개입하지 않는다. "
      "앞쪽 LB→프록시 구간에서만 Cluster 정책의 SNAT 가 클라이언트 IP 를 가린다.",
      "요청 경로를 구간별로 나눈 Service 소관과 프록시 소관의 경계")

NODES = [
    ("클라이언트", "브라우저", 120, False),
    ("로드밸런서", "Service 소관", 360, True),
    ("L7 프록시", "TLS · 쿠키 처리", 600, False),
    ("백엔드 파드", "파드 IP 직행", 840, False),
]
BW, BH, NY = 188, 76, 176
for title, sub, cx, focal in NODES:
    x, y = cx - BW // 2, NY - BH // 2
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="6" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
        tc, sc = ACC, ACC
    else:
        d.box(x, y, BW, BH, PAPER2, INFO, 1.1, 6)
        tc, sc = INFO, MUTED
    d.t(cx, NY - 6, title, 14, tc, KR, "middle", 600)
    d.t(cx, NY + 18, sub, 13, sc, KR, "middle")

for a, b in zip([n[2] for n in NODES], [n[2] for n in NODES][1:]):
    d.path(f"M {a + BW // 2 + 4} {NY} L {b - BW // 2 - 8} {NY}", MUTED, 1.5, m="ar")

# focal 충돌 주석
d.t(388, 248, "Cluster → SNAT · IP 오염", 13, ACC, KR, "middle", 600)

def span(x0, x1, y, label, c):
    d.path(f"M {x0} {y - 8} L {x0} {y} L {x1} {y} L {x1} {y - 8}", c, 1.4)
    d.t((x0 + x1) // 2, y + 22, label, 13, c, KR, "middle")

span(268, 508, 296, "Service 소관 — externalTrafficPolicy · sessionAffinity", MUTED)
span(508, 932, 356, "프록시 소관 — TLS · 쿠키 · 헤더", OK)

d.t(24, 416, "권장 설정 · LB Service · externalTrafficPolicy: Local", 13, INK, KR, "start")
d.legend(440, [("요청 경로", INFO), ("프록시 소관", OK), ("SNAT 충돌 지점", ACC)])
d.save("12-03-affinity-scope-boundary.svg")
print("ok 12-03-affinity-scope-boundary")
