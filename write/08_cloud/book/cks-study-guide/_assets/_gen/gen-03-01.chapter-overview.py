# 03-01 전체 요약 — 이 장의 네 절이 API 요청과 클러스터의 어느 자리를 맡는지 보인다.
# 본문 근거: 이 노트의 「API 요청이 들어와 처리되기까지」 표와 §1~§4. 번호 1~4 는 같은 번호의 절이다.
# 타입 스펙: type-architecture — kube-apiserver 를 경계로 신원, 요청 관문, 버전 유지 자리를 묶는다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, INFO, KR, MONO

W, H = 960, 488
d = D(W, H, "CKS STUDY GUIDE · 03-01",
      "클러스터 굳히기의 네 자리",
      "사람 사용자와 파드가 각각 신원을 가지고 kube-apiserver 의 인증, 인가, 어드미션 컨트롤을 지나 etcd 에 닿는 길과, "
      "컨트롤 플레인 노드에서 워커 노드 순서로 버전을 올리는 유지 작업의 위치를 보인 지도다.",
      "번호는 이 장의 절 번호입니다")


def badge(x, y, n):
    d.o.append(f'<circle cx="{x}" cy="{y}" r="14" fill="{ACC}"/>')
    d.t(x, y + 5, str(n), 14, PAPER, MONO, "middle", 600)


def node(x, y, w, h, title, sub, tsize=15):
    d.box(x, y, w, h, PAPER2, RULE, 1.0)
    d.t(x + w / 2, y + 32, title, tsize, INK, KR, "middle", 600)
    d.t(x + w / 2, y + 56, sub, 13, MUTED, KR)


# 신원 두 갈래
node(24, 116, 184, 72, "사람 사용자", "인증서의 CN·O")
badge(24, 116, 2)
node(24, 220, 184, 72, "파드", "ServiceAccount 토큰")
badge(24, 220, 3)

# 요청 관문
d.box(320, 100, 472, 208, INFO + "08", INFO + "66", 1.0)
d.t(336, 128, "kube-apiserver", 14, INFO, MONO, "start", 600)
badge(792, 100, 1)
node(336, 160, 136, 88, "인증", "신원 확인")
node(488, 160, 136, 88, "인가", "권한 판정")
node(640, 160, 136, 88, "어드미션", "쓰기 요청 검사")
for x in (472, 624):
    d.arrow([(x, 204), (x + 14, 204)], MUTED, "ar", 1.4)

d.arrow([(208, 152), (318, 152)], INFO, "info", 1.6)
d.chip(264, 152, "인증서", INFO, 13)
d.arrow([(208, 256), (318, 256)], INFO, "info", 1.6)
d.chip(264, 256, "토큰", INFO, 13)

node(840, 168, 96, 72, "etcd", "저장소", 14)
d.arrow([(792, 204), (838, 204)], MUTED, "ar", 1.4)

# 버전 유지
d.box(24, 336, 912, 88, PAPER2, RULE, 1.0)
badge(24, 336, 4)
d.t(48, 376, "버전 유지", 15, INK, KR, "start", 600)
d.t(48, 400, "마이너 하나씩", 13, MUTED, KR, "start")
node(232, 344, 264, 72, "컨트롤 플레인 노드", "먼저 올림", 14)
node(640, 344, 264, 72, "워커 노드", "그다음 올림", 14)
d.arrow([(496, 380), (638, 380)], MUTED, "ar", 1.6)
d.chip(568, 380, "kubeadm", MUTED, 12)

d.legend(448, [("이 장의 절 번호", ACC), ("신원과 API 서버", INFO)])
d.save("03-01.chapter-overview.svg")
