#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: Spring Boot 3.5 Reference — Kubernetes Probes(Lifecycle), Graceful Shutdown, Kubernetes Container Lifecycle
# 타입 스펙: type-sequence
"""Kubernetes Pod 종료 시 preStop·Endpoints 제거·SIGTERM·Readiness 503·우아한 종료 시퀀스.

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
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W = 920
LANE_W = 176
NAMES = [
    ("kubelet", "Node Agent"),
    ("Endpoints · Ingress", "kube-proxy"),
    ("Spring Boot App", ":8080 · :8081"),
    ("In-Flight Request", "진행 중 요청"),
]
LANES_Y = 96

# 4px 격자 등간격 레인 중심 x (stride = 232)
CX = [112 + 232 * i for i in range(len(NAMES))]
KUB, END, APP, REQ = CX

# 세로 배치 (4px 격자, 칩과 활성 막대 겹침 없음)
Y0 = 176   # kubelet -> Endpoints: Pod Terminating (async)
Y1 = 228   # kubelet -> App: preStop sleep (병렬)
Y2 = 276   # Endpoints state chip: 신규 유입 차단
Y3 = 328   # kubelet -> App: SIGTERM
Y4 = 384   # App 2-line state chip: REFUSING_TRAFFIC / /health/readiness 503
Y5 = 448   # App -> In-Flight: connector.pause()
Y6 = 500   # In-Flight -> App: HTTP 200 완료 (timeout-per-shutdown-phase)
Y7 = 556   # App state chip: 풀·컨텍스트 정상 종료

BOTTOM = Y7 + 28
LEGEND_Y = BOTTOM + 16
H = LEGEND_Y + 44

d = D(
    W,
    H,
    "SEQUENCE · K8S GRACEFUL SHUTDOWN",
    "K8s 프로브와 Spring Boot 우아한 종료 순서",
    "Pod 종료 시작 후 preStop 대기와 Endpoints 제거가 병렬로 진행되고, SIGTERM 수신 뒤 ReadinessState가 REFUSING_TRAFFIC(503)으로 전환되며 진행 중 요청이 완료된 뒤 컨텍스트가 종료되는 시퀀스",
    "preStop 대기로 Endpoints 전파 지연을 흡수한 뒤 SIGTERM과 REFUSING_TRAFFIC 전환으로 진행 중 요청을 완료한다",
)

# 비동기 fire-and-forget 용 열린 화살촉 마커 추가
open_marker = (
    f'<marker id="open-info" viewBox="0 0 8 8" refX="7" refY="4" '
    f'markerWidth="7" markerHeight="7" orient="auto">'
    f'<polyline points="1 1, 7 4, 1 7" fill="none" stroke="{INFO}" stroke-width="1.4"/>'
    f'</marker>'
)
idx_defs_end = d.o.index("</defs>")
d.o.insert(idx_defs_end, open_marker)

# 1. 레인 머리 (focal: Spring Boot App 한 곳)
for i, (nm, sub) in enumerate(NAMES):
    x = CX[i]
    if i == 2:
        d.o.append(
            f'<rect x="{x - LANE_W / 2}" y="{LANES_Y}" width="{LANE_W}" height="44" '
            f'rx="6" fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>'
        )
    else:
        d.box(x - LANE_W / 2, LANES_Y, LANE_W, 44, PAPER2, RULE, 1.0)
    nm_kr = any("가" <= ch <= "힣" for ch in nm)
    sub_kr = any("가" <= ch <= "힣" for ch in sub)
    d.t(x, LANES_Y + 19, nm, 13 if nm_kr else 12.5, INK, KR if nm_kr else MONO, "middle", 600)
    d.t(x, LANES_Y + 36, sub, 12.5 if sub_kr else 11, MUTED, KR if sub_kr else MONO)

# 2. 생명선
for x in CX:
    d.line(x, LANES_Y + 48, x, BOTTOM, RULE, 1.0, "3 6")


# 3. 활성 막대 (모든 상태 칩과 y 구간 분리)
def bar(x, y0, y1):
    d.o.append(
        f'<rect x="{x - 4}" y="{y0}" width="8" height="{y1 - y0}" '
        f'fill="{PAPER2}" stroke="{MUTED}" stroke-width="0.8"/>'
    )


bar(END, Y0 - 8, Y0 + 16)    # Endpoints 제거 전파 (Y2=276 칩과 80px 이격)
bar(APP, Y1 - 8, Y1 + 12)    # preStop 대기 (Y3과 이격)
bar(APP, Y3 - 8, Y3 + 12)    # SIGTERM 수신 (Y4=384 칩 top=362와 22px 이격)
bar(APP, Y5 - 8, Y6 + 12)    # 드레인 구간 (Y4 bottom=406과 34px, Y7 top=544와 32px 이격)
bar(REQ, Y0 - 8, Y6 + 12)    # 기존 진행 중 요청 수명


# 4. 메시지·상태 칩 헬퍼
def call(a, b, label, y, sub=None, c=MUTED, mk="ar", dash=None, end_pad=8):
    x1, x2 = CX[a], CX[b]
    s = 1 if x2 > x1 else -1
    d.path(f"M {x1 + 6 * s} {y} L {x2 - end_pad * s} {y}", c, 1.5, m=mk, dash=dash)
    # 0 -> 2 호출은 lane 0과 lane 1 사이 빈 구간에 배치해 lane 1 생명선 충돌 회피
    mx = (CX[0] + CX[1]) / 2 if (a == 0 and b == 2) else (x1 + x2) / 2
    l_kr = any("가" <= ch <= "힣" for ch in label)
    d.t(mx, y - 8, label, 13 if l_kr else 12, INK if c == MUTED else c, KR if l_kr else MONO, "middle", 600)
    if sub:
        s_kr = any("가" <= ch <= "힣" for ch in sub)
        d.t(mx, y + 16, sub, 12.5 if s_kr else 11.5, MUTED, KR if s_kr else MONO)


def ret(a, b, label, y, sub, c, mk):
    x1, x2 = CX[a], CX[b]
    s = 1 if x2 > x1 else -1
    d.path(f"M {x1 + 6 * s} {y} L {x2 - 8 * s} {y}", c, 1.5, m=mk, dash="6 4")
    mx = (x1 + x2) / 2
    l_kr = any("가" <= ch <= "힣" for ch in label)
    d.t(mx, y - 8, label, 13 if l_kr else 12, c, KR if l_kr else MONO, "middle", 600)
    if sub:
        s_kr = any("가" <= ch <= "힣" for ch in sub)
        d.t(mx, y + 16, sub, 12.5 if s_kr else 11.5, MUTED, KR if s_kr else MONO)


def state_chip(lane_idx, y, txt, c, sub=None):
    x = CX[lane_idx]
    kr = any("가" <= ch <= "힣" for ch in txt)
    sz = 13 if kr else 12
    tw1 = sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in txt)
    if sub:
        skr = any("가" <= ch <= "힣" for ch in sub)
        ssz = 12 if skr else 11
        tw2 = sum(ssz if "가" <= ch <= "힣" else ssz * 0.62 for ch in sub)
        w = int((max(tw1, tw2) + 24 + 3) // 4 * 4)
        h = 44
        d.o.append(
            f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" '
            f'rx="4" fill="{PAPER}" stroke="{c}" stroke-width="1.1"/>'
        )
        d.t(x, y - 4, txt, sz, c, KR if kr else MONO, "middle", 600)
        d.t(x, y + 14, sub, ssz, MUTED, KR if skr else MONO)
    else:
        w = int((tw1 + 24 + 3) // 4 * 4)
        h = 24
        d.o.append(
            f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" '
            f'rx="4" fill="{PAPER}" stroke="{c}" stroke-width="1.1"/>'
        )
        d.t(x, y + 4, txt, sz, c, KR if kr else MONO, "middle", 600)


# 5. 시퀀스 메시지 · 상태 칩
call(0, 1, "Pod Terminating", Y0, "Endpoints 제거 (병렬)", INFO, "open-info", dash="5 4", end_pad=2)
call(0, 2, "preStop sleep", Y1, "전파 지연 대기", WARN, "warn")
state_chip(1, Y2, "신규 트래픽 차단", OK)
call(0, 2, "SIGTERM", Y3, "doClose() 시작", ACC, "acc")
state_chip(2, Y4, "REFUSING_TRAFFIC", WARN, "/health/readiness 503")
call(2, 3, "connector.pause()", Y5, "신규 거절 · 드레인", INFO, "info")
ret(3, 2, "HTTP 200 완료", Y6, "timeout-per-shutdown-phase", OK, "ok")
state_chip(2, Y7, "풀·컨텍스트 정상 종료", OK)

# 6. 범례
d.legend(
    LEGEND_Y,
    [
        ("SIGTERM · 대상 앱", ACC),
        ("전파 · 드레인", INFO),
        ("preStop · 503 전환", WARN),
        ("차단 · 정상 종료", OK),
    ],
)

out = ASSETS / "01-01.k8s-probe-graceful-shutdown.svg"
d.save(str(out))
print(f"생성 완료: {out} ({W}x{H})")
