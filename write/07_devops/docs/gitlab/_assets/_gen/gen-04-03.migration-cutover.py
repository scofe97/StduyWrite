# 타입 스펙: type-swimlane
# 04-03 §2 GitLab 구 환경에서 신 환경(새 서버·Helm)으로의 6단계 데이터 이관과 컷오버 순서
"""04-03 GitLab 서버·배포 형태 이관 컷오버 흐름 — 도식 생성기.

실행: cd write/07_devops/docs/gitlab/_assets && python3 -B _gen/gen-04-03.migration-cutover.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import (  # noqa: E402
    D,
    PAPER,
    INK,
    MUTED,
    RULE,
    ACC,
    OK,
    WARN,
    INFO,
    KR,
    MONO,
)

W = 1000
LABEL_X0 = 16
LABEL_X1 = 112
LABEL_CX = 64

COL_W = 148
COL_GAP = 24
COL_X0 = 128
COLS = [COL_X0 + i * (COL_W + COL_GAP) for i in range(5)]  # 128, 300, 472, 644, 816 -> right=964 (< 984)

START_Y = 104
Y_L0 = 124
H_L0 = 128
Y_L1 = Y_L0 + H_L0  # 252
H_L1 = 124
Y_L2 = Y_L1 + H_L1  # 376
H_L2 = 132
Y_BOT = Y_L2 + H_L2  # 508

LEG_Y = Y_BOT + 24  # 532
H = LEG_Y + 48  # 580

BOX_H = 72
BOX_L0_Y = Y_L0 + 36  # 160
BOX_L1_Y = Y_L1 + 36  # 288
BOX_L2_Y = Y_L2 + 40  # 416


def col_cx(idx):
    return COLS[idx] + COL_W // 2


def draw_badge(d, cx, cy, num, color):
    r = 9
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{PAPER}" stroke="{color}" stroke-width="1.4"/>')
    d.t(cx, cy + 4, str(num), 11, color, MONO, "middle", 600)


def draw_node(d, col_idx, y, title, sub1, sub2, color, focal=False, sub1_kr=False, sub2_kr=True, box_h=BOX_H):
    x = COLS[col_idx]
    cx = col_cx(col_idx)
    d.o.append(f'<rect x="{x}" y="{y}" width="{COL_W}" height="{box_h}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, COL_W, box_h, ACC, 6, "1C", 1.5)
    else:
        d.tone(x, y, COL_W, box_h, color, 6, "12", 1.1)
    t_col = ACC if focal else (WARN if color == WARN else INK)
    s1_size = 13 if sub1_kr else (10 if len(sub1) > 18 else 10.5)
    s2_size = 13 if sub2_kr else (10 if len(sub2) > 18 else 10.5)
    d.t(cx, y + 22, title, 13, t_col, KR, "middle", 600)
    d.t(cx, y + 43, sub1, s1_size, MUTED, KR if sub1_kr else MONO, "middle", 400)
    d.t(cx, y + 61, sub2, s2_size, MUTED, KR if sub2_kr else MONO, "middle", 400)


d = D(
    W,
    H,
    "GITLAB · SERVER & PLATFORM MIGRATION CUTOVER",
    "GitLab 서버·배포 형태 이관 컷오버 6단계",
    "구 환경(Omnibus·Docker), 전송·공유 저장소, 신 환경(새 서버·Helm) 3레인에서 동일 버전 준비, 서비스 중지(PG·Gitaly 만 재기동), 백업·키 추출, 키 선배치 및 reconfigure, 데이터 복원, 검증 후 DNS·LB 컷오버까지 실행하는 순서",
    lead="동일 버전을 맞춘 뒤 쓰기를 멈추고 키 선배치·reconfigure·복원·검증 순으로 컷오버합니다",
)

# 시작 트리거
d.t(LABEL_X0, START_Y, "시작: 동일 버전·에디션 신 환경 사전 준비", 13, INFO, KR, "start", 600)

# 1. 레인 배경과 구분선 (sw=1.0 으로 범례 구분선 0.8 과 분리)
for yt, lh, tint in [(Y_L0, H_L0, True), (Y_L1, H_L1, False), (Y_L2, H_L2, True)]:
    if tint:
        d.o.append(f'<rect x="{LABEL_X0}" y="{yt}" width="{W - 32}" height="{lh}" fill="#F5F5F305"/>')
    d.line(LABEL_X0, yt, W - 16, yt, RULE, 1.0)
d.line(LABEL_X0, Y_BOT, W - 16, Y_BOT, RULE, 1.0)
d.line(LABEL_X1, Y_L0, LABEL_X1, Y_BOT, RULE, 1.0)

# 2. 좌측 레인 라벨
d.t(LABEL_CX, Y_L0 + 54, "구 환경", 13, INFO, KR, "middle", 600)
d.t(LABEL_CX, Y_L0 + 74, "Omnibus", 11, MUTED, MONO, "middle")
d.t(LABEL_CX, Y_L0 + 90, "Docker", 11, MUTED, MONO, "middle")

d.t(LABEL_CX, Y_L1 + 50, "전송 · 공유", 13, WARN, KR, "middle", 600)
d.t(LABEL_CX, Y_L1 + 70, "SCP · S3", 11, MUTED, MONO, "middle")
d.t(LABEL_CX, Y_L1 + 88, "저장소", 13, MUTED, KR, "middle")

d.t(LABEL_CX, Y_L2 + 56, "신 환경", 13, OK, KR, "middle", 600)
d.t(LABEL_CX, Y_L2 + 76, "새 서버", 13, MUTED, KR, "middle")
d.t(LABEL_CX, Y_L2 + 94, "Helm (CNG)", 11, MUTED, MONO, "middle")

# 3. 화살표 및 번호 배지 (직각·직선만 사용, z-order 유지)
y0_mid = BOX_L0_Y + BOX_H // 2  # 196
y2_mid = BOX_L2_Y + BOX_H // 2  # 452
cx0, cx1, cx2, cx3, cx4 = (col_cx(i) for i in range(5))

# 1 진입 배지 (Col 0 상단 여백, 박스와 10px 이격)
draw_badge(d, cx0, Y_L0 + 16, 1, INFO)

# 1 -> 2 (Col 0 -> Col 1, Lane 0)
d.arrow([(COLS[0] + COL_W, y0_mid), (COLS[1], y0_mid)], WARN, "warn", 1.5)
draw_badge(d, COLS[0] + COL_W + COL_GAP // 2, y0_mid - 20, 2, WARN)

# 2 -> 3 (Col 1 -> Col 2, Lane 0)
d.arrow([(COLS[1] + COL_W, y0_mid), (COLS[2], y0_mid)], INFO, "info", 1.5)
draw_badge(d, COLS[1] + COL_W + COL_GAP // 2, y0_mid - 20, 3, INFO)

# 3 하강: Col 2 Lane 0 -> Col 2 Lane 1 (백업·키 전송)
d.arrow([(cx2, BOX_L0_Y + BOX_H), (cx2, BOX_L1_Y)], WARN, "warn", 1.5)
d.t(cx2 + 12, Y_L1 + 24, "tar · 키 전송", 13, WARN, KR, "start", 600)

# 4 하강 (핵심 인계 ACC): Col 2 Lane 1 -> Col 2 Lane 2 (키·설정 선배치)
d.arrow([(cx2, BOX_L1_Y + BOX_H), (cx2, BOX_L2_Y)], ACC, "acc", 1.7)
draw_badge(d, cx2 - 20, Y_L2 + 20, 4, ACC)
d.t(cx2 + 12, Y_L2 + 24, "키 선배치 필수", 13, ACC, KR, "start", 600)

# 4 -> 5 (Col 2 -> Col 3, Lane 2)
d.arrow([(COLS[2] + COL_W, y2_mid), (COLS[3], y2_mid)], OK, "ok", 1.5)
draw_badge(d, COLS[2] + COL_W + COL_GAP // 2, y2_mid - 20, 5, OK)

# 5 -> 6 (Col 3 -> Col 4, Lane 2)
d.arrow([(COLS[3] + COL_W, y2_mid), (COLS[4], y2_mid)], OK, "ok", 1.5)
draw_badge(d, COLS[3] + COL_W + COL_GAP // 2, y2_mid - 20, 6, OK)

# 4. 노드 카드 배치
# Lane 0 (구 환경)
draw_node(d, 0, BOX_L0_Y, "동일 버전·동기화", "CE/EE · SSH 키", "사전 리허설", INFO, sub1_kr=True, sub2_kr=True)
draw_node(d, 1, BOX_L0_Y, "쓰기 중지", "gitlab-ctl stop", "PG · Gitaly 재기동", WARN, sub1_kr=False, sub2_kr=True)
draw_node(d, 2, BOX_L0_Y, "백업·키 추출", "gitlab-backup create", "secrets.json", INFO, sub1_kr=False, sub2_kr=False)

# Lane 1 (전송 · 공유 저장소)
draw_node(d, 2, BOX_L1_Y, "이관 산출물", "*_backup.tar · rdb", "secrets · gitlab.rb", WARN, sub1_kr=False, sub2_kr=False)

# Lane 2 (신 환경)
draw_node(d, 2, BOX_L2_Y, "키 배치·재구성", "secrets.json · Secret", "reconfigure", ACC, focal=True, sub1_kr=False, sub2_kr=False)
draw_node(d, 3, BOX_L2_Y, "데이터 복원", "gitlab-backup restore", "backup-utility", OK, sub1_kr=False, sub2_kr=False)
draw_node(d, 4, BOX_L2_Y, "검증·DNS 컷오버", "check · doctor", "ANALYZE · LB 전환", OK, sub1_kr=False, sub2_kr=True)

# 5. 범례
d.legend(
    LEG_Y,
    [
        ("사전·추출 단계", INFO),
        ("쓰기 중지·전송", WARN),
        ("키 선배치 (핵심)", ACC),
        ("복원·컷오버", OK),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "04-03.migration-cutover.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
