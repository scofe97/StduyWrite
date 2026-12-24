# 06-03 학습 목표 뒤 전체 지도 — 기본 매니페스트에 박힌 값마다 출처(호환·동작·편의)와 이유를 놓는다.
# 본문 근거: 이 노트 핵심 요약과 §2~§6, 결정 치트시트. ClusterRole 은 현행 coredns/deployment(coredns.yaml.sed)와
#            kubeadm(endpointslices 포함 · nodes 제거) 기준. replicas 의 kubeadm/애드온 차이는
#            kubeadm dns.go `coreDNSReplicas = 2` 와 coredns.yaml.sed `# replicas: not specified here:` 로 확인.
# 원서 근거: 6장 "Kubernetes" p.24(ClusterRole, Example 6-15), p.26-27(Service kube-dns & clusterIP, Example 6-17),
#            p.27-30(Deployment replicas, dnsPolicy, memory limit 170Mi, Example 6-18~20), p.31(Autoscaling),
#            p.32-34("A Better Configuration", Example 6-22~23).
# 타입 스펙: type-dp-security-matrix — 값(행) × 출처·이유(열) 격자에서 출처 열이 논지다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO

W, H = 880, 688
d = D(W, H, "LEARNING COREDNS · 06-03",
      "기본 매니페스트의 값은 어디서 왔나",
      "설명 없이 박힌 값마다 출처를 적었다. 호환은 kube-dns 에서 무중단으로 넘어오려고 정한 값, "
      "동작상 필요는 CoreDNS 가 제대로 돌려면 그래야 하는 값, 배포 편의는 나중에 고치지 않으려고 미리 넣은 값이다. "
      "현행 ClusterRole 은 nodes 를 빼고 endpointslices 를 포함하며, 나머지 두 줄은 5절과 6절이 다시 고르는 값이다.",
      "주황 열이 그 값의 출처입니다")

COLS = [(20, 210, "값"), (240, 150, "출처"), (400, 360, "이유"), (770, 90, "절")]
rows = [
    (("Service 이름", "kube-dns"), "호환", "불변 필드 · 변경 시 서비스 중단", "§3"),
    (("clusterIP", "10.7.240.10"), "동작상 필요", "kubelet 의 resolv.conf 작성에 사용", "§3"),
    (("ClusterRole", "pods · 현행 5종"), "배포 편의", "pods 는 verified 때만 · 현행 nodes 제거", "§2"),
    (("replicas", "2"), "작은 클러스터 기준", "kubeadm 만 2 · 애드온은 비움", "§4 · §5"),
    (("memory limit", "170Mi (≈178.3MB)"), "호환", "kube-dns 값 승계 · 기본 식 약 124,000개", "§4"),
    (("dnsPolicy", "Default"), "동작상 필요", "노드 상류 네임서버로 외부 이름 해석", "§4"),
    (("cache 30", "한 블록"), "개선 대상", "내부 이름엔 중복 · 블록 분리·disable", "§6"),
]
Y0, PITCH, RH = 132, 60, 52

for k, (x, w, head) in enumerate(COLS):
    d.t(x + 12, 118, head, 12, ACC if k == 1 else SOFT, KR, "start", 600)

d.tone(236, Y0 - 4, 158, PITCH * (len(rows) - 1) + RH + 8, ACC, 8, "12", 1.4)

for i, ((vm, vs), src, why, sec) in enumerate(rows):
    y = Y0 + i * PITCH
    for k, (x, w, _) in enumerate(COLS):
        if k != 1:
            d.box(x, y, w, RH, PAPER2, RULE, 1.0, 6)
    d.t(32, y + 22, vm, 14, INK, KR, "start", 600)
    d.t(32, y + 42, vs, 12, MUTED, KR if any("가" <= c <= "힣" for c in vs) else MONO, "start")
    d.t(252, y + 31, src, 13, ACC, KR, "start", 600)
    d.t(412, y + 31, why, 13, INK, KR, "start")
    d.t(815, y + 31, sec, 13, MUTED, KR)

d.t(20, 576, "현행 ClusterRole(coredns/deployment · kubeadm) · endpointslices 포함 · nodes 제거", 13, MUTED, KR, "start")
d.t(20, 600, "1~4절 · 값이 왜 그 값인가 · 5~6절 · 클러스터에 맞춰 다시 고르기", 13, MUTED, KR, "start")
d.t(20, 622, "10.7.240.10 은 예시 값 · 클러스터마다 다름", 12, SOFT, KR, "start")

d.legend(640, [("값의 출처", ACC)])
d.save("06-03.chapter-overview.svg")
