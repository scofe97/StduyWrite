# 03-01 §2 — 파일과 값이 개인 키 → CSR → 승인 → 인증서 → kubeconfig 로 옮겨 가고, 인증서의 O 가 그룹이 되어 권한을 받는다.
# 본문 근거: 이 노트 §2 「인증서 발급」·「kubeconfig 등록과 신원 확인」·「Role·RoleBinding 권한 부여」.
# 공식 근거: kubernetes.io/docs/tasks/tls/certificate-issue-client-csr/ — 키·CSR 파일·CertificateSigningRequest·승인·status.certificate·kubeconfig.
#            kubernetes.io/docs/reference/access-authn-authz/authentication/ — CN 이 사용자 이름, O 가 그룹.
# 타입 스펙: type-swimlane — 내 컴퓨터와 클러스터 두 레인을 오가는 순차 단계가 논지다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO

W, H = 1000, 644
d = D(W, H, "CKS STUDY GUIDE · 03-01 §2",
      "jill.key 에서 observer 권한까지",
      "내 컴퓨터에서 개인 키 jill.key 와 CSR 파일 jill.csr 을 만들고, 클러스터의 CertificateSigningRequest jill 을 관리자가 승인해 "
      "status.certificate 를 jill.crt 로 받아 kubeconfig 의 users jill 에 등록한다. 인증서 제출 시 O=observer 가 그룹 observer 가 되고, "
      "RoleBinding observer-binding 이 이 그룹에 Role observer 를 묶는다.",
      "클러스터로 나가는 것은 CSR 파일의 내용이고 개인 키는 내 컴퓨터에 남습니다")


def box(x, y, w, h, title, lines, c=None):
    if c:
        d.tone(x, y, w, h, c, 6, "12", 1.3 if c == ACC else 1.2)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0)
    if len(lines) == 1:
        d.t(x + w / 2, y + h / 2 - 6, title, 14, ACC if c == ACC else INK, KR, "middle", 600)
        txt, fam = lines[0]
        d.t(x + w / 2, y + h / 2 + 18, txt, 13 if fam == KR else 12, MUTED, fam)
    else:
        d.t(x + w / 2, y + 26, title, 14, ACC if c == ACC else INK, KR, "middle", 600)
        for j, (txt, fam) in enumerate(lines):
            d.t(x + w / 2, y + 48 + j * 18, txt, 13 if fam == KR else 12, MUTED, fam)


# 레인 1: 내 컴퓨터
d.t(12, 108, "내 컴퓨터", 13, INFO, KR, "start", 600)
d.line(12, 276, 976, 276, MUTED, 1.0, "6 5")
d.t(12, 300, "클러스터", 13, MUTED, KR, "start", 600)

box(24, 156, 132, 96, "개인 키", [("jill.key", MONO)], ACC)
box(188, 156, 132, 96, "CSR 파일", [("jill.csr", MONO), ("CN=jill", MONO), ("O=observer", MONO)], INFO)
box(672, 156, 132, 96, "인증서 파일", [("jill.crt", MONO), ("CN=jill", MONO), ("O=observer", MONO)], INFO)
box(840, 156, 136, 96, "kubeconfig", [("users: jill", MONO), ("키와 인증서", KR)], INFO)

# 레인 2: 클러스터
box(256, 316, 220, 96, "CSR 오브젝트 jill",
    [("kube-apiserver-client", MONO), ("usages: client auth", MONO), ("request: base64(CSR)", MONO)])
box(564, 316, 156, 96, "서명된 인증서", [("status.certificate", MONO)])

d.arrow([(156, 204), (186, 204)], MUTED, "ar", 1.5)
d.arrow([(320, 204), (366, 204), (366, 314)], MUTED, "ar", 1.5)
d.arrow([(476, 364), (562, 364)], MUTED, "ar", 1.5)
d.t(520, 354, "관리자 승인", 13, MUTED, KR)
d.arrow([(642, 316), (642, 204), (670, 204)], MUTED, "ar", 1.5)
d.arrow([(804, 204), (838, 204)], MUTED, "ar", 1.5)

# 개인 키는 내 컴퓨터 안에서만 kubeconfig 로 간다
d.arrow([(90, 156), (90, 128), (908, 128), (908, 154)], ACC, "acc", 1.8)
d.t(496, 118, "개인 키는 로컬에만", 13, ACC, KR)

# jill.crt → 인증서의 신원 점선 연결
d.arrow([(756, 252), (756, 428), (188, 428), (188, 486)], INFO, "info", 1.4, dash="5 4")
d.t(768, 368, "인증서 제출", 13, INFO, KR, "start")

# 레인 3: 권한 (클러스터 RBAC)
d.line(12, 444, 976, 444, RULE, 0.8)
d.t(12, 468, "권한 (클러스터 RBAC)", 13, MUTED, KR, "start", 600)
box(24, 488, 188, 84, "인증서의 신원", [("CN=jill", MONO), ("O=observer", MONO)], INFO)
box(284, 488, 144, 84, "그룹", [("observer", MONO)])
box(528, 488, 200, 84, "RoleBinding", [("observer-binding", MONO)])
box(824, 488, 152, 84, "Role observer", [("get·list·watch", MONO)])

d.arrow([(212, 530), (282, 530)], MUTED, "ar", 1.5)
d.arrow([(528, 530), (430, 530)], MUTED, "ar", 1.5)
d.t(478, 520, "subjects", 12, MUTED, MONO)
d.arrow([(728, 530), (822, 530)], MUTED, "ar", 1.5)
d.t(775, 520, "roleRef", 12, MUTED, MONO)

d.legend(600, [("내 컴퓨터·인증서 신원", INFO), ("로컬에만 남는 키", ACC)])
d.save("03-01.csr-user-flow.svg")
