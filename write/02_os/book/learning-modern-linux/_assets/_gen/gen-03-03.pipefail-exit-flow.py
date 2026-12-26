# 03-03 §4 — 파이프 종료 코드 분기 (기본 bash vs set -eo pipefail · SIGPIPE 141)
# 시맨틱 패턴: Paired policy-evaluation traces / 실제 값 갈림길 (상하 트랙 대조)
# 타입 스펙: type-flowchart — Oval(시작·종료) · Rect(규칙) · Diamond(pipefail 분기 판정)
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


W, H = 880, 560
d = LD(W, H, "LEARNING MODERN LINUX · 03-03 §4",
       "파이프 종료 코드 분기 — 기본 bash 와 pipefail",
       "기본 bash 에서 false | true 의 앞 실패 1 이 삼켜져 $?=0 으로 계속 실행되는 경로(A1~A3)와, "
       "set -eo pipefail 에서 $?=1 로 중단되거나 seq 1 200000 | head -1 이 SIGPIPE 141 로 중단되는 경로(B1~B3)를 대조한다.",
       "pipefail 유무로 $? 와 중단 여부가 갈리며, 정상 조기 종료의 SIGPIPE(141)도 전파됩니다")


def oval(x, y, w, h, line1, line2, stroke, fill=PAPER2, c1=INK, f1=KR, s1=13):
    d.box(x, y, w, h, fill, stroke, 1.2, r=20)
    d.t(x + w / 2, y + 26, line1, s1, c1, f1, "middle", 600)
    d.t(x + w / 2, y + 48, line2, 12, MUTED, MONO if all(ord(ch) < 128 or ch in " ·:" for ch in line2) else KR)


def rect_step(x, y, w, h, line1, line2, stroke, fill=PAPER2, c1=INK):
    d.box(x, y, w, h, fill, stroke, 1.1, r=6)
    d.t(x + w / 2, y + 26, line1, 13, c1, KR, "middle", 600)
    d.t(x + w / 2, y + 48, line2, 12, MUTED, KR)


def diamond(cx, cy, w, h, line1, line2):
    d.o.append(f'<path d="M {cx} {cy - h / 2} L {cx + w / 2} {cy} '
               f'L {cx} {cy + h / 2} L {cx - w / 2} {cy} Z" '
               f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    d.t(cx, cy - 3, line1, 13, ACC, KR, "middle", 600)
    d.t(cx, cy + 16, line2, 12, MUTED, MONO, "middle")


X1, W1 = 32, 236      # 32..268
X2, W2 = 316, 212     # 316..528 (arrow 44px)
X3, W3 = 576, 272     # 576..848 (arrow 44px)

# ── 상단 트랙 A: 기본 bash ──
d.box(16, 96, 848, 124, PAPER, RULE, 1.0, 8)
d.t(32, 118, "A. 기본 bash (pipefail 꺼짐)", 12, WARN, KR, "start", 600)

YA = 136
oval(X1, YA, W1, 64, "A1  false | true", "PIPESTATUS: 1 0", WARN, PAPER2, INK, MONO, 12)
d.arrow([(X1 + W1, YA + 32), (X2 - 4, YA + 32)], WARN, "warn", 1.4)
rect_step(X2, YA, W2, 64, "A2 마지막 코드만 채택", "앞 단계 1 무시 · 뒤 0 선택", RULE)
d.arrow([(X2 + W2, YA + 32), (X3 - 4, YA + 32)], BAD, "bad", 1.4)
oval(X3, YA, W3, 64, "A3  $? = 0 · 계속 실행", "조용한 실패 (앞 단계 1 삼킴)", BAD, f"{BAD}14", BAD, KR, 13)

# ── 하단 트랙 B: set -eo pipefail ──
d.box(16, 236, 848, 260, PAPER, RULE, 1.0, 8)
d.t(32, 258, "B. set -eo pipefail (오른쪽 첫 비0 실패 전파)", 12, OK, KR, "start", 600)

# 행 B-1: 진짜 실패 (false | true)
YB1 = 280
oval(X1, YB1, W1, 64, "B1  false | true", "PIPESTATUS: 1 0", RULE, PAPER2, INK, MONO, 12)
d.arrow([(X1 + W1, YB1 + 32), (X2 - 4, YB1 + 32)], ACC, "acc", 1.4)
diamond(X2 + W2 / 2, YB1 + 32, W2, 72, "B2 오른쪽 비0 전파", "1 != 0")
d.arrow([(X2 + W2, YB1 + 32), (X3 - 4, YB1 + 32)], OK, "ok", 1.4)
oval(X3, YB1, W3, 64, "B3  $? = 1 · 즉시 중단", "errexit 로 진짜 실패 차단", OK, f"{OK}14", OK, KR, 13)

# 구분 점선
d.line(32, 376, 848, 376, RULE, 0.8, dash="4 4")
d.t(32, 396, "부작용: 정상 조기 종료의 SIGPIPE 전파", 12, WARN, KR, "start", 600)

# 행 B-2: SIGPIPE 함정 (seq 1 200000 | head -1)
YB2 = 412
oval(X1, YB2, W1, 64, "B1' seq 1 200000 | head -1", "PIPESTATUS: 141 0", WARN, PAPER2, INK, MONO, 11)
d.arrow([(X1 + W1, YB2 + 32), (X2 - 4, YB2 + 32)], WARN, "warn", 1.4)
rect_step(X2, YB2, W2, 64, "B2' head 먼저 종료", "닫힌 파이프 → SIGPIPE(13)", WARN)
d.arrow([(X2 + W2, YB2 + 32), (X3 - 4, YB2 + 32)], WARN, "warn", 1.4)
oval(X3, YB2, W3, 64, "B3' $? = 141 · 조기 중단", "128+13 · || 에서 PIPESTATUS 분기", WARN, f"{WARN}14", WARN, KR, 13)

d.legend(512, [("pipefail 핵심 판정", ACC), ("정상 실패 차단", OK), ("SIGPIPE · 주의", WARN), ("조용한 실패", BAD)])
d.save("03-03.pipefail-exit-flow.svg")
print("ok 03-03.pipefail-exit-flow")
