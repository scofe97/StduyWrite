# 03-02 학습 목표 뒤 전체 지도 — 증상에서 원인 층과 담당 절로 이어지는 전체 지도.
# 타입 스펙: type-tree — 부모(증상 갈래) → 자식(구체 증상과 담당 절·원인 층). 루트를 왼쪽에 두고
#           오른쪽으로 펼치며 연결선은 직교 엘보다. focal 은 루트 하나만 건다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO

class D12(D):
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.t(12, 74, lead, 12, MUTED, KR, "start")
    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 100
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            x += 44 + len(lab) * 13

BRANCHES = [
    ("연결이 안 됨", [
        ("첫 SYN 에 RST 응답", "§1 · 닫힌 포트·방화벽 · 경로/앱"),
        ("handshake 뒤 RST", "§1 · 앞단·조기 종료 · 경로/앱"),
    ]),
    ("연결이 안 닫힘", [
        ("CLOSE_WAIT 단조 증가", "§2 · ss·close() 누락 · 앱"),
        ("TIME_WAIT 다수", "§3 · 2×MSL 대기 · 정상"),
    ]),
    ("응답이 느림", [
        ("handshake 구간 지연", "§4 · 경로·SYN 큐 · 경로/큐"),
        ("수신 창이 작게 고정", "§4 · tcp.window_size · 수신"),
        ("요청~첫 응답만 지연", "§4 · tcp.time_delta · 서버 앱"),
    ]),
    ("전송이 이상함", [
        ("같은 SEQ 세그먼트 반복", "§5 · Retransmission · 경로"),
        ("수신 창이 0 으로 고정", "§5 · ZeroWindow · 수신 앱"),
        ("ZeroWindow 뒤 창 탐침", "§5 · Probe·Keep-Alive · 수신"),
        ("같은 ACK 번호 반복", "§5 · Dup ACK · 경로"),
    ]),
]

LEAF_STRIDE, LEAF_H = 48, 40
ROOT_W, BR_W, LEAF_W = 152, 144, 504
X_ROOT, X_BR, X_LEAF = 20, 208, 388
Y0 = 112
n = sum(len(v) for _, v in BRANCHES)
W = X_LEAF + LEAF_W + 24
H = Y0 + n * LEAF_STRIDE + 76

d = D12(W, H, "PACKET ANALYSIS WITH WIRESHARK · 03-02",
        "증상에서 절로",
        "TCP 가 어긋날 때 겉으로 보이는 증상을 네 갈래로 나누고, 각 증상의 담당 절과 원인 층(경로·앱·정상)을 잇는다.",
        "증상 네 갈래에서 담당 절과 원인 층(경로 · 앱 · 정상)으로 바로 이어집니다")

def leaf_y(i): return Y0 + i * LEAF_STRIDE

idx = 0; br_mid = []
for name, leaves in BRANCHES:
    ys = [leaf_y(idx + j) + LEAF_H / 2 for j in range(len(leaves))]
    mid = (ys[0] + ys[-1]) / 2
    br_mid.append(mid)
    bus = X_BR + BR_W + 18
    if len(ys) > 1:
        d.line(bus, ys[0], bus, ys[-1], RULE, 1.0)
    d.line(X_BR + BR_W, mid, bus, mid, RULE, 1.0)
    for y in ys:
        d.line(bus, y, X_LEAF - 4, y, RULE, 1.0)
    idx += len(leaves)

root_mid = (br_mid[0] + br_mid[-1]) / 2
root_bus = X_ROOT + ROOT_W + 18
d.line(root_bus, br_mid[0], root_bus, br_mid[-1], RULE, 1.0)
d.line(X_ROOT + ROOT_W, root_mid, root_bus, root_mid, RULE, 1.0)
for m in br_mid:
    d.line(root_bus, m, X_BR - 4, m, RULE, 1.0)

d.o.append(f'<rect x="{X_ROOT}" y="{root_mid - 28}" width="{ROOT_W}" height="56" rx="6" '
           f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
d.t(X_ROOT + ROOT_W / 2, root_mid - 3, "TCP 이상 증상", 14, ACC, KR, "middle", 600)
d.t(X_ROOT + ROOT_W / 2, root_mid + 16, "ss · Wireshark", 11, MUTED, MONO)

idx = 0
for bi, (name, leaves) in enumerate(BRANCHES):
    m = br_mid[bi]
    d.box(X_BR, m - 22, BR_W, 44, PAPER2, RULE, 1.0, 6)
    d.t(X_BR + BR_W / 2, m + 5, name, 13, INK, KR, "middle", 600)
    for j, (sym, where) in enumerate(leaves):
        y = leaf_y(idx + j)
        d.box(X_LEAF, y, LEAF_W, LEAF_H, PAPER, RULE, 0.8, 6)
        d.t(X_LEAF + 14, y + 25, sym, 12, INK, KR, "start")
        fam = KR if any("가" <= c <= "힣" for c in where) else MONO
        d.t(X_LEAF + LEAF_W - 14, y + 25, where, 12, MUTED, fam, "end")
    idx += len(leaves)

d.legend(H - 52, [("진단 시작점", ACC)])
d.save("03-02.chapter-overview.svg")
