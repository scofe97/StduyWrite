# 타입 스펙: type-swimlane
# 01-01 §3·§4 요청 종류(웹 UI·API / Git HTTPS / Git SSH)별 GitLab 처리 경로와 Puma 우회 지점
"""01-01 GitLab 요청 경로 비교 — 도식 생성기.

실행: cd /Users/simbohyeon/runners-high/write/07_devops/docs/gitlab/_assets && python3 -B _gen/gen-01-01.request-paths.py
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

W = 960
LABEL_X0 = 16
LABEL_X1 = 168
LABEL_CX = 92

# 4개 아키텍처 단계 열 (4의 배수 정렬)
COLS = [
    (176, 152, "01 INGRESS"),
    (372, 152, "02 PROXY / SHELL"),
    (568, 152, "03 PUMA (RAILS)"),
    (764, 172, "04 DATA / GITALY"),
]

HDR_Y = 108
Y_L0 = 124
H_L0 = 164
Y_L1 = Y_L0 + H_L0  # 288
H_L1 = 148
Y_L2 = Y_L1 + H_L1  # 436
H_L2 = 148
Y_BOT = Y_L2 + H_L2  # 584

LEG_Y = Y_BOT + 24  # 608
H = LEG_Y + 48  # 656

BOX_H = 56


def col_box(idx):
    x, w, _ = COLS[idx]
    return x, w, x + w // 2


def draw_node(d, col_idx, y, title, sub, color, focal=False, title_kr=False, sub_kr=True, title_size=13, sub_size=13):
    x, w, cx = col_box(col_idx)
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{BOX_H}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, w, BOX_H, ACC, 6, "1C", 1.5)
    else:
        d.tone(x, y, w, BOX_H, color, 6, "12", 1.1)
    t_fam = KR if title_kr else MONO
    s_fam = KR if sub_kr else MONO
    t_col = ACC if focal else (WARN if color == WARN else INK)
    d.t(cx, y + 23, title, title_size, t_col, t_fam, "middle", 600)
    d.t(cx, y + 43, sub, sub_size, MUTED, s_fam, "middle", 400)


d = D(
    W,
    H,
    "GITLAB · REQUEST PATHS BY PROTOCOL",
    "요청 종류별 GitLab 처리 경로와 Puma 우회 지점",
    "웹 UI·API, Git HTTPS, Git SSH 세 요청이 NGINX, Workhorse, sshd, GitLab Shell, Puma, 객체 저장소, Gitaly 를 거치는 실제 값 흐름",
    lead="웹 UI·API 는 Puma 가 본 처리를 맡고, 대용량 업로드와 Git 데이터는 Puma 를 거치지 않고 흐릅니다",
)

# 1. 배경 레인 띠와 구분선 (sw=1.0 으로 범례 구분선 0.8 과 구분)
LANES_BG = [
    (Y_L0, H_L0, True),
    (Y_L1, H_L1, False),
    (Y_L2, H_L2, True),
]
for yt, lh, tint in LANES_BG:
    if tint:
        d.o.append(f'<rect x="16" y="{yt}" width="{W - 32}" height="{lh}" fill="#F5F5F305"/>')
    d.line(16, yt, W - 16, yt, RULE, 1.0)
d.line(16, Y_BOT, W - 16, Y_BOT, RULE, 1.0)
d.line(LABEL_X1, Y_L0, LABEL_X1, Y_BOT, RULE, 1.0)

# 2. 열 단계 헤더
for _, _, label in COLS:
    pass
for i, (_, _, label) in enumerate(COLS):
    _, _, cx = col_box(i)
    d.t(cx, HDR_Y, label, 11, MUTED, MONO, "middle", 600)

# 3. 좌측 레인 라벨
# Lane 0: Web UI / API
d.t(LABEL_CX, Y_L0 + 68, "웹 UI · API", 13, INFO, KR, "middle", 600)
d.t(LABEL_CX, Y_L0 + 88, "TCP 443", 11, MUTED, MONO, "middle")
d.t(LABEL_CX, Y_L0 + 106, "GET /users/sign_in", 10.5, MUTED, MONO, "middle")

# Lane 1: Git HTTPS
d.t(LABEL_CX, Y_L1 + 56, "Git HTTPS", 13, OK, MONO, "middle", 600)
d.t(LABEL_CX, Y_L1 + 76, "TCP 443", 11, MUTED, MONO, "middle")
d.t(LABEL_CX, Y_L1 + 94, "POST /git-upload-pack", 10, MUTED, MONO, "middle")

# Lane 2: Git SSH
d.t(LABEL_CX, Y_L2 + 56, "Git SSH", 13, OK, MONO, "middle", 600)
d.t(LABEL_CX, Y_L2 + 76, "TCP 22", 11, MUTED, MONO, "middle")
d.t(LABEL_CX, Y_L2 + 94, "ssh git@host", 10.5, MUTED, MONO, "middle")

# 4. 화살표 (노드보다 먼저 그려 z-order 유지, 전부 직각 꺾임)
x0, w0, cx0 = col_box(0)
x1, w1, cx1 = col_box(1)
x2, w2, cx2 = col_box(2)
x3, w3, cx3 = col_box(3)

# --- Lane 0 화살표 ---
y0_top = Y_L0 + 16  # 140
y0_mid = y0_top + BOX_H // 2  # 168
y0_off = Y_L0 + 92  # 216
y0_off_mid = y0_off + BOX_H // 2  # 244

d.arrow([(x0 + w0, y0_mid), (x1, y0_mid)], INFO, "info", 1.5)
d.arrow([(x1 + w1, y0_mid), (x2, y0_mid)], INFO, "info", 1.5)
d.arrow([(x2 + w2, y0_mid), (x3, y0_mid)], INFO, "info", 1.5)

# Workhorse -> 객체 저장소·디스크 (Puma 우회, focal ACC)
d.arrow([(cx1, y0_top + BOX_H), (cx1, y0_off_mid), (x3, y0_off_mid)], ACC, "acc", 1.6)
d.t(cx2, y0_off_mid - 14, "정적 · 대용량 업로드", 13, ACC, KR, "middle", 600)
d.t(cx2, y0_off_mid + 22, "Puma 우회", 13, MUTED, KR, "middle")

# --- Lane 1 화살표 (Git HTTPS) ---
y1_top = Y_L1 + 16  # 304
y1_mid = y1_top + BOX_H // 2  # 332
y1_bus = Y_L1 + 124  # 412

d.arrow([(x0 + w0, y1_mid), (x1, y1_mid)], OK, "ok", 1.5)
# Workhorse <-> Puma 권한 확인 왕복
d.arrow([(x1 + w1, y1_mid - 10), (x2, y1_mid - 10)], WARN, "warn", 1.4, dash="4 3")
d.arrow([(x2, y1_mid + 10), (x1 + w1, y1_mid + 10)], WARN, "warn", 1.4, dash="4 3")
# Workhorse -> Gitaly 직접 gRPC 스트리밍
d.arrow([(cx1, y1_top + BOX_H), (cx1, y1_bus), (cx3, y1_bus), (cx3, y1_top + BOX_H)], OK, "ok", 1.6)
d.t(cx2, y1_bus - 16, "gRPC 직접 스트리밍", 13, OK, KR, "middle", 600)

# --- Lane 2 화살표 (Git SSH) ---
y2_top = Y_L2 + 16  # 452
y2_mid = y2_top + BOX_H // 2  # 480
y2_bus = Y_L2 + 124  # 560

d.arrow([(x0 + w0, y2_mid), (x1, y2_mid)], OK, "ok", 1.5)
# GitLab Shell <-> Puma 권한 확인 왕복
d.arrow([(x1 + w1, y2_mid - 10), (x2, y2_mid - 10)], WARN, "warn", 1.4, dash="4 3")
d.arrow([(x2, y2_mid + 10), (x1 + w1, y2_mid + 10)], WARN, "warn", 1.4, dash="4 3")
# GitLab Shell -> Gitaly 직접 gRPC 스트리밍
d.arrow([(cx1, y2_top + BOX_H), (cx1, y2_bus), (cx3, y2_bus), (cx3, y2_top + BOX_H)], OK, "ok", 1.6)
d.t(cx2, y2_bus - 16, "gRPC 직접 스트리밍", 13, OK, KR, "middle", 600)

# 5. 노드 카드 배치
# Lane 0
draw_node(d, 0, y0_top, "NGINX", ":443 TLS 종단", INFO)
draw_node(d, 1, y0_top, "Workhorse", "스마트 프록시", ACC, focal=True)
draw_node(d, 2, y0_top, "Puma (Rails)", "UI · API 본 처리", INFO)
draw_node(d, 3, y0_top, "PG · Redis · Gitaly", "메타 · 세션 · 코드", INFO, title_size=12)
draw_node(d, 3, y0_off, "객체 저장소 · 디스크", "public · 업로드", INFO, title_kr=True)

# Lane 1
draw_node(d, 0, y1_top, "NGINX", ":443 프록시", OK)
draw_node(d, 1, y1_top, "Workhorse", "Smart HTTP 처리", OK)
draw_node(d, 2, y1_top, "Puma (권한만)", "git_http_ok 응답", WARN, title_kr=True)
draw_node(d, 3, y1_top, "Gitaly", "SmartHTTPService", OK, sub_kr=False, sub_size=11.5)

# Lane 2
draw_node(d, 0, y2_top, "sshd", "AuthorizedKeys", OK, sub_kr=False, sub_size=11.5)
draw_node(d, 1, y2_top, "GitLab Shell", "key_id 세션 제어", OK)
draw_node(d, 2, y2_top, "Puma (권한만)", "/internal/api/allowed", WARN, title_kr=True, sub_kr=False, sub_size=10.5)
draw_node(d, 3, y2_top, "Gitaly", "SSHService", OK, sub_kr=False, sub_size=12)

# 6. 범례
d.legend(
    LEG_Y,
    [
        ("웹·API 처리", INFO),
        ("Workhorse 우회", ACC),
        ("Puma 권한 확인", WARN),
        ("Git→Gitaly 직접", OK),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "01-01.request-paths.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
