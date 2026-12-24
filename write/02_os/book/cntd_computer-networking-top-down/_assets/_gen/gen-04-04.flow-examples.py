# 타입 스펙: type-architecture — 6호스트·3스위치 예제 망 위 단순 포워딩(첫째 예) 경로와 흐름 표.
# 출처: 《Computer Networking A Top-Down Approach》 9판 §4.4.3 Figure 4.30 (단순 포워딩)
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, BAD, KR, MONO

W, H = 1000, 668
d = D(W, H, "OPENFLOW 1.0 · EXAMPLE 1 · SIMPLE FORWARDING",
      "단순 포워딩 — 직통 링크 대신 s3 → s1 → s2 우회",
      "패킷 스위치 셋과 호스트 여섯으로 이루어진 예제 망에서 첫째 예 단순 포워딩을 보인다. "
      "h5·h6 에서 h3·h4 로 가는 패킷이 s3-s2 직통 링크를 비우고 s3(포트 3) → s1(포트 1→4) → s2(포트 2→3·4) 경로로 전달된다.",
      "주황 경로가 첫째 예입니다 — h5·h6 → s3 → s1 → s2 → h3·h4 (직통 링크 미사용)")


def node(x, y, w, h, name, sub, kind="host", stroke=None):
    c = stroke or (INK if kind == "sw" else MUTED)
    d.box(x, y, w, h, PAPER2, c if stroke else f"{c}66", 1.3 if stroke else 1.0, 7)
    d.t(x + w / 2, y + 23, name, 13, ACC if stroke == ACC else INK, MONO, "middle", 600)
    d.t(x + w / 2, y + 42, sub, 12, MUTED, MONO)


def port(x, y, n, c=MUTED):
    d.box(x - 11, y - 11, 22, 22, PAPER, c, 1.1, 4)
    d.t(x, y + 4, str(n), 12, c, MONO, "middle", 600)


# 스위치 (s3, s2, s1)
node(208, 176, 104, 56, "s3", "10.3.*.*", "sw", ACC)
node(688, 176, 104, 56, "s2", "10.2.*.*", "sw", ACC)
node(448, 328, 104, 56, "s1", "10.1.*.*", "sw", ACC)

# 호스트 (h6, h5, h4, h3, h1, h2)
node(28, 116, 116, 52, "h6", "10.3.0.6", stroke=ACC)
node(28, 228, 116, 52, "h5", "10.3.0.5", stroke=ACC)
node(856, 116, 116, 52, "h4", "10.2.0.4", stroke=ACC)
node(856, 228, 116, 52, "h3", "10.2.0.3", stroke=ACC)
node(276, 444, 120, 52, "h1", "10.1.0.1")
node(604, 444, 120, 52, "h2", "10.1.0.2")

# 포트 상자 (22x22, 12px mono — 링크 끝이 상자 바깥 변에 닿아 글자와 선이 겹치지 않음)
# s3: 1=h6 2=h5 3=s1 4=s2
port(194, 190, 1, ACC); port(194, 218, 2, ACC); port(284, 246, 3, ACC); port(326, 204, 4, BAD)
# s2: 1=s3 2=s1 3=h3 4=h4
port(674, 204, 1, BAD); port(716, 246, 2, ACC); port(806, 218, 3, ACC); port(806, 190, 4, ACC)
# s1: 1=s3 2=h1 3=h2 4=s2
port(434, 356, 1, ACC); port(476, 398, 2, MUTED); port(524, 398, 3, MUTED); port(566, 356, 4, ACC)

# 첫째 예 호스트 구간 강조 (h6·h5 → s3, s2 → h3·h4)
d.arrow([(144, 142), (164, 142), (164, 190), (181, 190)], ACC, "acc", 1.8)
d.arrow([(144, 254), (164, 254), (164, 218), (181, 218)], ACC, "acc", 1.8)
d.arrow([(819, 190), (836, 190), (836, 142), (854, 142)], ACC, "acc", 1.8)
d.arrow([(819, 218), (836, 218), (836, 254), (854, 254)], ACC, "acc", 1.8)

# 미사용 호스트 링크 (s1 ↔ h1·h2)
d.path("M 476 411 L 476 428 L 336 428 L 336 444", MUTED, 1.2)
d.path("M 524 411 L 524 428 L 664 428 L 664 444", MUTED, 1.2)

# 스위치 간 첫째 예 경로 (s3:3 → s1:1, s1:4 → s2:2)
d.arrow([(284, 259), (284, 356), (421, 356)], ACC, "acc", 2.0)
d.arrow([(579, 356), (716, 356), (716, 259)], ACC, "acc", 2.0)

# 일부러 비워 두는 직통 링크 (s3:4 ↔ s2:1)
d.path("M 339 204 L 661 204", BAD, 1.5, dash="6 5")
d.t(500, 190, "직통 링크 미사용", 13, BAD, KR, "middle", 600)

d.t(500, 294, "원격 컨트롤러가 세 스위치 표를 함께 설치", 13, MUTED, KR)

# 하단 핵심 흐름 표 요약
d.box(28, 514, 944, 80, PAPER2, RULE, 1.0, 6)
d.t(44, 536, "s3: IP Src 10.3.*.*, Dst 10.2.*.* → Fwd(3)", 12, ACC, MONO, "start")
d.t(44, 558, "s1: Ingress Port 1, Src 10.3.*.*, Dst 10.2.*.* → Fwd(4)", 12, ACC, MONO, "start")
d.t(44, 580, "s2: Ingress Port 2, Dst 10.2.0.3 → Fwd(3)  |  Dst 10.2.0.4 → Fwd(4)", 12, ACC, MONO, "start")

d.legend(612, [("첫째 예 포워딩 경로 (호스트 포함)", ACC), ("미사용 직통 링크", BAD), ("비활성 링크·포트", MUTED)])
d.t(972, H - 8, "KUROSE-ROSS 9E FIG 4.30 · EXAMPLE 1", 8, SOFT, MONO, "end")

out = pathlib.Path(__file__).resolve().parent.parent / "04-04.flow-examples.svg"
d.save(out)
print("→", out)
