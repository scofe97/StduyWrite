# 00-03 §4 비밀 없는 호출이 확인을 거쳐 SVID 로 돌아오는 길.
# 값 근거(본문 00-03 §4, SPIFFE 규격):
#   - 워크로드는 인증 토큰 없이 Workload API 를 호출한다(spiffe-concepts, Workload API 절).
#   - 엔드포인트는 클라이언트 직접 인증을 요구해서는 안 되며(MUST NOT), 커널 인트로스펙션·
#     오케스트레이터 질의 같은 밖의 확인을 권한다(SHOULD) (SPIFFE_Workload_Endpoint.md §5).
#   - Workload API 는 SVID 와 신뢰 번들을 내준다(SPIFFE_Workload_API.md §1, concepts).
# 타입 스펙: type-flowchart — 값(호출·확인 질의·SVID)이 움직이는 길이 논점이다.
#           모든 화살표는 직교 경로이며 accent 는 호출자를 밖에서 확인하는 한 칸에 건다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, INFO, PAPER, PAPER2, RULE, KR, MONO

W, H = 1000, 584
d = D(W, H, "ISTIO IN ACTION · 00-03 §4",
      "비밀 없는 호출을 밖에서 확인한다",
      "워크로드는 토큰 없이 엔드포인트를 부른다. 엔드포인트는 인증을 요구하는 대신 커널이나 "
      "오케스트레이터에 호출자를 확인하고, 확인되면 API 가 SVID 와 신뢰 번들을 내준다.",
      "인증을 요구하지 않는 대신 확인을 호출 밖으로 옮겼습니다")


def node(x, y, w, h, title, sub, c=None, focal=False, fam=KR):
    if focal:
        d.tone(x, y, w, h, ACC, 6, "14", 1.4)
    elif c:
        d.tone(x, y, w, h, c, 6, "14", 1.2)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0, 6)
    col = ACC if focal else (c or INK)
    d.t(x + w / 2, y + 36, title, 14, col, fam, "middle", 600)
    d.t(x + w / 2, y + 64, sub, 13, MUTED, KR, "middle")


def lab(x, y, txt, c=MUTED, pad=16):
    lw = sum(13 if "가" <= ch <= "힣" else 8 for ch in txt) + pad
    d.o.append(f'<rect x="{x - lw / 2}" y="{y - 14}" width="{lw}" height="20" rx="3" fill="{PAPER}"/>')
    d.t(x, y, txt, 13, c, KR, "middle", 600)


node(28, 160, 252, 96, "워크로드", "토큰도 비밀도 없이 호출")
node(374, 160, 252, 96, "Workload Endpoint", "노드 로컬 권장 · 인증 요구 안 함", INFO, fam=MONO)
node(720, 160, 252, 96, "커널 · 오케스트레이터", "누가 부르는지 확인", focal=True)
node(374, 336, 252, 96, "Workload API", "SVID · 신뢰 번들", INFO, fam=MONO)

d.arrow([(280, 208), (372, 208)], MUTED, "ar", 1.4)
lab(326, 194, "호출", MUTED, pad=8)
d.arrow([(626, 208), (718, 208)], ACC, "acc", 1.5)
lab(672, 194, "확인 질의", ACC, pad=4)
d.arrow([(500, 256), (500, 334)], INFO, "info", 1.4)
lab(500, 302, "확인됨", INFO, pad=12)
d.arrow([(374, 384), (154, 384), (154, 258)], INFO, "info", 1.4)
lab(264, 370, "SVID · 번들", INFO)

d.t(28, 476, "엔드포인트는 호출자에게 인증을 요구하지 않고 밖의 확인에 맡기며, 확인 방법은 구현이 정한다", 13, SOFT, KR, "start")
d.legend(504, [("호출자 확인", ACC), ("SPIFFE 규격의 두 부품", INFO)])
d.save("00-03.secret-constraint.svg")
print("ok secret-constraint")
