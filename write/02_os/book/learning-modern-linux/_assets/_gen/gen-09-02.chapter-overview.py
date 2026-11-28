# 09-02 학습 목표 뒤 전체 지도 — 절 다섯을 읽는 순서로, 절마다 그 절을 불러내는 조건과 시그널의 어느 쪽을 다루는지를 붙인다.
# 판단: 노트 제목이 "시그널은 번호 하나만 보내고 끝나는 모양은 처리 방식이 정한다" 라 보내는 쪽은 번호 하나뿐이고
#       끝나는 모양은 받는 쪽이 정한다. 그래서 조건이 맨 앞 열에 오고(09-01 지도와 같은 꼴), 셋째 열은 그 절이
#       시그널의 어느 쪽을 다루는지다 — 받는 쪽의 처리 방식(§1·§2), 보낸 뒤 읽기(§3·§4), 소스 없이 다루기(§5).
#       셋째 열의 묶음은 노트가 직접 말하지 않고 제목의 두 문장을 절에 대 본 것이다.
# 값 근거(노트 대조 2026-11-29):
#   §1 조건 — "서비스를 내렸는데 프로세스가 한참 버티다 강제로 죽는 일이 있습니다"(§1 첫 문단)
#   §2 조건 — "프로세스를 죽이지 않고 진행 상황을 보거나 로그 파일을 다시 열게 하려면"(「USR1 로 쓰는 자리」),
#             "기본 동작이 Core 라도 코어 파일이 항상 생기지는 않습니다"(「코어 덤프와 자원 한도」)
#   §3 조건 — "컨테이너나 서비스가 137 이나 143 으로 끝나면 먼저 128 을 빼 봅니다"(「128+n 종료 코드와 systemctl stop」),
#             「kill·pkill·timeout 비교」 첫 문장 "쓰는 도구가 다릅니다"
#   §4 조건 — "프로세스가 살아 있으나 CPU 를 쓰지 않고 kill 에 반응이 없으면 ps 의 STAT 열부터 봅니다"(§4 첫 문단)
#   §5 조건 — "소스 없이 프로세스가 시그널을 어떻게 다루는지 보려면"(「/proc/PID/status 로 처리 방식 읽기」),
#             "SSH 세션에 남은 프로세스를 정리할 때는"(「loginctl·pkill -t 로 세션 끝내기」)
#   셋째 열 — §1 인용문 "처리 방식에 따라 143 이나 0 으로 끝나고", §2 인용문 "SIGUSR1 은 프로그램마다 뜻이 다르고",
#             §3 인용문 "시그널로 죽은 모양은 종료 코드 128+n 으로 읽습니다", §4 첫 문단 "STAT 열부터",
#             §5 인용문 "소스 없이도 /proc 마스크로 처리 방식을 읽고, 세션이나 터미널 단위로 프로세스를 끝낼 수 있습니다"
# 타입 스펙: type-process — 절마다 같은 의미 슬롯(조건 · 절 · 시그널의 어느 쪽)이 반복되고 읽는 순서가
#           화살표로 흐른다. 축약: 주체 lane 이 없어 행 stride 로 놓는다. 09-01 지도와 열·행 치수·색·글자 크기가 같다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, INFO, OK, PAPER2, RULE, KR, MONO

W = 880
CX, CWID = 20, 300          # 조건 열
TX, TWID = 352, 300         # 절 열
OX, OWID = 676, 184         # 시그널의 어느 쪽 열
RH, STRIDE, Y0 = 72, 92, 128
H = Y0 + 4 * STRIDE + RH + 28 + 44

d = D(W, H, "LEARNING MODERN LINUX · 09-02",
      "시그널은 번호 하나만 보내고 끝나는 모양은 처리 방식이 정한다",
      "둘째 편의 절 다섯을 읽는 순서로 이은 지도. 왼쪽 조건이 생겨야 가운데 절이 필요해지고, "
      "오른쪽은 그 절이 시그널의 어느 쪽을 다루는지다.",
      "137 종료도 시그널로 읽습니다")

