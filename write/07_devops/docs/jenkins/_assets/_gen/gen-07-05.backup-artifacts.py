# 타입 스펙: type-data-flow
# 07-05 §2 Jenkins 일반 백업 아카이브·암호화 키 금고·Git 선언 저장소·제외 대상의 데이터 분기 경로
"""07-05 Jenkins 백업 산출물 구성과 분리 보관 경계 — 도식 생성기.

실행: cd write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-05.backup-artifacts.py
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

W = 960

# 좌측 레인 라벨 영역과 3단계 열 배치 (모두 4의 배수)
LABEL_X0 = 16
LABEL_X1 = 140
LABEL_CX = 78

COLS = [
    (156, 236, "01 SOURCE DATA"),
    (448, 200, "02 BACKUP METHOD"),
    (704, 240, "03 ARCHIVE / STORE"),
]

HDR_Y = 108
Y_L0 = 124
H_L0 = 204
Y_L1 = Y_L0 + H_L0  # 328
H_L1 = 84
Y_L2 = Y_L1 + H_L1  # 412
H_L2 = 84
Y_L3 = Y_L2 + H_L2  # 496
H_L3 = 84
Y_BOT = Y_L3 + H_L3  # 580

LEG_Y = Y_BOT + 24  # 604
H = LEG_Y + 48  # 652

BOX_H = 52


def col_box(idx):
    x, w, _ = COLS[idx]
    return x, w, x + w // 2


def draw_node(
    d,
    col_idx,
    y,
    title,
    sub,
    color,
    h=BOX_H,
    focal=False,
    title_kr=False,
    sub_kr=False,
    title_size=13,
    sub_size=11,
):
    x, w, cx = col_box(col_idx)
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, w, h, ACC, 6, "1C", 1.5)
    else:
        d.tone(x, y, w, h, color, 6, "12", 1.1)
    t_fam = KR if title_kr else MONO
    s_fam = KR if sub_kr else MONO
    t_col = ACC if focal else (WARN if color == WARN else (BAD if color == BAD else INK))
    y_t = y + h // 2 - 4
    y_s = y + h // 2 + 15
    d.t(cx, y_t, title, title_size, t_col, t_fam, "middle", 600)
    d.t(cx, y_s, sub, sub_size, MUTED, s_fam, "middle", 400)


d = D(
    W,
    H,
    "JENKINS · BACKUP ARTIFACTS & SEPARATION BOUNDARY",
    "Jenkins 백업 산출물 구성과 암호화 키·JCasC 분리 보관 경계",
    "JENKINS_HOME 설정·잡·사용자·플러그인 일반 백업 아카이브, secrets/master.key·hudson.util.Secret 별도 암호화 금고, JCasC·plugins.txt Git 선언 저장소, workspace·caches·war 제외 경로의 분기",
    lead="일반 백업 아카이브에서 암호화 키를 분리하고, 선언형 코드는 Git 에 보관하며 복원에 필요 없는 디렉터리는 제외합니다",
)

# 1. 배경 레인 띠와 구분선 (sw=1.0 으로 범례 구분선 0.8 과 분리)
for yt, lh, tint in [
    (Y_L0, H_L0, True),
    (Y_L1, H_L1, False),
    (Y_L2, H_L2, True),
    (Y_L3, H_L3, False),
]:
    if tint:
        d.o.append(f'<rect x="16" y="{yt}" width="{W - 32}" height="{lh}" fill="#F5F5F305"/>')
    d.line(16, yt, W - 16, yt, RULE, 1.0)
d.line(16, Y_BOT, W - 16, Y_BOT, RULE, 1.0)
d.line(LABEL_X1, Y_L0, LABEL_X1, Y_BOT, RULE, 1.0)

# 2. 열 단계 헤더 (03 열이 focal)
for i, (_, _, label) in enumerate(COLS):
    _, _, cx = col_box(i)
    col_c = ACC if i == 2 else MUTED
    d.t(cx, HDR_Y, label, 11, col_c, MONO, "middle", 600)

# 3. 좌측 레인 라벨
d.t(LABEL_CX, Y_L0 + 84, "일반 백업 포함", 13, INFO, KR, "middle", 600)
d.t(LABEL_CX, Y_L0 + 106, "시작: quietDown", 13, MUTED, KR, "middle")
d.t(LABEL_CX, Y_L0 + 124, "JENKINS_HOME", 10.5, MUTED, MONO, "middle")

d.t(LABEL_CX, Y_L1 + 36, "키 분리 보관", 13, WARN, KR, "middle", 600)
d.t(LABEL_CX, Y_L1 + 56, "일반 tar 제외", 13, MUTED, KR, "middle")

d.t(LABEL_CX, Y_L2 + 36, "선언형 코드", 13, OK, KR, "middle", 600)
d.t(LABEL_CX, Y_L2 + 56, "Git 형상 관리", 13, MUTED, KR, "middle")

d.t(LABEL_CX, Y_L3 + 36, "백업 제외", 13, BAD, KR, "middle", 600)
d.t(LABEL_CX, Y_L3 + 56, "복원에 불필요", 13, MUTED, KR, "middle")

# 좌표 계산 (모두 4의 배수)
x0, w0, cx0 = col_box(0)
x1, w1, cx1 = col_box(1)
x2, w2, cx2 = col_box(2)

# Lane 0: 3개 원본 -> 중앙 수집 -> focal 아카이브
y0_a = Y_L0 + 12  # 136
y0_b = Y_L0 + 76  # 200
y0_c = Y_L0 + 140  # 264
m0_a = y0_a + BOX_H // 2  # 162
m0_b = y0_b + BOX_H // 2  # 226
m0_c = y0_c + BOX_H // 2  # 290
y0_col1 = Y_L0 + 72  # 196 (h=60 -> mid 226)
y0_col2 = Y_L0 + 68  # 192 (h=68 -> mid 226)
bus_x = x0 + w0 + 28  # 420

# Lane 1~3 단일 행 y 좌표
y1_a = Y_L1 + 16  # 344
m1_a = y1_a + BOX_H // 2  # 370
y2_a = Y_L2 + 16  # 428
m2_a = y2_a + BOX_H // 2  # 454
y3_a = Y_L3 + 16  # 512
m3_a = y3_a + BOX_H // 2  # 538

# 4. 화살표 (노드보다 먼저 그려 z-order 유지, 전부 직각)
# Lane 0 합류 화살표 (1)
d.line(x0 + w0, m0_a, bus_x, m0_a, INFO, 1.5)
d.line(x0 + w0, m0_b, bus_x, m0_b, INFO, 1.5)
d.line(x0 + w0, m0_c, bus_x, m0_c, INFO, 1.5)
d.line(bus_x, m0_a, bus_x, m0_c, INFO, 1.5)
d.arrow([(bus_x, m0_b), (x1, m0_b)], INFO, "info", 1.5)
d.t((bus_x + x1) // 2, m0_b - 12, "1", 12, INFO, MONO, "middle", 600)

# Lane 0 focal 화살표 (2)
d.arrow([(x1 + w1, m0_b), (x2, m0_b)], ACC, "acc", 1.8)
d.t((x1 + w1 + x2) // 2, m0_b - 12, "2 tar", 12, ACC, MONO, "middle", 600)

# Lane 1: 키 분리 보관 (3)
d.arrow([(x0 + w0, m1_a), (x1, m1_a)], WARN, "warn", 1.5)
d.t((x0 + w0 + x1) // 2, m1_a - 12, "3", 12, WARN, MONO, "middle", 600)
d.arrow([(x1 + w1, m1_a), (x2, m1_a)], WARN, "warn", 1.5)

# Lane 2: Git 선언 코드 (4)
d.arrow([(x0 + w0, m2_a), (x1, m2_a)], OK, "ok", 1.5)
d.t((x0 + w0 + x1) // 2, m2_a - 12, "4", 12, OK, MONO, "middle", 600)
d.arrow([(x1 + w1, m2_a), (x2, m2_a)], OK, "ok", 1.5)

# Lane 3: 백업 제외 점선 (5)
d.arrow([(x0 + w0, m3_a), (x1, m3_a)], BAD, "bad", 1.4, dash="4 3")
d.t((x0 + w0 + x1) // 2, m3_a - 12, "5", 12, BAD, MONO, "middle", 600)

# 5. 노드 배치
# Lane 0
draw_node(
    d,
    0,
    y0_a,
    "config.xml · credentials.xml",
    "전역 설정 · 암호화 자격증명",
    INFO,
    title_size=10.5,
    sub_kr=True,
    sub_size=13,
)
draw_node(
    d,
    0,
    y0_b,
    "jobs/*/config.xml · builds/",
    "잡 정의 · 빌드 이력(선택)",
    INFO,
    title_size=10.5,
    sub_kr=True,
    sub_size=13,
)
draw_node(
    d,
    0,
    y0_c,
    "users/ · nodes/ · *.jpi",
    "사용자 · 노드 · 플러그인",
    INFO,
    title_size=11,
    sub_kr=True,
    sub_size=13,
)
draw_node(
    d,
    1,
    y0_col1,
    "tar · rsync · Snapshot",
    "quietDown 뒤 수집",
    INFO,
    h=60,
    title_size=11,
    sub_kr=True,
    sub_size=13,
)
draw_node(
    d,
    2,
    y0_col2,
    "jenkins-home-<ts>.tar.gz",
    "VolumeSnapshot (키 포함)",
    ACC,
    h=68,
    focal=True,
    title_size=11.5,
    sub_size=11,
)

# Lane 1
draw_node(
    d,
    0,
    y1_a,
    "secrets/master.key",
    "hudson.util.Secret",
    WARN,
    title_size=12,
    sub_size=11,
)
draw_node(
    d,
    1,
    y1_a,
    "별도 추출 · 암호화",
    "chmod 600",
    WARN,
    title_kr=True,
    sub_size=11,
)
draw_node(
    d,
    2,
    y1_a,
    "Vault · KMS 금고",
    "아카이브 분리 보관",
    WARN,
    title_kr=True,
    sub_kr=True,
    sub_size=13,
)

# Lane 2
draw_node(
    d,
    0,
    y2_a,
    "jenkins.yaml · plugins.txt",
    "values.yaml · Jenkinsfile",
    OK,
    title_size=11,
    sub_size=10.5,
)
draw_node(
    d,
    1,
    y2_a,
    "Git 커밋 · 버전 태그",
    "JCasC · Helm 선언",
    OK,
    title_kr=True,
    sub_kr=True,
    sub_size=13,
)
draw_node(
    d,
    2,
    y2_a,
    "Git 원격 저장소",
    "동일 구성 재현",
    OK,
    title_kr=True,
    sub_kr=True,
    sub_size=13,
)

# Lane 3 (Col 2 는 빈 셀 — 역할 미참여 열 생략)
draw_node(
    d,
    0,
    y3_a,
    "workspace/ · caches/ · war/",
    "logs/ · plugins/<dir>/",
    BAD,
    title_size=10.5,
    sub_size=10.5,
)
draw_node(
    d,
    1,
    y3_a,
    "--exclude 제외",
    "재생성 파일 · 로그",
    BAD,
    title_kr=True,
    sub_kr=True,
    sub_size=13,
)

# 6. 범례
d.legend(
    LEG_Y,
    [
        ("일반 백업 포함", INFO),
        ("백업 아카이브", ACC),
        ("키 분리 보관", WARN),
        ("Git 선언 코드", OK),
        ("백업 제외", BAD),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-05.backup-artifacts.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
