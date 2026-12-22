# 타입 스펙: type-dp-security-matrix
# 04-03 §4 GitLab 이관 4방식과 6개 데이터·제약 축의 보존 범위 비교 행렬
"""04-03 GitLab 이관 방식별 보존 범위·제약 비교 행렬 — 도식 생성기.

실행: cd write/07_devops/docs/gitlab/_assets && python3 -B _gen/gen-04-03.transfer-scope-matrix.py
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

# 스펙 §2 공식 기반 좌표 산출 (4열 × 6행, 한글 12.5~13px 가독성 확보)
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
    ("백업 · 복원", "gitlab-backup"),
    ("Direct Transfer", "API 스트리밍"),
    ("Export / Import", ".tar.gz 파일"),
    ("git push --mirror", "순수 Git 전송"),
]

COMPONENTS = [
    ("Git 저장소", "코드·태그"),
    ("이슈 · MR · 댓글", "협업 이력"),
    ("CI 변수 · 시크릿", "암호화 값"),
    ("레지스트리", "이미지·패키지"),
    ("사용자 · 권한", "계정·매핑"),
    ("버전 일치 제약", "원본→대상"),
]

# (row, col) -> (value, state, sub_or_None, focal)
CELLS = {
    # Row 0: Git 저장소
    (0, 0): ("전체 보존", "ok", None, False),
    (0, 1): ("전체 보존", "ok", None, False),
    (0, 2): ("전체 보존", "ok", None, False),
    (0, 3): ("전체 보존", "ok", None, False),
    # Row 1: 이슈 · MR · 댓글
    (1, 0): ("전체 보존", "ok", None, False),
    (1, 1): ("대부분 보존", "ok", None, False),
    (1, 2): ("최신 diff만", "warn", None, False),
    (1, 3): ("누락", "bad", None, False),
    # Row 2: CI 변수 · 시크릿 (단일 focal 셀)
    (2, 0): ("키 동반 보존", "focal", "secrets.json 필수", True),
    (2, 1): ("제외", "bad", None, False),
    (2, 2): ("제외", "bad", None, False),
    (2, 3): ("제외", "bad", None, False),
    # Row 3: Container / Package Registry
    (3, 0): ("로컬만 포함", "warn", None, False),
    (3, 1): ("제외", "bad", None, False),
    (3, 2): ("제외", "bad", None, False),
    (3, 3): ("제외", "bad", None, False),
    # Row 4: 사용자 · 전역 권한
    (4, 0): ("전체 보존", "ok", None, False),
    (4, 1): ("임시 사용자", "warn", None, False),
    (4, 2): ("관리자 Import", "warn", None, False),
    (4, 3): ("미포함", "bad", None, False),
    # Row 5: 버전 일치 제약
    (5, 0): ("동일 필수", "bad", None, False),
    (5, 1): ("2마이너 이내", "warn", None, False),
    (5, 2): ("2마이너 이내", "warn", None, False),
    (5, 3): ("제약 없음", "ok", None, False),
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
    "GITLAB · MIGRATION SCOPE & CONSTRAINT MATRIX",
    "GitLab 이관 4방식별 보존 범위와 버전 제약 비교",
    "백업·복원, Direct Transfer, Export/Import, git push --mirror 4방식과 Git 저장소, 이슈·MR·댓글, CI 변수·시크릿, 레지스트리, 사용자·권한, 버전 일치 제약 6개 축을 대조한 행렬",
    lead="암호화 CI 변수·시크릿과 사용자 권한까지 살리는 방식은 키를 동반한 백업·복원뿐입니다",
)

# 1. 헤더 행
d.box(COMP_COL_X, HEADER_Y, COMP_COL_W, HEADER_H, PAPER2, RULE, 0.9, 6)
d.t(COMP_COL_X + COMP_COL_W // 2, HEADER_Y + 23, "데이터 · 제약 축", 13, INK, KR, "middle", 600)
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
    # 좌측 축 라벨 셀
    d.box(COMP_COL_X, ry, COMP_COL_W, ROW_H, PAPER2, RULE, 0.9, 4)
    d.t(COMP_COL_X + 12, ry + 26, cname, 13, INK, KR, "start", 600)
    d.t(COMP_COL_X + COMP_COL_W - 10, ry + 26, chint, 12, MUTED, KR, "end", 400)

    # 교차 값 셀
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
        ("보존 · 제약 없음", OK),
        ("조건부 · 부분 제한", WARN),
        ("제외 · 엄격 제약", BAD),
        ("핵심 조건 (키 필수)", ACC),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "04-03.transfer-scope-matrix.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
