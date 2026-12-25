# 타입 스펙: type-swimlane
# 07-06 §2 Jenkins VM·패키지에서 Docker·K8s(Helm)로의 4레인 6단계 데이터 이관과 컷오버 순서
"""07-06 Jenkins 서버·배포 형태 이관 컷오버 흐름 — 도식 생성기.

실행: cd write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-06.migration-cutover.py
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
    BAD,
    INFO,
    KR,
    MONO,
)

W = 1000
LABEL_X0 = 16
LABEL_X1 = 120
LABEL_CX = 68

COL_W = 144
COL_GAP = 28
COL_X0 = 132
COLS = [COL_X0 + i * (COL_W + COL_GAP) for i in range(5)]  # 132, 304, 476, 648, 820 -> right=964

START_Y = 104
Y_L0 = 120
H_L0 = 120
Y_L1 = Y_L0 + H_L0  # 240
H_L1 = 120
Y_L2 = Y_L1 + H_L1  # 360
H_L2 = 120
Y_L3 = Y_L2 + H_L2  # 480
H_L3 = 120
Y_BOT = Y_L3 + H_L3  # 600

LEG_Y = Y_BOT + 24  # 624
H = LEG_Y + 48  # 672

BOX_H = 72
BOX_L0_Y = Y_L0 + 32  # 152
BOX_L1_Y = Y_L1 + 32  # 272
BOX_L2_Y = Y_L2 + 32  # 392
BOX_L3_Y = Y_L3 + 32  # 512


def col_cx(idx):
    return COLS[idx] + COL_W // 2


def draw_badge(d, cx, cy, num, color):
    r = 9
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{PAPER}" stroke="{color}" stroke-width="1.4"/>')
    d.t(cx, cy + 4, str(num), 11, color, MONO, "middle", 600)


def draw_node(d, col_idx, y, title, sub1, sub2, color, focal=False, sub1_kr=False, sub2_kr=False):
    x = COLS[col_idx]
    cx = col_cx(col_idx)
    d.o.append(f'<rect x="{x}" y="{y}" width="{COL_W}" height="{BOX_H}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, COL_W, BOX_H, ACC, 6, "1C", 1.5)
    else:
        d.tone(x, y, COL_W, BOX_H, color, 6, "12", 1.1)
    t_col = ACC if focal else (WARN if color == WARN else (BAD if color == BAD else INK))
    s1_size = 13 if sub1_kr else (10 if len(sub1) > 18 else 10.5)
    s2_size = 13 if sub2_kr else (10 if len(sub2) > 18 else 10.5)
    d.t(cx, y + 22, title, 13, t_col, KR, "middle", 600)
    d.t(cx, y + 43, sub1, s1_size, MUTED, KR if sub1_kr else MONO, "middle", 400)
    d.t(cx, y + 61, sub2, s2_size, MUTED, KR if sub2_kr else MONO, "middle", 400)


d = D(
    W,
    H,
    "JENKINS · SERVER & PLATFORM MIGRATION CUTOVER",
    "Jenkins 서버·배포 형태 이관 컷오버 6단계",
    "구 환경(VM·패키지), 이관 파이프라인(rsync·PVC·JCasC), 신 환경(Docker·Helm), 외부 연동(GitLab·Agent) 4레인에서 동일 LTS·플러그인 고정, quietDown 동결, JENKINS_HOME·secrets/ 적재와 fsGroup:1000 정렬, 신 환경 4축 검증, URL·Webhook·Agent 전환, 구 인스턴스 차단과 롤백 창 마감까지 실행하는 순서",
    lead="동일 LTS·플러그인을 먼저 고정하고 quietDown 뒤 데이터·키 적재, 4축 검증, 연동 전환 순으로 컷오버합니다",
)

# 시작 트리거
d.t(LABEL_X0, START_Y, "시작: 구 환경 LTS·플러그인 목록 추출 및 1차 증분 동기화", 13, INFO, KR, "start", 600)

# 1. 레인 배경과 구분선
for yt, lh, tint in [
    (Y_L0, H_L0, True),
    (Y_L1, H_L1, False),
    (Y_L2, H_L2, True),
    (Y_L3, H_L3, False),
]:
    if tint:
        d.o.append(f'<rect x="{LABEL_X0}" y="{yt}" width="{W - 32}" height="{lh}" fill="#F5F5F305"/>')
    d.line(LABEL_X0, yt, W - 16, yt, RULE, 1.0)
d.line(LABEL_X0, Y_BOT, W - 16, Y_BOT, RULE, 1.0)
d.line(LABEL_X1, Y_L0, LABEL_X1, Y_BOT, RULE, 1.0)

# 2. 좌측 레인 라벨
d.t(LABEL_CX, Y_L0 + 48, "구 환경", 13, INFO, KR, "middle", 600)
d.t(LABEL_CX, Y_L0 + 68, "VM · 패키지", 13, MUTED, KR, "middle")
d.t(LABEL_CX, Y_L0 + 86, "systemd", 11, MUTED, MONO, "middle")

d.t(LABEL_CX, Y_L1 + 48, "이관 계층", 13, ACC, KR, "middle", 600)
d.t(LABEL_CX, Y_L1 + 68, "rsync · PVC", 11, MUTED, MONO, "middle")
d.t(LABEL_CX, Y_L1 + 86, "JCasC", 11, MUTED, MONO, "middle")

d.t(LABEL_CX, Y_L2 + 48, "신 환경", 13, OK, KR, "middle", 600)
d.t(LABEL_CX, Y_L2 + 68, "Docker", 11, MUTED, MONO, "middle")
d.t(LABEL_CX, Y_L2 + 86, "K8s · Helm", 11, MUTED, MONO, "middle")

d.t(LABEL_CX, Y_L3 + 48, "외부 연동", 13, WARN, KR, "middle", 600)
d.t(LABEL_CX, Y_L3 + 68, "GitLab", 11, MUTED, MONO, "middle")
d.t(LABEL_CX, Y_L3 + 86, "Agent · DNS", 11, MUTED, MONO, "middle")

# 3. 화살표 및 번호 배지 (직각·직선만 사용)
y0_mid = BOX_L0_Y + BOX_H // 2  # 188
y2_mid = BOX_L2_Y + BOX_H // 2  # 428
y3_mid = BOX_L3_Y + BOX_H // 2  # 548
cx0, cx1, cx2, cx3, cx4 = (col_cx(i) for i in range(5))

# 1 진입 배지 (Col 0 상단 여백)
draw_badge(d, cx0, Y_L0 + 16, 1, INFO)

# 1 -> 2 (Col 0 -> Col 1, Lane 0)
d.arrow([(COLS[0] + COL_W, y0_mid), (COLS[1], y0_mid)], WARN, "warn", 1.5)
draw_badge(d, COLS[0] + COL_W + COL_GAP // 2, y0_mid - 22, 2, WARN)

# 2 -> 3 (Col 1 Lane 0 -> Col 2 Lane 1: 최종 델타 복사)
d.arrow([(COLS[1] + COL_W, y0_mid), (cx2, y0_mid), (cx2, BOX_L1_Y)], ACC, "acc", 1.7)
draw_badge(d, cx2 - 22, Y_L1 + 16, 3, ACC)
d.t(cx2 + 12, Y_L1 + 20, "최종 델타 복사", 13, ACC, KR, "start", 600)

# 3 -> 4 (Col 2 Lane 1 -> Col 2 Lane 2: PVC·JCasC 기동)
d.arrow([(cx2, BOX_L1_Y + BOX_H), (cx2, BOX_L2_Y)], OK, "ok", 1.5)
draw_badge(d, cx2 - 22, Y_L2 + 16, 4, OK)
d.t(cx2 + 12, Y_L2 + 20, "PVC·JCasC 기동", 13, OK, KR, "start", 600)

# 4 -> 5 (Col 2 Lane 2 -> Col 3 Lane 3: 4축 검증 통과)
d.arrow([(COLS[2] + COL_W, y2_mid), (cx3, y2_mid), (cx3, BOX_L3_Y)], OK, "ok", 1.5)
draw_badge(d, cx3 - 22, Y_L3 + 16, 5, OK)
d.t(cx3 + 12, Y_L3 + 20, "검증 통과", 13, OK, KR, "start", 600)

# 5 -> 6 (Col 3 Lane 3 -> Col 4 Lane 0: 전환 완료 후 구 서버 격리)
d.arrow([(COLS[3] + COL_W, y3_mid), (cx4, y3_mid), (cx4, BOX_L0_Y + BOX_H)], BAD, "bad", 1.5)
draw_badge(d, cx4 - 22, Y_L1 + 68, 6, BAD)
d.t(cx4 + 12, Y_L1 + 72, "전환 완료", 13, BAD, KR, "start", 600)

# 4. 노드 카드 배치
# Lane 0 (구 환경)
draw_node(d, 0, BOX_L0_Y, "LTS·플러그인 고정", "동일 LTS · jpm", "1차 증분 rsync", INFO, sub1_kr=True, sub2_kr=True)
draw_node(d, 1, BOX_L0_Y, "quietDown 동결", "quiet-down -block", "실행 빌드 정리", WARN, sub1_kr=False, sub2_kr=True)
draw_node(d, 4, BOX_L0_Y, "구 서버 차단·폐기", "프로세스 중지", "롤백 창 마감", BAD, sub1_kr=True, sub2_kr=True)

# Lane 1 (이관 계층 — 단일 focal)
draw_node(d, 2, BOX_L1_Y, "데이터·키 적재", "rsync · secrets/", "UID·fsGroup:1000", ACC, focal=True, sub1_kr=False, sub2_kr=False)

# Lane 2 (신 환경)
draw_node(d, 2, BOX_L2_Y, "신 환경 4축 검증", "복호화 · 플러그인", "JCasC · 스모크 빌드", OK, sub1_kr=True, sub2_kr=True)

# Lane 3 (외부 연동)
draw_node(d, 3, BOX_L3_Y, "연동·Agent 전환", "location.url", "Webhook · Agent", OK, sub1_kr=False, sub2_kr=False)

# 5. 범례
d.legend(
    LEG_Y,
    [
        ("사전 고정", INFO),
        ("쓰기 동결", WARN),
        ("데이터·키 적재 (핵심)", ACC),
        ("검증·전환", OK),
        ("구 서버 차단", BAD),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-06.migration-cutover.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
