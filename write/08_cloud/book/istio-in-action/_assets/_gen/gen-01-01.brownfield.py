# 01-01 §7 VM 의 모놀리스도 인스턴스 옆에 프록시를 두면 메시에 들어온다(사이드카 모드).
# 두 프록시 모두 istiod 의 설정을 받고, 메트릭은 프록시에서 수집 백엔드로 간다.
# 타입 스펙: type-deployment — 무엇이 어디에 놓이는지가 논점. 환경 2(Kubernetes·VM), 컨트롤 플레인 1. 초점 1(VM).
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, INFO, MUTED, SOFT, INK, PAPER, KR, MONO

d = D(1000, 520, "ISTIO IN ACTION · 01-01 §7", "VM 의 모놀리스가 들어오는 자리",
      "Kubernetes 의 서비스와 VM 의 모놀리스가 각각 프록시를 두고 istiod 의 설정을 받는다. 요청 메트릭은 프록시에서 수집 백엔드로 간다.",
      "모놀리스 코드는 그대로 두고 옆에 프록시를 놓습니다")

def zone(x, y, w, h, label, c=None):
    col = c if c else INK
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{col}08" stroke="{col}66" stroke-width="1" stroke-dasharray="4 4"/>')
    d.o.append(f'<rect x="{x + 12}" y="{y - 7}" width="{len(label) * 6 + 12}" height="14" fill="{PAPER}"/>')
    d.t(x + 18, y + 3, label, 8, c if c else SOFT, MONO, "start", 600)

def node(x, y, w, name, sub):
    d.box(x, y, w, 72)
    d.t(x + w / 2, y + 31, name, 14, INK, KR, "middle", 600)
    d.t(x + w / 2, y + 53, sub, 13, MUTED)

node(380, 104, 240, "istiod", "컨트롤 플레인")
zone(32, 256, 392, 128, "KUBERNETES POD")
zone(576, 256, 392, 128, "VM", ACC)
node(52, 284, 160, "서비스", "애플리케이션")
node(244, 284, 160, "Envoy", "사이드카")
node(596, 284, 160, "Envoy", "사이드카 모드")
node(788, 284, 160, "모놀리스", "코드 변경 없음")

d.path("M 500 176 L 500 216", INFO, 1.5)
d.path("M 324 216 L 676 216", INFO, 1.5)
d.path("M 324 216 L 324 282", INFO, 1.5, m="info")
d.path("M 676 216 L 676 282", INFO, 1.5, m="info")
d.t(512, 204, "설정·정책", 13, INFO, KR, "start", 600)

d.arrow([(404, 320), (596, 320)], MUTED, "ar", 1.8)
d.t(500, 308, "서비스 요청", 13, MUTED)

node(384, 424, 232, "수집 백엔드", "요청 메트릭")
d.path("M 296 356 L 296 460 L 382 460", OK, 1.4, m="ok", dash="5 4")
d.path("M 704 356 L 704 460 L 618 460", OK, 1.4, m="ok", dash="5 4")
d.t(716, 420, "메트릭", 13, OK, KR, "start")
d.save("01-01.brownfield.svg")
