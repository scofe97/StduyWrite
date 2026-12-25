# 02-03.pick-unit-l4-l7 — 백엔드를 고를 기회가 몇 번인가 (L4 연결당 1회 vs L7 요청마다)
# 본문 요구: L4(kube-proxy·IPVS)는 연결이 맺어질 때 5-tuple 로 1회만 백엔드를 고른다.
#           L7 은 요청마다 고르며, 같은 풀 내 요청 분배와 URL 경로 라우팅 둘로 나뉜다.
# 타입 스펙: type-swimlane — 가로 레인 셋, 첫 칸(고르는 기준) + 결과 칸 셋.
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, WARN, BAD, INFO, OK, PAPER, PAPER2, KR, MONO

W, H = 920, 488
d = D(W, H, "L4 VS L7 · HOW OFTEN A BACKEND IS PICKED",
      "백엔드를 고를 기회가 몇 번인가",
      "L4 는 연결이 맺어질 때 5-tuple 로 한 번만 백엔드를 고르므로 그 연결 위의 요청은 모두 같은 Pod 로 간다. "
      "L7 은 요청마다 고르므로 같은 풀 내 요청 분배와 URL 경로 라우팅이 가능하다.",
      lead="세 레인 모두 TCP 연결 하나 위에 요청 셋을 실어 보낸다")

HX, HW = 140, 124
CX, CW, STRIDE = 280, 188, 204
COL = [CX + i * STRIDE for i in range(3)]
BANDS = [104, 208, 312]
BH, CELLH = 84, 60
LABEL_X = 16


def cell(x, y, w, top, sub, c, sub_c, focal=False):
    d.tone(x, y, w, CELLH, ACC if focal else c, 6, "14" if focal else "12", 1.4 if focal else 1.2)
    is_mono_t = all(ord(ch) < 128 or ch in '·-' for ch in top)
    d.t(x + w / 2, y + 26, top, 13, ACC if focal else c, MONO if is_mono_t else KR, "middle", 600)
    is_mono_s = all(ord(ch) < 128 for ch in sub)
    d.t(x + w / 2, y + 46, sub, 12, sub_c, MONO if is_mono_s else KR)


def lane(band, label, sublabel, head, rows, c, focal=False):
    y = band + (BH - CELLH) // 2
    d.t(LABEL_X, band + 34, label, 12, c, MONO if all(ord(ch) < 128 for ch in label) else KR, "start", 600)
    d.t(LABEL_X, band + 54, sublabel, 12, SOFT, KR, "start")
    cell(HX, y, HW, head[0], head[1], WARN if not focal else ACC, MUTED, focal)
    for i, (top, sub) in enumerate(rows):
        cell(COL[i], y, CW, top, sub, c, MUTED)
        prev = HX + HW if i == 0 else COL[i - 1] + CW
        d.arrow([(prev + 6, y + CELLH // 2), (COL[i] - 8, y + CELLH // 2)],
                c, "info" if c is INFO else "ok", 1.4)


lane(BANDS[0], "L4", "kube-proxy · IPVS", ("5-tuple", "연결당 1회"),
     [("요청 1", "Pod A"), ("요청 2", "Pod A"), ("요청 3", "Pod A")], INFO, focal=True)
d.line(16, 196, W - 16, 196, RULE, 1.0)

lane(BANDS[1], "L7 · 분배", "같은 백엔드 풀", ("HTTP 요청", "요청마다"),
     [("요청 1", "Pod A"), ("요청 2", "Pod B"), ("요청 3", "Pod C")], OK)
d.line(16, 300, W - 16, 300, RULE, 1.0)

lane(BANDS[2], "L7 · 라우팅", "URL 경로 선택", ("URL 경로", "요청마다"),
     [("GET /api", "api 서비스"), ("GET /img", "img 서비스"), ("GET /api", "api 서비스")], OK)

d.t(HX + HW / 2, 412, "여기가 갈리는 축", 12, ACC, KR, "middle", 600)

d.legend(436, [("연결당 1회 (L4)", ACC), ("요청마다 (L7)", WARN), ("고정된 목적지", INFO), ("갈리는 목적지", OK)])
d.save("02-03.pick-unit-l4-l7.svg")
print("ok pick-unit-l4-l7")
