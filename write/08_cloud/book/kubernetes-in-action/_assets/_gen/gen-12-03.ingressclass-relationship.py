# 12-03 §2 — Ingress · IngressClass · 컨트롤러 다대일 참조 관계.
# 타입 스펙: type-dependency — Ingress 셋 → IngressClass 둘 → 컨트롤러 둘의 참조 팬인.
#           한 Ingress 는 반드시 클래스 하나만 가리킨다. 기본 클래스 2개+ 시 DefaultIngressClass 어드미션의 생성 거부 반영.
# 값 근거: 12-03 §2 본문 및 Kubernetes Ingress / DefaultIngressClass 공식 문서.
import sys
sys.path.insert(0, ".")
from dd import D, ACC, INFO, OK, MUTED, INK, PAPER2, KR, MONO

W, H = 960, 540
assert W % 4 == 0 and H % 4 == 0

d = D(W, H, "KUBERNETES IN ACTION · 12-03",
      "ingressClassName 하나가 처리 컨트롤러를 정한다",
      "여러 Ingress 가 각자 IngressClass 하나를 지목하고 그 클래스의 spec.controller 가 담당 컨트롤러를 결정한다. "
      "다중 컨트롤러는 트래픽 분산이 아니라 Ingress 집합의 분담이다.",
      "spec.ingressClassName → IngressClass.metadata.name → spec.controller")

ING = [
    ("사내 관리자 페이지", "ingressClassName: nginx", 168, 0),
    ("외부 공개 API", "ingressClassName: alb-public", 280, 1),
    ("외부 결제 API", "ingressClassName: alb-public", 392, 1),
]
for title, sub, cy, _ in ING:
    d.box(24, cy - 38, 240, 76, PAPER2, INFO, 1.1, 6)
    d.t(144, cy - 6, title, 14, INFO, KR, "middle", 600)
    d.t(144, cy + 18, sub, 11, MUTED, MONO, "middle")

CLS = [
    ("IngressClass · nginx", "k8s.io/ingress-nginx", 200),
    ("IngressClass · alb-public", "ingress.k8s.aws/alb", 348),
]
for title, sub, cy in CLS:
    d.o.append(f'<rect x="364" y="{cy - 40}" width="260" height="80" rx="6" '
               f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    d.t(494, cy - 8, title, 12, ACC, MONO, "middle", 600)
    d.t(494, cy + 18, sub, 11, MUTED, MONO, "middle")

CTL = [
    ("NGINX 컨트롤러", "프록시 파드 제어", 200),
    ("AWS LB 컨트롤러", "ALB 프로비저닝", 348),
]
for title, sub, cy in CTL:
    d.box(696, cy - 38, 240, 76, PAPER2, OK, 1.1, 6)
    d.t(816, cy - 6, title, 14, OK, KR, "middle", 600)
    d.t(816, cy + 18, sub, 13, MUTED, KR, "middle")

for i, (_, _, cy, idx) in enumerate(ING):
    ty = CLS[idx][2]
    ay = ty + (0 if cy == ty else (-14 if cy < ty else 14))
    bx = 296 + i * 20
    d.path(f"M 266 {cy} L {bx} {cy} L {bx} {ay} L 358 {ay}", ACC, 1.4, m="acc")

for _, _, cy in CLS:
    d.path(f"M 626 {cy} L 690 {cy}", OK, 1.4, m="ok")

d.t(494, 424, "Ingress 1개 → 컨트롤러 1개", 13, ACC, KR, "middle", 600)
d.t(24, 464, "클래스 생략 — 기본 0개: 컨트롤러별 상이(NGINX·ALB 무시, GKE 생성) · 기본 2개+: 생성 거부", 13, MUTED, KR, "start")
d.legend(488, [("Ingress", INFO), ("IngressClass", ACC), ("담당 컨트롤러", OK)])
d.save("12-03-ingressclass-relationship.svg")
print("ok 12-03-ingressclass-relationship")
