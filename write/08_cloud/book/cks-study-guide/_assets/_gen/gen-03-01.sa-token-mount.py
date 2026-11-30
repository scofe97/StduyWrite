# 03-01 §3 — 파드 생성 → ServiceAccount 어드미션(볼륨 추가) → kubelet → TokenRequest → 토큰 파일. create token 은 파드 밖 갈래다.
# 본문 근거: 이 노트 §3 「투사 볼륨으로 들어오는 토큰」·「토큰 자동 마운트 끄기」·「파드 밖에서 쓰는 토큰」.
# 공식 근거: kubernetes.io/docs/reference/access-authn-authz/service-accounts-admin/ — 어드미션 컨트롤러가 투사 볼륨을 추가하고
#            kubelet 이 TokenRequest 로 파드에 묶인 토큰(audience 는 kube-apiserver)을 받아 만료 전에 갱신. 예시 JWT 의 exp·aud·pod 클레임.
# 타입 스펙: type-architecture — 구성요소를 거쳐 토큰이 파일이 되는 경로와, 그 경로가 없는 두 경우를 나란히 놓는다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO

W, H = 1000, 560
d = D(W, H, "CKS STUDY GUIDE · 03-01 §3",
      "ServiceAccount 토큰이 파드에 들어가는 길",
      "파드 service-list 를 만들면 ServiceAccount 어드미션 컨트롤러가 kube-api-access 투사 볼륨을 넣고, kubelet 이 TokenRequest API 로 "
      "받은 토큰이 serviceaccount 디렉터리의 token 파일이 된다. 자동 마운트를 끈 파드에는 이 볼륨이 없다. "
      "파드 밖에서는 kubectl create token 으로 만료 있는 토큰을 따로 받는다.",
      "토큰은 파드에 묶이고, kubelet 이 만료 전에 갱신합니다")


def box(x, y, w, h, title, lines, c=None, tc=INK):
    if c:
        d.tone(x, y, w, h, c, 8, "12", 1.4)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0, 8)
    d.t(x + w / 2, y + 28, title, 14, tc, KR, "middle", 600)
    for j, (txt, fam) in enumerate(lines):
        d.t(x + w / 2, y + 50 + j * 20, txt, 13 if fam == KR or any("가" <= ch <= "힣" for ch in txt) else 12, MUTED, fam)


box(24, 104, 184, 88, "파드 생성", [("service-list", MONO), ("api-call", MONO)])
box(256, 104, 232, 88, "ServiceAccount 어드미션", [("볼륨 추가", KR), ("kube-api-access-<접미사>", MONO)])
box(536, 104, 168, 88, "kubelet", [("토큰 요청과 갱신", KR)])
box(800, 104, 176, 88, "TokenRequest API", [("kube-apiserver", MONO)])
d.arrow([(208, 148), (254, 148)], MUTED, "ar", 1.5)
d.arrow([(488, 148), (534, 148)], MUTED, "ar", 1.5)
d.arrow([(704, 148), (798, 148)], MUTED, "ar", 1.5)
d.chip(752, 148, "요청", MUTED, 13)

# 볼륨의 세 출처
box(24, 240, 464, 112, "볼륨의 세 출처",
    [("serviceAccountToken → token", MONO), ("configMap kube-root-ca.crt → ca.crt", MONO), ("downwardAPI → namespace", MONO)])
d.arrow([(372, 192), (372, 238)], MUTED, "ar", 1.5)

# 토큰 파일과 클레임
d.tone(536, 240, 440, 112, ACC, 8, "12", 1.4)
d.t(756, 264, "/var/run/secrets/kubernetes.io/serviceaccount/token", 12, ACC, MONO, "middle", 600)
for j, txt in enumerate(["exp = 만료 시각", "aud = API 서버", "pod = service-list 의 name·uid"]):
    d.t(756, 290 + j * 21, txt, 13, INK, KR)
d.arrow([(888, 192), (888, 238)], MUTED, "ar", 1.5)
d.chip(888, 215, "발급", MUTED, 13)

# 이 길이 없는 두 경우
d.line(12, 376, 988, 376, RULE, 0.8)
d.t(24, 404, "automountServiceAccountToken: false", 13, MUTED, MONO, "start", 600)
box(24, 420, 464, 72, "파드 service-list", [("볼륨 없음 · 마운트 경로 없음", KR)])

d.t(536, 404, "파드 밖 갈래 · kubectl create token api-call -n t23", 13, INFO, KR, "start", 600)
box(536, 420, 144, 72, "사람·도구", [("파드 밖 호출자", KR)], INFO)
box(824, 420, 152, 72, "토큰 문자열", [("만료 있음", KR)], INFO)
d.arrow([(680, 456), (822, 456)], INFO, "info", 1.6)
d.chip(752, 456, "TokenRequest", INFO, 12)

d.legend(520, [("파드 안 토큰 파일", ACC), ("파드 밖 발급", INFO)])
d.save("03-01.sa-token-mount.svg")
