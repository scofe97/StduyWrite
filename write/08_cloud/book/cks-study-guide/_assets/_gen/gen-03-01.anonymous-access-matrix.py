# 03-01 §1 — 익명 접근 설정 3안(기본 · --anonymous-auth=false · AuthenticationConfiguration)에 따른 경로 4종의 HTTP 응답 격자.
# 본문 근거: 이 노트 §1 「익명 접근 끄기와 좁히기」.
# 공식 근거: kubernetes.io/docs/reference/access-authn-authz/authentication/#anonymous-authenticator-configuration,
#            kubernetes.io/docs/reference/access-authn-authz/rbac/#discovery-roles,
#            kubernetes.io/docs/reference/setup-tools/kubeadm/kubeadm-join/#turning-off-public-access-to-the-cluster-info-configmap.
# 타입 스펙: type-dp-security-matrix — 설정 3안(열) × 요청 경로 4종(행)의 허용·차단·장애 결과를 교차 비교한다.
# 축약: 스펙의 10~11px 라벨은 스타일 계약의 한글 13px 이상(1.3% 비율)에 맞춰 키우고 행 높이를 56 으로 잡았다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO

LEFT, COMP_W, GAP = 12, 208, 16
ROLE_W, ROLE_GAP = 216, 16
HEAD_Y, HEAD_H = 100, 60
ROW_Y0, ROW_H, STRIDE = 176, 56, 68

cols = [
    ("기본 설정", KR, "--anonymous-auth=true", MONO),
    ("--anonymous-auth=false", MONO, "익명 인증 전면 끄기", KR),
    ("anonymous.conditions", MONO, "지정 경로만 익명 허용", KR),
]
rows = [
    ("/livez · /readyz", "정적 파드 probe"),
    ("/version", "클러스터 버전"),
    ("cluster-info", "kubeadm join CA"),
    ("pods (default)", "워크로드 목록"),
]

# (행, 열) -> (상태 코드, 보조 라벨, 색, focal 여부)
cells = {
    (0, 0): ("200 OK", "probe 정상", INFO, False),
    (0, 1): ("401 Unauthorized", "probe 실패·재시작", BAD, False),
    (0, 2): ("200 OK", "조건 경로만 허용", ACC, True),

    (1, 0): ("200 OK", "버전 정보 노출", WARN, False),
    (1, 1): ("401 Unauthorized", "인증에서 차단", OK, False),
    (1, 2): ("401 Unauthorized", "인증에서 차단", OK, False),

    (2, 0): ("200 OK", "join 용 공개", WARN, False),
    (2, 1): ("401 Unauthorized", "토큰 join 불가", WARN, False),
    (2, 2): ("401 Unauthorized", "토큰 join 불가", WARN, False),

    (3, 0): ("403 Forbidden", "인가에서 거절", OK, False),
    (3, 1): ("401 Unauthorized", "인증에서 차단", OK, False),
    (3, 2): ("401 Unauthorized", "인증에서 차단", OK, False),
}

n_roles = len(cols)
W = LEFT + COMP_W + GAP + n_roles * ROLE_W + (n_roles - 1) * ROLE_GAP + 48
rows_bottom = ROW_Y0 + (len(rows) - 1) * STRIDE + ROW_H
LEG_Y = rows_bottom + 28
H = LEG_Y + 44

d = D(W, H, "CKS STUDY GUIDE · 03-01 §1",
      "익명 접근 설정별 경로 응답 비교",
      "기본 설정, --anonymous-auth=false, AuthenticationConfiguration 의 anonymous.conditions 세 설정에서 "
      "/livez·/readyz, /version, cluster-info, pods 경로의 익명 요청이 200·401·403 중 무엇으로 응답하는지 비교한 행렬이다.",
      "AuthenticationConfiguration 은 probe 경로만 200 으로 두고 나머지 익명 경로를 401 로 막습니다")


def col_x(j):
    return LEFT + COMP_W + GAP + j * (ROLE_W + ROLE_GAP)


# 헤더
d.box(LEFT, HEAD_Y, COMP_W, HEAD_H, PAPER2, RULE, 0.9)
d.t(LEFT + 16, HEAD_Y + 26, "익명 요청 경로", 14, INK, KR, "start", 600)
d.t(LEFT + 16, HEAD_Y + 46, "자격 증명 없는 GET", 13, MUTED, KR, "start")
for j, (name, nfam, sub, sfam) in enumerate(cols):
    x = col_x(j)
    d.box(x, HEAD_Y, ROLE_W, HEAD_H, PAPER2, RULE, 0.9)
    d.t(x + ROLE_W / 2, HEAD_Y + 26, name, 13, INK, nfam, "middle", 600)
    d.t(x + ROLE_W / 2, HEAD_Y + 46, sub, 13 if sfam == KR else 12, MUTED, sfam)

# 행
for i, (name, sub) in enumerate(rows):
    y = ROW_Y0 + i * STRIDE
    d.box(LEFT, y, COMP_W, ROW_H, PAPER2, RULE, 0.9)
    d.t(LEFT + 16, y + 24, name, 13, INK, MONO, "start", 600)
    d.t(LEFT + 16, y + 44, sub, 13, MUTED, KR, "start")
    for j in range(n_roles):
        x = col_x(j)
        code, note, c, focal = cells[(i, j)]
        d.tone(x, y, ROLE_W, ROW_H, c, 6, "22" if focal else "14", 1.5 if focal else 1.0)
        d.t(x + ROLE_W / 2, y + 24, code, 14, c, MONO, "middle", 600)
        d.t(x + ROLE_W / 2, y + 44, note, 13, MUTED, KR)

d.legend(LEG_Y, [
    ("기본 probe 허용", INFO),
    ("의도한 차단", OK),
    ("노출·join 주의", WARN),
    ("probe 장애", BAD),
    ("probe 만 허용", ACC),
])
d.save("03-01.anonymous-access-matrix.svg")
