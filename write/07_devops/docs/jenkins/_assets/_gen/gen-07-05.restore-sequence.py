# 타입 스펙: type-steps
# 07-05 §4 Jenkins Cold 복원 6단계 실행 순서와 핵심 확인 값
"""07-05 Jenkins Cold 복원 6단계 실행 순서 — 도식 생성기.

실행: cd write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-05.restore-sequence.py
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
    INFO,
    KR,
    MONO,
)

W = 960
OUTER_X = 24
N = 6
STAGE_W = (W - 2 * OUTER_X) // N  # 152 (4의 배수)

START_Y = 104
NUM_Y = 136
GUIDE_Y0 = 148
GUIDE_Y1 = 172
RAIL_Y = 176
RAIL_H = 48
MED_CY = RAIL_Y + RAIL_H // 2  # 200
MED_R = 24

TITLE_Y = 256
CMD1_Y = 284
CMD2_Y = 308
NOTE_Y = 336

LEG_Y = 368
H = LEG_Y + 48  # 416

STEPS = [
    ("01", "1", "중지·경로 준비", "stop / replicas=0", "mkdir JENKINS_HOME", "쓰기 충돌 차단", False),
    ("02", "2", "홈·권한 복원", "tar xzf backup.tgz", "chown 1000:1000", "실행 계정 정합", False),
    ("03", "3", "분리 키 배치", "secrets/master.key", "hudson.util.Secret", "자격증명 복호화", True),
    ("04", "4", "LTS·플러그인", "same / newer LTS", "clean plugins/", "ref 충돌 정리", False),
    ("05", "5", "기동·4축 검증", "Secret · Plugin", "JCasC · Agent", "오류 로그 0건", False),
    ("06", "6", "운영 재개", "open traffic", "Webhook · UI", "트래픽 재개", False),
]

d = D(
    W,
    H,
    "JENKINS · COLD RESTORE EXECUTION SEQUENCE",
    "Jenkins Cold 복원 6단계 실행 순서와 핵심 확인 값",
    "Controller 중지·PVC 준비, JENKINS_HOME 복원·1000:1000 권한 정합, 분리 보관 secrets/master.key·hudson.util.Secret 배치, 동일·호환 LTS 및 플러그인 정리, 기동 후 4축 검증, 트래픽 재개 순서",
    lead="Controller 를 내린 뒤 홈·권한·분리 키·LTS 플러그인을 맞춘 다음 기동해 4축 검증을 통과하면 트래픽을 엽니다",
)

# 시작 트리거 표시
d.t(OUTER_X, START_Y, "시작: Controller 중지 상태와 동일·호환 LTS 대상 환경", 13, INFO, KR, "start", 600)

# 1. 연속 수평 레일 (화살표 없이 세그먼트 연속 배치)
for i, (_, _, _, _, _, _, focal) in enumerate(STEPS):
    sx = OUTER_X + i * STAGE_W
    if focal:
        d.o.append(f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" fill="{ACC}1C"/>')
        d.line(sx, RAIL_Y, sx + STAGE_W, RAIL_Y, ACC, 1.4)
        d.line(sx, RAIL_Y + RAIL_H, sx + STAGE_W, RAIL_Y + RAIL_H, ACC, 1.4)
    else:
        tint = "#F5F5F30A" if i % 2 == 0 else "#F5F5F314"
        d.o.append(f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" fill="{tint}"/>')
        d.line(sx, RAIL_Y, sx + STAGE_W, RAIL_Y, RULE, 1.0)
        d.line(sx, RAIL_Y + RAIL_H, sx + STAGE_W, RAIL_Y + RAIL_H, RULE, 1.0)

# 2. 번호·가이드선·메달리온·설명 블록
for i, (num2, num1, title, cmd1, cmd2, note, focal) in enumerate(STEPS):
    cx = OUTER_X + i * STAGE_W + STAGE_W // 2
    col_c = ACC if focal else INFO

    # 단계 번호 + 가이드선
    d.t(cx, NUM_Y, num2, 11, col_c if focal else MUTED, MONO, "middle", 600)
    d.line(cx, GUIDE_Y0, cx, GUIDE_Y1, ACC if focal else RULE, 1.2 if focal else 1.0)

    # 불투명 배경 원 + 테두리 원 + 단계 숫자
    d.o.append(f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{PAPER}"/>')
    if focal:
        d.o.append(
            f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{ACC}1C" stroke="{ACC}" stroke-width="1.8"/>'
        )
    else:
        d.o.append(
            f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{INFO}14" stroke="{INFO}" stroke-width="1.4"/>'
        )
    d.t(cx, MED_CY + 5, num1, 15, col_c, MONO, "middle", 600)

    # 하단 텍스트 블록 (제목 · 명령/값 2줄 · 확인 값)
    d.t(cx, TITLE_Y, title, 13, ACC if focal else INK, KR, "middle", 600)
    d.t(cx, CMD1_Y, cmd1, 10.5, ACC if focal else INFO, MONO, "middle", 600)
    d.t(cx, CMD2_Y, cmd2, 10.5, MUTED, MONO, "middle", 400)
    d.t(cx, NOTE_Y, note, 13, MUTED, KR, "middle", 400)

# 3. 범례
d.legend(
    LEG_Y,
    [
        ("순차 복원 단계", INFO),
        ("핵심 암호화 키 복원", ACC),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-05.restore-sequence.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
