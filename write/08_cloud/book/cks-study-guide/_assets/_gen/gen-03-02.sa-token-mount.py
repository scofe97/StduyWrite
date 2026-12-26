# 03-02 §1 — 파드 생성 → ServiceAccount 어드미션(볼륨 추가) → kubelet ⇄ TokenRequest API → 파드 안 serviceaccount 디렉터리 기록·재요청 갱신.
# 본문 근거: 이 노트 §1 「투사 볼륨으로 들어오는 토큰」·「토큰 자동 마운트 끄기」·「토큰 발급 방식 비교」.
# 공식 근거: kubernetes.io/docs/reference/access-authn-authz/service-accounts-admin/ — 어드미션 컨트롤러가 투사 볼륨을 추가하고
#            kubelet 이 TokenRequest API 로 파드에 묶인 토큰을 받아 디렉터리에 쓰며 요청 TTL 80%(48분)·24h 에 재요청 갱신.
# 타입 스펙: type-architecture — 구성요소를 거쳐 kubelet 이 파드 안 세 파일 디렉터리로 기록하는 경로와, 그 길이 없는 두 갈래를 배치한다.
import sys; sys.path.insert(0, ".")
from dd import D, esc, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO


class D12(D):
    """공용 dd.py 수정 없이 폭 920 이하에서 lead·legend 한글을 12px 이상으로 유지한다."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w = sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += int(w) + 52


W, H = 920, 628
d = D12(W, H, "CKS STUDY GUIDE · 03-02 §1",
        "ServiceAccount 토큰이 파드에 들어가는 길",
        "파드 service-list 를 만들면 ServiceAccount 어드미션 컨트롤러가 kube-api-access 투사 볼륨을 추가한다. "
        "kubelet 이 TokenRequest API 로 단기 JWT 토큰을 받아 파드 안 serviceaccount 디렉터리에 ca.crt·namespace·token 세 파일로 기록하고, "
        "요청 TTL 80%(약 48분)나 24시간이 되면 TokenRequest API 에 재요청해 갱신한다. "
        "자동 마운트를 끄면 SA 어드미션 단계에서 볼륨 주입이 차단되며, 파드 밖 kubectl create token 은 기본 미결합 토큰 문자열을 받는다.",
        "kubelet 이 TokenRequest API 로 받은 토큰을 디렉터리에 쓰고 만료 전에 재요청합니다")


def box(x, y, w, h, title, lines, c=None, tc=INK):
    if c:
        d.tone(x, y, w, h, c, 8, "12", 1.4)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0, 8)
    if lines:
        d.t(x + w / 2, y + 26, title, 14, tc, KR, "middle", 600)
        for j, (txt, fam) in enumerate(lines):
            sz = 13 if fam == KR or any("가" <= ch <= "힣" for ch in txt) else 12
            d.t(x + w / 2, y + 50 + j * 21, txt, sz, MUTED, fam)
    else:
        d.t(x + w / 2, y + h / 2 + 5, title, 14, tc, KR, "middle", 600)


# 윗줄: 생성 → 어드미션 → kubelet ⇄ TokenRequest API
box(20, 100, 144, 104, "시작: 파드 생성", [("service-list", MONO), ("SA: api-call", MONO)])
box(208, 100, 188, 104, "SA 어드미션", [("투사 볼륨 추가", KR), ("kube-api-access-*", MONO)])
box(456, 100, 164, 104, "kubelet", [("요청 TTL 80%(48분)", KR), ("또는 24h 갱신", KR)])
box(736, 100, 164, 104, "TokenRequest API", [("kube-apiserver", MONO), ("단기 JWT 서명", KR)])

d.arrow([(164, 152), (206, 152)], MUTED, "ar", 1.5)
d.t(186, 140, "1", 13, MUTED, MONO, "middle", 600)
d.arrow([(396, 152), (454, 152)], MUTED, "ar", 1.5)
d.t(426, 140, "2 배치", 13, MUTED, KR, "middle", 600)

# kubelet ⇄ TokenRequest API (요청 · 발급 · kubelet 재요청 점선)
d.arrow([(620, 120), (734, 120)], MUTED, "ar", 1.5)
d.t(678, 112, "3 토큰 요청", 13, MUTED, KR, "middle", 600)
d.arrow([(736, 156), (622, 156)], MUTED, "ar", 1.5)
d.t(678, 148, "4 발급 응답", 13, MUTED, KR, "middle", 600)
d.arrow([(620, 192), (734, 192)], OK, "ok", 1.5, "5 4")
d.t(678, 184, "kubelet 재요청", 13, OK, KR, "middle", 600)

# 파드 안 점선 구획 (화살표 x=300 을 피하도록 구획 라벨을 왼쪽에 짧게 배치)
d.o.append(f'<rect x="20" y="248" width="880" height="164" rx="8" fill="{PAPER2}55" stroke="{MUTED}" stroke-width="1.0" stroke-dasharray="6 4"/>')
d.t(36, 270, "파드 안", 13, MUTED, KR, "start", 600)

# 투사 볼륨 출처
box(36, 284, 324, 116, "투사 볼륨 출처",
    [("serviceAccountToken → token", MONO),
     ("kube-root-ca.crt → ca.crt", MONO),
     ("downwardAPI → namespace", MONO)])
d.arrow([(300, 204), (300, 282)], MUTED, "ar", 1.5)
d.t(288, 228, "볼륨 정의", 13, MUTED, KR, "end", 600)
d.t(316, 228, "해제 시 주입 차단", 13, WARN, KR, "start", 600)

# 마운트 디렉터리(세 파일)와 token 중첩 JWT 클레임 (focal 1곳)
d.tone(420, 284, 464, 116, ACC, 8, "12", 1.4)
d.t(652, 308, "/var/run/secrets/kubernetes.io/serviceaccount/", 12, ACC, MONO, "middle", 600)
d.t(652, 332, "ca.crt · namespace · token", 12, INK, MONO, "middle", 600)
d.t(652, 356, "token exp: 최대 1년 연장 · aud: API 서버", 13, INK, KR, "middle")
d.t(652, 380, "중첩 kubernetes.io.pod: name · uid", 13, MUTED, KR, "middle")

# kubelet → 디렉터리 기록 + 볼륨 출처 투사 연결 점선
d.arrow([(536, 204), (536, 282)], ACC, "acc", 1.6)
d.t(552, 228, "5 파일 기록", 13, ACC, KR, "start", 600)
d.arrow([(360, 340), (418, 340)], MUTED, "ar", 1.4, "4 4")
d.t(390, 328, "투사", 13, MUTED, KR, "middle")

# 이 길이 없는 두 경우
d.line(12, 436, 908, 436, RULE, 0.8)

d.t(20, 460, "automountServiceAccountToken: false", 13, WARN, MONO, "start", 600)
box(20, 476, 404, 80, "자동 마운트 해제 · SA 어드미션 차단", [("투사 볼륨·token·ca.crt 미생성", KR)], WARN, WARN)

d.t(460, 460, "파드 밖 · kubectl create token", 13, INFO, KR, "start", 600)
box(460, 476, 128, 80, "사람 · 도구", [], INFO)
box(708, 476, 192, 80, "토큰 문자열", [("만료 있음 · 기본 미결합", KR)], INFO)
d.arrow([(588, 516), (706, 516)], INFO, "info", 1.6)
d.t(648, 504, "TokenRequest", 12, INFO, MONO, "middle", 600)

d.legend(584, [("파드 안 디렉터리·토큰", ACC), ("kubelet 재요청", OK), ("자동 마운트 차단", WARN), ("파드 밖 발급", INFO)])
d.save("03-02.sa-token-mount.svg")
