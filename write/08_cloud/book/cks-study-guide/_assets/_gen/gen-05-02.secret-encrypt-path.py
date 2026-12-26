# 05-02 §1 — Secret 은 API 서버가 첫 provider 로 암호화해 etcd 에 쓰고, 읽을 때 접두어가 가리키는 키로 복호화한다.
# 본문 근거: 이 노트 ## 1. 「etcd 암호화로 Secret 지키기」.
# 검증 근거: kind v1.35.0 에서 aescbc EncryptionConfiguration 을 kube-apiserver 정적 파드에 연결하고,
#            etcdctl 로 새 Secret 의 값이 k8s:enc:aescbc:v1:key1: 접두어로 시작하는 암호문임을 확인.
#            기존 Secret 은 kubectl replace 뒤에 같은 접두어로 바뀌는 것을 확인.
# 공식 근거: kubernetes.io 「Encrypting Confidential Data at Rest」.
# 타입 스펙: type-swimlane — 쓰기·읽기·etcd 직접 읽기 세 레인이 같은 열 격자 위에서 오간다.
import sys; sys.path.insert(0, ".")
from dd import D, esc, ACC, MUTED, SOFT, INK, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO


class D12(D):
    """공용 dd.py 수정 없이 폭 880 에서 lead·legend 한글을 12px 이상으로 유지한다."""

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
            x += int(w) + 40


W, H = 880, 660
d = D12(W, H, "CKS STUDY GUIDE · 05-02 §1",
        "Secret 이 etcd 에 쓰이고 읽히는 길",
        "kubectl 이 보낸 Secret 을 kube-apiserver 내부에서 EncryptionConfiguration 의 첫 provider 로 암호화해 etcd 에 쓰고, "
        "읽기 요청 뒤 etcd 에서 꺼낸 암호문을 kube-apiserver 내부에서 접두어 키로 복호화하는 흐름과, "
        "etcdctl 로 직접 읽으면 복호화 없이 접두어와 암호문만 보이는 흐름을 세 레인으로 그린 도식이다.",
        "API 서버가 쓰기·읽기 시 암호화·복호화를 맡고, etcdctl 은 복호화 없이 원본 바이트만 읽습니다")

BW, BH, PITCH, X0 = 176, 72, 216, 24
LANE_X, LANE_W = 12, 856
W_Y, W_H = 96, 156
R_Y, R_H = 268, 192
E_Y, E_H = 476, 120


def col(i):
    return X0 + i * PITCH


def lane(y, h, name, c=SOFT):
    d.o.append(f'<rect x="{LANE_X}" y="{y}" width="{LANE_W}" height="{h}" rx="8" fill="{c}0A" stroke="{c}" stroke-width="0.9"/>')
    d.t(LANE_X + 12, y + 22, name, 12, MUTED, KR, "start", 600)


def apiserver_group(by):
    gx = col(1) - 12
    gy = by - 30
    gw = PITCH + BW + 24
    gh = BH + 40
    d.o.append(f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="6" fill="none" stroke="{MUTED}" stroke-width="1.0" stroke-dasharray="5 4"/>')
    d.t(gx + 10, gy + 18, "kube-apiserver 내부", 12, MUTED, KR, "start", 600)


def box(i, by, title, sub, c, mono=True):
    x = col(i)
    d.tone(x, by, BW, BH, c, 6, "14", 1.4 if c == ACC else 1.1)
    d.t(x + BW / 2, by + 28, title, 13, INK, KR, "middle", 600)
    d.t(x + BW / 2, by + 54, sub, 11 if mono else 12, MUTED, MONO if mono else KR)


def right(i, by, step):
    my = by + BH / 2
    x1, x2 = col(i) + BW + 2, col(i + 1) - 2
    d.path(f"M {x1} {my} L {x2} {my}", MUTED, 1.4, m="ar")
    d.t((x1 + x2) / 2, my - 10, str(step), 12, INK, MONO, "middle", 600)


def left(i, by, step):
    my = by + BH / 2
    x1, x2 = col(i + 1) - 2, col(i) + BW + 2
    d.path(f"M {x1} {my} L {x2} {my}", MUTED, 1.4, m="ar")
    d.t((x1 + x2) / 2, my - 10, str(step), 12, INK, MONO, "middle", 600)


# 1. 쓰기 경로
lane(W_Y, W_H, "쓰기 경로 · 시작: kubectl create secret")
W_BY = W_Y + 62
apiserver_group(W_BY)
box(0, W_BY, "kubectl", "create secret", INFO)
box(1, W_BY, "설정 로드", "EncryptionConfiguration", SOFT)
box(2, W_BY, "첫 provider 암호화", "aescbc · key1", ACC)
box(3, W_BY, "etcd", "k8s:enc:aescbc:v1:key1:", SOFT)
right(0, W_BY, 1)
right(1, W_BY, 2)
right(2, W_BY, 3)

# 2. 읽기 경로 (상단 요청 화살표 + 하단 역순 복호화 반환)
lane(R_Y, R_H, "읽기 경로 · 시작: kubectl get secret")
R_BY = R_Y + 102
apiserver_group(R_BY)
box(0, R_BY, "kubectl", "평문 Secret 수신", INFO, False)
box(1, R_BY, "응답 반환", "평문 Secret 조립", SOFT, False)
box(2, R_BY, "접두어 키로 복호화", "aescbc · key1", OK)
box(3, R_BY, "etcd", "접두어 + 암호문", SOFT, False)

# 상단 읽기 요청 경로 (4)
REQ_Y = R_Y + 56
cx0, cx3 = col(0) + BW / 2, col(3) + BW / 2
d.path(f"M {cx0} {R_BY - 2} L {cx0} {REQ_Y} L {cx3} {REQ_Y} L {cx3} {R_BY - 4}", INFO, 1.4, m="info")
d.t((cx0 + cx3) / 2, REQ_Y - 10, "4 읽기 요청 · kubectl → API → etcd", 12, INFO, KR, "middle", 600)

left(2, R_BY, 5)
left(1, R_BY, 6)
left(0, R_BY, 7)

# 3. 직접 조회 경로
lane(E_Y, E_H, "직접 조회 · 시작: etcdctl get (암호화 적용 후)", WARN)
E_BY = E_Y + 36
box(2, E_BY, "etcdctl get", "--cacert --cert --key", WARN)
box(3, E_BY, "접두어 + 암호문", "etcdctl 은 복호화 안 함", SOFT, False)
right(2, E_BY, 8)

d.legend(612, [("명령 요청", INFO), ("API·저장소", SOFT), ("쓰기 암호화", ACC), ("읽기 복호화", OK), ("etcd 직접 조회", WARN)])
d.save("05-02.secret-encrypt-path.svg")
