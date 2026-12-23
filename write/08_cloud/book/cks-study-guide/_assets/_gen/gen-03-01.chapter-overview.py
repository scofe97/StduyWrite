# 03-01 전체 요약 — 3장 전반부(§1 API 요청 3관문·익명 접근 제한 + §2 사람 사용자 CSR·RBAC)의 자리를 보인다.
# 본문 근거: 이 노트의 「API 요청이 들어와 처리되기까지」 표와 §1~§2. 번호 1~2 는 같은 번호의 절이다.
# 타입 스펙: type-architecture — kube-apiserver 를 경계로 사람 신원·RBAC, 요청 3관문(읽기 우회), etcd 를 묶는다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, INFO, KR, MONO

W, H = 960, 384
d = D(W, H, "CKS STUDY GUIDE · 03-01",
      "API 접근과 사람 사용자 권한의 지도",
      "사람 사용자가 클라이언트 인증서의 CN·O(이름·그룹)와 그룹 RBAC 으로 kube-apiserver 의 인증·인가·어드미션(변경·검증)을 지나 "
      "etcd 에 닿는 흐름과, 읽기 요청이 인가 뒤 어드미션을 생략하는 경로를 보인 지도다.",
      "번호는 이 편의 절 번호이며, 파드 ServiceAccount 와 업그레이드는 다음 편(03-02)에서 다룹니다")


def badge(x, y, n):
    d.tone(x, y, 24, 24, ACC, 4, "22", 1.4)
    d.t(x + 12, y + 17, str(n), 13, ACC, MONO, "middle", 700)


def node(x, y, w, h, title, sub, c=None, tsize=14):
    if c:
        d.tone(x, y, w, h, c, 6, "12", 1.2)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0)
    d.t(x + w / 2, y + h / 2 - 6, title, tsize, INK, KR, "middle", 600)
    d.t(x + w / 2, y + h / 2 + 16, sub, 13, MUTED, KR)


# 2절: 사람 사용자 신원과 그룹 RBAC
d.tone(24, 104, 208, 204, INFO, 6, "0C", 1.2)
badge(36, 114, 2)
d.t(68, 131, "사람 신원·RBAC", 14, INFO, KR, "start", 600)
node(36, 152, 184, 64, "클라이언트 인증서", "CN·O(이름·그룹)")
node(36, 228, 184, 64, "그룹 RBAC", "Role·RoleBinding")

# 1절: kube-apiserver 세 관문과 익명 제한
d.tone(296, 104, 504, 204, INFO, 6, "0C", 1.2)
badge(308, 114, 1)
d.t(340, 131, "kube-apiserver", 14, INFO, MONO, "start", 600)
d.t(788, 131, "네트워크 경계 안", 13, MUTED, KR, "end")

node(312, 152, 136, 80, "인증", "신원·익명 제한")
node(484, 152, 136, 80, "인가", "RBAC 판정")
node(652, 152, 136, 80, "어드미션", "변경·검증")

# 인증서 제출과 관문 이동
d.arrow([(232, 184), (294, 184)], INFO, "info", 1.6)
d.t(264, 174, "인증서", 13, INFO, KR)
d.arrow([(448, 192), (482, 192)], MUTED, "ar", 1.4)
d.arrow([(620, 192), (650, 192)], MUTED, "ar", 1.4)

# 그룹 RBAC → 인가 참조 연결
d.arrow([(232, 260), (528, 260), (528, 234)], INFO, "info", 1.3, dash="5 4")
d.t(392, 252, "그룹 권한 참조", 13, MUTED, KR)

# etcd 저장소와 읽기 우회 응답
node(840, 152, 96, 80, "etcd", "저장소", None, 14)
d.arrow([(788, 192), (838, 192)], MUTED, "ar", 1.4)

node(840, 248, 96, 60, "읽기 응답", "조회 결과", OK, 14)
d.arrow([(576, 232), (576, 280), (838, 280)], OK, "ok", 1.5, dash="5 4")
d.t(708, 270, "읽기(어드미션 생략)", 13, OK, KR)

d.legend(340, [("이 편의 절 번호", ACC), ("신원과 API 서버", INFO), ("읽기 우회 응답", OK)])
d.save("03-01.chapter-overview.svg")
