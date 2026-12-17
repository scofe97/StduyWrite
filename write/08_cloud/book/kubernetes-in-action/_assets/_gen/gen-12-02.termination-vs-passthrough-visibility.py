# 12-02 §1 — 무엇이 보이느냐가 무엇을 할 수 있느냐를 정한다
# 두 방식 × 할 수 있는 일의 교차라 행렬. 호스트 분기는 양쪽 다 되고 경로 분기에서 갈리므로
# 그 열을 판정 축으로 둔다.
# 타입 스펙: type-dp-security-matrix — 행은 두 방식, 열은 프록시가 보는 것·경로 분기·호스트 분기. 가능/불가능 칸이 판정이다.
import sys; sys.path.insert(0, ".")
from dd import D, OK, BAD, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO

W, H = 920, 412
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 12-02",
    "TLS 가 감추는 것이 프록시가 읽어야 할 그 부분이다",
    "passthrough 에서 프록시가 보는 것은 17 03 03 으로 시작하는 암호문 바이트뿐이라, "
    "경로가 어디에 적혀 있는지조차 알 수 없다.",
    "암호가 어디서 풀리느냐가 프록시의 가시성과 라우팅 범위를 가른다",
)

COLS = [(196, "방식"), (232, "프록시가 보는 것"), (196, "경로 분기"), (212, "호스트 분기")]
ROWS = [
    ([("termination", "프록시가 인증서 보유"), ("평문 HTTP", "GET /quote  Host: ..."),
      ("가능", "pathType 작동"), ("가능", "Host 헤더 기준")], OK),
    ([("passthrough", "파드가 인증서 보유"), ("암호문 바이트", "17 03 03 ..."),
      ("불가능", "경로 읽기 불가"), ("가능", "SNI 평문 기준")], BAD),
]

X0, HDR_Y, ROW_H, GAP = 24, 132, 92, 12
# 24 + (196+232+196+212) + 3*12 = 24 + 836 + 36 = 896 <= 920
XS, x = [], X0
for w, name in COLS:
    XS.append((x, w))
    d.t(x + w // 2, HDR_Y, name, 13, SOFT, KR, "middle", 600)
    x += w + GAP

for r, (cells, rc) in enumerate(ROWS):
    y = HDR_Y + 20 + r * (ROW_H + GAP)
    for i, (cx0, cw) in enumerate(XS):
        hit = (i == 2)
        d.o.append(
            f'<rect x="{cx0}" y="{y}" width="{cw}" height="{ROW_H}" rx="6" '
            f'fill="{rc + "12" if hit else PAPER2}" stroke="{rc if hit else RULE}" '
            f'stroke-width="{1.4 if hit else 1.1}"/>'
        )
        t1, t2 = cells[i]
        f1 = MONO if all(ord(ch) < 128 for ch in t1) else KR
        f2 = MONO if all(ord(ch) < 128 for ch in t2) else KR
        d.t(cx0 + 18, y + 36, t1, 14, rc if hit else INK, f1, "start", 600)
        d.t(cx0 + 18, y + 62, t2, 12, MUTED, f2, "start")

d.legend(H - 52, [("프록시가 읽는다", OK), ("프록시가 못 읽는다", BAD)])
d.save("12-02-termination-vs-passthrough-visibility.svg")
print("ok")
