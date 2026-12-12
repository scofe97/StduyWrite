# 타입 스펙: type-dp-security-matrix
# 4절 렌더링 결과 사전 검증 — 클라이언트 렌더 vs 서버 렌더 검증 범위 비교
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, PAPER, PAPER2, KR, MONO

# Parametric matrix geometry (§2 adapted to 2 mode columns × 5 verification checks)
LEFT_PAD = 24
COMP_W = 240
COMP_GAP = 16
ROLE_W = 280
ROLE_GAP = 16
RIGHT_PAD = 24

W = LEFT_PAD + COMP_W + COMP_GAP + 2 * ROLE_W + ROLE_GAP + RIGHT_PAD  # 880
HEADER_Y = 92
HEADER_H = 52
ROW_Y0 = 156
ROW_H = 48
ROW_STRIDE = 52

ROWS = [
    (
        "API 서버 접속", "KUBECONFIG",
        ("미접속", "/nonexistent 통과", INFO, False),
        ("접속", "kube-apiserver 질의", INFO, False),
    ),
    (
        "lookup 조회", "hl-valr-existing-cm",
        ("빈 결과", 'clusterConnected: "false"', WARN, False),
        ("실제 조회", 'clusterConnected: "true"', OK, False),
    ),
    (
        ".Capabilities", "KubeVersion",
        ("v1.35.0", "내장 기본값", INFO, False),
        ("v1.35.0", "출처 구분 불가", INFO, False),
    ),
    (
        "미지원 API 버전", "policy/v1beta1 PDB",
        ("통과 (미검출)", "pending-install", WARN, False),
        ("차단 (검출)", "no matches for kind", OK, False),
    ),
    (
        "필드·범위 오류", "port: 99999 · protcol",
        ("통과 (미검출)", "template 렌더 통과", WARN, False),
        ("통과 (서버도 놓침)", "pending-install · lint 도 통과", ACC, True),
    ),
]

ROWS_BOTTOM = ROW_Y0 + (len(ROWS) - 1) * ROW_STRIDE + ROW_H  # 412
LEG_Y = ROWS_BOTTOM + 16                                      # 428
H = LEG_Y + 48                                                # 476

d = D(W, H, "HELM · CLIENT VS SERVER RENDER",
      "클라이언트·서버 렌더 검증 범위 비교",
      "클라이언트 렌더와 서버 렌더의 API 서버 접속 여부, lookup, API 버전 및 필드 오류 검출 비교",
      lead="서버 모드만 API 서버에 접속 · 미지원 kind·API 버전은 막고 내부 필드 오류는 통과")

COMP_X = LEFT_PAD
COL_X = [
    LEFT_PAD + COMP_W + COMP_GAP,
    LEFT_PAD + COMP_W + COMP_GAP + ROLE_W + ROLE_GAP,
]

# 헤더 행
d.box(COMP_X, HEADER_Y, COMP_W, HEADER_H, PAPER2, RULE, 0.9, 6)
d.t(COMP_X + COMP_W // 2, HEADER_Y + 22, "검증 항목", 13, INK, KR, "middle", 600)
d.t(COMP_X + COMP_W // 2, HEADER_Y + 40, "실습 대상", 13, MUTED, KR, "middle")

ROLES = [
    ("클라이언트 렌더", "helm template · --dry-run=client", RULE, INK),
    ("서버 렌더", "--dry-run=server", INFO, INFO),
]
for j, (rname, rcode, rborder, rcol) in enumerate(ROLES):
    x = COL_X[j]
    d.box(x, HEADER_Y, ROLE_W, HEADER_H, PAPER2, rborder, 1.0, 6)
    d.t(x + ROLE_W // 2, HEADER_Y + 22, rname, 14, rcol, KR, "middle", 600)
    d.t(x + ROLE_W // 2, HEADER_Y + 40, rcode, 11, MUTED, MONO, "middle")

# 데이터 행 (커넥터 없음 — type-dp-security-matrix §3)
for i, (cname, chint, c_client, c_server) in enumerate(ROWS):
    y = ROW_Y0 + i * ROW_STRIDE
    d.box(COMP_X, y, COMP_W, ROW_H, PAPER2, RULE, 0.8, 4)
    is_ascii = all(ord(ch) < 128 for ch in cname)
    d.t(COMP_X + 12, y + 20, cname, 13, INK, MONO if is_ascii else KR, "start", 600)
    d.t(COMP_X + 12, y + 38, chint, 11, MUTED, MONO, "start")

    for j, (val, sub, col, focal) in enumerate((c_client, c_server)):
        x = COL_X[j]
        cx = x + ROLE_W // 2
        if focal:
            d.tone(x, y, ROLE_W, ROW_H, ACC, 4, "14", 1.4)
        elif col in (OK, WARN):
            d.tone(x, y, ROLE_W, ROW_H, col, 4, "10", 0.9)
        else:
            d.box(x, y, ROLE_W, ROW_H, PAPER, RULE, 0.8, 4)

        val_ascii = all(ord(ch) < 128 for ch in val)
        sub_kr = any("가" <= ch <= "힣" for ch in sub)
        d.t(cx, y + 20, val, 13, col if focal or col != INFO else INK, MONO if val_ascii else KR, "middle", 600)
        d.t(cx, y + 38, sub, 13 if sub_kr else 11, ACC if focal else MUTED, KR if sub_kr else MONO, "middle")

# 범례
d.legend(LEG_Y, [
    ("검출·조회 성공", OK),
    ("미검출·빈 값 통과", WARN),
    ("접속·버전 정보", INFO),
    ("서버 미검증 한계", ACC),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "01-02.Helm values와 렌더 검증.render-client-server.svg")
d.save(out_path)
print("ok gen-01-02.render-client-server")
