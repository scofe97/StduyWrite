# 06-03 §4 — Deployment 한 장을 바깥에서 안으로 읽고, 컨테이너 내부에 자원과 보안·두 프로브를 병렬 배치한다.
# 본문 근거: 이 노트 §4 「Deployment 기본 설정」 — 01 Deployment spec, 02 파드 템플릿, 03 컨테이너 하나
#            (내부 병렬 카드: 04 자원과 보안 · 05 두 프로브).
# 1차 근거: coredns/deployment coredns.yaml.sed(L85-165), kubeadm dns.go(coreDNSReplicas = 2),
#           Kubernetes Deployment RollingUpdate maxSurge 25%, livenessProbe initialDelaySeconds 60.
# 타입 스펙: type-layers — 바깥 겹이 안쪽 겹을 품는 계층이고, 컨테이너 안에 자원·보안과 프로브가 병렬로 놓인다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 880, 620
d = D(W, H, "LEARNING COREDNS · 06-03 §4",
      "Deployment 설정 계층과 컨테이너 내부 구성",
      "위에서 아래로 갈수록 안쪽 겹이다. Deployment spec 과 파드 템플릿 아래에 컨테이너 하나가 놓이고, "
      "자원과 보안 설정 및 두 프로브는 그 컨테이너 스펙 안에 병렬로 들어간다.",
      "주황 카드에 kube-dns 에서 가져온 170Mi 가 있습니다")

LX, LW, Y0 = 100, 740, 108

# 01 Deployment spec
d.box(LX, Y0, LW, 64, PAPER2, RULE, 1.0, 4)
d.t(LX + 16, Y0 + 38, "01", 12, MUTED, MONO, "start", 600)
d.t(LX + 56, Y0 + 38, "Deployment spec", 15, INK, KR, "start", 600)
d.t(LX + LW - 16, Y0 + 38, "복제본 2(kubeadm) · RollingUpdate maxUnavailable 1 · maxSurge 25%", 12, MUTED, KR, "end")

# 02 파드 템플릿
Y1 = Y0 + 72
d.box(LX, Y1, LW, 64, PAPER2, RULE, 1.0, 4)
d.t(LX + 16, Y1 + 38, "02", 12, MUTED, MONO, "start", 600)
d.t(LX + 56, Y1 + 38, "파드 템플릿", 15, INK, KR, "start", 600)
d.t(LX + LW - 16, Y1 + 38, "serviceAccountName · Corefile 볼륨 · dnsPolicy Default", 12, MUTED, KR, "end")

# 03 컨테이너 하나 (내부에 04 자원과 보안 · 05 두 프로브 병렬 카드)
Y2, H2 = Y1 + 72, 188
d.box(LX, Y2, LW, H2, PAPER2, RULE, 1.0, 4)
d.t(LX + 16, Y2 + 34, "03", 12, MUTED, MONO, "start", 600)
d.t(LX + 56, Y2 + 34, "컨테이너 하나", 15, INK, KR, "start", 600)
d.t(LX + LW - 16, Y2 + 34, "단일 프로세스 · kube-dns 는 프로세스 셋", 12, MUTED, KR, "end")

CY, CH, CW = Y2 + 56, 116, 346
# 04 자원과 보안 (좌측 병렬 카드 · focal)
d.tone(LX + 16, CY, CW, CH, ACC, 6, "12", 1.4)
d.t(LX + 32, CY + 26, "04", 12, ACC, MONO, "start", 600)
d.t(LX + 60, CY + 26, "자원과 보안", 14, ACC, KR, "start", 600)
d.t(LX + 32, CY + 54, "CPU 요청 100m · 상한 없음", 12, INK, KR, "start")
d.t(LX + 32, CY + 78, "메모리 요청 70Mi · 상한 170Mi", 12, INK, KR, "start")
d.t(LX + 32, CY + 102, "NET_BIND_SERVICE · 비루트 53 바인드", 12, MUTED, KR, "start")

# 05 두 프로브 (우측 병렬 카드)
RX = LX + 16 + CW + 16
d.box(RX, CY, CW, CH, PAPER, RULE, 1.0, 6)
d.t(RX + 16, CY + 26, "05", 12, MUTED, MONO, "start", 600)
d.t(RX + 44, CY + 26, "두 프로브", 14, INK, KR, "start", 600)
d.t(RX + 16, CY + 54, "liveness · /health:8080 (유예 60s · 5회)", 12, INK, KR, "start")
d.t(RX + 16, CY + 78, "실패 시 kubelet 이 컨테이너 재시작", 12, MUTED, KR, "start")
d.t(RX + 16, CY + 102, "readiness · /ready:8181 → 풀 편입", 12, INK, KR, "start")

BOT = Y2 + H2
d.path(f"M 60 {Y0 + 16} L 60 {BOT - 12}", SOFT, 1.4, m="soft")
d.t(20, Y0 - 4, "바깥에서", 12, SOFT, KR, "start")
d.t(20, BOT + 18, "안으로", 12, SOFT, KR, "start")

d.t(LX, BOT + 44, "2겹 · dnsPolicy Default = 노드 설정 · 파드 기본은 ClusterFirst", 13, MUTED, KR, "start")
d.t(LX, BOT + 68, "04·05 는 03 컨테이너 스펙 내부의 병렬 필드", 13, MUTED, KR, "start")
d.t(LX, BOT + 92, "170Mi · 성능이 아닌 kube-dns 호환에서 온 값", 13, MUTED, KR, "start")

d.legend(BOT + 120, [("제목의 170Mi 가 있는 카드", ACC)])
d.save("06-03.deployment-layers.svg")
