# 타입 스펙: type-process
# 04-01 §2 필수 정지점 체인(17.8.5 -> 19.8.z)과 정지점별 4단계 통과 게이트
"""04-01 다단계 업그레이드 정지점 체인과 단계별 게이트 — 도식 생성기.

실행: cd write/07_devops/docs/gitlab/_assets && python3 -B _gen/gen-04-01.upgrade-stops.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import (  # noqa: E402
    D,
    PAPER,
    PAPER2,
    INK,
    MUTED,
    RULE,
    ACC,
    OK,
    WARN,
    BAD,
    INFO,
    KR,
    MONO,
)

W = 960

# 상단 존: 공식 Upgrade Path 필수 정지점 체인 (2행 × 5열, 모든 좌표 4의 배수)
Z1_X, Z1_Y, Z1_W, Z1_H = 24, 108, 912, 224
COL5_X = [48, 228, 408, 588, 768]  # stride=180, w=144, gap=36
BOX5_W, BOX5_H = 144, 60
R1_Y = 144
R2_Y = 248

# 하단 존: 각 정지점에서 반복하는 4단계 검증 게이트 (4열 + 하단 분기 결과)
Z2_X, Z2_Y, Z2_W, Z2_H = 24, 368, 912, 240
COL4_X = [48, 272, 496, 720]  # stride=224, w=192, gap=32
BOX4_W, BOX4_H = 192, 80
S_Y = 408
OUT_Y = 532
OUT_H = 52

LEG_Y = 636
H = LEG_Y + 48  # 684 (하단 여유 24px >= 16px)


def is_kr(s):
    return any("가" <= ch <= "힣" for ch in s)


def draw_stop(d, x, y, ver, sub, color):
    d.o.append(f'<rect x="{x}" y="{y}" width="{BOX5_W}" height="{BOX5_H}" rx="6" fill="{PAPER}"/>')
    d.tone(x, y, BOX5_W, BOX5_H, color, 6, "14", 1.2)
    cx = x + BOX5_W // 2
    t_col = color if color in (WARN, OK) else INK
    d.t(cx, y + 25, ver, 14, t_col, MONO, "middle", 600)
    d.t(cx, y + 46, sub, 13, MUTED, KR if is_kr(sub) else MONO, "middle", 400)


def draw_gate(d, x, y, title, cmd, sub, color, focal=False):
    d.o.append(f'<rect x="{x}" y="{y}" width="{BOX4_W}" height="{BOX4_H}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, BOX4_W, BOX4_H, ACC, 6, "1C", 1.5)
    else:
        d.tone(x, y, BOX4_W, BOX4_H, color, 6, "12", 1.1)
    cx = x + BOX4_W // 2
    t_col = ACC if focal else (WARN if color == WARN else INK)
    d.t(cx, y + 25, title, 13, t_col, KR, "middle", 600)
    d.t(cx, y + 47, cmd, 11.5, INK if focal else MUTED, MONO, "middle", 500 if focal else 400)
    sub_sz = 13 if is_kr(sub) else 11.5
    d.t(cx, y + 68, sub, sub_sz, ACC if focal else MUTED, KR if is_kr(sub) else MONO, "middle", 400)


d = D(
    W,
    H,
    "GITLAB · UPGRADE PATH STOPS & GATES",
    "다단계 필수 정지점 경로와 단계별 통과 게이트",
    "GitLab 17.8.5 에서 19.8.z 까지 공식 필수 정지점(x.2·x.5·x.8·x.11)을 순서대로 거치며, "
    "정지점마다 패키지 교체, DB 마이그레이션, Batched Background Migrations 완료 확인, "
    "PostgreSQL 자동 업그레이드와 상태 점검을 통과해야 다음 정지점으로 넘어가는 절차",
    lead="필수 정지점마다 1~4 게이트를 통과해야 다음 버전으로 넘어갈 수 있습니다",
)

# 1. 두 영역 존
d.zone(Z1_X, Z1_Y, Z1_W, Z1_H, "시작: 17.8.5 -> 19.8.z 필수 정지점 체인", 13, MUTED)
d.zone(Z2_X, Z2_Y, Z2_W, Z2_H, "정지점 1회마다 반복하는 4단계 게이트", 13, MUTED)

# 2. 상단 체인 연결선 (전부 직각, 짧은 화살표 균일 길이 유지)
r1_mid = R1_Y + BOX5_H // 2
r2_mid = R2_Y + BOX5_H // 2

for i in range(4):
    d.arrow([(COL5_X[i] + BOX5_W, r1_mid), (COL5_X[i + 1] - 2, r1_mid)], INFO, "info", 1.4)

# 1행 끝(18.5.z) -> 행 사이 레일 -> 2행 시작(18.8.z)
mid_rail_y = (R1_Y + BOX5_H + R2_Y) // 2  # 226 -> 4배수 맞추기: 224
mid_rail_y = 224
src_cx = COL5_X[4] + BOX5_W // 2  # 840
dst_cx = COL5_X[0] + BOX5_W // 2  # 120
d.line(src_cx, R1_Y + BOX5_H, src_cx, mid_rail_y, INFO, 1.4)
d.line(src_cx, mid_rail_y, dst_cx, mid_rail_y, INFO, 1.4)
d.arrow([(dst_cx, mid_rail_y), (dst_cx, R2_Y - 2)], INFO, "info", 1.4)

for i in range(4):
    col = OK if i == 3 else INFO
    mk = "ok" if i == 3 else "info"
    d.arrow([(COL5_X[i] + BOX5_W, r2_mid), (COL5_X[i + 1] - 2, r2_mid)], col, mk, 1.4)

# 3. 상단 10개 정지점 카드
row1 = [
    ("17.8.5", "현재 버전", INFO),
    ("17.8.7", "최신 패치", INFO),
    ("17.11.7", "PG 16 자동", WARN),
    ("18.2.z", "PG 16 필수", INFO),
    ("18.5.z", "필수 정지점", INFO),
]
row2 = [
    ("18.8.z", "필수 정지점", INFO),
    ("18.11.z", "PG 17 자동", WARN),
    ("19.2.z", "PG 17 필수", INFO),
    ("19.5.z", "필수 정지점", INFO),
    ("19.8.z", "목표 버전", OK),
]
for i, (ver, sub, col) in enumerate(row1):
    draw_stop(d, COL5_X[i], R1_Y, ver, sub, col)
for i, (ver, sub, col) in enumerate(row2):
    draw_stop(d, COL5_X[i], R2_Y, ver, sub, col)

# 4. 하단 4단계 게이트 연결선 (노드보다 먼저 그려 z-order 유지)
s_mid = S_Y + BOX4_H // 2  # 448
d.arrow([(COL4_X[0] + BOX4_W, s_mid), (COL4_X[1] - 2, s_mid)], INFO, "info", 1.5)
d.arrow([(COL4_X[1] + BOX4_W, s_mid), (COL4_X[2] - 2, s_mid)], ACC, "acc", 1.6)
d.arrow([(COL4_X[2] + BOX4_W, s_mid), (COL4_X[3] - 2, s_mid)], ACC, "acc", 1.6)

# 사전 백업 -> Step 1 진입 전 필수 (점선 화살표)
cx0 = COL4_X[0] + BOX4_W // 2  # 144
d.arrow([(cx0, OUT_Y), (cx0, S_Y + BOX4_H + 2)], INFO, "info", 1.3, dash="4 3")
d.t(cx0 + 12, S_Y + BOX4_H + 26, "진입 전 필수", 13, MUTED, KR, "start", 400)

# Step 3 -> 미완료 차단 (BAD)
cx2 = COL4_X[2] + BOX4_W // 2  # 592
d.arrow([(cx2, S_Y + BOX4_H), (cx2, OUT_Y - 2)], BAD, "bad", 1.5)
d.t(cx2 + 12, S_Y + BOX4_H + 26, "active · failed", 11.5, BAD, MONO, "start", 600)

# Step 4 -> 다음 정지점 통과 (OK)
cx3 = COL4_X[3] + BOX4_W // 2  # 816
d.arrow([(cx3, S_Y + BOX4_H), (cx3, OUT_Y - 2)], OK, "ok", 1.5)
d.t(cx3 + 12, S_Y + BOX4_H + 26, "체크 통과", 13, OK, KR, "start", 600)

# 5. 하단 4단계 게이트 노드
draw_gate(d, COL4_X[0], S_Y, "1 패키지·이미지 교체", "apt · compose up -d", "목표 정지점 지정", INFO)
draw_gate(d, COL4_X[1], S_Y, "2 스키마 마이그레이션", "reconfigure · migrate", "정규·배포 후 반영", INFO)
draw_gate(d, COL4_X[2], S_Y, "3 BBM 완료 검증", "background_migrations", "finished · finalized", ACC, focal=True)
draw_gate(d, COL4_X[3], S_Y, "4 PG 전환·상태 점검", "pg-upgrade · ANALYZE", "gitlab:check 확인", WARN)

# 하단 좌측 요약 박스 (Step 1~2 아래 공간: 재시도/반복 전제 명시, 4배수)
d.box(COL4_X[0], OUT_Y, 416, OUT_H, PAPER2, RULE, 1.0, 6)
d.t(COL4_X[0] + 208, OUT_Y + 22, "사전 백업 · gitlab:doctor:secrets 확인", 13, INK, KR, "middle", 600)
d.t(COL4_X[0] + 208, OUT_Y + 42, "정지점 진입 전 매 단계 복구 지점 확보", 13, MUTED, KR, "middle")

# Step 3 하단 결과: 진입 차단 (BAD)
d.o.append(f'<rect x="{COL4_X[2]}" y="{OUT_Y}" width="{BOX4_W}" height="{OUT_H}" rx="6" fill="{PAPER}"/>')
d.tone(COL4_X[2], OUT_Y, BOX4_W, OUT_H, BAD, 6, "14", 1.2)
d.t(cx2, OUT_Y + 22, "다음 정지점 차단", 13, BAD, KR, "middle", 600)
d.t(cx2, OUT_Y + 42, "완료 대기 · 실패 해결", 13, MUTED, KR, "middle")

# Step 4 하단 결과: 다음 정지점 이동 (OK)
d.o.append(f'<rect x="{COL4_X[3]}" y="{OUT_Y}" width="{BOX4_W}" height="{OUT_H}" rx="6" fill="{PAPER}"/>')
d.tone(COL4_X[3], OUT_Y, BOX4_W, OUT_H, OK, 6, "14", 1.2)
d.t(cx3, OUT_Y + 22, "다음 정지점으로 이동", 13, OK, KR, "middle", 600)
d.t(cx3, OUT_Y + 42, "19.8.z 까지 반복", 13, MUTED, KR, "middle")

# 6. 범례
d.legend(
    LEG_Y,
    [
        ("정지점·기본 절차", INFO),
        ("BBM 완료 게이트", ACC),
        ("PG 자동 전환", WARN),
        ("진입 차단", BAD),
        ("목표·통과", OK),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "04-01.upgrade-stops.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
