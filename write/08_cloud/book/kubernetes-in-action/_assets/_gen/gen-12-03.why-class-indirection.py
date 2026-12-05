# 12-03 §2 — 한 단계가 무엇을 가능하게 하나
# 본문이 "직접 적는 구조였다면 이 구분이 불가능하다"고 반사실로 설명한다. 그러니 두 구조를
# 나란히 놓고, 위쪽에서 구별이 안 된다는 사실 자체를 보여야 한다.
# 타입 스펙: type-dependency.md — Ingress 가 무엇을 가리키느냐의 참조 그래프. 직접 controller 이름을 적으면 구별이 안 되고,
#           클래스를 한 단계 두면 이름이 경계가 된다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, INFO, OK, BAD, MUTED, SOFT, INK, KR, MONO
import ddx

d = D(1000, 684, "KUBERNETES IN ACTION · 12-03",
      "설정 묶음마다 붙일 이름이 필요했다",
      "같은 컨트롤러를 다른 파라미터로 여러 번 쓰려면 컨트롤러 이름 말고 따로 붙일 이름이 있어야 한다. "
      "참조가 한 단계 늘어나는 대신 설정을 갈라 둘 자리를 얻는다.",
      "ALB 컨트롤러 하나로 public 과 internal 을 나누려면")

ddx.band(d, 100, 316, "컨트롤러를 직접 적는다면", x=24, w=952)
for t, cy in (("사내 API", 186), ("외부 공개 API", 262)):
    ddx.node(d, 170, cy, t, "controller: ingress.k8s.aws/alb", 260, 62, INFO)
    d.path(f"M 302 {cy} L 400 {cy}", MUTED, 1.4)
d.path("M 400 186 L 400 262", MUTED, 1.4)
d.path("M 400 224 L 500 224", MUTED, 1.4, m="ar")
ddx.node(d, 636, 224, "ALB 컨트롤러", "둘 다 같은 이름을 적었다", 260, 76)
ddx.tag(d, 874, 224, "구별할 방법이 없다", BAD, 180)

ddx.band(d, 340, 588, "클래스를 한 단계 두면", x=24, w=952)
for t, cy, cls in (("사내 API", 426, "alb-internal"), ("외부 공개 API", 502, "alb-public")):
    ddx.node(d, 170, cy, t, f"ingressClassName: {cls}", 260, 62, INFO)
for cls, param, cy in (("alb-internal", "scheme: internal", 426), ("alb-public", "scheme: internet-facing", 502)):
    d.o.append(f'<rect x="{480-130}" y="{cy-31}" width="260" height="62" rx="6" '
               f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    d.t(480, cy - 6, cls, 12, ACC, MONO, "middle", 600)
    d.t(480, cy + 16, param, 11, MUTED, MONO)
    d.path(f"M 302 {cy} L 344 {cy}", ACC, 1.4, m="acc")
    d.path(f"M 612 {cy} L 650 {cy}", OK, 1.4)
d.path("M 650 426 L 650 502", OK, 1.4)
d.path("M 650 464 L 702 464", OK, 1.4, m="ok")
ddx.node(d, 838, 464, "ALB 컨트롤러", "같은 컨트롤러, 다른 설정", 260, 76, OK)
d.t(480, 552, "이름이 경계가 되어 앱 쪽은 클래스 이름 하나만 알면 된다", 11, ACC, KR)

# 한 줄이 폭 1000 예산을 넘어 두 줄로 접는다. 라벨은 <text> 하나로 두고 tspan 으로만 나눈다.
# tspan 안 글자는 overflow·legibility 센서가 읽지 않으므로 눈으로 확인한다.
L1 = "클래스 파라미터가 Ingress annotation 을 이긴다. 앱 쪽에서 scheme: internet-facing 을 적어도 "
L2 = "클래스가 internal 로 못 박아 두었으면 공인 IP 가 열리지 않는다 — 인프라팀의 결정이 뚫리지 않는다."
d.o.append(f'<text x="24" y="610" text-anchor="start" font-family="{KR}" font-size="11" fill="{MUTED}">'
           f'<tspan x="24">{L1}</tspan><tspan x="24" dy="18">{L2}</tspan></text>')
d.legend(636, [("Ingress", INFO), ("갈라 둘 자리", ACC), ("한 컨트롤러", OK), ("구별 불가", BAD)])
d.save("12-03-why-class-indirection.svg")
print("ok")
