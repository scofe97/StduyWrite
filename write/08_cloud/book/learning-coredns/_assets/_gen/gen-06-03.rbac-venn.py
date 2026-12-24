# 06-03 §2 — 현행 ClusterRole(coredns/deployment · kubeadm)이 준 자원 다섯과 기본 설정이 실제로 감시하는 셋.
# 본문 근거: 이 노트 §2 「필요보다 넓은 접근권」과 「배포 편의 권한 — 파드와 노드」.
# 1차 근거: coredns/deployment kubernetes/coredns.yaml.sed(L13-30) 및 Kubernetes kubeadm manifests.go —
#           endpoints·services·pods·namespaces(core) + endpointslices(discovery.k8s.io), 모두 list·watch, nodes 제거.
#           CoreDNS v1.15.0/master controller.go 는 services·endpointslices·namespaces 셋만 watch(레거시 endpoints 미감시).
#           2019년 원서 구형 역할의 nodes(get)는 federation 전용이었으며 CoreDNS 1.7.0 에서 플러그인 제거.
# 타입 스펙: type-venn — 두 집합의 포함 관계가 논지이고, 바깥 고리가 미감시 권한(pods·endpoints)이다.
#           안쪽 원은 바깥 고리 상단에 pods·endpoints 라벨 상자가 원 경계 안에 완전히 들도록 아래로 오프셋했다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, KR, MONO

W, H = 880, 748
d = D(W, H, "LEARNING COREDNS · 06-03 §2",
      "부여된 권한과 실제로 쓰는 권한",
      "바깥 원이 현행 ClusterRole 이 준 자원 다섯, 안쪽 원이 기본 Corefile 이 실제로 감시하는 셋이다. "
      "두 원 사이의 고리(pods·endpoints)는 배포 편의와 옛 폴백 잔재이며, 2019년 구형 역할의 nodes 는 현행에서 제거되었다.",
      "주황은 기본 설정이 감시하지 않는 권한(편의·옛 잔재)입니다")

CAX, CAY, RA = 440, 344, 236
CBX, CBY, RB = 440, 408, 160

d.o.append(f'<circle cx="{CAX}" cy="{CAY}" r="{RA}" fill="{MUTED}0A" stroke="{MUTED}" stroke-width="1.2"/>')
d.o.append(f'<circle cx="{CBX}" cy="{CBY}" r="{RB}" fill="{OK}12" stroke="{OK}" stroke-width="1.4"/>')

d.t(24, 128, "현행 ClusterRole 5종", 14, MUTED, KR, "start", 600)
d.t(24, 148, "system:coredns (list · watch)", 12, SOFT, MONO, "start")
d.t(856, 128, "기본 Corefile 감시 3종", 14, OK, KR, "end", 600)
d.t(856, 148, "endpointslices 포함 · nodes 제거", 12, SOFT, KR, "end")

# 바깥 원(r=236) 상단 초승달 영역 내부에 완전히 수용(y=162에서 반폭 150px > 상자 반폭 138px)
d.tone(302, 162, 276, 72, ACC, 8, "12", 1.4)
d.t(440, 191, "pods · endpoints", 14, ACC, MONO, "middle", 600)
d.t(440, 214, "pods: 편의 · endpoints: 옛 잔재", 12, ACC, KR)

d.t(440, 372, "services · endpointslices", 14, OK, MONO, "middle", 600)
d.t(440, 398, "namespaces", 14, OK, MONO, "middle", 600)
d.t(440, 428, "실제 list · watch 및 레코드 생성", 12, MUTED, KR)

# 설명 줄은 두 원 바깥에 둔다.
d.t(20, 612, "현행 역할(coredns/deployment · kubeadm) · 5종 모두 list·watch · 쓰기 동사 없음", 13, MUTED, KR, "start")
d.t(20, 636, "endpoints · v1.15.0/master controller.go 미감시 · 옛 클러스터 폴백 잔재", 13, MUTED, KR, "start")
d.t(20, 660, "pods · verified/autopath 용 편의 · 2019년 nodes(get)는 1.7.0 이후 현행 삭제", 13, MUTED, KR, "start")

d.legend(688, [("미감시(편의·잔재)", ACC), ("기본 설정이 감시하는 집합", OK)])
d.save("06-03.rbac-venn.svg")
