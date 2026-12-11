# 00-01 §1 리소스를 클러스터에 올리는 길 넷.
# 본문(부록 A 도입): helm · istioctl · istio-operator · kubectl 넷이고, "All the customization
#       possibilities of the Istio installation are powered by Helm templating" 이므로 셋은
#       결국 같은 템플릿을 돌린다. istioctl 은 "Under the hood, it uses Helm to generate the
#       Istio resources". kubectl 은 이미 만들어진 리소스를 받는 쪽이라 축이 다르다.
# 타입 스펙: type-dependency — 무엇이 무엇에 기대는가. 랭크 행으로 놓는다.
#           Helm 템플릿이 다중 부모를 받는 수렴점이라 tree 가 아니라 이 타입이다.
#           축약: 되돌아가는 의존이 없으므로 back-edge 를 그리지 않고, accent 는 수렴점 하나에 쓴다.
#           틀이 남기는 `0 in`·`2 in` 같은 진입 차수 배지는 독자에게 뜻이 없어 찍지 않는다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, INFO, PAPER2, RULE, KR, MONO

W, H = 940, 520
d = D(W, H, "ISTIO IN ACTION · 00-01 §1",
      "셋은 결국 같은 템플릿을 돌린다",
      "설치 도구가 넷이지만 대등한 선택지가 아니다. 셋은 Helm 템플릿이라는 같은 바닥 위에 서 있고, "
      "화살표 위 글자는 각 도구가 템플릿 쪽으로 넘기는 값이고, 갈리는 것은 값을 넣기 전에 무엇이 검사하느냐다. 색이 붙은 칸이 수렴점이다.",
      "kubectl 은 이미 만들어진 리소스를 받는 쪽이라 축이 다릅니다")

NW, NH = 200, 60
AW = 420  # API·템플릿 칸 폭: 두 도구의 화살표가 곧게 내려오도록 넓힌다
def node(x, y, name, sub, focal=False, ext=False, NW=NW):
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{NW}" height="{NH}" rx="6" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    elif ext:
        d.o.append(f'<rect x="{x}" y="{y}" width="{NW}" height="{NH}" rx="6" '
                   f'fill="{INK}05" stroke="{INK}4D" stroke-width="1" stroke-dasharray="5 5"/>')
    else:
        d.box(x, y, NW, NH, PAPER2, RULE, 1.0, 6)
    d.t(x + 16, y + 26, name, 13, ACC if focal else (SOFT if ext else INK), MONO, "start", 600)
    d.t(x + 16, y + 46, sub, 11, MUTED, KR, "start")

R0, R1, R2 = 132, 252, 372
XS = [40, 260, 480]

node(XS[0], R0, "helm", "차트로 직접 만든다")
node(XS[1], R0, "istioctl", "API 로 감싼다")
node(XS[2], R0, "istio-operator", "클러스터 안에서 지켜본다")
node(700, R0, "kubectl", "만들어진 것을 올린다", ext=True)

node(260, R1, "IstioOperator API", "바라는 상태를 적는 스키마", NW=AW)
node(260, R2, "Helm 템플릿", "Deployment · Service 등을 만든다", focal=True, NW=AW)

# istioctl · istio-operator 는 IstioOperator API 로 곧게 내려가고, 화살표에 실제 입력이 실린다
for cx, lab_x, txt in ((XS[1] + NW / 2, XS[1] + NW / 2 + 10, "--set profile=demo · -f 파일"),
                       (XS[2] + NW / 2, XS[2] + NW / 2 + 10, "IstioOperator 리소스")):
    d.arrow([(cx, R0 + NH), (cx, R1 - 2)], MUTED, "ar", 1.3)
    d.t(lab_x, R0 + NH + 34, txt, 11, MUTED, MONO, "start")
# API -> 템플릿: 검증을 통과한 값
d.arrow([(470, R1 + NH), (470, R2 - 2)], ACC, "acc", 1.5)
d.t(480, R1 + NH + 34, "검증을 통과한 값", 11, ACC, KR, "start", 600)
# helm 은 API 를 건너뛰고 values.yaml 을 템플릿으로 곧장 넘긴다
d.path(f"M {XS[0] + NW / 2} {R0 + NH} L {XS[0] + NW / 2} {R2 + NH / 2} L {260 - 2} {R2 + NH / 2}",
       ACC, 1.3, m="acc")
d.t(XS[0] + NW / 2 + 10, R2 + NH / 2 - 10, "values.yaml", 11, ACC, MONO, "start")

d.t(700, R1 + 34, "검증이 붙는 층", 11, MUTED, KR, "start", 600)

d.legend(464, [("모두가 수렴하는 바닥", ACC)])
# 범례의 둘째 항목은 kubectl 칸과 같은 점선 테두리로 그린다
d.o.append(f'<rect x="{100 + 44 + len("모두가 수렴하는 바닥") * 13}" y="476" width="14" height="12" rx="2" '
           f'fill="{INK}05" stroke="{INK}4D" stroke-width="1" stroke-dasharray="3 2"/>')
d.t(100 + 44 + len("모두가 수렴하는 바닥") * 13 + 22, 486, "사슬 밖에 서는 쪽", 11, MUTED, KR, "start")
d.save("00-01.install-paths.svg")
