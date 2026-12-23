# 02-02 §1 — metadata-egress 정책 하나를 적용했을 때 조건 5종 × 목적지 4종별 실제 통신 결과 격자.
# 근거 문장: Kubernetes Network Policies(CNI 컨트롤러 필수·hostNetwork 미정의·egress 합집합),
#           Cilium Layer 3 / Kubernetes Policy(ipBlock 은 기본으로 파드·노드 IP 미매칭),
#           AWS IMDS 옵션 문서(IPv6 엔드포인트 [fd00:ec2::254] · IPv4 전용 규칙 시 IPv6 미허용).
# 타입 스펙: type-dp-security-matrix — 조건 5종 × 목적지 4종의 통과·누수·오차단 조합을 공식 §2 격자로 대조한다.
# 축약: 스펙의 10~11px 라벨은 스타일 계약의 한글 12px 이상 규칙에 맞춰 키우고 행 높이를 52 로 늘렸다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, BAD, MUTED, INK, PAPER2, RULE, KR, MONO

# §2 Layout formulas (n_roles=4 → W=920)
LEFT, COMP_W, GAP = 12, 208, 12
ROLE_W, ROLE_GAP = 148, 16
HEAD_Y, HEAD_H = 96, 56
ROW_Y0, ROW_H, STRIDE = 168, 52, 60

cols = [
    ("외부 대상", "IPv4 · IPv6"),
    ("메타데이터", "169.254.169.254"),
    ("DNS · 파드", "클러스터 내부"),
    ("API 서버", "노드 IP 경로"),
]

rows = [
    ("CNI 정책 미지원", "구현 컨트롤러 없음"),
    ("hostNetwork 파드", "노드 IP 로 취급"),
    ("타 정책이 허용", "허용 규칙 합집합"),
    ("Cilium 기본 ipBlock", "내부 IP 미매칭"),
    ("듀얼스택 IPv6", "IPv4 규칙만 존재"),
]

# (행, 열) → (결과, 부연, 상태: neutral | ok | warn | bad | focal)
cells = {
    (0, 0): ("허용", "정책 무효", "neutral"),
    (0, 1): ("허용 (누수)", "정책 무효", "bad"),
    (0, 2): ("허용", "정책 무효", "neutral"),
    (0, 3): ("허용", "정책 무효", "neutral"),

    (1, 0): ("허용", "매칭 제외 흔함", "neutral"),
    (1, 1): ("허용 (누수)", "매칭 제외 흔함", "bad"),
    (1, 2): ("허용", "매칭 제외 흔함", "neutral"),
    (1, 3): ("허용", "매칭 제외 흔함", "neutral"),

    (2, 0): ("허용", "합집합 유지", "neutral"),
    (2, 1): ("허용 (누수)", "타 정책 개방", "bad"),
    (2, 2): ("허용", "타 정책 의존", "neutral"),
    (2, 3): ("허용", "타 정책 의존", "neutral"),

    (3, 0): ("허용", "외부 CIDR 일치", "neutral"),
    (3, 1): ("차단", "except 일치", "ok"),
    (3, 2): ("차단 (주의)", "내부 IP 제외", "focal"),
    (3, 3): ("차단 (주의)", "노드 IP 제외", "warn"),

    (4, 0): ("IPv6 차단", "IPv4 만 허용", "warn"),
    (4, 1): ("차단", "IPv4·IPv6 차단", "ok"),
    (4, 2): ("IPv6 차단", "IPv6 규칙 없음", "warn"),
    (4, 3): ("IPv6 차단", "IPv6 규칙 없음", "warn"),
}

n_roles = len(cols)
W = LEFT + COMP_W + GAP + n_roles * ROLE_W + (n_roles - 1) * ROLE_GAP + 48
rows_bottom = ROW_Y0 + (len(rows) - 1) * STRIDE + ROW_H
LEG_Y = rows_bottom + 24
H = LEG_Y + 44

d = D(W, H, "CKS STUDY GUIDE · 02-02 §1",
      "egress 정책이 덜 막거나 더 막는 5가지 조건",
      "metadata-egress 정책 적용 시 CNI 미지원, hostNetwork, 타 정책 합집합, Cilium 기본 ipBlock, "
      "듀얼스택 IPv6 다섯 조건이 외부 대상, 메타데이터, DNS·파드, API 서버에 내는 결과를 비교한 행렬이다.",
      "조건에 따라 메타데이터가 새거나(덜 막힘) DNS·API 서버·IPv6 가 끊깁니다(더 막힘)")


def col_x(j):
    return LEFT + COMP_W + GAP + j * (ROLE_W + ROLE_GAP)


def _kr(txt):
    return KR if any("가" <= c <= "힣" for c in str(txt)) else MONO


# 헤더 행
d.box(LEFT, HEAD_Y, COMP_W, HEAD_H, PAPER2, RULE, 0.9)
d.t(LEFT + 14, HEAD_Y + 24, "예외 조건", 13, INK, KR, "start", 600)
d.t(LEFT + 14, HEAD_Y + 44, "정책 평가 전제", 12, MUTED, KR, "start")

for j, (name, sub) in enumerate(cols):
    x = col_x(j)
    d.box(x, HEAD_Y, ROLE_W, HEAD_H, PAPER2, RULE, 0.9)
    d.t(x + ROLE_W / 2, HEAD_Y + 24, name, 13, INK, _kr(name), "middle", 600)
    d.t(x + ROLE_W / 2, HEAD_Y + 44, sub, 12, MUTED, _kr(sub))

# 데이터 행
TONE = {"ok": OK, "warn": WARN, "bad": BAD, "focal": ACC}

for i, (name, sub) in enumerate(rows):
    y = ROW_Y0 + i * STRIDE
    d.box(LEFT, y, COMP_W, ROW_H, PAPER2, RULE, 0.9)
    d.t(LEFT + 14, y + 22, name, 13, INK, _kr(name), "start", 600)
    d.t(LEFT + 14, y + 42, sub, 12, MUTED, _kr(sub), "start")
    for j in range(n_roles):
        x = col_x(j)
        verdict, note, kind = cells[(i, j)]
        if kind == "neutral":
            d.box(x, y, ROLE_W, ROW_H, PAPER2, RULE, 0.9, r=4)
            d.t(x + ROLE_W / 2, y + 22, verdict, 13, INK, _kr(verdict), "middle", 600)
            d.t(x + ROLE_W / 2, y + 42, note, 12, MUTED, _kr(note))
        else:
            c = TONE[kind]
            op = "24" if kind == "focal" else "18"
            sw = 1.4 if kind == "focal" else 1.0
            d.tone(x, y, ROLE_W, ROW_H, c, 4, op, sw)
            d.t(x + ROLE_W / 2, y + 22, verdict, 13, c, _kr(verdict), "middle", 600)
            d.t(x + ROLE_W / 2, y + 42, note, 12, MUTED, _kr(note))

d.legend(LEG_Y, [
    ("의도 차단", OK),
    ("덜 막힘 (누수)", BAD),
    ("더 막힘 (오차단)", WARN),
    ("핵심 함정 (Cilium)", ACC),
])
d.save("02-02.egress-exceptions-matrix.svg")
