# 03-01 §1 — 파드의 Service 목록 조회 한 건이 인증·인가에서 어디로 갈리는지, 생성·수정·삭제·연결 요청만 어드미션을 지나는지를 보인다.
# 본문 근거: 이 노트 §1 「API 요청 처리와 접속 경로」·「인가 판정과 어드미션」.
# 공식 근거: kubernetes.io/docs/concepts/security/controlling-access/ — 인증 실패 401, 인가 거부 403,
#            어드미션은 생성·수정·삭제·연결 요청에만 적용되고 읽기에는 적용되지 않음. 요청을 변경(mutating)하거나 검증(validating) 뒤 저장.
#            kubernetes.io/docs/reference/access-authn-authz/authorization/ — 허용·거부 판정은 즉시, 모두 의견 없음이면 403.
# 타입 스펙: type-flowchart — 관문마다 통과·거절·우회로 갈리는 순차 절차가 논지다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO

W, H = 1000, 576
d = D(W, H, "CKS STUDY GUIDE · 03-01 §1",
      "API 요청의 세 관문과 조회 요청의 길",
      "t23 네임스페이스의 ServiceAccount api-call 로 도는 파드가 default 의 Service 목록을 GET 하면, 인증에서 사용자 이름이 정해지고 "
      "인가에서 RoleBinding 이 없으면 403, 있으면 어드미션 없이 ServiceList 응답이 된다. 생성·수정·삭제·연결 요청은 어드미션의 변경·검증을 지나 etcd 에 저장된다.",
      "읽기 요청은 인가를 통과하면 어드미션을 거치지 않습니다")


def box(x, y, w, h, title, lines, c=None, tc=INK):
    if c:
        d.tone(x, y, w, h, c, 8, "12", 1.4)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0, 8)
    d.t(x + w / 2, y + 28, title, 15, tc, KR, "middle", 600)
    for j, (txt, fam, size) in enumerate(lines):
        d.t(x + w / 2, y + 52 + j * 22, txt, size, MUTED, fam)


box(24, 112, 260, 104, "시작: service-list 요청",
    [("GET …/namespaces/default/services", MONO, 11), ("Bearer 토큰", KR, 13)], INFO)
box(324, 112, 192, 104, "1 인증",
    [("system:serviceaccount:", MONO, 12), ("t23:api-call", MONO, 12)])
box(556, 112, 176, 104, "2 인가",
    [("services 의 list", KR, 13), ("default 에서 판정", KR, 13)], ACC, ACC)
box(824, 112, 152, 104, "ServiceList",
    [("바인딩 있음", KR, 13), ("어드미션 생략", KR, 13)], OK, OK)

d.arrow([(284, 164), (322, 164)], MUTED, "ar", 1.5)
d.arrow([(516, 164), (554, 164)], MUTED, "ar", 1.5)
d.arrow([(732, 144), (822, 144)], OK, "ok", 1.7)

# 거절 자리
box(324, 268, 192, 80, "401 Unauthorized", [("자격 증명 거절", KR, 13)], BAD, BAD)
box(556, 268, 176, 80, "403 Forbidden", [("바인딩 없음", KR, 13)], BAD, BAD)
d.arrow([(420, 216), (420, 266)], BAD, "bad", 1.5)
d.arrow([(644, 216), (644, 266)], BAD, "bad", 1.5)

# 쓰기·연결 갈래
d.arrow([(732, 188), (776, 188), (776, 406)], MUTED, "ar", 1.5, dash="5 4")
d.t(788, 320, "생성·수정·삭제·연결 요청", 13, MUTED, KR, "start")
box(688, 408, 172, 88, "3 어드미션", [("변경·검증(쓰기·연결)", KR, 13), ("요청 수정·차단", KR, 13)])
box(892, 408, 84, 88, "etcd", [("검증 후", KR, 13), ("저장", KR, 13)])
d.arrow([(860, 452), (890, 452)], MUTED, "ar", 1.5)
box(476, 408, 176, 88, "즉시 거절", [("어드미션 컨트롤러 중", KR, 13), ("하나라도 거부", KR, 13)], BAD, BAD)
d.arrow([(688, 452), (654, 452)], BAD, "bad", 1.5)

d.legend(532, [("요청", INFO), ("판정 자리", ACC), ("읽기 응답", OK), ("거절", BAD)])
d.save("03-01.request-stages.svg")
