# 04-02.fib-tree — 가장 긴 접두사가 이기는 경로 트리, 그리고 없는 Pod 주소가 닿는 블랙홀
# 본문 요구: "커널은 이 규칙을 접두사 기준 트리인 FIB 로 보관 … Longest Prefix Match … 막 사라져 calixxx
#           인터페이스가 없는 IP 는 윗단의 /26 블랙홀 규칙에 걸려 버려집니다"
#           10.0.0.0/8 과 10.244.0.0/16 은 설명용 분기점(실제 경로 아님)이므로 회색 점선으로 구분한다.
# 타입 스펙: type-tree — 왼쪽 → 오른쪽 트리. 열은 접두사 길이(기본 경로 → /8 → /16 → /26 → /32 · 블랙홀)이고 노드는 주소 대역이다.
#           focal 은 블랙홀. 연결선은 직각 버스 하나이고 노드 높이 56, 모든 좌표는 4의 배수.
import sys
sys.path.insert(0, ".")
import ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, INFO, PAPER, PAPER2, KR, MONO

W, H = 1000, 480
NH = 56
COLS = [(20, 148), (204, 152), (392, 152), (580, 168), (816, 164)]

d = D(W, H, "TREE · LONGEST PREFIX MATCH",
      "가장 긴 접두사가 이기고, 없는 주소는 /26 블랙홀이 받습니다",
      "기본 경로에서 시작해 설명용 분기점 10.0.0.0/8 과 10.244.0.0/16 을 거쳐 /26 블록 셋(워커1·워커2·이 노드)으로 갈린다. "
      "이 노드의 블록 10.244.242.64/26 자체가 blackhole 경로이고 살아 있는 Pod 만 10.244.242.66/32 경로가 calixxx 로 붙어 우선 적용된다. "
      "calixxx 가 없는 주소는 /32 가 없어 /26 blackhole 에서 버려진다. 10.0.0.0/8 과 10.244.0.0/16 은 실제 Calico 경로가 아닌 설명용 분기점이다.",
      lead="목적지에 맞는 규칙 중 접두사가 가장 긴 것이 이긴다")


def node(col, y, title, sub, c=None, virtual=False):
    x, w = COLS[col]
    if virtual:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{NH}" rx="6" '
            f'fill="{PAPER}" stroke="{SOFT}" stroke-width="1.1" stroke-dasharray="5 4"/>'
        )
        tc, sc = MUTED, SOFT
    elif c:
        d.tone(x, y, w, NH, c, 6, "1F" if c == ACC else "14", 1.6 if c == ACC else 1.1)
        tc, sc = c, MUTED
    else:
        d.box(x, y, w, NH, PAPER2, RULE, 1.0, 6)
        tc, sc = INK, MUTED
    fam = KR if any("가" <= ch <= "힣" for ch in title) else MONO
    d.t(x + w / 2, y + 23, ddx.fit(title, 13, w - 12, title), 13, tc, fam, "middle", 600)
    d.t(x + w / 2, y + 44, ddx.fit(sub, 13, w - 12, sub), 13, sc, KR, "middle")


def bus(col_a, ya, col_b, ys):
    xa = COLS[col_a][0] + COLS[col_a][1]
    xb = COLS[col_b][0]
    xm = xa + 16
    d.line(xa, ya, xm, ya, SOFT, 1.2)
    d.line(xm, min(ys + [ya]), xm, max(ys + [ya]), SOFT, 1.2)
    for y in ys:
        d.arrow([(xm, y), (xb - 4, y)], SOFT, "soft", 1.2)


# 열 머리
for c, name in enumerate(["기본 경로", "상위 8비트(가상)", "상위 16비트(가상)", "/26 블록", "/32 Pod 경로"]):
    d.t(COLS[c][0], 104, name, 13, MUTED, KR, "start", 600)

ROOT, EXT, P8 = 276, 348, 204
P16, OTH = 204, 348
B1, B2, B3 = 124, 200, 288
L1 = 288

mid = lambda y: y + NH // 2
bus(0, mid(ROOT), 1, [mid(P8), mid(EXT)])
bus(1, mid(P8), 2, [mid(P16), mid(OTH)])
bus(2, mid(P16), 3, [mid(B1), mid(B2), mid(B3)])

# /26 → /32 직접 우선순위 화살표
x3r = COLS[3][0] + COLS[3][1]
x4l = COLS[4][0]
d.arrow([(x3r + 4, mid(B3)), (x4l - 6, mid(L1))], OK, "ok", 1.5)
mx = (x3r + x4l) // 2
d.t(mx, mid(B3) - 12, "존재 시", 13, OK, KR, "middle", 600)
d.t(mx, mid(B3) + 22, "/32 우선", 13, OK, KR, "middle", 600)

node(0, ROOT, "0.0.0.0/0", "기본 게이트웨이")
node(1, P8, "10.0.0.0/8", "설명용 분기점", virtual=True)
node(1, EXT, "그 밖의 목적지", "외부망 · ens5", INFO)
node(2, P16, "10.244.0.0/16", "설명용 분기점", virtual=True)
node(2, OTH, "그 밖의 10.x", "호스트 대역", INFO)
node(3, B1, "10.244.175.0/26", "워커1 노드로", INFO)
node(3, B2, "10.244.49.64/26", "워커2 노드로", INFO)
node(3, B3, "10.244.242.64/26", "blackhole 경로", ACC)
node(4, L1, "10.244.242.66/32", "cali… Pod 경로", OK)

d.legend(428, [("설명용 분기점 · 실제 경로 아님", SOFT), ("다른 곳으로 나감", INFO), ("이 노드의 Pod 경로", OK), ("블랙홀 안전망", ACC)])
d.save("04-02.fib-tree.svg")
print("ok fib-tree")
