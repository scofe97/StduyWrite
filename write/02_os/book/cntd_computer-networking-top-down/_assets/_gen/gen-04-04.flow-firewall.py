# 타입 스펙: type-architecture — 6호스트·3스위치 예제 망 위 방화벽(셋째 예) 허용 흐름과 차단/컨트롤러행 경계.
# 출처: 《Computer Networking A Top-Down Approach》 9판 §4.4.3 Figure 4.30 · OpenFlow 1.0.0 §3.3·§3.4
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, WARN, KR, MONO

W, H = 1000, 688
d = D(W, H, "OPENFLOW 1.0 · EXAMPLE 3 · FIREWALL",
      "방화벽 — s3 발 한 방향만 허용하고 나머지는 차단",
      "6호스트·3스위치 토폴로지에서 s2 방화벽 흐름 표가 10.3.*.*(s3 포워딩 전제)에서 온 한 방향 트래픽만 h3·h4 로 허용하고, "
      "s1(10.1.*.*) 등 비허용 트래픽과 역방향 응답은 빈 동작 항목으로 폐기하거나 미일치 시 컨트롤러로 올리는 경계를 보인다.",
      "단방향 허용(s3→s2→h3·h4, s3 포워딩 전제) · h3·h4 응답엔 역방향 항목 별도 필요")


def node(x, y, w, h, name, sub, kind="host", stroke=None):
    c = stroke or (INK if kind == "sw" else MUTED)
    d.box(x, y, w, h, PAPER2, c if stroke else f"{c}66", 1.3 if stroke else 1.0, 7)
    d.t(x + w / 2, y + 23, name, 13, stroke if stroke in (ACC, OK, BAD) else INK, MONO, "middle", 600)
    d.t(x + w / 2, y + 42, sub, 12, MUTED, MONO)


def port(x, y, n, c=MUTED):
    d.box(x - 11, y - 11, 22, 22, PAPER, c, 1.1, 4)
    d.t(x, y + 4, str(n), 12, c, MONO, "middle", 600)


# s2 방화벽 경계 존 (먼저 그림)
d.o.append(f'<rect x="652" y="132" width="176" height="148" rx="10" '
           f'fill="{ACC}0A" stroke="{ACC}" stroke-width="1.3" stroke-dasharray="5 4"/>')
d.t(740, 154, "s2 방화벽 경계", 13, ACC, KR, "middle", 600)

# 스위치
node(208, 176, 104, 56, "s3", "10.3.*.*", "sw", OK)
node(688, 176, 104, 56, "s2", "방화벽 표", "sw", ACC)
node(448, 328, 104, 56, "s1", "10.1.*.*", "sw", BAD)

# 호스트
node(28, 116, 116, 52, "h6", "10.3.0.6", stroke=OK)
node(28, 228, 116, 52, "h5", "10.3.0.5", stroke=OK)
node(856, 116, 116, 52, "h4", "10.2.0.4", stroke=OK)
node(856, 228, 116, 52, "h3", "10.2.0.3", stroke=OK)
node(276, 444, 120, 52, "h1", "10.1.0.1", stroke=BAD)
node(604, 444, 120, 52, "h2", "10.1.0.2", stroke=BAD)

# 포트 상자
port(194, 190, 1, OK);    port(194, 218, 2, OK);    port(284, 246, 3, MUTED); port(326, 204, 4, OK)
port(674, 204, 1, OK);    port(716, 246, 2, BAD);   port(806, 218, 3, OK);    port(806, 190, 4, OK)
port(434, 356, 1, MUTED); port(476, 398, 2, BAD);   port(524, 398, 3, BAD);   port(566, 356, 4, BAD)

# 허용 흐름 (OK 초록): h5·h6 → s3 → s2 → h3·h4
d.arrow([(144, 142), (164, 142), (164, 190), (181, 190)], OK, "ok", 1.8)
d.arrow([(144, 254), (164, 254), (164, 218), (181, 218)], OK, "ok", 1.8)
d.arrow([(339, 204), (661, 204)], OK, "ok", 2.0)
d.t(494, 190, "단방향 허용: Src 10.3.*.*", 13, OK, KR, "middle", 600)
d.arrow([(819, 190), (836, 190), (836, 142), (854, 142)], OK, "ok", 1.8)
d.arrow([(819, 218), (836, 218), (836, 254), (854, 254)], OK, "ok", 1.8)

# 비활성 s3-s1 링크
d.path("M 284 259 L 284 356 L 421 356", MUTED, 1.1)

# 비허용 흐름 (BAD 빨강): h1·h2 → s1 → s2(포트 2 앞 차단)
d.arrow([(336, 442), (336, 428), (476, 428), (476, 411)], BAD, "bad", 1.6)
d.arrow([(664, 442), (664, 428), (524, 428), (524, 411)], BAD, "bad", 1.6)
d.arrow([(579, 356), (716, 356), (716, 292)], BAD, "bad", 2.0)
# 차단 X (s2 경계 바로 아래)
d.line(709, 273, 723, 287, BAD, 2.2)
d.line(709, 287, 723, 273, BAD, 2.2)
d.t(736, 326, "비허용: Src 10.1.*.*", 13, BAD, KR, "start", 600)

# 미일치 시 컨트롤러행 vs 즉시 폐기 분기 상자
d.tone(740, 356, 232, 54, WARN, 6, "14", 1.2)
d.t(856, 378, "미일치 기본: 컨트롤러 전송", 13, WARN, KR, "middle", 600)
d.t(856, 398, "최저 우선순위 * + 빈 동작 = 즉시 폐기", 12, MUTED, KR)

# 하단 s2 방화벽 흐름 표
d.box(28, 514, 944, 102, PAPER2, RULE, 1.0, 6)
d.t(44, 536, "s2 허용 1: IP Src 10.3.*.*, Dst 10.2.0.3 → Fwd(3)", 12, OK, MONO, "start")
d.t(44, 558, "s2 허용 2: IP Src 10.3.*.*, Dst 10.2.0.4 → Fwd(4)", 12, OK, MONO, "start")
d.t(44, 580, "s2 차단  : Match * (최저 우선순위) → (빈 동작 = Drop)   [미기재 시 컨트롤러행]", 12, BAD, MONO, "start")
d.t(44, 602, "전제·한계: s3→s2 포워딩 필요 · 단방향만 허용 · 응답엔 Src 10.2.*.*, Dst 10.3.*.* → Fwd(1)", 12, WARN, KR, "start")

d.legend(632, [("단방향 허용 (10.3.*.*)", OK), ("차단 흐름", BAD), ("s2 방화벽 경계", ACC), ("미일치·단방향 주의", WARN)])
d.t(972, H - 8, "KUROSE-ROSS 9E FIG 4.30 · OPENFLOW 1.0.0 §3.3 §3.4", 8, SOFT, MONO, "end")

out = pathlib.Path(__file__).resolve().parent.parent / "04-04.flow-firewall.svg"
d.save(out)
print("→", out)
