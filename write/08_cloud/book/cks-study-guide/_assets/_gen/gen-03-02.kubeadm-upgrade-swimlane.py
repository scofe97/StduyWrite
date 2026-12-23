# 03-02 §2 — 컨트롤 플레인 노드와 워커 노드 두 레인을 오가는 kubeadm v1.36 → v1.37 업그레이드 순서.
# 본문 근거: 이 노트 §2 「첫 컨트롤 플레인 노드」·「워커와 나머지 노드」.
# 공식 근거: kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade/ 및 upgrading-linux-nodes/ —
#            컨트롤 플레인 선업그레이드 뒤 워커 kubeadm upgrade node, 워커 drain/uncordon 은 컨트롤 플레인에서 실행.
# 타입 스펙: type-swimlane — 어느 노드에서 명령을 치는지 컨트롤 플레인·워커 두 레인을 횡단해 보인다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO

W, H = 1000, 512
d = D(W, H, "CKS STUDY GUIDE · 03-02 §2",
      "컨트롤 플레인에서 워커로 가는 kubeadm 업그레이드",
      "v1.36 에서 v1.37 로 마이너 버전을 하나 올리는 순서다. 컨트롤 플레인 노드에서 저장소 전환과 kubeadm upgrade apply, "
      "kubelet 교체를 마친 뒤 워커 노드에서 kubeadm·kubectl 설치와 kubeadm upgrade node 를 실행한다. "
      "워커의 drain 과 uncordon 은 컨트롤 플레인에서 수행한다.",
      "시작: v1.36 → v1.37(마이너 +1) · 워커의 drain 과 uncordon 은 컨트롤 플레인에서 실행합니다")


def step(x, y, w, h, title, lines, c=None, tc=INK):
    if c:
        d.tone(x, y, w, h, c, 8, "12", 1.4)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0, 8)
    d.t(x + w / 2, y + 26, title, 14, tc, KR, "middle", 600)
    for j, (txt, fam) in enumerate(lines):
        sz = 13 if fam == KR or any("가" <= ch <= "힣" for ch in txt) else 12
        d.t(x + w / 2, y + 52 + j * 22, txt, sz, MUTED, fam)


# 레인 이름과 경계선
d.t(20, 126, "컨트롤 플레인 노드", 13, INFO, KR, "start", 600)
d.line(12, 280, 988, 280, MUTED, 1.0, "6 5")
d.t(20, 304, "워커 노드", 13, WARN, KR, "start", 600)

# 컨트롤 플레인 레인 단계 (1, 2, 4, 6)
step(20, 148, 176, 96, "1 CP 저장소·apply", [("apt v1.37 · kubeadm", MONO), ("upgrade plan · apply", MONO)], INFO)
step(224, 148, 176, 96, "2 CP drain·kubelet", [("drain · kubelet 교체", KR), ("restart · uncordon", MONO)], INFO)
step(620, 148, 192, 96, "4 워커 drain", [("kubectl drain <노드>", MONO), ("단독·emptyDir 확인", KR)], ACC, ACC)
step(844, 148, 136, 96, "6 uncordon", [("kubectl uncordon", MONO), ("get nodes 확인", KR)], OK, OK)

# 워커 레인 단계 (3, 5)
step(412, 324, 180, 96, "3 워커 node", [("kubeadm·kubectl 설치", KR), ("kubeadm upgrade node", MONO)], WARN)
step(620, 324, 192, 96, "5 워커 kubelet", [("apt install kubelet", MONO), ("daemon-reload · restart", MONO)], WARN)

# 흐름 화살표 (전부 직각, 교차 없음)
d.arrow([(196, 196), (222, 196)], INFO, "info", 1.5)

# 2 → 3 (CP 완료 → 워커로 이동)
d.arrow([(400, 196), (492, 196), (492, 322)], INFO, "info", 1.5)
d.t(446, 184, "CP 완료", 13, INFO, KR, "middle", 600)

# 3 → 4 (워커 설정 완료 → CP에서 drain 실행)
d.arrow([(556, 324), (556, 196), (618, 196)], ACC, "acc", 1.6)
d.t(588, 184, "설정 완료", 13, ACC, KR, "middle", 600)

# 4 → 5 (CP drain 완료 → 워커 kubelet 교체)
d.arrow([(716, 244), (716, 322)], ACC, "acc", 1.6)
d.t(728, 270, "비움 완료", 13, ACC, KR, "start", 600)

# 5 → 6 (워커 재시작 완료 → CP에서 uncordon)
d.arrow([(812, 372), (912, 372), (912, 246)], OK, "ok", 1.6)
d.t(864, 360, "재시작 완료", 13, OK, KR, "middle", 600)

d.legend(464, [("컨트롤 플레인 단계", INFO), ("워커 원격 drain", ACC), ("워커 로컬 단계", WARN), ("복구·검증 완료", OK)])
d.save("03-02.kubeadm-upgrade-swimlane.svg")
