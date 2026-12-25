# 타입 스펙: type-dp-security-matrix
# 07-06 §3 Jenkins 이관 4방식과 6개 보존·제약 축의 범위 비교 행렬
"""07-06 Jenkins 이관 방식별 보존 범위·제약 비교 행렬 — 도식 생성기.

실행: cd write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-06.transfer-scope-matrix.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import (  # noqa: E402
    D,
    PAPER2,
    INK,
    MUTED,
    RULE,
    ACC,
    OK,
    WARN,
    BAD,
    KR,
    MONO,
)

# 스펙 §2 공식 기반 좌표 산출 (4열 × 6행, 한글 12~13px 가독성 확보)
LEFT_PAD = 12
RIGHT_PAD = 48
COMP_COL_W = 208
COMP_ROLE_GAP = 12
ROLE_COL_W = 148
ROLE_COL_GAP = 16
HEADER_H = 52
ROW_H = 44
ROW_STRIDE = 48

ROLES = [
    ("JENKINS_HOME", "통복사 · rsync"),
    ("JCasC + Git", "클린 재구축"),
    ("Jenkins CLI", "get/create-job"),
    ("Job Import", "원격 XML 가져오기"),
]

COMPONENTS = [
    ("전역 설정", "config.xml"),
    ("자격증명·키", "secrets/"),
    ("Job 정의", "jobs/*/config"),
    ("빌드 이력", "builds/archive"),
    ("플러그인 일치", "OldData"),
    ("다운타임·위험", "컷오버"),
]

# (row, col) -> (value, state, sub_or_None, focal)
CELLS = {
    # Row 0: 전역 설정
    (0, 0): ("전체 보존", "ok", None, False),
    (0, 1): ("YAML 선언", "ok", None, False),
    (0, 2): ("제외", "bad", None, False),
    (0, 3): ("제외", "bad", None, False),
    # Row 1: 자격증명·키 (단일 focal 셀)
    (1, 0): ("키 동반 복호화", "focal", "master.key 필수", True),
    (1, 1): ("외부 시크릿 주입", "warn", None, False),
    (1, 2): ("제외 (ID만)", "bad", None, False),
    (1, 3): ("제외 (ID만)", "bad", None, False),
    # Row 2: Job 정의
    (2, 0): ("전체 보존", "ok", None, False),
    (2, 1): ("Seed·SCM 생성", "warn", None, False),
    (2, 2): ("선택 XML 복사", "ok", None, False),
    (2, 3): ("선택 XML 복사", "ok", None, False),
    # Row 3: 빌드 이력·아티팩트
    (3, 0): ("전체 보존", "ok", None, False),
    (3, 1): ("미이전", "bad", None, False),
    (3, 2): ("미이전", "bad", None, False),
    (3, 3): ("미이전", "bad", None, False),
    # Row 4: 플러그인 일치
    (4, 0): ("동일 버전 필수", "bad", None, False),
    (4, 1): ("선언 세트 고정", "ok", None, False),
    (4, 2): ("OldData 주의", "warn", None, False),
    (4, 3): ("자동설치·주의", "warn", None, False),
    # Row 5: 다운타임·충돌 위험
    (5, 0): ("quietDown 필수", "warn", None, False),
    (5, 1): ("병행 구축 가능", "ok", None, False),
    (5, 2): ("재스캔 폭주 주의", "warn", None, False),
    (5, 3): ("재스캔 폭주 주의", "warn", None, False),
}

N_ROLES = len(ROLES)
N_COMP = len(COMPONENTS)

W = LEFT_PAD + COMP_COL_W + COMP_ROLE_GAP + N_ROLES * ROLE_COL_W + (N_ROLES - 1) * ROLE_COL_GAP + RIGHT_PAD  # 920
HEADER_Y = 96
ROW_Y0 = HEADER_Y + HEADER_H + 16  # 164
ROWS_BOT = ROW_Y0 + (N_COMP - 1) * ROW_STRIDE + ROW_H  # 448
LEG_Y = ROWS_BOT + 24  # 472
H = LEG_Y + 48  # 520

COMP_COL_X = LEFT_PAD


def role_x(j):
    return LEFT_PAD + COMP_COL_W + COMP_ROLE_GAP + j * (ROLE_COL_W + ROLE_COL_GAP)


def role_cx(j):
    return role_x(j) + ROLE_COL_W // 2


def row_y(k):
    return ROW_Y0 + k * ROW_STRIDE


STATE_COL = {
    "ok": OK,
    "warn": WARN,
    "bad": BAD,
    "focal": ACC,
}

d = D(
    W,
    H,
    "JENKINS · MIGRATION SCOPE & CONSTRAINT MATRIX",
    "Jenkins 이관 4방식별 보존 범위와 제약 비교 행렬",
    "JENKINS_HOME 통복사, JCasC+Git 클린 재구축, Jenkins CLI get-job/create-job, Job Import 4방식과 전역 설정, 자격증명·secrets/, Job 정의, 빌드 이력·아티팩트, 플러그인 일치, 다운타임·충돌 위험 6개 축을 대조한 행렬",
    lead="기존 암호화 자격증명과 빌드 이력까지 그대로 옮기는 방식은 secrets/ 키를 동반한 JENKINS_HOME 통복사뿐입니다",
)

# 1. 헤더 행
d.box(COMP_COL_X, HEADER_Y, COMP_COL_W, HEADER_H, PAPER2, RULE, 0.9, 6)
d.t(COMP_COL_X + COMP_COL_W // 2, HEADER_Y + 23, "보존 · 제약 축", 13, INK, KR, "middle", 600)
d.t(COMP_COL_X + COMP_COL_W // 2, HEADER_Y + 41, "이관 방식 대조", 12, MUTED, KR, "middle", 400)

for j, (rname, rcode) in enumerate(ROLES):
    rx = role_x(j)
    rcx = role_cx(j)
    d.box(rx, HEADER_Y, ROLE_COL_W, HEADER_H, PAPER2, RULE, 1.0, 6)
    is_kr_name = any("가" <= ch <= "힣" for ch in rname)
    is_kr_code = any("가" <= ch <= "힣" for ch in rcode)
    d.t(rcx, HEADER_Y + 23, rname, 13 if is_kr_name else 12, INK, KR if is_kr_name else MONO, "middle", 600)
    d.t(rcx, HEADER_Y + 41, rcode, 12 if is_kr_code else 11, MUTED, KR if is_kr_code else MONO, "middle", 400)

# 2. 데이터 행 (커넥터 없음)
for k, (cname, chint) in enumerate(COMPONENTS):
    ry = row_y(k)
    d.box(COMP_COL_X, ry, COMP_COL_W, ROW_H, PAPER2, RULE, 0.9, 4)
    d.t(COMP_COL_X + 12, ry + 26, cname, 13, INK, KR, "start", 600)
    is_kr_hint = any("가" <= ch <= "힣" for ch in chint)
    d.t(COMP_COL_X + COMP_COL_W - 10, ry + 26, chint, 12 if is_kr_hint else 11, MUTED, KR if is_kr_hint else MONO, "end", 400)

    for j in range(N_ROLES):
        val, st, sub, focal = CELLS[(k, j)]
        rx = role_x(j)
        rcx = role_cx(j)
        col = STATE_COL[st]
        if focal:
            d.tone(rx, ry, ROLE_COL_W, ROW_H, ACC, 4, "1C", 1.5)
            d.t(rcx, ry + 19, val, 13, ACC, KR, "middle", 600)
            d.t(rcx, ry + 36, sub, 12, ACC, KR, "middle", 400)
        else:
            op = "12" if st != "bad" else "10"
            d.tone(rx, ry, ROLE_COL_W, ROW_H, col, 4, op, 1.0)
            d.t(rcx, ry + 27, val, 13, col, KR, "middle", 600)

# 3. 범례
d.legend(
    LEG_Y,
    [
        ("보존 · 병행 가능", OK),
        ("조건부 · 주의 필요", WARN),
        ("제외 · 엄격 제약", BAD),
        ("핵심 조건 (키 필수)", ACC),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-06.transfer-scope-matrix.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
