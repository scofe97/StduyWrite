# 사실 출처: RFC 2328 §9.4·§10.1·§10.5·§10.6, RFC 4271 §3.2·§8.2.2, RFC 8212 §3, FRR docs (ospfd.html, bgp.html)
# 타입 스펙: type-state
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


class Canvas(D):
    """dd.py 무수정으로 부제·범례 한글을 13px 로 렌더한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 13 * 0.62 for ch in lab)
            x += int(tw) + 44


def draw_zone(d, x, y, w, h, label, size=13, c=MUTED):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    tw = sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in label) + 16
    d.o.append(
        f'<rect x="{x + 12}" y="{y - size * 0.75:.1f}" width="{tw:.1f}" height="{size * 1.5:.1f}" fill="{PAPER}"/>'
    )
    d.t(x + 20, y + size * 0.35, label, size, c, KR, "start", 600)


def start_dot(d, cx, cy):
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="6" fill="{INK}"/>')


def end_ring(d, cx, cy, c):
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="8" fill="none" stroke="{c}" stroke-width="1.4"/>')
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="4.5" fill="{c}"/>')


W, H = 960, 628
d = Canvas(
    W,
    H,
    "OSPF VS BGP STATE MACHINES",
    "OSPF 인접 상태와 BGP 세션·광고 단계 대비",
    "상단 OSPF 상태 머신(Down→Init→2-Way→ExStart·Exchange→Full)은 Full 도달이 LSDB 동기화 완료이며 Hello 불일치, DROther 쌍의 2-Way 머묾, MTU 불일치에서 멈춘다. 하단 BGP 상태 머신(Idle→Connect·Active→OpenSent·Confirm→Established)은 TCP 179 세션만 세우며 이후 별도의 UPDATE 광고·RFC 8212 정책 관문을 통과해야 PfxRcd가 채워진다.",
    "OSPF 는 Full 이 곧 DB 동기화 완료이지만, BGP 는 Established 뒤에 별도 광고 · 정책 관문이 이어짐",
)

# ── 상단 존: OSPF 상태 머신 (y=108..320, h=212) ──
draw_zone(d, 20, 108, 920, 212, "A. OSPF 이웃 상태 머신 (RFC 2328)")

AY = 148
AH = 52
ACY = AY + AH // 2  # 174

start_dot(d, 36, ACY)

# 5개 상태 상자 (수평 간격 76px 고정 — 화살표 위 번호 + 아래 트리거가 상자 변과 닿지 않게)
OSPF_STATES = [
    (60, 84, "Down", "Hello 대기", PAPER2, 1.0),
    (220, 92, "Init", "단방향 수신", INFO, 1.2),
    (388, 108, "2-Way", "양방향 · DR", WARN, 1.2),
    (572, 132, "ExStart·Exch", "MTU · DD 교환", INFO, 1.2),
    (780, 108, "Full", "LSDB 동기화", OK, 1.4),
]

d.arrow([(42, ACY), (56, ACY)], MUTED, "ar", sw=1.4)

for x, w, name, sub, col, sw in OSPF_STATES:
    if col == PAPER2:
        d.box(x, AY, w, AH, PAPER2, RULE, sw, r=8)
    else:
        d.tone(x, AY, w, AH, col, r=8, op="14", sw=sw)
    d.t(x + w // 2, AY + 22, name, 13, OK if col == OK else INK, MONO, "middle", 600)
    d.t(x + w // 2, AY + 42, sub, 13, MUTED, KR)

end_ring(d, 920, ACY, OK)
d.arrow([(888, ACY), (908, ACY)], OK, "ok", sw=1.4)

# OSPF 수평 전이 화살표 (위: 번호, 아래: 트리거)
OSPF_EDGES = [
    (144, 216, "A1", "Hello", INFO, "info"),
    (312, 384, "A2", "내 ID", INFO, "info"),
    (496, 568, "A3", "DR·BDR", INFO, "info"),
    (704, 776, "A4", "LSR·LSU", OK, "ok"),
]
for x1, x2, num, lab, c, mk in OSPF_EDGES:
    d.arrow([(x1, ACY), (x2, ACY)], c, mk, sw=1.4)
    mx = (x1 + x2) // 2
    d.t(mx, ACY - 10, num, 12, c, MONO, "middle", 600)
    is_kr = any("가" <= ch <= "힣" for ch in lab)
    d.t(mx, ACY + 20, lab, 13 if is_kr else 12, MUTED, KR if is_kr else MONO, "middle")

# OSPF 하단 고착/드롭 분기 (y=252..300, h=48, 수직 화살표 길이 48px)
AY_FAIL = 252
AH_FAIL = 48
OSPF_FAILS = [
    (102, 40, 168, "불일치", BAD, "bad", "Hello 드롭", "Area · 타이머 · 인증"),
    (442, 344, 196, "DROther", WARN, "warn", "2-Way 머묾", "DROther 쌍이면 정상"),
    (638, 556, 176, "MTU 차이", BAD, "bad", "ExStart 고착", "DD 교환 중단"),
]
for ax, bx, bw, elab, col, mk, f1, f2 in OSPF_FAILS:
    d.arrow([(ax, AY + AH), (ax, AY_FAIL - 4)], col, mk, sw=1.4)
    is_kr = any("가" <= ch <= "힣" for ch in elab)
    d.t(ax + 10, AY + AH + 28, elab, 13 if is_kr else 12, col, KR if is_kr else MONO, "start", 600)
    d.tone(bx, AY_FAIL, bw, AH_FAIL, col, r=8, op="12", sw=1.2)
    d.t(bx + bw // 2, AY_FAIL + 20, f1, 13, INK, KR, "middle", 600)
    d.t(bx + bw // 2, AY_FAIL + 40, f2, 13, MUTED, KR)

# ── 하단 존: BGP 상태 머신 + 별도 광고 관문 (y=344..556, h=212) ──
draw_zone(d, 20, 344, 920, 212, "B. BGP 세션 상태 머신과 별도 광고 단계 (RFC 4271 · RFC 8212)")

BY = 384
BH = 52
BCY = BY + BH // 2  # 410

start_dot(d, 36, BCY)

# 5개 상태 상자 (수평 간격 68~72px 확보)
BGP_STATES = [
    (60, 80, "Idle", "시작 대기", PAPER2, 1.0),
    (212, 128, "Connect·Active", "TCP 179 시도", WARN, 1.2),
    (412, 132, "OpenSent·Conf", "OPEN · KA", INFO, 1.2),
    (616, 112, "Established", "세션만 수립", OK, 1.3),
    (796, 100, "UPDATE 광고", "PfxRcd > 0", ACC, 1.6),
]

d.arrow([(42, BCY), (56, BCY)], MUTED, "ar", sw=1.4)

for x, w, name, sub, col, sw in BGP_STATES:
    if col == PAPER2:
        d.box(x, BY, w, BH, PAPER2, RULE, sw, r=8)
    else:
        d.tone(x, BY, w, BH, col, r=8, op="18" if col == ACC else "14", sw=sw)
    is_kr = any("가" <= ch <= "힣" for ch in name)
    sub_kr = any("가" <= ch <= "힣" for ch in sub)
    txt_col = ACC if col == ACC else (OK if col == OK else INK)
    d.t(x + w // 2, BY + 22, name, 13, txt_col, KR if is_kr else MONO, "middle", 600)
    d.t(x + w // 2, BY + 42, sub, 13 if sub_kr else 12, MUTED, KR if sub_kr else MONO)

end_ring(d, 924, BCY, ACC)
d.arrow([(896, BCY), (912, BCY)], ACC, "acc", sw=1.5)

BGP_EDGES = [
    (140, 208, "B1", "시작", INFO, "info"),
    (340, 408, "B2", "TCP 179", INFO, "info"),
    (544, 612, "B3", "ASN·Hold", OK, "ok"),
    (728, 792, "B4", "정책·선언", ACC, "acc"),
]
for x1, x2, num, lab, c, mk in BGP_EDGES:
    d.arrow([(x1, BCY), (x2, BCY)], c, mk, sw=1.5 if c == ACC else 1.4)
    mx = (x1 + x2) // 2
    d.t(mx, BCY - 10, num, 12, c, MONO, "middle", 600)
    is_kr = any("가" <= ch <= "힣" for ch in lab)
    d.t(mx, BCY + 20, lab, 13 if is_kr else 12, MUTED, KR if is_kr else MONO, "middle")

# BGP 하단 고착/실패 분기 (y=488..536, h=48, 수직 화살표 길이 48px)
BY_FAIL = 488
BH_FAIL = 48
BGP_FAILS = [
    (276, 176, 200, "연결 실패", BAD, "bad", "Active 반복", "179 차단 · 피어 IP 오류"),
    (672, 556, 232, "광고 없음", WARN, "warn", "PfxRcd=0 · (Policy)", "network · RFC 8212 누락"),
]
for ax, bx, bw, elab, col, mk, f1, f2 in BGP_FAILS:
    d.arrow([(ax, BY + BH), (ax, BY_FAIL - 4)], col, mk, sw=1.4)
    d.t(ax + 10, BY + BH + 28, elab, 13, col, KR, "start", 600)
    d.tone(bx, BY_FAIL, bw, BH_FAIL, col, r=8, op="12", sw=1.2)
    is_kr = any("가" <= ch <= "힣" for ch in f1)
    d.t(bx + bw // 2, BY_FAIL + 20, f1, 13, INK, KR if is_kr else MONO, "middle", 600)
    d.t(bx + bw // 2, BY_FAIL + 40, f2, 13, MUTED, KR)

d.legend(
    576,
    [
        ("정상 전이", INFO),
        ("세션 · 인접 성립", OK),
        ("BGP 별도 광고 관문", ACC),
        ("고착 · 광고 누락", WARN),
        ("드롭 · 연결 차단", BAD),
    ],
)

d.save("06-02.ospf-bgp-states.svg")
