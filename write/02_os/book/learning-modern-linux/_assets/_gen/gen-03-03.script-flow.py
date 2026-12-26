# 03-03 §7 — gh-user-info.sh 의 실행 경로(1~5)와 남겨진 실무 과제 넷.
# 타입 스펙: type-flowchart — 조건에 따라 갈라지는 판단 논리. accent 는 유일한 사전 검사(jq).
import sys; sys.path.insert(0, ".")
from dd import D, esc, ACC, MUTED, SOFT, INK, OK, BAD, WARN, PAPER, PAPER2, RULE, KR, MONO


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


W, H = 880, 704
d = LD(W, H, "LEARNING MODERN LINUX · 03-03 §7",
       "예제 스크립트가 밟는 길과 밟지 않는 길",
       "보강된 gh-user-info.sh 의 실행·실패 경로(1~5, 2a·3a)와 남겨진 실무 과제 넷을 대조한다. "
       "왼쪽이 구현된 정상 경로, 오른쪽 위가 실패 중단 분기, 오른쪽 아래가 추가 확장 과제다.",
       "jq 검사·curl --fail·mktemp·EXIT 트랩을 반영했고, 응답 내용·타임아웃 등은 확장 과제로 남습니다")


def oval(x, y, w, h, txt, sub=None, c=MUTED, fill=PAPER2):
    d.box(x, y, w, h, fill, c, 1.1, r=20)
    if sub:
        d.t(x + w / 2, y + 24, txt, 13, INK, KR, "middle", 600)
        is_ascii = all(ord(ch) < 128 or ch in " ·-/" for ch in sub)
        d.t(x + w / 2, y + 44, sub, 12, MUTED, MONO if is_ascii else KR)
    else:
        is_ascii = all(ord(ch) < 128 or ch in " []/.-_" for ch in txt)
        d.t(x + w / 2, y + h / 2 + 5, txt, 13, INK, MONO if is_ascii else KR, "middle", 600)


def step(x, y, w, h, txt, sub=None, c=RULE):
    d.box(x, y, w, h, PAPER2, c, 1.0, r=6)
    d.t(x + w / 2, y + (24 if sub else h / 2 + 5), txt, 13, INK, KR, "middle", 600)
    if sub:
        is_ascii = all(ord(ch) < 128 or ch in " ·-/$:{}*.→" for ch in sub)
        d.t(x + w / 2, y + 44, sub, 12, MUTED, MONO if is_ascii else KR)


def dia(cx, cy, w, h, txt):
    d.o.append(f'<path d="M {cx} {cy - h / 2} L {cx + w / 2} {cy} '
               f'L {cx} {cy + h / 2} L {cx - w / 2} {cy} Z" '
               f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    d.t(cx, cy + 5, txt, 13, ACC, KR, "middle", 600)


CX = 236
BW = 288
RX, RW = 492, 356

# 시작 요청
oval(CX - BW / 2, 96, BW, 40, "시작: ./gh-user-info.sh [user]")

# 1단계: 기본값
step(CX - BW / 2, 172, BW, 56, "1 기본값 채움", '${1:-mhausenblas}', RULE)
d.arrow([(CX, 136), (CX, 170)], MUTED, "ar", 1.3)

# 2단계: jq 검사 (focal)
dia(CX, 296, 276, 64, "2 jq 설치 확인")
d.arrow([(CX, 228), (CX, 262)], MUTED, "ar", 1.3)

# 2a 실패 분기
step(RX, 268, RW, 56, "2a 오류 출력 · 종료", "stderr · exit 1", BAD)
d.arrow([(CX + 138, 296), (RX - 4, 296)], BAD, "bad", 1.4)
d.t(430, 286, "없음", 12, BAD, KR)

# 3단계: API 호출
step(CX - BW / 2, 368, BW, 56, "3 API 호출 · 임시 저장", "curl -sS --fail → mktemp", OK)
d.arrow([(CX, 328), (CX, 366)], OK, "ok", 1.3)
d.t(CX + 16, 352, "있음", 12, OK, KR, "start")

# 3a API/연결 실패 분기
step(RX, 368, RW, 56, "3a API · 연결 실패 종료", "HTTP 4xx·5xx(22) · 연결(7)", BAD)
d.arrow([(CX + BW / 2, 396), (RX - 4, 396)], BAD, "bad", 1.4)
d.t(434, 386, "실패", 12, BAD, KR)

# 4단계: JSON 추출
step(CX - BW / 2, 460, BW, 56, "4 JSON 필드 추출", "jq -r .name · .created_at", OK)
d.arrow([(CX, 424), (CX, 458)], OK, "ok", 1.3)

# 5단계: 연도 절단 · 출력 · 정리
oval(CX - BW / 2, 552, BW, 60, "5 연도 출력 · 파일 정리", "cut -f1 -d'-' · EXIT 트랩", OK, PAPER2)
d.arrow([(CX, 516), (CX, 550)], OK, "ok", 1.3)

# 오른쪽 남겨진 실무 과제 넷
d.box(RX, 448, RW, 176, PAPER, WARN, 1.0, 6)
d.t(RX + RW / 2, 474, "남겨진 실무 과제 넷", 13, WARN, KR, "middle", 600)
for k, line in enumerate([
    "1) HTTP 200 깨진 JSON · null 검증",
    "2) --connect-timeout · --max-time",
    "3) curl 사전 검사 · wget 대체 분기",
    "4) -h · --help 사용법 안내",
]):
    d.t(RX + 24, 504 + k * 26, line, 12, MUTED, KR, "start")
d.t(RX + 24, 608, "보강 예제에도 남는 확장 과제", 12, SOFT, KR, "start")

d.legend(656, [("사전 검사", ACC), ("실패 종료", BAD), ("정상 경로", OK), ("남은 과제", WARN)])
d.save("03-03.script-flow.svg")
print("ok 03-03.script-flow")
