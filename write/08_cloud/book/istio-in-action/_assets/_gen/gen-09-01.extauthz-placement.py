# 09-01 §8 외부 인가 서비스가 놓일 수 있는 자리.
# 본문(저자 9.5): ExtAuthz 서비스는 메시 안에, 애플리케이션의 사이드카로, 또는 메시 밖에 살 수 있다.
#       호출이 요청 경로 안에서 일어나므로 지연이 늘고, 오버헤드를 줄이려면 사이드카 배치를 고를 수 있다.
# 저자의 실습은 첫 번째(메시 안 별도 서비스)이고, 주소·포트는 컨피그맵 값 그대로다.
# 타입 스펙: type-deployment — 무엇이 어디에 놓이고 어느 포트로 열리는지가 논점이다.
#           존 3 · 노드 5 · 경로 3, accent 는 요청 경로에 끼어드는 호출 하나.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, INFO, PAPER, PAPER2, RULE, KR, MONO

W, H = 1000, 620
d = D(W, H, "ISTIO IN ACTION · 09-01 §8",
      "판단을 밖으로 내보내면 요청 경로가 하나 길어진다",
      "프록시가 요청을 잠시 멈추고 외부 인가 서비스에 물어본다. 그 서비스가 살 수 있는 자리는 셋이고, "
      "어디에 두든 호출은 요청 경로 안에서 일어난다. 색이 붙은 경로가 늘어나는 지연이다.",
      "메시 안 별도 서비스 · 같은 Pod 사이드카 · 메시 밖 서버 셋 중 하나를 고릅니다")

def zone(x, y, w, h, label):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{INK}05" '
               f'stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>')
    d.t(x + 16, y + 24, label, 12, MUTED, MONO, "start", 600)

def node(x, y, w, h, tag, name, sub, focal=False, sfam=MONO):
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0, 6)
    d.o.append(f'<rect x="{x + 12}" y="{y + 12}" width="44" height="16" rx="2" fill="{INK}14"/>')
    d.t(x + 34, y + 24, tag, 9, INK, MONO, "middle", 600)
    d.t(x + 66, y + 25, name, 13, ACC if focal else INK, KR, "start", 600)
    d.t(x + 66, y + 45, sub, 11, MUTED, sfam, "start")

zone(84, 120, 380, 240, "1 · IN-MESH SERVICE (ISTIOINACTION)")
zone(512, 120, 420, 240, "2 · SAME POD SIDECAR")
zone(84, 412, 848, 124, "3 · OUTSIDE THE MESH")

node(112, 160, 324, 68, "POD", "webapp", "app + istio-proxy", focal=True)
node(112, 276, 324, 64, "SVC", "ext-authz", "8000/TCP · 9000/TCP")

node(540, 160, 364, 68, "POD", "webapp", "app + istio-proxy")
node(540, 276, 364, 64, "CONT", "ext-authz 사이드카", "localhost · 네트워크 홉 없음", sfam=KR)

node(112, 452, 792, 64, "EXT", "메시 밖 인가 서버", "OPA · Gloo Edge · 자체 구현 — CheckRequest API")

# 1. 메시 안 별도 서비스 호출 (실습 경로)
d.path("M 274 228 L 274 274", ACC, 1.6, m="acc")
d.t(286, 256, "요청 정지 · ExtAuthz 호출", 12, ACC, KR, "start", 600)

# 2. 같은 Pod 안 사이드카 호출
d.path("M 722 228 L 722 274", MUTED, 1.4, m="ar")
d.t(734, 256, "로컬 호출 (오버헤드 최소)", 12, MUTED, KR, "start")

# 3. 메시 밖 인가 서버 호출 (webapp 프록시 왼쪽에서 메시 밖으로 직접 우회)
d.path("M 112 194 L 44 194 L 44 484 L 110 484", INFO, 1.4, m="info")
d.t(56, 396, "extensionProviders 등록 주소로 직접 호출", 11, INFO, KR, "start")

d.legend(564, [("요청 경로에 더해지는 지연 (실습)", ACC), ("메시 밖 외부 호출 경로", INFO)])
d.save("09-01.extauthz-placement.svg")
