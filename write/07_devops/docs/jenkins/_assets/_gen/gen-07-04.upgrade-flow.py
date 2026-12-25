# 타입 스펙: type-process
# 07-04 §3 Jenkins 코어·플러그인 업그레이드 4단계 흐름과 배포 형태별 적용 경로
"""07-04 코어·플러그인 업그레이드 4단계 흐름과 검증 게이트 — 도식 생성기.

실행: cd write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-04.upgrade-flow.py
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

# 상단 존: 4단계 업그레이드 파이프라인 + 검증 게이트 분기 (모든 좌표 4의 배수)
Z1_X, Z1_Y, Z1_W, Z1_H = 24, 108, 912, 260
COL4_X = [48, 272, 496, 720]  # stride=224, w=192, gap=32
BOX4_W, BOX4_H = 192, 92
S_Y = 148
OUT_Y = 296
OUT_H = 56

# 하단 존: 3단계 배포 형태별 적용 경로 (패키지·WAR / Docker / Helm)
Z2_X, Z2_Y, Z2_W, Z2_H = 24, 400, 912, 152
COL3_X = [48, 348, 648]  # stride=300, w=264, gap=36
BOX3_W, BOX3_H = 264, 92
R2_Y = 440

LEG_Y = 580
H = LEG_Y + 48  # 628 (하단 여유 24px >= 16px)


def is_kr(s):
    return any("가" <= ch <= "힣" for ch in s)


def draw_zone(d, x, y, w, h, label, size=13, c=MUTED):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    tw = sum(size * (0.9 if "가" <= ch <= "힣" else 0.28 if ch == " " else 0.6) for ch in label) + 16
    d.o.append(f'<rect x="{x + 12}" y="{y - size * 0.75}" width="{tw:.1f}" height="{size * 1.5}" fill="{PAPER}"/>')
    d.t(x + 20, y + size * 0.35, label, size, c, KR if is_kr(label) else MONO, "start", 600)


def draw_stage(d, x, y, title, line1, line2, color, focal=False):
    d.o.append(f'<rect x="{x}" y="{y}" width="{BOX4_W}" height="{BOX4_H}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, BOX4_W, BOX4_H, ACC, 6, "1C", 1.5)
    else:
        d.tone(x, y, BOX4_W, BOX4_H, color, 6, "12", 1.1)
    cx = x + BOX4_W // 2
    t_col = ACC if focal else (WARN if color == WARN else INK)
    d.t(cx, y + 26, title, 13, t_col, KR, "middle", 600)
    d.t(cx, y + 52, line1, 11.5, INK if focal else MUTED, MONO, "middle", 500 if focal else 400)
    l2_sz = 13 if is_kr(line2) else 11.5
    d.t(cx, y + 76, line2, l2_sz, ACC if focal else MUTED, KR if is_kr(line2) else MONO, "middle", 400)


def draw_target(d, x, y, title, cmd, note, color):
    d.o.append(f'<rect x="{x}" y="{y}" width="{BOX3_W}" height="{BOX3_H}" rx="6" fill="{PAPER}"/>')
    d.tone(x, y, BOX3_W, BOX3_H, color, 6, "12", 1.1)
    cx = x + BOX3_W // 2
    t_col = WARN if color == WARN else INK
    d.t(cx, y + 26, title, 13, t_col, KR, "middle", 600)
    d.t(cx, y + 52, cmd, 11.5, MUTED, MONO, "middle", 400)
    d.t(cx, y + 76, note, 13, WARN if color == WARN else MUTED, KR if is_kr(note) else MONO, "middle", 400)


d = D(
    W,
    H,
    "JENKINS · UPGRADE FLOW & VERIFICATION GATES",
    "Jenkins 코어·플러그인 업그레이드 4단계 흐름과 검증 게이트",
    "사전 점검(JDK 17→21·requiredCore·JCasC)에서 플러그인 세트 굽기(plugins.txt→jpm→ref/plugins), "
    "비운영 리허설과 배포 형태별 적용(패키지/WAR·Docker·Helm), 기동·검증 게이트를 거쳐 "
    "컷오버 통과 또는 롤백으로 분기하는 절차",
    lead="사전 점검과 이미지 굽기를 마친 뒤 검증 게이트를 통과해야 컷오버로 진행합니다",
)

# 1. 두 영역 존
draw_zone(d, Z1_X, Z1_Y, Z1_W, Z1_H, "시작: 목표 LTS 확정 -> 4단계 업그레이드 파이프라인", 13, MUTED)
draw_zone(d, Z2_X, Z2_Y, Z2_W, Z2_H, "3단계 배포 형태별 적용 경로", 13, MUTED)

# 2. 상단 4단계 연결선 (노드보다 먼저 그려 z-order 유지)
s_mid = S_Y + BOX4_H // 2  # 194
d.arrow([(COL4_X[0] + BOX4_W, s_mid), (COL4_X[1] - 2, s_mid)], INFO, "info", 1.5)
d.arrow([(COL4_X[1] + BOX4_W, s_mid), (COL4_X[2] - 2, s_mid)], INFO, "info", 1.5)
d.arrow([(COL4_X[2] + BOX4_W, s_mid), (COL4_X[3] - 2, s_mid)], ACC, "acc", 1.6)

# 선행 전제 -> 1 사전 점검 (점선 트리거 화살표)
cx0 = COL4_X[0] + BOX4_W // 2  # 144
d.arrow([(cx0, OUT_Y), (cx0, S_Y + BOX4_H + 2)], INFO, "info", 1.3, dash="4 3")
d.t(cx0 + 12, S_Y + BOX4_H + 30, "운영 진입 전", 13, MUTED, KR, "start", 400)

# 4 기동·검증 게이트 -> 4b 롤백 분기 (직각 경로, BAD)
cx2 = COL4_X[2] + BOX4_W // 2  # 592
cx3 = COL4_X[3] + BOX4_W // 2  # 816
fail_x = COL4_X[3] + 40  # 760
rail_y = 268
d.arrow([(fail_x, S_Y + BOX4_H), (fail_x, rail_y), (cx2, rail_y), (cx2, OUT_Y - 2)], BAD, "bad", 1.5)
d.t((fail_x + cx2) // 2, rail_y - 8, "검증 실패", 13, BAD, KR, "middle", 600)

# 4 기동·검증 게이트 -> 4a 컷오버 통과 (직선 수직, OK)
pass_x = COL4_X[3] + 132  # 852
d.arrow([(pass_x, S_Y + BOX4_H), (pass_x, OUT_Y - 2)], OK, "ok", 1.5)
d.t(pass_x + 12, S_Y + BOX4_H + 30, "통과", 13, OK, KR, "start", 600)

# 3. 상단 4단계 노드
draw_stage(d, COL4_X[0], S_Y, "1 사전 점검", "JDK 17->21 · requiredCore", "JCasC · 분리 플러그인", INFO)
draw_stage(d, COL4_X[1], S_Y, "2 플러그인 굽기", "plugins.txt -> jpm", "/usr/share/jenkins/ref", INFO)
draw_stage(d, COL4_X[2], S_Y, "3 리허설·배포 적용", "/quietDown · plugins/", "사전 백업 · 비우고 기동", WARN)
draw_stage(d, COL4_X[3], S_Y, "4 기동·검증 게이트", "copy_reference_file.log", "JCasC · Agent · 빌드", ACC, focal=True)

# 4. 상단 존 하단 박스 3개
d.box(COL4_X[0], OUT_Y, 416, OUT_H, PAPER2, RULE, 1.0, 6)
d.t(COL4_X[0] + 208, OUT_Y + 23, "선행 조건 · Java 21 선전환과 사전 리허설", 13, INK, KR, "middle", 600)
d.t(COL4_X[0] + 208, OUT_Y + 44, "비운영 복제본에서 1~4단계 전 과정을 선검증", 13, MUTED, KR, "middle")

d.o.append(f'<rect x="{COL4_X[2]}" y="{OUT_Y}" width="{BOX4_W}" height="{OUT_H}" rx="6" fill="{PAPER}"/>')
d.tone(COL4_X[2], OUT_Y, BOX4_W, OUT_H, BAD, 6, "14", 1.2)
d.t(cx2, OUT_Y + 23, "4b 롤백 분기", 13, BAD, KR, "middle", 600)
d.t(cx2, OUT_Y + 44, "plugins/ · 전체 복원", 13, MUTED, KR, "middle")

d.o.append(f'<rect x="{COL4_X[3]}" y="{OUT_Y}" width="{BOX4_W}" height="{OUT_H}" rx="6" fill="{PAPER}"/>')
d.tone(COL4_X[3], OUT_Y, BOX4_W, OUT_H, OK, 6, "14", 1.2)
d.t(cx3, OUT_Y + 23, "4a 컷오버 개방", 13, OK, KR, "middle", 600)
d.t(cx3, OUT_Y + 44, "Webhook·트래픽 개방", 13, MUTED, KR, "middle")

# 5. 하단 존: 배포 형태별 적용 경로 카드 3개
draw_target(d, COL3_X[0], R2_Y, "패키지 · WAR (systemd)", "apt · dnf · jenkins.war", "서비스 정지 후 교체", INFO)
draw_target(d, COL3_X[1], R2_Y, "Docker (단일 컨테이너)", "2.x-jdk21 · ref/plugins", "copy_reference_file 적용", INFO)
draw_target(d, COL3_X[2], R2_Y, "Kubernetes (Helm)", "installPlugins · overwritePlugins", "overwritePluginsFromImage 주의", WARN)

# 6. 범례
d.legend(
    LEG_Y,
    [
        ("기본 흐름", INFO),
        ("적용·주의", WARN),
        ("검증 게이트", ACC),
        ("컷오버 통과", OK),
        ("롤백 분기", BAD),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-04.upgrade-flow.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
