# 00-03 §2 규격 넷이 맡은 자리.
# 값 근거(본문 00-03 §2, SPIFFE 규격):
#   - SPIFFE ID: 신뢰 도메인 안에서 워크로드를 가리키는 이름(SPIFFE-ID.md).
#   - Workload Endpoint: Workload API 를 서비스하는 위치, 노드 로컬 노출 SHOULD,
#     클라이언트 직접 인증 요구 MUST NOT (SPIFFE_Workload_Endpoint.md §2·§5).
#   - Workload API: SVID 와 신뢰 번들을 내주는 API, X.509·JWT 프로파일 (SPIFFE_Workload_API.md §1).
#   - SVID: 검증 가능한 신원 문서(SPIFFE ID, 서명, X.509 는 공개 키도).
# 타입 스펙: type-uml-class — 규격 넷이 각각 책임을 갖고 서로를 참조하는 구조가 논점이다.
#           클래스 상자에 이름과 책임을 적고 관계선에 방향과 의미를 단다.
#           축약: 상속이 없는 규격 묶음이라 연관(association)만 그린다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, INFO, PAPER, PAPER2, RULE, KR, MONO

W, H = 1000, 628
d = D(W, H, "ISTIO IN ACTION · 00-03 §2",
      "이름 · 위치 · API · 결과물이 하나씩",
      "규격 넷은 겹치지 않는 자리를 하나씩 맡는다. 엔드포인트가 노드 안에서 API 를 서비스하고 "
      "API 가 SVID 를 내준다. 색이 붙은 것이 그 결과물이다.",
      "SPIFFE ID 는 이름이고 SVID 는 그 이름이 서명까지 받은 문서입니다")


def cls(x, y, w, tag, name, rows, focal=False, c=None):
    hh, fh = 50, 24
    h = hh + fh * len(rows) + 12
    if focal:
        d.tone(x, y, w, h, ACC, 6, "14", 1.4)
    elif c:
        d.tone(x, y, w, h, c, 6, "14", 1.2)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0, 6)
    d.line(x, y + hh, x + w, y + hh, RULE, 0.9)
    d.t(x + 16, y + 20, tag, 11, SOFT, MONO, "start", 600)
    d.t(x + 16, y + 40, name, 14, ACC if focal else (c or INK), MONO, "start", 600)
    for i, r in enumerate(rows):
        d.t(x + 16, y + hh + 20 + i * fh, r, 13, MUTED, KR, "start")
    return h


def lab(x, y, txt, c=MUTED):
    lw = sum(13 if "가" <= ch <= "힣" else 8 for ch in txt) + 18
    d.o.append(f'<rect x="{x - lw / 2}" y="{y - 14}" width="{lw}" height="20" rx="3" fill="{PAPER}"/>')
    d.t(x, y, txt, 13, c, KR, "middle", 600)


cls(28, 128, 280, "SPEC · 이름", "SPIFFE ID", ["신뢰 도메인 안에서", "서비스를 유일하게 가리킨다"])
cls(28, 320, 280, "SPEC · 위치", "Workload Endpoint",
    ["노드 로컬 노출을 권장한다", "호출자 인증을 요구하지 않는다", "호출자는 밖에서 확인한다"], c=INFO)
cls(400, 320, 280, "SPEC · API", "Workload API",
    ["SVID 를 내준다", "신뢰 번들을 내준다"], c=INFO)
cls(692, 128, 280, "SPEC · 결과물", "SVID",
    ["SPIFFE ID 를 담는다", "유효한 서명을 담는다", "공개 키는 X.509 에 실린다"], focal=True)

# 관계 — 출발 노드를 주어로 라벨 통일
d.path("M 308 178 L 688 178", MUTED, 1.3, m="ar")
lab(498, 166, "URI 로 담김")
d.arrow([(308, 384), (396, 384)], INFO, "info", 1.4)
lab(352, 366, "서비스", INFO)
d.path("M 680 384 L 832 384 L 832 266", ACC, 1.5, m="acc")
lab(756, 366, "SVID 를 내줌", ACC)

d.t(28, 524, "워크로드는 엔드포인트가 서비스하는 Workload API 를 불러 SVID 와 신뢰 번들을 받는다", 13, SOFT, KR, "start")
d.legend(552, [("규격이 내놓는 결과물", ACC), ("신원을 내주는 두 부품", INFO)])
d.save("00-03.spiffe-specs.svg")
print("ok spiffe-specs")
