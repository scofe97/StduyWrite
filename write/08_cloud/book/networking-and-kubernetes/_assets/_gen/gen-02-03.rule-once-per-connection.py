# 02-03.rule-once-per-connection — nat 규칙을 다시 보는 것은 첫 패킷뿐(filter 는 매번 평가)
# 본문 요구: KUBE-SVC 목록을 갱신해도 이미 열린 연결은 conntrack 항목의 옛 결정을 쓰고,
#           새 연결만 갱신된 KUBE-SVC 규칙을 본다. 단 건너뛰는 것은 nat 규칙이며 filter 는 매번 평가한다.
# 타입 스펙: type-swimlane — 가로 레인 둘(ESTABLISHED / NEW), 중간에 목록 갱신 경계 표지.
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, WARN, BAD, INFO, OK, PAPER, PAPER2, KR, MONO

W, H = 920, 444
d = D(W, H, "KUBE-PROXY · WHO RE-READS NAT RULES",
      "nat 규칙을 다시 보는 것은 첫 패킷뿐이다",
      "KUBE-SVC 목록을 갱신해도 이미 열린 연결은 nat(KUBE-SVC)를 건너뛰고 conntrack 의 옛 결정을 쓴다. "
      "단 filter 규칙은 두 연결 모두 매 패킷 평가된다.",
      lead="목록 갱신 후 같은 네 칸을 지나지만 KUBE-SVC 규칙에 들어가는 레인은 NEW 하나뿐")

LX, LW, STRIDE = 148, 172, 192
COL = [LX + i * STRIDE for i in range(4)]
BANDS = [104, 240]
BH, CELLH = 88, 64
LABEL_X = 16


def cell(x, y, top, sub, c, dash=None, focal=False):
    if focal:
        d.tone(x, y, LW, CELLH, ACC, 6, "14", 1.4)
    elif dash:
        d.o.append(f'<rect x="{x}" y="{y}" width="{LW}" height="{CELLH}" rx="6" '
                   f'fill="none" stroke="{c}" stroke-width="1.1" stroke-dasharray="{dash}"/>')
    else:
        d.tone(x, y, LW, CELLH, c, 6, "12", 1.2)
    d.t(x + LW / 2, y + 26, top, 12, ACC if focal else c, KR, "middle", 600)
    is_mono = all(ord(ch) < 128 for ch in sub)
    d.t(x + LW / 2, y + 48, sub, 12, MUTED, MONO if is_mono else KR)


def lane(band, label, sublabel, rows, c):
    y = band + (BH - CELLH) // 2
    d.t(LABEL_X, band + 38, label, 12, c, MONO, "start", 600)
    d.t(LABEL_X, band + 58, sublabel, 12, SOFT, KR, "start")
    for i, (top, sub, cc, dash, focal) in enumerate(rows):
        cell(COL[i], y, top, sub, cc, dash, focal)
        if i:
            d.arrow([(COL[i] - STRIDE + LW + 4, y + CELLH // 2), (COL[i] - 6, y + CELLH // 2)],
                    c, "info" if c is INFO else "ok", 1.4)


lane(BANDS[0], "ESTABLISHED", "이미 열린 연결", [
    ("연결 중 패킷", "후속 패킷", INFO, None, False),
    ("conntrack 조회", "항목 있음", INFO, None, False),
    ("nat(KUBE-SVC) 건너뜀", "filter 는 매번 평가", MUTED, "5 4", False),
    ("Pod A", "갱신 전 결정", WARN, None, False),
], INFO)

# 레인 구분선 + 목록 갱신 표지 (선 분절로 text-line 0 · 칩 좌우 14px 여유)
d.line(16, 216, 468, 216, WARN, 1.0, "5 4")
d.line(768, 216, W - 16, 216, WARN, 1.0, "5 4")
d.chip(COL[2] + LW / 2, 216, "KUBE-SVC 목록 갱신 (Pod C)", WARN, 12)

lane(BANDS[1], "NEW", "새로 여는 연결", [
    ("첫 패킷", "SYN", OK, None, False),
    ("conntrack 조회", "항목 없음", OK, None, False),
    ("KUBE-SVC 규칙", "갱신된 목록", ACC, None, True),
    ("Pod C", "갱신 후 결정", OK, None, False),
], OK)

d.t(COL[2] + LW / 2, 356, "nat 평가는 연결당 1회 · filter 는 매 패킷", 12, ACC, KR, "middle", 600)

d.legend(384, [("이미 열린 연결", INFO), ("새 연결", OK), ("갱신 전 결정 · 목록 갱신", WARN), ("nat 규칙 평가 자리", ACC)])
d.save("02-03.rule-once-per-connection.svg")
print("ok rule-once-per-connection")
