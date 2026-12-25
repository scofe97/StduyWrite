# 02-04.triage-ladder — 관문 1~4와 실행 명령·위치를 위아래로 짝지운다
# 본문 요구: "수사 순서 한눈에" 절. 왼쪽부터 관문 1→4 순서대로 묻고 처음 막힌 관문이 원인 층이다.
#           윗줄이 관문, 아랫줄이 실행 명령과 읽을 자리이며, 관문 3만 대상 서버 내부에서 실행한다.
# 타입 스펙: type-process — 관문마다 "확인할 질문 / 실행 명령·읽을 자리"라는 같은 슬롯이 반복된다
#           (semantic-patterns: Stage framework with semantic slots).
# 이력: 2026-12-25 1차 doc-review 반영 — sys.path 보완, 관문 1~4 번호·실행 위치(클라이언트 vs
#       대상 서버 내부) 명시, "계층 순서"·"위에서부터" 모순 제거, K8s Service·바인딩/방화벽·
#       dig SERVER 추가, W=960·13px 한글로 kr-ratio 개선 및 존 라벨 테두리 겹침 제거.
import sys
sys.path.insert(0, ".")
import ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, INFO, PAPER2, KR, MONO

W, H = 960, 616
d = D(W, H, "TRIAGE LADDER · GATE 1 TO 4",
      "수사 사다리 — 관문 1→4와 실행 위치",
      "왼쪽부터 관문 1~4를 차례로 확인하고 처음 막히는 관문에서 멈춘다. "
      "관문 1·2·4는 클라이언트에서, 관문 3의 ss는 대상 서버 내부에서 실행한다.",
      lead="윗줄은 왼쪽→오른쪽 관문 순서, 아랫줄은 각 관문의 실행 명령과 읽을 자리입니다.")

BW, BH, GAP = 184, 104, 36
ZONE_X, ZONE_W = 36, 888
X0 = ZONE_X + 22
CX = [X0 + BW // 2 + i * (BW + GAP) for i in range(4)]

TOP_ZONE_Y, TOP_ZONE_H = 132, 164
BOT_ZONE_Y, BOT_ZONE_H = 340, 164
TOP_CY = 224
BOT_CY = 432

# 바깥 틀
d.box(20, 96, 920, 424, PAPER2, RULE, 0.9, 8)
d.t(36, 118, "관문 1→4 순서대로 묻기 · 앞 관문이 막히면 뒤 단계 생략", 13, MUTED, KR, "start")

# 두 점선 존 (라벨을 테두리 안쪽 상단 여백에 배치해 text-box 겹침 제거)
d.o.append(f'<rect x="{ZONE_X}" y="{TOP_ZONE_Y}" width="{ZONE_W}" height="{TOP_ZONE_H}" rx="8" '
           f'fill="{INFO}08" stroke="{INFO}" stroke-width="1.2" stroke-dasharray="7 6"/>')
d.t(ZONE_X + 16, TOP_ZONE_Y + 22, "관문 1→4 (왼쪽부터 차례로 확인)", 13, INFO, KR, "start", 600)

d.o.append(f'<rect x="{ZONE_X}" y="{BOT_ZONE_Y}" width="{ZONE_W}" height="{BOT_ZONE_H}" rx="8" '
           f'fill="{OK}08" stroke="{OK}" stroke-width="1.2" stroke-dasharray="7 6"/>')
d.t(ZONE_X + 16, BOT_ZONE_Y + 22, "실행 명령", 13, OK, KR, "start", 600)

TOP_CARDS = [
    ("1 이름 해석", "DNS 실패 시 중단", "클라이언트 실행"),
    ("2 호스트 도달", "경로·차단 확인", "K8s Service 예외"),
    ("3 포트·방화벽", "바인딩·방화벽 점검", "서버 ss · 외부 nmap"),
    ("4 프로토콜 대화", "TLS·HTTP 응답", "클라이언트 실행"),
]

# (명령, 읽을 자리, 판정 단서, 색, focal여부)
BOT_CARDS = [
    ("dig <도메인>", "status·ANSWER·SERVER", "NXDOMAIN·빈 응답", OK, False),
    ("ping -c 3 <IP>", "손실률 · RTT 확인", "Service는 3·4 직행", OK, False),
    ("sudo ss -ltnp", "Local Address:Port", "0.0.0.0·* vs 127.0.0.1", ACC, True),
    ("curl -v <URL>", "핸드셰이크·응답 헤더", "openssl 심화 확인", OK, False),
]

# 가로 화살표 (관문 1→2→3→4) — 카드보다 먼저 그려 z-order 확보
for a, b in zip(CX, CX[1:]):
    d.path(f"M {a + BW // 2 + 3} {TOP_CY} L {b - BW // 2 - 4} {TOP_CY}", MUTED, 1.5, m="ar")

# 세로 화살표 (관문 → 실행 명령)
LINK_LABELS = ["1 조회", "2 확인", "3 점검", "4 대화"]
for i, (cx, lab) in enumerate(zip(CX, LINK_LABELS)):
    is_srv = (i == 2)
    lc = ACC if is_srv else OK
    mk = "acc" if is_srv else "ok"
    d.path(f"M {cx} {TOP_CY + BH // 2 + 4} L {cx} {BOT_CY - BH // 2 - 5}", lc, 1.5, m=mk)
    d.t(cx + 10, (TOP_ZONE_Y + TOP_ZONE_H + BOT_ZONE_Y) // 2 + 4, lab, 13, lc, KR, "start", 600)

# 윗줄 관문 카드
for cx, (t, s, tag) in zip(CX, TOP_CARDS):
    d.box(cx - BW // 2, TOP_CY - BH // 2, BW, BH, PAPER2, INFO, 1.1, 6)
    d.t(cx, TOP_CY - 22, ddx.fit(t, 13, BW - 14, t), 13, INFO, KR, "middle", 600)
    d.t(cx, TOP_CY + 4, ddx.fit(s, 13, BW - 12, s), 13, INK, KR)
    d.t(cx, TOP_CY + 30, ddx.fit(tag, 13, BW - 10, tag), 13, MUTED, KR)

# 아랫줄 명령 카드 (관문 3 ss 만 focal ACC 로 서버 내부 전환 강조)
for cx, (cmd, col, cue, c, focal) in zip(CX, BOT_CARDS):
    fill = f"{ACC}14" if focal else PAPER2
    sw = 1.4 if focal else 1.1
    d.box(cx - BW // 2, BOT_CY - BH // 2, BW, BH, fill, c, sw, 6)
    cmd_kr = any("가" <= ch <= "힣" for ch in cmd)
    d.t(cx, BOT_CY - 22, ddx.fit(cmd, 13 if cmd_kr else 12, BW - 12, cmd),
        13 if cmd_kr else 12, c, KR if cmd_kr else MONO, "middle", 600)
    col_ascii = all(ord(ch) < 128 or ch in "·:" for ch in col)
    d.t(cx, BOT_CY + 4, col, 11 if col_ascii else 13, INK, MONO if col_ascii else KR)
    cue_ascii = all(ord(ch) < 128 or ch in "·.*" for ch in cue)
    d.t(cx, BOT_CY + 30, cue, 10.5 if cue_ascii else 13, MUTED, MONO if cue_ascii else KR)

d.legend(552, [
    ("관문 (확인 질문)", INFO),
    ("클라이언트 실행", OK),
    ("대상 서버 내부 실행 (관문 3)", ACC),
])
d.save("02-04.triage-ladder.svg")
print("ok triage-ladder")
