"""Blackbox Exporter 단일 HTTP 프로브 실행과 메트릭 반환 시퀀스.

# 타입 스펙: type-sequence
"""
import importlib.util
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

try:
    from dd import Seq, ACC, OK, INFO, INK, MUTED, PAPER2, RULE, KR, MONO
except ImportError:
    _dd_src = Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _dd_src)
    _dd = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_dd)
    Seq = _dd.Seq
    ACC, OK, INFO, INK, MUTED = _dd.ACC, _dd.OK, _dd.INFO, _dd.INK, _dd.MUTED
    PAPER2, RULE, KR, MONO = _dd.PAPER2, _dd.RULE, _dd.KR, _dd.MONO


def _fam(txt):
    return KR if any("가" <= c <= "힣" for c in str(txt)) else MONO


class ProbeSeq(Seq):
    def lanes_fixed(s, items, y0=104, lane_w=216, centers=(136, 460, 784)):
        s.LX = {}
        for (nm, sub), cx in zip(items, centers):
            s.LX[nm] = cx
            s.box(cx - lane_w // 2, y0, lane_w, 44, PAPER2, RULE, 1.0)
            s.t(cx, y0 + 20, nm, 13, INK, _fam(nm), "middle", 600)
            s.t(cx, y0 + 37, sub, 11, MUTED, _fam(sub))
        s.lane_top = y0 + 44
        return s.LX

    def activation(s, actor, y_top, y_bot):
        cx = s.LX[actor]
        s.o.append(
            f'<rect x="{cx - 4}" y="{y_top}" width="8" height="{y_bot - y_top}" '
            f'fill="{PAPER2}" stroke="{MUTED}" stroke-width="0.9"/>'
        )

    def call(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, sub2=None, lsize=11):
        x1, x2 = s.LX[a], s.LX[b]
        d = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 12 * d} {y} L {x2 - 12 * d} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) // 2
        s.t(mx, y - 10, label, lsize, c, _fam(label), "middle", 600)
        if sub:
            s.t(mx, y + 18, sub, 10.5, MUTED, _fam(sub))
        if sub2:
            s.t(mx, y + 34, sub2, 10.5, MUTED, _fam(sub2))


W, H = 920, 608
d = ProbeSeq(
    W,
    H,
    "BLACKBOX EXPORTER · HTTP PROBE FLOW",
    "Blackbox Exporter 단일 HTTP 프로브 실행 시퀀스",
    "Prometheus가 /probe 요청을 보내면 Blackbox Exporter가 대상의 DNS·TCP·TLS·HTTP 단계를 측정해 probe_success와 단계별 지연 및 인증서 만료 메트릭을 반환하는 시퀀스",
    lead="단일 /probe 호출마다 DNS·TCP·TLS·HTTP 구간을 측정해 probe_success와 단계 지연을 반환합니다",
)

d.lanes_fixed(
    [
        ("Prometheus", "Scraper · :9090"),
        ("Blackbox Exporter", ":9115 /probe"),
        ("api.example.com", "DNS · HTTPS :443"),
    ],
    y0=104,
    lane_w=216,
    centers=(136, 460, 784),
)

d.rails(540)
d.activation("Blackbox Exporter", 172, 504)
d.activation("api.example.com", 224, 448)

# 1. Prometheus -> Blackbox Exporter: /probe 요청
d.call(
    "Prometheus",
    "Blackbox Exporter",
    "GET /probe?target=https://api.example.com",
    180,
    MUTED,
    mk="ar",
    sub="module=http_2xx · Timeout: 10s",
    lsize=10.5,
)

# 2~5. Blackbox Exporter -> Target: DNS / TCP / TLS / HTTP 요청
d.call(
    "Blackbox Exporter",
    "api.example.com",
    "1. DNS resolve (A)",
    232,
    INFO,
    mk="info",
    sub='phase="resolve" 0.012s',
)
d.call(
    "Blackbox Exporter",
    "api.example.com",
    "2. TCP connect :443",
    284,
    INFO,
    mk="info",
    sub='phase="connect" 0.018s',
)
d.call(
    "Blackbox Exporter",
    "api.example.com",
    "3. TLS handshake",
    336,
    INFO,
    mk="info",
    sub='phase="tls" 0.034s · cert expiry',
)
d.call(
    "Blackbox Exporter",
    "api.example.com",
    "4. HTTP GET /",
    388,
    INFO,
    mk="info",
    sub="Host: api.example.com",
)

# 6. Target -> Blackbox Exporter: HTTP 응답
d.call(
    "api.example.com",
    "Blackbox Exporter",
    "HTTP/2 200 OK",
    440,
    OK,
    mk="ok",
    dash="4 4",
    sub="processing 0.042s · transfer 0.004s",
)

# 7. Blackbox Exporter -> Prometheus: 메트릭 반환 (Focal)
d.call(
    "Blackbox Exporter",
    "Prometheus",
    "200 OK · probe_success 1",
    496,
    ACC,
    mk="acc",
    sub="probe_http_duration_seconds{phase}",
    sub2="probe_ssl_earliest_cert_expiry",
)

d.legend(
    560,
    [
        ("프로브 호출", MUTED),
        ("단계별 네트워크 측정", INFO),
        ("대상 응답", OK),
        ("메트릭 반환 (Focal)", ACC),
    ],
)

d.save("02-01.blackbox-probe-flow.svg")
