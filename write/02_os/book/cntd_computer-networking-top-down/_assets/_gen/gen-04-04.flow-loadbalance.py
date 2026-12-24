# 타입 스펙: type-architecture — 6호스트·3스위치 예제 망 위 부하 분산(둘째 예) 경로 분기와 흐름 표.
# 출처: 《Computer Networking A Top-Down Approach》 9판 §4.4.3 Figure 4.30 (부하 분산)
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, KR, MONO

W, H = 1000, 668
d = D(W, H, "OPENFLOW 1.0 · EXAMPLE 2 · LOAD BALANCING",
      "부하 분산 — 같은 목적지 10.1.*.* 를 진입 포트로 분기",
      "6호스트·3스위치 토폴로지에서 목적지가 모두 10.1.*.* 인 트래픽을 s2 가 진입 포트 3(h3)은 직통 링크(포트 2 → s1)로, "
      "진입 포트 4(h4)는 우회 링크(포트 1 → s3 → s1)로 나누어 보내고 s3·s1 표가 목적지 호스트 h1·h2 까지 완성한다.",
      "목적지가 같아도 진입 포트(3 vs 4)가 다르면 서로 다른 경로로 보냅니다")


def node(x, y, w, h, name, sub, kind="host", stroke=None):
    c = stroke or (INK if kind == "sw" else MUTED)
    d.box(x, y, w, h, PAPER2, c if stroke else f"{c}66", 1.3 if stroke else 1.0, 7)
    d.t(x + w / 2, y + 23, name, 13, stroke if stroke in (ACC, OK) else INK, MONO, "middle", 600)
    d.t(x + w / 2, y + 42, sub, 12, MUTED, MONO)


def port(x, y, n, c=MUTED):
    d.box(x - 11, y - 11, 22, 22, PAPER, c, 1.1, 4)
    d.t(x, y + 4, str(n), 12, c, MONO, "middle", 600)


# 스위치 (s2 가 분기 핵심이므로 ACC)
node(208, 176, 104, 56, "s3", "10.3.*.*", "sw", ACC)
node(688, 176, 104, 56, "s2", "10.2.*.*", "sw", ACC)
node(448, 328, 104, 56, "s1", "10.1.*.*", "sw", OK)

# 호스트
node(28, 116, 116, 52, "h6", "10.3.0.6")
node(28, 228, 116, 52, "h5", "10.3.0.5")
node(856, 116, 116, 52, "h4", "10.2.0.4", stroke=ACC)
node(856, 228, 116, 52, "h3", "10.2.0.3", stroke=OK)
node(276, 444, 120, 52, "h1", "10.1.0.1", stroke=OK)
node(604, 444, 120, 52, "h2", "10.1.0.2", stroke=OK)

# 포트 상자 (22x22, 12px mono)
port(194, 190, 1, MUTED); port(194, 218, 2, MUTED); port(284, 246, 3, ACC); port(326, 204, 4, ACC)
port(674, 204, 1, ACC);   port(716, 246, 2, OK);    port(806, 218, 3, OK);  port(806, 190, 4, ACC)
port(434, 356, 1, ACC);   port(476, 398, 2, OK);    port(524, 398, 3, OK);  port(566, 356, 4, OK)

# 비활성 링크 (h6·h5 ↔ s3)
d.path("M 144 142 L 164 142 L 164 190 L 181 190", MUTED, 1.1)
d.path("M 144 254 L 164 254 L 164 218 L 181 218", MUTED, 1.1)

# 경로 A (OK 초록): h3 → s2(포트 3→2) → s1(포트 4) → h1·h2
d.arrow([(854, 254), (836, 254), (836, 218), (819, 218)], OK, "ok", 1.9)
d.arrow([(716, 259), (716, 356), (579, 356)], OK, "ok", 2.0)
d.t(732, 316, "포트 3 입력 → 직통", 13, OK, KR, "start", 600)

# 경로 B (ACC 주황 · focal): h4 → s2(포트 4→1) → s3(포트 4→3) → s1(포트 1)
d.arrow([(854, 142), (836, 142), (836, 190), (819, 190)], ACC, "acc", 1.9)
d.arrow([(661, 204), (339, 204)], ACC, "acc", 2.0)
d.t(500, 190, "포트 4 입력 → s3 우회", 13, ACC, KR, "middle", 600)
d.arrow([(284, 259), (284, 356), (421, 356)], ACC, "acc", 2.0)

# 공통 목적지 전달 (s1 → h1·h2)
d.arrow([(476, 411), (476, 428), (336, 428), (336, 442)], OK, "ok", 1.8)
d.arrow([(524, 411), (524, 428), (664, 428), (664, 442)], OK, "ok", 1.8)

# 하단 완성 흐름 표 (s2 · s3 · s1)
d.box(28, 514, 944, 80, PAPER2, RULE, 1.0, 6)
d.t(44, 536, "s2: Ingress Port 3, Dst 10.1.*.* → Fwd(2)   |   Ingress Port 4, Dst 10.1.*.* → Fwd(1)", 12, ACC, MONO, "start")
d.t(44, 558, "s3: Ingress Port 4, Dst 10.1.*.* → Fwd(3)   (우회 중계)", 12, MUTED, MONO, "start")
d.t(44, 580, "s1: Dst 10.1.0.1 → Fwd(2)   |   Dst 10.1.0.2 → Fwd(3)   (최종 전달)", 12, OK, MONO, "start")

d.legend(612, [("h4 우회 경로 (Port 4 · 핵심)", ACC), ("h3 직통 및 최종 전달 (Port 3)", OK), ("비활성 링크", MUTED)])
d.t(972, H - 8, "KUROSE-ROSS 9E FIG 4.30 · EXAMPLE 2", 8, SOFT, MONO, "end")

out = pathlib.Path(__file__).resolve().parent.parent / "04-04.flow-loadbalance.svg"
d.save(out)
print("→", out)
