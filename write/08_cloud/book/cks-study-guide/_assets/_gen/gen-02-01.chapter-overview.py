# 02-01 전체 요약 — 이 편(2장 전반부)의 세 조치(NetworkPolicy · kube-bench · TLS Ingress)가 클러스터의 어느 자리에 걸리는지 보인다.
# 본문 근거: 이 노트의 「클러스터 경계를 세우는 세 단계」 표와 §1~§3. 원 안 숫자는 이 노트의 절 번호다.
# 타입 스펙: type-architecture — 클러스터 경계를 기준으로 외부 입구, 파드 네트워크, 노드·구성요소 설정 자리를 묶는다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, INFO, KR, MONO

W, H = 960, 556
d = D(W, H, "CKS STUDY GUIDE · 02-01",
      "클러스터 경계를 세우는 세 자리",
      "이 편(2장 전반부)이 다루는 세 조치의 위치 지도다. 밖에서 들어오는 요청은 3절 Ingress 컨트롤러가 HTTPS 를 끝내 "
      "파드로 넘기고, 파드 사이 통신은 1절 NetworkPolicy 가 막으며, 컨트롤 플레인과 워커 설정은 2절 kube-bench Job 이 점검한다.",
      "이 편(2장 전반부)의 세 조치가 걸리는 위치입니다. 원 안 숫자는 이 노트의 절 번호입니다")


def badge(cx, cy, n):
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="12" fill="{ACC}"/>')
    d.t(cx, cy + 5, str(n), 13, "#FFFFFF", MONO, "middle", 600)


def node(x, y, w, h, title, sub):
    d.box(x, y, w, h, PAPER2, RULE, 1.0)
    d.t(x + w / 2, y + 28, title, 14, INK, KR, "middle", 600)
    d.t(x + w / 2, y + 50, sub, 13, MUTED, KR)


# 클러스터 경계
d.box(216, 96, 728, 392, INFO + "08", INFO + "66", 1.0)
d.t(232, 120, "쿠버네티스 클러스터", 13, INFO, KR, "start", 600)

# 클라이언트 (외부)
node(16, 176, 128, 72, "클라이언트", "클러스터 밖")

# 3절: Ingress 컨트롤러 (외부 입구)
d.box(240, 168, 184, 88, PAPER2, RULE, 1.0)
badge(406, 186, 3)
d.t(332, 218, "Ingress 컨트롤러", 14, INK, KR, "middle", 600)
d.t(332, 240, "TLS 종료 입구", 13, MUTED, KR)

# 외부 -> Ingress (HTTPS)
d.path("M 144 212 L 238 212", OK, 1.8, m="ok")
d.chip(191, 188, "HTTPS", OK, 11)

# 1절: 파드 네트워크 · NetworkPolicy
d.box(504, 132, 424, 152, PAPER, RULE, 1.0)
d.t(520, 156, "파드 네트워크 · NetworkPolicy", 13, INK, KR, "start", 600)
badge(908, 150, 1)
node(520, 176, 148, 72, "대상 파드", "기본 거부 뒤 허용")
node(772, 176, 140, 72, "호출 파드", "라벨 일치 시 허용")

# Ingress -> 대상 파드 (HTTP, 외부 요청 진입)
d.path("M 424 212 L 518 212", WARN, 1.8, m="warn")
d.chip(464, 188, "HTTP", WARN, 11)

# 호출 파드 -> 대상 파드 (내부 파드 간 통신, 허용 규칙만)
d.path("M 772 212 L 670 212", MUTED, 1.4, m="ar", dash="5 4")
d.t(721, 198, "허용 규칙만", 13, MUTED, KR, "middle")

# 2절: 구성요소 설정 · kube-bench 점검
d.box(240, 304, 688, 168, PAPER, RULE, 1.0)
d.t(256, 328, "구성요소 설정 · kube-bench 점검", 13, INK, KR, "start", 600)
badge(908, 322, 2)

d.tone(256, 368, 172, 68, INFO, 6, "14", 1.2)
d.t(342, 396, "kube-bench Job", 14, INFO, MONO, "middle", 600)
d.t(342, 418, "CIS 기준 자동 점검", 13, MUTED, KR)

d.box(532, 344, 376, 56, PAPER2, RULE, 1.0)
d.t(720, 368, "컨트롤 플레인 노드", 14, INK, KR, "middle", 600)
d.t(720, 388, "정적 파드 매니페스트", 13, MUTED, KR)

d.box(532, 408, 376, 56, PAPER2, RULE, 1.0)
d.t(720, 432, "워커 노드", 14, INK, KR, "middle", 600)
d.t(720, 452, "kubelet 설정 파일", 13, MUTED, KR)

# ② 점선 연결 (kube-bench Job -> 컨트롤 플레인 · 워커 노드)
d.path("M 428 392 L 480 392 L 480 372 L 530 372", INFO, 1.4, m="info", dash="5 4")
d.path("M 428 412 L 480 412 L 480 436 L 530 436", INFO, 1.4, m="info", dash="5 4")
d.t(480, 356, "CIS 점검", 13, INFO, KR, "middle")

# 범례 (절 번호는 본문 배지와 동일한 채움 주황 원으로 통일)
LEG_Y = 508
d.line(12, LEG_Y, W - 48, LEG_Y, RULE, 0.8)
d.t(12, LEG_Y + 22, "LEGEND", 8, SOFT, MONO, "start")
d.o.append(f'<circle cx="107" cy="{LEG_Y + 18}" r="6" fill="{ACC}"/>')
d.t(122, LEG_Y + 22, "이 노트의 절 번호", 11, MUTED, KR, "start")
lx = 264
for lab, c in [("클러스터 · 점검", INFO), ("암호화 구간", OK), ("평문 구간", WARN)]:
    d.o.append(f'<rect x="{lx}" y="{LEG_Y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
    d.t(lx + 22, LEG_Y + 22, lab, 11, MUTED, KR, "start")
    lx += 44 + len(lab) * 13

d.save("02-01.chapter-overview.svg")
