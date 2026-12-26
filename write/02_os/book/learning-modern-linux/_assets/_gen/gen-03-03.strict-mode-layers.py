# 03-03 §4 — 엄격 모드 4층 보상 방어와 각 층의 통과 구멍
# 시맨틱 패턴: Compensating security layers (앞 층이 놓친 실패를 뒤 층이 메우고 잔여 위험이 남음)
# 타입 스펙: type-layers — 4개 방어층(set -e → pipefail → nounset+${VAR:?} → set -E+trap)의 보상 계층
import sys; sys.path.insert(0, ".")
from dd import D, esc, ACC, OK, WARN, BAD, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO


class LD(D):
    """공용 dd.py 를 수정하지 않고 lead·legend 한글 12px(폭 880 기준 1.36%)를 적용한다."""
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 20, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 88
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            lw = sum(12.5 if "가" <= ch <= "힣" else 7.6 for ch in lab)
            x += int(lw) + 46


W, H = 880, 608
d = LD(W, H, "LEARNING MODERN LINUX · 03-03 §4",
       "엄격 모드 4층 방어와 구멍·부작용",
       "set -e, set -o pipefail, set -u + ${VAR:?}, set -E + trap ERR/EXIT 네 방어층이 "
       "막는 침묵 실패와 통과 구멍·과잉 차단 부작용, 남는 위험을 계층으로 보인다.",
       "앞 층이 놓친 실패를 뒤 층이 막지만, 층마다 통과 구멍이나 과잉 차단 부작용이 남습니다")

BX, BW = 88, 768
COL1_END = BX + 240   # 328
COL2_END = BX + 480   # 568

# 상단 위협 입력 배너
d.tone(BX, 96, BW, 36, WARN, r=6, op="12", sw=1.1)
d.t(BX + BW / 2, 119, "침묵 실패 입력: 비0 종료 · 파이프 실패 · 빈 변수 · 함수 오류",
    12, WARN, KR, "middle", 600)

# 좌측 방어 심화 방향 표시 (회전 없이 가로 2줄, 선을 글자 위아래로 분리)
d.line(44, 156, 44, 286, MUTED, 1.1)
d.t(44, 308, "방어", 12, MUTED, KR, "middle", 600)
d.t(44, 326, "심화 ↓", 12, MUTED, KR, "middle", 600)
d.line(44, 340, 44, 480, MUTED, 1.1)

layers = [
    ("1", "set -e", "errexit · 기본 중단",
     "막음 · 단일 명령 비0 중단", "비정상 종료 시 즉시 멈춤",
     "구멍 · 파이프 앞 · 조건문 · local", "if·&&/||·! 안 함수도 set -e 무시", True),
    ("2", "set -o pipefail", "파이프 오른쪽 비0 전파",
     "막음 · 파이프 중간 실패 전파", "false | true → $? = 1",
     "과잉 차단 · SIGPIPE 141 · grep 1", "|| 에서 PIPESTATUS·$? 분기 필요", False),
    ("3", "set -u + ${VAR:?}", "미정의 · 빈 값 차단",
     "막음 · 미정의·빈 값(\"\") 차단", "rm -rf /* 삭제 사고 선차단",
     "구멍 · 따옴표 누락 분리·글로브", "\"$VAR\" 로 방어 (IFS 는 분리만)", False),
    ("4", "set -E + trap", "ERR 추적 · EXIT 정리",
     "막음 · 함수·서브셸 오류 추적", "$LINENO 기록 · 임시 파일 정리",
     "구멍 · SIGKILL(9) 트랩 불가", "외부 API·락은 별도 검증 필요", False),
]

Y0, LH, GAP = 152, 68, 20
STRIDE = LH + GAP
AX = 712  # 통과 구멍 열 중앙에서 아래로 내려가는 잔여 위험 화살표 x

# 입력 배너 → 1층 화살표 (길이 20)
d.arrow([(AX, 132), (AX, Y0 - 2)], WARN, "warn", 1.3)

for i, (num, name, sub, ok1, ok2, hole1, hole2, focal) in enumerate(layers):
    y = Y0 + i * STRIDE
    if focal:
        d.o.append(f'<rect x="{BX}" y="{y}" width="{BW}" height="{LH}" rx="6" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    else:
        d.box(BX, y, BW, LH, PAPER2, RULE, 1.0, 6)

    # 열 구분 세로선
    d.line(COL1_END, y + 10, COL1_END, y + LH - 10, RULE, 0.8)
    d.line(COL2_END, y + 10, COL2_END, y + LH - 10, RULE, 0.8)

    # Col 1: 번호 배지 + 옵션 이름
    badge_c = ACC if focal else SOFT
    d.box(BX + 12, y + 20, 28, 28, PAPER, badge_c, 1.1, 14)
    d.t(BX + 26, y + 39, num, 12, badge_c, MONO, "middle", 600)
    d.t(BX + 52, y + 30, name, 14, ACC if focal else INK, MONO, "start", 600)
    d.t(BX + 52, y + 52, sub, 12, MUTED, KR, "start")

    # Col 2: 막는 실패
    d.t(COL1_END + 14, y + 28, ok1, 12, OK, KR, "start", 600)
    d.t(COL1_END + 14, y + 50, ok2, 12, MUTED, KR, "start")

    # Col 3: 통과 구멍·과잉 차단
    d.t(COL2_END + 14, y + 28, hole1, 12, WARN, KR, "start", 600)
    d.t(COL2_END + 14, y + 50, hole2, 12, MUTED, KR, "start")

    # 다음 층 또는 잔여 위험으로 내려가는 화살표 (전부 길이 20px 통일)
    y_next = (Y0 + (i + 1) * STRIDE) if i < 3 else (Y0 + 4 * STRIDE - GAP + 20)
    d.arrow([(AX, y + LH), (AX, y_next - 2)], WARN if i < 3 else BAD, "warn" if i < 3 else "bad", 1.3)

# 하단 남는 위험 배너 (y = 504)
RES_Y = Y0 + 3 * STRIDE + LH + GAP
d.tone(BX, RES_Y, BW, 36, BAD, r=6, op="12", sw=1.1)
d.t(BX + BW / 2, RES_Y + 23, "남는 위험: 조건문 예외 · SIGKILL(9) · 따옴표 누락 · 외부 장애 — 각각 명시 방어 필요",
    12, BAD, KR, "middle", 600)

d.legend(560, [("핵심 기반층", ACC), ("차단 범위", OK), ("구멍 · 과잉 차단", WARN), ("남는 위험", BAD)])
d.save("03-03.strict-mode-layers.svg")
print("ok 03-03.strict-mode-layers")
