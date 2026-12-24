# 04-04 §3 경로 MTU 여섯 장의 공용 골격 — 송신자 · 방화벽 · 터널 입구 라우터 · 수신자를 상단 한 줄에 두고
# 네 노드의 세로 라이프라인 위로 번호(또는 A~D) 붙은 수평 화살표를 시간순으로 쌓는다.
# 모든 장이 같은 노드 자리와 트랙 stride 를 써서, 달라지는 한 가지(차단·허용·TCPMSS·탐색·고정)가 바로 눈에 띈다.
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

W = 1000
NODE_Y, NODE_H = 104, 60
NODE_CY = NODE_Y + NODE_H // 2               # 134
SND_X, FW_X, RT_X, RCV_X = 36, 264, 500, 836
SND_W, FW_W, RT_W, RCV_W = 124, 132, 144, 128
SND_CX = SND_X + SND_W // 2                  # 98
FW_CX = FW_X + FW_W // 2                     # 330
RT_CX = RT_X + RT_W // 2                     # 572
RCV_CX = RCV_X + RCV_W // 2                  # 900
DROP_X = RT_CX                               # 터널 입구 라우터 라이프라인에서 버림


def frame(h, eyebrow, title, desc, lead):
    return D(W, h, eyebrow, title, desc, lead)


def _node(d, x, w, name, sub, sub_c=MUTED, stroke=RULE):
    d.box(x, NODE_Y, w, NODE_H, PAPER2, stroke, 1.0, 7)
    d.t(x + w / 2, NODE_Y + 25, name, 13, INK, KR, "middle", 600)
    d.t(x + w / 2, NODE_Y + 46, sub, 13, sub_c, KR)


def _split_link(d, x1, x2, txt, c=MUTED):
    """링크 선을 중앙 칩 좌우로 끊어 그려 선이 글자 몸통을 지나가지 않게 한다."""
    cx = (x1 + x2) / 2
    cw = len(txt) * 7.8 + 16
    d.line(x1, NODE_CY, cx - cw / 2, NODE_CY, MUTED, 1.4)
    d.line(cx + cw / 2, NODE_CY, x2, NODE_CY, MUTED, 1.4)
    d.box(cx - cw / 2, NODE_CY - 11, cw, 22, PAPER, c, 0.9, 4)
    d.t(cx, NODE_CY + 4, txt, 12, c, MONO)


def lifelines(d, y_bot):
    """네 노드 중심에서 아래로 떨어지는 세로 라이프라인. 화살표·칩보다 먼저 그린다."""
    y0 = NODE_Y + NODE_H + 4
    for x in (SND_CX, FW_CX, RT_CX, RCV_CX):
        d.line(x, y0, x, y_bot, RULE, 1.0, "3 5")


def topology(d, fw_sub, fw_c, rt_sub, rt_c=MUTED, rt_stroke=RULE, y_bot=None):
    """세로 라이프라인(선택) + 노드 넷 + 링크 셋."""
    if y_bot is not None:
        lifelines(d, y_bot)
    _split_link(d, SND_X + SND_W, FW_X, "1500")
    _split_link(d, FW_X + FW_W, RT_X, "1500")
    d.tone(RT_X + RT_W, NODE_CY - 14, RCV_X - RT_X - RT_W, 28, INFO, 4, "14", 1.1)
    d.t((RT_X + RT_W + RCV_X) / 2, NODE_CY + 5, "터널 안쪽 1480", 13, INFO, KR, "middle", 600)
    _node(d, SND_X, SND_W, "송신자", "IPv6 호스트")
    _node(d, FW_X, FW_W, "방화벽", fw_sub, fw_c)
    _node(d, RT_X, RT_W, "터널 입구 라우터", rt_sub, rt_c, rt_stroke)
    _node(d, RCV_X, RCV_W, "수신자", "터널 건너편")


def badge(d, cx, cy, n, c):
    d.box(cx - 10, cy - 10, 20, 20, PAPER, c, 1.2, 9)
    d.t(cx, cy + 4, str(n), 12, c, MONO, "middle", 600)


def step(d, x, track_y, n, label, c, anchor="start"):
    """트랙 위 번호 배지와 라벨. 배지는 트랙 20px 위에 둔다."""
    has_kr = any("가" <= ch <= "힣" for ch in label)
    fam = KR if has_kr else MONO
    sz = 13 if has_kr else 12
    if anchor == "start":
        badge(d, x, track_y - 20, n, c)
        d.t(x + 16, track_y - 15, label, sz, c, fam, "start", 600)
    else:
        badge(d, x, track_y - 20, n, c)
        d.t(x - 16, track_y - 15, label, sz, c, fam, "end", 600)


def cross(d, x, y, c):
    d.line(x - 7, y - 7, x + 7, y + 7, c, 2.2)
    d.line(x - 7, y + 7, x + 7, y - 7, c, 2.2)


def send(d, y, x1, x2, c, dash=None, drop=None):
    """수평 화살표 한 줄. drop 이 색이면 화살촉을 X 바로 앞까지 그려 방향을 살린다."""
    m = {OK: "ok", INFO: "info", ACC: "acc", BAD: "bad"}.get(c, "ar")
    if drop is None:
        d.arrow([(x1, y), (x2, y)], c, m, 1.8, dash)
    else:
        sign = 1 if x2 > x1 else -1
        d.arrow([(x1, y), (x2 - 14 * sign, y)], c, m, 1.8, dash)
        cross(d, x2, y, drop)


def chip(d, cx, cy, txt, c):
    w = sum(13 if "가" <= ch <= "힣" else 7.8 for ch in txt) + 22
    d.tone(cx - w / 2, cy - 13, w, 26, c, 5, "18", 1.1)
    d.t(cx, cy + 5, txt, 13, c, KR, "middle", 600)


def state_box(d, x, cy, txt, c, n=None):
    """라이프라인 위 상태 상자. 왼쪽 모서리 기준으로 그려 좌우 균형을 잡는다."""
    w = sum(13 if "가" <= ch <= "힣" else 7.8 for ch in txt) + 24
    if n is not None:
        badge(d, x, cy, n, c)
        bx = x + 16
    else:
        bx = x
    d.tone(bx, cy - 15, w, 30, c, 5, "18", 1.2)
    d.t(bx + w / 2, cy + 5, txt, 13, c, KR, "middle", 600)
