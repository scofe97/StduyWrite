#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""HAProxy 단일 워커 프로세스 이벤트 루프와 핵심 5대 섹션 요청 처리 흐름.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO
except ModuleNotFoundError:
    _home = pathlib.Path(str(pathlib.Path.home()).split("/.agy-homes/")[0])
    _prim = _home / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 536
LEG_Y = 488
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = D(
    W,
    H,
    "PROXY · 00-01 · HAPROXY ARCHITECTURE",
    "HAProxy 설정 섹션과 단일 워커 요청 흐름",
    "클라이언트 HTTPS 요청이 VIP 192.0.2.20:13100 으로 들어와 HAProxy 단일 워커 프로세스(nbthread 이벤트 루프) 내부의 "
    "global 전역 설정과 defaults 상속을 거쳐 frontend(TLS 종료·분기)와 backend(server 선택·능동 검사)를 지나 "
    "원본 호스트 log1(192.0.2.21:3100)·log2(192.0.2.22:3100) 두 대로 전달되는 구조를 보인다.",
    lead="시작: 클라이언트 HTTPS 요청이 VIP(192.0.2.20:13100)로 진입해 frontend·backend 를 거쳐 원본 2대로 전달됩니다.",
)


def zone(x, y, w, h, label):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="rgba(245,245,243,0.02)" stroke="{RULE}" stroke-width="1.0" stroke-dasharray="4 3"/>'
    )
    d.t(x + 12, y + 20, label, 13, MUTED, KR, "start", 600)


# 1. Execution Zones (drawn first: bg -> zones -> arrows -> nodes)
zone(16, 100, 176, 368, "클라이언트")
zone(244, 100, 452, 368, "HAProxy 단일 워커 프로세스")
zone(748, 100, 196, 368, "원본 풀 (2대)")

# Inner pool container for log1 + log2 inside Origin zone
d.o.append(
    f'<rect x="764" y="212" width="164" height="212" rx="8" '
    f'fill="rgba(63,185,140,0.05)" stroke="{OK}" stroke-width="1.1"/>'
)

# 2. Orthogonal Connectors (drawn before boxes; lengths 44..88px, ratio 2.0 < 4)
# defaults -> frontend / backend inheritance (straight vertical, len=44px)
d.arrow([(356, 232), (356, 276)], MUTED, "ar", 1.2, dash="4 3")
d.arrow([(592, 232), (592, 276)], MUTED, "ar", 1.2, dash="4 3")

# 1: Client -> frontend (horizontal, len=88px)
d.arrow([(176, 324), (264, 324)], INFO, "info", 1.6)
# 2: frontend -> backend (horizontal, len=56px)
d.arrow([(448, 324), (504, 324)], ACC, "acc", 1.6)
# 3: backend -> origin pool (horizontal, len=88px)
d.arrow([(676, 300), (764, 300)], OK, "ok", 1.6)
# 4: backend active check -> origin pool (horizontal dashed, len=88px)
d.arrow([(676, 352), (764, 352)], WARN, "warn", 1.4, dash="5 3")

# 3. Nodes
# Client box (x=32..176, y=276..372)
d.tone(32, 276, 144, 96, INFO, r=6, op="14", sw=1.2)
d.t(104, 302, "log-collector", 13, INK, MONO, "middle", 600)
d.t(104, 326, "시작: HTTPS", 13, INFO, KR, "middle", 600)
d.t(104, 350, "192.0.2.20:13100", 12, MUTED, MONO, "middle")

# global bar inside HAProxy zone (process-wide, x=264..676, y=132..176)
d.box(264, 132, 412, 44, PAPER2, RULE, 1.0)
d.t(470, 151, "global (프로세스 전역 설정)", 13, INK, KR, "middle", 600)
d.t(470, 169, "nbthread · maxconn · stats", 12, MUTED, MONO, "middle")

# defaults box inside HAProxy zone (x=324..616, y=188..232)
d.box(324, 188, 292, 44, PAPER2, RULE, 1.0)
d.t(470, 207, "defaults", 13, INK, MONO, "middle", 600)
d.t(470, 225, "mode · timeout 기본값", 13, MUTED, KR, "middle")

# frontend box — FOCAL 1 (ACC, x=264..448, y=276..372)
d.tone(264, 276, 184, 96, ACC, r=6, op="14", sw=1.6)
d.t(356, 302, "frontend", 13, ACC, MONO, "middle", 600)
d.t(356, 326, "bind 192.0.2.20:13100", 12, INK, MONO, "middle")
d.t(356, 350, "TLS 복호화 · 분기", 13, MUTED, KR, "middle")

# backend box (OK, x=504..676, y=276..372)
d.tone(504, 276, 172, 96, OK, r=6, op="14", sw=1.2)
d.t(590, 302, "backend", 13, OK, MONO, "middle", 600)
d.t(590, 326, "server · check", 12, INK, MONO, "middle")
d.t(590, 350, "timeout", 12, MUTED, MONO, "middle")

# listen shorthand bar (x=264..676, y=400..448)
d.o.append(
    f'<rect x="264" y="400" width="412" height="48" rx="6" '
    f'fill="{PAPER2}" stroke="{RULE}" stroke-width="0.9" stroke-dasharray="4 3"/>'
)
d.t(470, 420, "listen (frontend+backend 합본)", 13, INK, KR, "middle", 600)
d.t(470, 439, "분기 없는 순수 TCP 전달용", 13, MUTED, KR, "middle")

# Origin server 1: log1 (x=776..916, y=228..312)
d.box(776, 228, 140, 84, PAPER2, OK, 1.2)
d.t(846, 252, "log1", 13, INK, MONO, "middle", 600)
d.t(846, 274, "192.0.2.21:3100", 12, OK, MONO, "middle", 600)
d.t(846, 296, "/ready", 12, MUTED, MONO, "middle")

# Origin server 2: log2 (x=776..916, y=328..412)
d.box(776, 328, 140, 84, PAPER2, OK, 1.2)
d.t(846, 352, "log2", 13, INK, MONO, "middle", 600)
d.t(846, 374, "192.0.2.22:3100", 12, OK, MONO, "middle", 600)
d.t(846, 396, "/ready", 12, MUTED, MONO, "middle")

# 4. Connector labels (placed clear of lines & boxes)
d.t(470, 260, "상속", 13, MUTED, KR, "middle")
d.t(220, 310, "1 수신", 13, INFO, KR, "middle", 600)
d.t(476, 310, "2 분기", 13, ACC, KR, "middle", 600)
d.t(720, 286, "3 전달", 13, OK, KR, "middle", 600)
d.t(720, 372, "4 검사", 13, WARN, KR, "middle", 600)

# 5. Legend
d.legend(
    LEG_Y,
    [
        ("요청 유입", INFO),
        ("진입 경계 (focal)", ACC),
        ("전달·원본", OK),
        ("능동 검사", WARN),
    ],
)

out_path = ASSETS / "00-01.haproxy-architecture-pipeline.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
