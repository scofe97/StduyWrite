# 03-02 §1 — 파드 생성 → ServiceAccount 어드미션(볼륨 추가) → kubelet ⇄ TokenRequest API → 파드 안 token 파일 기록·갱신.
# 본문 근거: 이 노트 §1 「투사 볼륨으로 들어오는 토큰」·「토큰 자동 마운트 끄기」·「토큰 발급 방식 비교」.
# 공식 근거: kubernetes.io/docs/reference/access-authn-authz/service-accounts-admin/ — 어드미션 컨트롤러가 투사 볼륨을 추가하고
#            kubelet 이 TokenRequest API 로 파드에 묶인 토큰을 받아 파일로 쓰며 만료 전에 갱신. JWT 중첩 클레임 kubernetes.io.pod.
# 타입 스펙: type-architecture — 구성요소를 거쳐 kubelet 이 파드 안 파일로 기록하는 경로와, 그 길이 없는 두 갈래를 배치한다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO

W, H = 1000, 616
d = D(W, H, "CKS STUDY GUIDE · 03-02 §1",
      "ServiceAccount 토큰이 파드에 들어가는 길",
      "파드 service-list 를 만들면 ServiceAccount 어드미션 컨트롤러가 kube-api-access 투사 볼륨을 추가한다. "
      "kubelet 이 TokenRequest API 로 단기 JWT 토큰을 받아 파드 안 token 파일로 기록하고 만료 전에 갱신한다. "
      "자동 마운트를 끈 파드에는 볼륨이 없으며, 파드 밖 kubectl create token 은 파드에 묶이지 않은 토큰 문자열을 받는다.",
      "kubelet 이 TokenRequest API 로 받은 토큰을 파일로 쓰고 만료 전에 갱신합니다")


def box(x, y, w, h, title, lines, c=None, tc=INK):
    if c:
        d.tone(x, y, w, h, c, 8, "12", 1.4)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0, 8)
    d.t(x + w / 2, y + 26, title, 14, tc, KR, "middle", 600)
    for j, (txt, fam) in enumerate(lines):
        sz = 13 if fam == KR or any("가" <= ch <= "힣" for ch in txt) else 12
        d.t(x + w / 2, y + 50 + j * 21, txt, sz, MUTED, fam)


# 윗줄: 생성 → 어드미션 → kubelet ⇄ TokenRequest API
box(20, 100, 148, 104, "시작: 파드 생성", [("service-list", MONO), ("SA: api-call", MONO)])
box(212, 100, 204, 104, "SA 어드미션", [("투사 볼륨 추가", KR), ("kube-api-access-*", MONO)])
box(480, 100, 184, 104, "kubelet", [("토큰 요청·기록", KR), ("TTL 80%·24h 갱신", KR)])
box(796, 100, 184, 104, "TokenRequest API", [("kube-apiserver", MONO), ("단기 JWT 서명", KR)])

d.arrow([(168, 152), (210, 152)], MUTED, "ar", 1.5)
d.t(189, 140, "1", 13, MUTED, MONO, "middle", 600)
d.arrow([(416, 152), (478, 152)], MUTED, "ar", 1.5)
d.t(447, 140, "2 배치", 13, MUTED, KR, "middle", 600)

# kubelet ⇄ TokenRequest API (요청 · 발급 · 갱신 점선)
d.arrow([(664, 120), (794, 120)], MUTED, "ar", 1.5)
d.t(730, 112, "3 토큰 요청", 13, MUTED, KR, "middle", 600)
d.arrow([(796, 156), (666, 156)], MUTED, "ar", 1.5)
d.t(730, 148, "4 발급 응답", 13, MUTED, KR, "middle", 600)
d.arrow([(796, 192), (666, 192)], OK, "ok", 1.5, "5 4")
d.t(730, 184, "만료 전 갱신", 13, OK, KR, "middle", 600)

# 파드 안 점선 구획 (화살표 x=314 를 피하도록 구획 라벨을 왼쪽에 짧게 배치)
d.o.append(f'<rect x="20" y="240" width="960" height="152" rx="8" fill="{PAPER2}55" stroke="{MUTED}" stroke-width="1.0" stroke-dasharray="6 4"/>')
d.t(36, 262, "파드 안 (service-list)", 13, MUTED, KR, "start", 600)

# 볼륨의 세 출처
box(36, 276, 380, 104, "볼륨의 세 출처",
    [("serviceAccountToken → token", MONO),
     ("configMap kube-root-ca.crt → ca.crt", MONO),
     ("downwardAPI → namespace", MONO)])
d.arrow([(314, 204), (314, 274)], MUTED, "ar", 1.5)
d.t(302, 224, "볼륨 정의", 13, MUTED, KR, "end", 600)

# 토큰 파일과 중첩 JWT 클레임 (focal 1곳)
d.tone(480, 276, 484, 104, ACC, 8, "12", 1.4)
d.t(722, 302, "/var/run/secrets/kubernetes.io/serviceaccount/token", 12, ACC, MONO, "middle", 600)
d.t(722, 328, "exp: 만료 (최대 1년 연장) · aud: API 서버", 13, INK, KR, "middle")
d.t(722, 354, "kubernetes.io.pod (중첩): name · uid", 13, INK, KR, "middle")

# kubelet → token 파일 직접 기록 + 볼륨 출처 연결 점선
d.arrow([(572, 204), (572, 274)], ACC, "acc", 1.6)
d.t(584, 224, "5 파일 기록", 13, ACC, KR, "start", 600)
d.arrow([(416, 328), (478, 328)], MUTED, "ar", 1.4, "4 4")
d.t(447, 318, "투사", 13, MUTED, KR, "middle")

# 이 길이 없는 두 경우
d.line(12, 416, 988, 416, RULE, 0.8)

d.t(20, 440, "automountServiceAccountToken: false", 13, WARN, MONO, "start", 600)
box(20, 456, 448, 84, "자동 마운트 해제 파드", [("투사 볼륨 없음 · token·ca.crt 없음", KR)], WARN, WARN)

d.t(504, 440, "파드 밖 · kubectl create token api-call -n t23", 13, INFO, KR, "start", 600)
box(504, 456, 140, 84, "사람 · 도구", [("파드 밖", KR)], INFO)
box(780, 456, 200, 84, "토큰 문자열", [("만료 있음 · 파드 미결합", KR)], INFO)
d.arrow([(644, 498), (778, 498)], INFO, "info", 1.6)
d.t(711, 488, "TokenRequest", 12, INFO, MONO, "middle", 600)

d.legend(568, [("파드 안 토큰 파일", ACC), ("만료 전 갱신", OK), ("자동 마운트 해제", WARN), ("파드 밖 발급", INFO)])
d.save("03-02.sa-token-mount.svg")
