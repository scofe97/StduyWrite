# 03-01 §2 — 파일과 값이 개인 키 → CSR → 승인 → 인증서 → kubeconfig 로 옮겨 가고, 인증서의 O 가 그룹이 되어 권한을 받는다.
# 본문 근거: 이 노트 §2 「인증서 발급」·「kubeconfig 등록과 신원 확인」·「Role 과 RoleBinding 으로 권한 주기」.
# 공식 근거: kubernetes.io/docs/tasks/tls/certificate-issue-client-csr/ — 키·CSR 파일·CertificateSigningRequest·승인·status.certificate·kubeconfig.
#            kubernetes.io/docs/reference/access-authn-authz/authentication/ — CN 이 사용자 이름, O 가 그룹.
# 타입 스펙: type-swimlane — 내 컴퓨터와 클러스터 두 레인을 오가는 순차 단계가 논지다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO

W, H = 1000, 608
d = D(W, H, "CKS STUDY GUIDE · 03-01 §2",
      "jill.key 에서 observer 권한까지",
      "내 컴퓨터에서 개인 키 jill.key 와 CSR 파일 jill.csr 을 만들고, 클러스터의 CertificateSigningRequest jill 을 승인해 "
      "status.certificate 를 jill.crt 로 받아 kubeconfig 의 users jill 에 등록한다. 인증서의 O=observer 가 그룹 observer 가 되고, "
      "RoleBinding observer-binding 이 이 그룹에 Role observer 를 묶는다.",
      "클러스터로 나가는 것은 CSR 파일의 내용이고 개인 키는 내 컴퓨터에 남습니다")


def box(x, y, w, h, title, lines, c=None):
    if c:
        d.tone(x, y, w, h, c, 6, "12", 1.2)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0)
    d.t(x + w / 2, y + 24, title, 14, INK, KR, "middle", 600)
    for j, (txt, fam) in enumerate(lines):
        d.t(x + w / 2, y + 46 + j * 18, txt, 13 if fam == KR else 12, MUTED, fam)


# 레인 이름과 경계
d.t(12, 108, "내 컴퓨터", 13, INFO, KR, "start", 600)
d.line(12, 264, 988, 264, MUTED, 1.0, "6 5")
d.t(12, 288, "클러스터", 13, MUTED, KR, "start", 600)

box(24, 152, 132, 88, "개인 키", [("jill.key", MONO)], INFO)
box(188, 152, 132, 88, "CSR 파일", [("jill.csr", MONO), ("CN=jill", MONO), ("O=observer", MONO)], INFO)
box(668, 152, 132, 88, "인증서 파일", [("jill.crt", MONO), ("CN=jill", MONO), ("O=observer", MONO)], INFO)
box(840, 152, 136, 88, "kubeconfig", [("users: jill", MONO), ("키와 인증서", KR)], INFO)

box(260, 304, 216, 96, "CSR 오브젝트 jill",
    [("kube-apiserver-client", MONO), ("usages: client auth", MONO), ("request: base64(CSR)", MONO)])
box(560, 304, 160, 96, "서명된 인증서", [("status.certificate", MONO)])

d.arrow([(156, 196), (186, 196)], MUTED, "ar", 1.5)
d.arrow([(320, 196), (368, 196), (368, 302)], MUTED, "ar", 1.5)
d.arrow([(476, 352), (558, 352)], MUTED, "ar", 1.5)
d.chip(518, 352, "승인", MUTED, 13)
d.arrow([(640, 304), (640, 196), (666, 196)], MUTED, "ar", 1.5)
d.arrow([(800, 196), (838, 196)], MUTED, "ar", 1.5)

# 개인 키는 내 컴퓨터 안에서만 kubeconfig 로 간다
d.arrow([(90, 152), (90, 128), (908, 128), (908, 150)], ACC, "acc", 1.8)
d.chip(496, 128, "개인 키는 로컬에만", ACC, 13)

# 권한 쪽
d.line(12, 432, 988, 432, RULE, 0.8)
d.t(12, 456, "권한", 13, MUTED, KR, "start", 600)
box(24, 472, 192, 80, "인증서의 신원", [("CN=jill", MONO), ("O=observer", MONO)], INFO)
box(288, 472, 144, 80, "그룹", [("observer", MONO)])
box(560, 472, 192, 80, "RoleBinding", [("observer-binding", MONO)])
box(856, 472, 132, 80, "Role observer", [("get·list·watch", MONO)])
d.arrow([(216, 512), (286, 512)], MUTED, "ar", 1.5)
d.arrow([(560, 512), (434, 512)], MUTED, "ar", 1.5)
d.chip(497, 512, "subjects", MUTED, 12)
d.arrow([(752, 512), (854, 512)], MUTED, "ar", 1.5)
d.chip(804, 512, "roleRef", MUTED, 12)

d.legend(568, [("내 컴퓨터의 값", INFO), ("로컬에만 남는 키", ACC)])
d.save("03-01.csr-user-flow.svg")
