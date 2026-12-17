# 타입 스펙: type-steps
# 03-04 학습 목표 — GitLab 연동·이미지 등록 파이프라인 설계 5단계 전체 지도
"""03-04 전체 지도(type-steps) — 도식 생성기.

실행: cd ~/runners-high/write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-03-04.chapter-overview.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, KR, MONO  # noqa: E402

W = 960
OUTER_X = 40
N = 5
USABLE_W = W - 2 * OUTER_X  # 880
STAGE_W = USABLE_W // N  # 176 (4px grid)
START_X = OUTER_X

NUM_Y = 124
GUIDE_TOP = 136
GUIDE_BOT = 164
RAIL_Y = 168
RAIL_H = 44
MED_CY = RAIL_Y + RAIL_H // 2  # 190
MED_R = 26
TITLE_Y = 252
DESC1_Y = 276
DESC2_Y = 298
SEC_Y = 328
LEG_Y = 360
H = LEG_Y + 48  # 408

STEPS = [
    ("01", "배치 선택", "Jenkinsfile 위치", "앱·중앙·공유 Lib", "§1", False, "repo"),
    ("02", "Webhook 트리거", "Push·MR 수신", "4회 차단·3개 한도", "§2", False, "hook"),
    ("03", "격리 빌드·등록", "Buildx·원격 캐시", "불변 SHA·정리", "§3", True, "box"),
    ("04", "머지 게이트", "Commit Status", "성공 필수 규칙", "§2", False, "gate"),
    ("05", "사전 검증", "Linter·단위 시험", "GitLab CI 비교", "§4", False, "check"),
]

d = D(
    W,
    H,
    "JENKINS · GITLAB PIPELINE DESIGN OVERVIEW",
    "GitLab 연동·이미지 등록 파이프라인 5단계",
    "Jenkinsfile 배치 선택부터 GitLab Webhook 트리거, 컨테이너 격리 빌드와 레지스트리 등록, MR 머지 게이트, 사전 검증까지 5단계 순서를 보이는 전체 지도",
    lead="저장소 배치에서 사전 검증까지 한 흐름으로 잇고, 핵심 보안·산출물 구간인 03단계를 강조합니다",
)


def draw_icon(kind, cx, cy, col):
    if kind == "repo":
        d.o.append(
            f'<rect x="{cx - 9}" y="{cy - 10}" width="18" height="20" rx="2" '
            f'fill="none" stroke="{col}" stroke-width="1.5"/>'
        )
        d.line(cx - 5, cy - 3, cx + 5, cy - 3, col, 1.4)
        d.line(cx - 5, cy + 3, cx + 3, cy + 3, col, 1.4)
    elif kind == "hook":
        d.o.append(
            f'<circle cx="{cx - 7}" cy="{cy}" r="3.5" fill="none" stroke="{col}" stroke-width="1.5"/>'
        )
        d.o.append(
            f'<circle cx="{cx + 7}" cy="{cy - 6}" r="3.5" fill="none" stroke="{col}" stroke-width="1.5"/>'
        )
        d.o.append(
            f'<circle cx="{cx + 7}" cy="{cy + 6}" r="3.5" fill="none" stroke="{col}" stroke-width="1.5"/>'
        )
        d.line(cx - 3, cy - 2, cx + 4, cy - 5, col, 1.4)
        d.line(cx - 3, cy + 2, cx + 4, cy + 5, col, 1.4)
    elif kind == "box":
        d.o.append(
            f'<rect x="{cx - 10}" y="{cy - 9}" width="20" height="18" rx="2" '
            f'fill="none" stroke="{col}" stroke-width="1.6"/>'
        )
        d.line(cx - 10, cy - 2, cx + 10, cy - 2, col, 1.4)
        d.line(cx, cy - 2, cx, cy + 9, col, 1.4)
    elif kind == "gate":
        d.o.append(
            f'<path d="M {cx} {cy - 11} L {cx + 10} {cy - 6} L {cx + 10} {cy + 3} '
            f'L {cx} {cy + 11} L {cx - 10} {cy + 3} L {cx - 10} {cy - 6} Z" '
            f'fill="none" stroke="{col}" stroke-width="1.5"/>'
        )
        d.o.append(
            f'<path d="M {cx - 4} {cy} L {cx - 1} {cy + 3} L {cx + 5} {cy - 3}" '
            f'fill="none" stroke="{col}" stroke-width="1.5"/>'
        )
    elif kind == "check":
        d.o.append(
            f'<circle cx="{cx}" cy="{cy}" r="10" fill="none" stroke="{col}" stroke-width="1.5"/>'
        )
        d.o.append(
            f'<path d="M {cx - 5} {cy} L {cx - 1} {cy + 4} L {cx + 5} {cy - 4}" '
            f'fill="none" stroke="{col}" stroke-width="1.5"/>'
        )


# 1. 연속 가로 레일 (인접 구간 화살표 없음 — type-steps 규칙)
for i, (num, title, desc1, desc2, sec, focal, icon) in enumerate(STEPS):
    sx = START_X + i * STAGE_W
    if focal:
        d.o.append(
            f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
            f'fill="{ACC}22"/>'
        )
        d.line(sx, RAIL_Y, sx + STAGE_W, RAIL_Y, ACC, 1.2)
        d.line(sx, RAIL_Y + RAIL_H, sx + STAGE_W, RAIL_Y + RAIL_H, ACC, 1.2)
    else:
        bg = PAPER2 if i % 2 == 0 else "#1D2430"
        d.o.append(
            f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
            f'fill="{bg}"/>'
        )
        d.line(sx, RAIL_Y, sx + STAGE_W, RAIL_Y, RULE, 0.9)
        d.line(sx, RAIL_Y + RAIL_H, sx + STAGE_W, RAIL_Y + RAIL_H, RULE, 0.9)

# 2. 번호, 세로 가이드, 메달리온(불투명 paper 마스크), 텍스트 블록
for i, (num, title, desc1, desc2, sec, focal, icon) in enumerate(STEPS):
    cx = START_X + i * STAGE_W + STAGE_W // 2
    col = ACC if focal else INFO

    d.t(cx, NUM_Y, num, 12, col, MONO, "middle", 600)
    d.line(cx, GUIDE_TOP, cx, GUIDE_BOT, ACC if focal else RULE, 1.2 if focal else 1.0)

    # 불투명 배경 원으로 레일을 가린 뒤 테두리와 아이콘 배치
    d.o.append(f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{PAPER}"/>')
    if focal:
        d.o.append(
            f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{ACC}1C" '
            f'stroke="{ACC}" stroke-width="1.6"/>'
        )
    else:
        d.o.append(
            f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="none" '
            f'stroke="{INFO}" stroke-width="1.2"/>'
        )
    draw_icon(icon, cx, MED_CY, col)

    d.t(cx, TITLE_Y, title, 14, ACC if focal else INK, KR, "middle", 600)
    d.t(cx, DESC1_Y, desc1, 13, MUTED, KR, "middle")
    d.t(cx, DESC2_Y, desc2, 13, MUTED, KR, "middle")

    # 절 번호 배지 (작은 mono 칩)
    d.o.append(
        f'<rect x="{cx - 22}" y="{SEC_Y - 13}" width="44" height="20" rx="4" '
        f'fill="{PAPER2}" stroke="{col}" stroke-width="0.9"/>'
    )
    d.t(cx, SEC_Y + 1, sec, 12, col, MONO, "middle", 600)

d.legend(
    LEG_Y,
    [
        ("설계 단계", INFO),
        ("핵심 빌드·등록 구간", ACC),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "03-04.chapter-overview.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
