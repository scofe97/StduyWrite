# 02-01 전체 요약 — 이 장의 세 조치(NetworkPolicy · kube-bench · TLS Ingress)가 클러스터의 어느 자리에 걸리는지 보인다.
# 본문 근거: 이 노트의 「클러스터 경계를 세우는 세 단계」 표와 §1~§3. 번호 1·2·3 은 같은 번호의 절이다.
# 타입 스펙: type-architecture — 클러스터 경계를 기준으로 구성요소와 설정 자리를 묶는다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, INFO, KR, MONO

W, H = 960, 520
d = D(W, H, "CKS STUDY GUIDE · 02-01",
      "클러스터 경계를 세우는 세 자리",
      "클러스터 안에서 파드 사이 통신에는 NetworkPolicy, 컨트롤 플레인과 워커 노드의 설정에는 kube-bench 점검, "
      "밖에서 들어오는 입구에는 TLS 를 끝내는 Ingress 가 걸리는 위치를 보인 지도다.",
      "번호는 이 장의 절 번호입니다")


def badge(x, y, n):
    d.o.append(f'<circle cx="{x}" cy="{y}" r="14" fill="{ACC}"/>')
    d.t(x, y + 5, str(n), 14, "#FFFFFF", MONO, "middle", 600)


def node(x, y, w, h, title, sub):
    d.box(x, y, w, h, PAPER2, RULE, 1.0)
    d.t(x + w / 2, y + 28, title, 15, INK, KR, "middle", 600)
    d.t(x + w / 2, y + 50, sub, 12, MUTED, KR)


# 클러스터 경계
d.box(216, 100, 720, 356, INFO + "08", INFO + "66", 1.0)
d.t(232, 124, "쿠버네티스 클러스터", 13, INFO, KR, "start", 600)

node(24, 180, 136, 68, "클라이언트", "클러스터 밖")
node(248, 180, 168, 68, "Ingress 컨트롤러", "TLS 를 끝내는 입구")
badge(248, 180, 3)
d.path("M 160 214 L 246 214", OK, 1.8, m="ok")
d.chip(188, 192, "HTTPS", OK, 12)

d.box(504, 140, 416, 136, PAPER, RULE, 1.0)
d.t(520, 164, "파드 사이 통신 · NetworkPolicy", 13, INK, KR, "start", 600)
badge(920, 140, 1)
node(520, 180, 128, 68, "호출 파드", "라벨로 고름")
node(776, 180, 128, 68, "대상 파드", "기본 거부 뒤 허용")
d.path("M 648 214 L 774 214", MUTED, 1.4, m="ar", dash="5 4")
d.chip(712, 192, "허용한 호출만", MUTED, 12)
d.path("M 416 214 L 502 214", WARN, 1.8, m="warn")
d.chip(460, 192, "HTTP", WARN, 12)

# 설정 자리
d.box(248, 308, 672, 124, PAPER, RULE, 1.0)
d.t(264, 332, "구성요소의 설정 · kube-bench 가 점검", 13, INK, KR, "start", 600)
badge(920, 308, 2)
node(264, 348, 312, 68, "컨트롤 플레인 노드", "정적 파드 매니페스트")
node(592, 348, 312, 68, "워커 노드", "kubelet 설정 파일")

d.legend(476, [("이 장의 절 번호", ACC), ("클러스터 안", INFO), ("암호화 구간", OK), ("평문 구간", WARN)])
d.save("02-01.chapter-overview.svg")
