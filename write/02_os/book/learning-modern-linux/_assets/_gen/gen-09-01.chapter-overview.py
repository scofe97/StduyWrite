# 09-01 학습 목표 뒤 전체 지도 — 절 여섯을 읽는 순서로, 절마다 그 절을 불러내는 조건과 앞 장과의 관계를 붙인다.
# 원문 9장 서두: "This final chapter is a bit of a mixed bag. We cover a range of topics, from virtual
#       machines to security to new ways to use Linux. What the topics in this chapter have in common is
#       that most of them are relevant for you only if you have a specific use case in mind, or if you
#       require them in a professional setup."
# 판단: 노트 제목이 "이 장을 묶는 것은 주제가 아니라 필요해지는 조건" 이라 조건이 맨 앞 열에 온다. 조건이
#       절을 불러내는 방향(조건 → 절)을 수평 화살표로, 읽는 순서를 절 카드 사이 수직 화살표로 둔다.
#       셋째 열은 핵심 요약의 구분을 그대로 옮긴 것이다 — 프로세스 사이 통신은 3장 파이프와 7장 소켓을 한 기계
#       안으로 좁힌 것, 인증은 4장 접근 제어에서 인증만 떼어 낸 것, 나머지 셋(VM·현대 배포판·아직 주류가
#       아닌 것)은 새 이야기.
# 값 근거(노트 대조 2026-11-29):
#   §1 조건 — 핵심 요약 "서비스 중지가 90초를 끌거나 컨테이너가 137 로 끝났다는 알림", 내용은 09-02 로 옮겨 감
#   §2 조건 — 「같은 기계의 두 프로그램을 붙일 때」 / 결정 치트시트 "두 프로세스가 데이터를 흘려보낸다"
#   §3 조건 — 결정 치트시트 "워크로드를 강하게 격리해야 한다"
#   §4 조건 — 결정 치트시트 "기계 무리를 관리한다", 이유 "조금씩 고치는 일이 규모에서 무너집니다"
#   §5 조건 — 치트시트 "기업망에서 신원을 증명해야 한다"(Kerberos)·"인증 방식이 바뀔 수 있다"(PAM)·
#             "limits.conf 를 고쳤는데 그대로다"(pam_limits)
#   §6 조건 — §6 도입 "향후 변화를 가늠"
# 타입 스펙: type-process — 절마다 같은 의미 슬롯(조건 · 절 · 앞 장과의 관계)이 반복되고 읽는 순서가
#           화살표로 흐른다. 축약: 주체 lane 이 없어 행 stride 로 놓는다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, INFO, OK, PAPER2, RULE, KR, MONO

W = 880
CX, CWID = 20, 300          # 조건 열
TX, TWID = 352, 300         # 절 열
OX, OWID = 676, 184         # 앞 장과의 관계 열
RH, STRIDE, Y0 = 72, 92, 128
H = Y0 + 5 * STRIDE + RH + 28 + 44

d = D(W, H, "LEARNING MODERN LINUX · 09-01",
      "이 장을 묶는 것은 주제가 아니라 필요해지는 조건이다",
      "마지막 장의 절 여섯을 읽는 순서로 이은 지도. 왼쪽 조건이 생겨야 가운데 절이 필요해지고, "
      "오른쪽은 그 절이 앞 장을 좁힌 것인지 새 이야기인지다.",
      "조건이 먼저고 절이 뒤따릅니다. 저자도 쓸 일이 생겨야 필요하다고 서두에 적습니다")

rows = [
    # 번호, 조건 줄들, 절 제목 줄들, 묶음 색
    ("§1", ["서비스 중지가 90초를 끌 때", "컨테이너가 137 로 끝날 때"],
     ["시그널, 번호 하나로", "오는 알림"], INFO),
    ("§2", ["같은 기계의 두 프로세스가", "데이터를 넘겨야 할 때"],
     ["데이터를 나르는 명명 파이프와", "도메인 소켓"], INFO),
    ("§3", ["워크로드를 강하게", "격리해야 할 때"],
     ["컨테이너보다 강한 격리,", "가상 머신"], OK),
    ("§4", ["기계 무리를 관리할 때", "조금씩 고치는 일이 무너질 때"],
     ["고치지 않고 새로 만드는", "현대 배포판"], OK),
    ("§5", ["기업망에서 신원을 증명할 때", "인증 방식이 바뀔 때", "limits.conf 가 안 먹을 때"],
     ["인증을 프로그램 밖으로", "빼는 두 방법"], INFO),
    ("§6", ["앞으로의 전개가", "궁금할 때"],
     ["아직 주류가 아닌 것들"], OK),
]
# 셋째 열 묶음: (첫 행, 끝 행, 제목, 부연 줄들, 색)
groups = [
    (0, 1, "앞 장을 좁힌 것", ["3장 파이프 · 7장 소켓을", "한 기계 안으로"], INFO),
    (2, 3, "새 이야기", [], OK),
    (4, 4, "앞 장을 좁힌 것", ["4장 접근 제어에서", "인증만 떼어 냄"], INFO),
    (5, 5, "새 이야기", [], OK),
]


def ry(i):
    return Y0 + i * STRIDE


# 열 머리
d.t(CX, Y0 - 16, "필요해지는 조건", 12, MUTED, KR, "start", 600)
d.t(TX, Y0 - 16, "절", 12, MUTED, KR, "start", 600)
d.t(OX, Y0 - 16, "앞 장과의 관계", 12, MUTED, KR, "start", 600)

# 셋째 열 묶음 띠 (글자·카드보다 먼저)
for a, b, name, sub, c in groups:
    y = ry(a); h = (b - a) * STRIDE + RH
    d.o.append(f'<rect x="{OX}" y="{y}" width="{OWID}" height="{h}" rx="8" '
               f'fill="{c}0A" stroke="{c}" stroke-width="0.9" stroke-dasharray="5 4"/>')
    if sub:
        span = 20 + 18 * (len(sub) - 1)          # 제목 기준선에서 마지막 부연 기준선까지
        top = y + (h - span) / 2 + 4
        d.t(OX + 16, top, name, 13, c, KR, "start", 600)
        for k, s in enumerate(sub):
            d.t(OX + 16, top + 20 + 18 * k, s, 12, MUTED, KR, "start")
    else:
        d.t(OX + 16, y + h / 2 + 5, name, 13, c, KR, "start", 600)

# 절 사이 읽는 순서 화살표
for i in range(len(rows) - 1):
    cx = TX + TWID / 2
    d.arrow([(cx, ry(i) + RH + 2), (cx, ry(i + 1) - 2)], MUTED, "ar", 1.3)

for i, (n, conds, title, c) in enumerate(rows):
    y = ry(i)
    focal = (i == 0)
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
        d.box(TX, y, TWID, RH, PAPER2, c, 1.0, 8)
    d.t(TX + 16, y + 28, n, 12, ACC if focal else c, MONO, "start", 600)
    tl = 20
    ttop = y + (RH - tl * (len(title) - 1)) / 2 + 4
    for k, s in enumerate(title):
        d.t(TX + 50, ttop + tl * k, s, 13, ACC if focal else INK, KR, "start", 600)
    # 절 → 셋째 열
    d.line(TX + TWID, y + RH / 2, OX, y + RH / 2, RULE, 1.0)

d.legend(Y0 + 5 * STRIDE + RH + 28,
         [("운영에서 가장 자주 손에 닿는 절", ACC), ("앞 장을 좁힌 것", INFO), ("새 이야기", OK)])
d.save("09-01.chapter-overview.svg")
print("ok 09-01.chapter-overview", H)