rows = [
    # 번호, 조건 줄들, 절 제목 줄들(`##` 제목과 같은 말)
    ("§1", ["서비스를 내렸는데", "한참 버티다 강제로 죽을 때"],
     ["시그널의 정체와 기본 동작"]),
    ("§2", ["로그를 다시 열게 해야 할 때", "코어 파일이 안 생길 때"],
     ["USR1 의 쓰임과 자원 한도"]),
    ("§3", ["컨테이너가 137·143 으로 끝날 때", "시그널 보내는 도구를 고를 때"],
     ["보내는 도구와 종료 코드"]),
    ("§4", ["살아 있는데 CPU 를 안 쓰고", "kill 에 반응이 없을 때"],
     ["멈춤과 재개"]),
    ("§5", ["소스 없이 처리 방식을 볼 때", "남은 SSH 세션을 정리할 때"],
     ["처리 방식 읽기와 세션 끝내기"]),
]
FOCAL = 2
# 셋째 열 묶음: (첫 행, 끝 행, 제목, 부연 줄들, 색)
groups = [
    (0, 1, "받는 쪽의 처리 방식", ["끝나는 모양을", "받는 쪽이 정한다"], INFO),
    (2, 3, "보낸 뒤 읽기", ["도구로 보내고 종료", "코드·STAT 으로 읽음"], OK),
    (4, 4, "소스 없이 다루기", ["/proc 마스크로 읽고", "세션 단위로 정리"], MUTED),
]


def ry(i):
    return Y0 + i * STRIDE


# 열 머리
d.t(CX, Y0 - 16, "필요해지는 조건", 12, MUTED, KR, "start", 600)
d.t(TX, Y0 - 16, "절", 12, MUTED, KR, "start", 600)
d.t(OX, Y0 - 16, "시그널의 어느 쪽", 12, MUTED, KR, "start", 600)

# 셋째 열 묶음 띠 (글자·카드보다 먼저)
for a, b, name, sub, c in groups:
    y = ry(a); h = (b - a) * STRIDE + RH
    d.o.append(f'<rect x="{OX}" y="{y}" width="{OWID}" height="{h}" rx="8" '
               f'fill="{c}0A" stroke="{c}" stroke-width="0.9" stroke-dasharray="5 4"/>')
    span = 20 + 18 * (len(sub) - 1)          # 제목 기준선에서 마지막 부연 기준선까지
    top = y + (h - span) / 2 + 4
    d.t(OX + 16, top, name, 13, c, KR, "start", 600)
    for k, s in enumerate(sub):
        d.t(OX + 16, top + 20 + 18 * k, s, 12, MUTED, KR, "start")

# 절 사이 읽는 순서 화살표
for i in range(len(rows) - 1):
    cx = TX + TWID / 2
    d.arrow([(cx, ry(i) + RH + 2), (cx, ry(i + 1) - 2)], MUTED, "ar", 1.3)

for i, (n, conds, title) in enumerate(rows):
    y = ry(i)
    focal = (i == FOCAL)
    # 조건 카드
    d.box(CX, y, CWID, RH, PAPER2, RULE, 1.0, 8)
    lh = 18
    top = y + (RH - lh * (len(conds) - 1)) / 2 + 4
    for k, s in enumerate(conds):
        d.t(CX + 16, top + lh * k, s, 13, INK, KR, "start", 600)
    # 조건 → 절
    d.arrow([(CX + CWID, y + RH / 2), (TX - 2, y + RH / 2)], MUTED, "ar", 1.3)
    # 절 카드
    if focal:
        d.tone(TX, y, TWID, RH, ACC, 8, "12", 1.4)
    else:
        d.box(TX, y, TWID, RH, PAPER2, RULE, 1.0, 8)
    d.t(TX + 16, y + 28, n, 12, ACC if focal else SOFT, MONO, "start", 600)
    tl = 20
    ttop = y + (RH - tl * (len(title) - 1)) / 2 + 4
    for k, s in enumerate(title):
        d.t(TX + 50, ttop + tl * k, s, 13, ACC if focal else INK, KR, "start", 600)
    # 절 → 셋째 열
    d.line(TX + TWID, y + RH / 2, OX, y + RH / 2, RULE, 1.0)

d.legend(Y0 + 4 * STRIDE + RH + 28,
         [("운영 알림을 읽는 절", ACC), ("받는 쪽의 처리 방식", INFO), ("보낸 뒤 읽기", OK), ("소스 없이 다루기", MUTED)])
d.save("09-02.chapter-overview.svg")
print("ok 09-02.chapter-overview", H)
