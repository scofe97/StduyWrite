# 03-01 §1 — 파드의 Service 목록 조회 한 건이 인증·인가에서 어디로 갈리는지, 쓰기 요청만 어드미션을 지나는지를 보인다.
# 본문 근거: 이 노트 §1 「인가 판정과 어드미션」, 정답 4(바인딩 전 403)·정답 5(바인딩 뒤 ServiceList).
# 공식 근거: kubernetes.io/docs/concepts/security/controlling-access/ — 인증 실패 401, 인가 거부 403,
#            어드미션은 생성·수정·삭제·연결 요청에만 적용되고 읽기에는 적용되지 않음. 통과 후 검증과 저장.
#            kubernetes.io/docs/reference/access-authn-authz/authorization/ — 허용·거부 판정은 즉시, 모두 의견 없음이면 403.
# 타입 스펙: type-flowchart — 관문마다 통과·거절·우회로 갈리는 순차 절차가 논지다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO

W, H = 1000, 568
d = D(W, H, "CKS STUDY GUIDE · 03-01 §1",
      "파드의 조회 요청이 지나는 세 관문",
      "t23 네임스페이스의 ServiceAccount api-call 로 도는 파드가 default 의 Service 목록을 GET 하면, 인증에서 사용자 이름이 정해지고 "
      "인가에서 RoleBinding 이 없으면 403, 있으면 어드미션 없이 ServiceList 응답이 된다. 생성·수정 요청은 어드미션과 검증을 지나 etcd 에 저장된다.",
      "읽기 요청은 인가를 통과하면 어드미션을 거치지 않습니다")


def box(x, y, w, h, title, lines, c=None, tc=INK):
    if c:
        d.tone(x, y, w, h, c, 8, "12", 1.4)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0, 8)
    d.t(x + w / 2, y + 28, title, 15, tc, KR, "middle", 600)
    for j, (txt, fam, size) in enumerate(lines):
        d.t(x + w / 2, y + 52 + j * 20, txt, size, MUTED, fam)


box(24, 112, 264, 104, "파드 service-list 의 요청",
    [("GET …/namespaces/default/services", MONO, 12), ("Bearer 토큰", KR, 13)], INFO)
box(328, 112, 192, 104, "1 인증",
    [("system:serviceaccount:", MONO, 12), ("t23:api-call", MONO, 12)])
box(560, 112, 176, 104, "2 인가",
    [("services 의 list", KR, 13), ("default 에서 판정", KR, 13)], ACC, ACC)
box(824, 112, 152, 104, "ServiceList",
    [("바인딩 있음", KR, 13), ("어드미션 생략", KR, 13)], OK, OK)

d.arrow([(288, 164), (326, 164)], MUTED, "ar", 1.5)
d.arrow([(520, 164), (558, 164)], MUTED, "ar", 1.5)
d.arrow([(736, 144), (822, 144)], OK, "ok", 1.7)

# 거절 자리
box(328, 272, 192, 80, "401 Unauthorized", [("자격 증명 거절", KR, 13)], BAD, BAD)
box(560, 272, 176, 80, "403 Forbidden", [("바인딩 없음", KR, 13)], BAD, BAD)
d.arrow([(424, 216), (424, 270)], BAD, "bad", 1.5)
d.arrow([(648, 216), (648, 270)], BAD, "bad", 1.5)

# 쓰기 갈래
d.arrow([(736, 188), (776, 188), (776, 414)], MUTED, "ar", 1.5, dash="5 4")
d.chip(776, 384, "생성·수정 요청", MUTED, 13)
box(704, 416, 144, 80, "3 어드미션", [("쓰기·연결 요청", KR, 13)])
box(888, 416, 88, 80, "etcd", [("검증 후 저장", KR, 13)])
d.arrow([(848, 456), (886, 456)], MUTED, "ar", 1.5)
box(528, 416, 128, 80, "즉시 거절", [("하나라도 거부", KR, 13)], BAD, BAD)
d.arrow([(704, 456), (658, 456)], BAD, "bad", 1.5)

d.legend(528, [("요청", INFO), ("판정 자리", ACC), ("읽기 응답", OK), ("거절", BAD)])
d.save("03-01.request-stages.svg")
