# 타입 스펙: type-flowchart
"""TBD 통합 게이트와 Feature Flag 점진 출시·정리 흐름도."""
import importlib.util
import sys
from pathlib import Path

_src = Path("dd.py") if Path("dd.py").exists() else Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
_spec = importlib.util.spec_from_file_location("dd", _src)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
sys.modules["dd"] = _mod

from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 760
d = D(
    W,
    H,
    "TBD MERGE TO RELEASE · FLOWCHART",
    "TBD 통합 게이트와 Feature Flag 출시 흐름",
    "단기 PR 이 필수 CI·시크릿 검사와 코드 리뷰를 통과해 main 에 병합된 뒤, 미완성 기능은 flag=off 배포와 점진 활성화를 거쳐 플래그를 정리하는 흐름입니다.",
    lead="PR 검증과 리뷰를 거쳐 main 에 병합한 뒤, 미완성 기능은 flag=off 배포로 출시 시점을 분리합니다.",
)

CX = 264  # 메인 흐름 중심 x
RX_L = 492  # 우측 분기 상자 시작 x
RX_W = 248  # 우측 분기 상자 폭
RX_C = RX_L + RX_W // 2  # 616


def oval(cx, y, w, h, label, stroke=RULE, fill=PAPER2, tc=INK):
    d.o.append(
        f'<rect x="{cx - w // 2}" y="{y}" width="{w}" height="{h}" rx="{h // 2}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>'
    )
    d.t(cx, y + h // 2 + 5, label, 13, tc, KR, "middle", 600)


def diamond(cx, cy, dx, dy, lines, stroke=RULE, fill=PAPER2, sw=1.2, tc=INK):
    pts = f"{cx},{cy - dy} {cx + dx},{cy} {cx},{cy + dy} {cx - dx},{cy}"
    d.o.append(
        f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    )
    if len(lines) == 1:
        d.t(cx, cy + 5, lines[0], 13, tc, KR, "middle", 600)
    else:
        d.t(cx, cy - 4, lines[0], 12, tc, KR, "middle", 600)
        d.t(cx, cy + 14, lines[1], 12, MUTED, KR, "middle", 400)


# 1. Start Oval: PR 생성
oval(CX, 100, 224, 40, "PR 생성 (단기 브랜치)", stroke=INFO, fill=f"{INFO}18", tc=INK)
d.arrow([(CX, 140), (CX, 176)], c=MUTED, m="ar")

# 2. Decision 1: 필수 CI · 시크릿 검사
diamond(CX, 216, 108, 40, ["필수 CI · 시크릿", "10분 이내 통과?"])

# 실패 분기 (우측)
d.arrow([(CX + 108, 216), (RX_L, 216)], c=BAD, m="bad")
d.t((CX + 108 + RX_L) // 2, 206, "실패", 12, BAD, KR, "middle", 600)
d.tone(RX_L, 190, RX_W, 52, BAD, r=6, op="14", sw=1.2)
d.t(RX_C, 212, "병합 차단 · 로컬 수정", 13, INK, KR, "middle", 600)
d.t(RX_C, 231, "CI 실패 · 시크릿 탐지(03-01)", 12, MUTED, KR)

# 재시도 합류 점 (r=4 규약) 및 복귀선
MX, MY = RX_C, 120
d.arrow([(RX_C, 190), (MX, MY), (CX + 114, MY)], c=MUTED, m="ar", sw=1.4, dash="4 4")
d.o.append(f'<circle cx="{MX}" cy="{MY}" r="4" fill="{MUTED}"/>')

# 통과 (하단)
d.arrow([(CX, 256), (CX, 296)], c=OK, m="ok")
d.t(CX + 12, 280, "통과", 12, OK, KR, "start", 600)

# 3. Decision 2: 코드 리뷰 승인
diamond(CX, 336, 104, 40, ["코드 리뷰 승인?"])

# 수정 요청 분기 (우측)
d.arrow([(CX + 104, 336), (RX_L, 336)], c=WARN, m="warn")
d.t((CX + 104 + RX_L) // 2, 326, "수정 요청", 12, WARN, KR, "middle", 600)
d.tone(RX_L, 310, RX_W, 52, WARN, r=6, op="14", sw=1.2)
d.t(RX_C, 332, "피드백 반영 · 재푸시", 13, INK, KR, "middle", 600)
d.t(RX_C, 351, "PR 갱신 후 CI 재실행", 12, MUTED, KR)

# 우측 외곽 복귀선 (교차 없음)
d.path(
    f"M {RX_L + RX_W} 336 L 800 336 L 800 {MY} L {MX + 4} {MY}",
    c=MUTED,
    sw=1.4,
    dash="4 4",
)

# 승인 (하단)
d.arrow([(CX, 376), (CX, 416)], c=OK, m="ok")
d.t(CX + 12, 400, "승인", 12, OK, KR, "start", 600)

# 4. Step: main 병합
d.tone(CX - 120, 416, 240, 52, OK, r=6, op="14", sw=1.2)
d.t(CX, 438, "main 브랜치 병합", 13, INK, KR, "middle", 600)
d.t(CX, 457, "보호 규칙 충족 · 단기 브랜치 삭제", 12, MUTED, KR)

d.arrow([(CX, 468), (CX, 504)], c=OK, m="ok")

# 5. Decision 3 (FOCAL): 미완성 기능?
diamond(
    CX,
    544,
    108,
    40,
    ["미완성 기능?", "(배포 · 출시 분리)"],
    stroke=ACC,
    fill=f"{ACC}16",
    sw=1.6,
    tc=ACC,
)

# 아니오 (완성 -> 즉시 배포·출시 End Oval)
d.arrow([(CX + 108, 544), (RX_L, 544)], c=OK, m="ok")
d.t((CX + 108 + RX_L) // 2, 534, "아니오", 12, OK, KR, "middle", 600)
oval(RX_C, 524, RX_W, 40, "프로덕션 즉시 배포 · 출시", stroke=OK, fill=f"{OK}18", tc=OK)

# 예 (미완성 -> Feature Flag 단계)
d.arrow([(CX, 584), (CX, 624)], c=ACC, m="acc")
d.t(CX + 12, 608, "예 (flag=off)", 12, ACC, KR, "start", 600)

# 6. Feature Flag 3단계 (가로 전개)
# Step A: flag=off 배포
BX1, BW1 = 140, 248
d.tone(BX1, 624, BW1, 52, INFO, r=6, op="14", sw=1.2)
d.t(BX1 + BW1 // 2, 646, "flag=off 프로덕션 배포", 13, INK, KR, "middle", 600)
d.t(BX1 + BW1 // 2, 665, "코드 배포 · 사용자 비노출", 12, MUTED, KR)

# Arrow A -> B
BX2, BW2 = 436, 224
d.arrow([(BX1 + BW1, 650), (BX2, 650)], c=INFO, m="info")

# Step B: 점진 활성화
d.tone(BX2, 624, BW2, 52, INFO, r=6, op="14", sw=1.2)
d.t(BX2 + BW2 // 2, 646, "점진 활성화 (10%→100%)", 13, INK, KR, "middle", 600)
d.t(BX2 + BW2 // 2, 665, "지표 검증 · 이상 시 즉시 off", 12, MUTED, KR)

# Arrow B -> End Oval
BX3, BW3 = 708, 188
d.arrow([(BX2 + BW2, 650), (BX3, 650)], c=OK, m="ok")

# End Oval: 플래그 정리
oval(BX3 + BW3 // 2, 630, BW3, 40, "플래그 · 구코드 정리", stroke=OK, fill=f"{OK}18", tc=OK)

# 범례 (margin >= 16px: 760 - (708 + 24) = 28px)
d.legend(
    708,
    [
        ("통과 · 출시", OK),
        ("수정 요청", WARN),
        ("차단 · 실패", BAD),
        ("플래그 제어", INFO),
        ("배포·출시 분기", ACC),
    ],
)

d.save("02-01.tbd-guardrails.svg")
