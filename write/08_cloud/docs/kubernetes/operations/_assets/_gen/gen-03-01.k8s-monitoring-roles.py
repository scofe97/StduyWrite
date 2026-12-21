#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture — 컨트롤 플레인·워커 노드·클러스터 수집 계층·소비·저장 계층 4개 구획(zone)을 두고, K8s 모니터링 5개 수집 계층(컨트롤 플레인 컴포넌트·kube-state-metrics·cAdvisor·node-exporter·metrics-server)이 어떤 엔드포인트(/metrics, /metrics/cadvisor, /metrics/resource, /stats/summary, metrics.k8s.io)를 노출·수집해 장기 저장(Prometheus·Grafana)과 단기 소비(kubectl top·HPA)로 갈리는지 번호 화살표 1~7로 그린다. focal 은 통합 스크레이프·TSDB 허브인 Prometheus.
"""K8s 모니터링 5개 수집 계층 역할 지도 (컨트롤 플레인 · 워커 노드 · 수집 · 소비/저장).

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, INK, MUTED, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 588
assert W % 4 == 0 and H % 4 == 0


def zone(d, x, y, w, h, label, size=12.5, c=MUTED):
    """dd-primitives D.zone 동일 구현(점선 경계 위 paper 마스크)."""
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    kr = any("가" <= ch <= "힣" for ch in str(label))
    tw = sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(label)) + 16
    d.o.append(
        f'<rect x="{x + 12}" y="{y - size * 0.75}" width="{tw}" height="{size * 1.5}" fill="{PAPER}"/>'
    )
    d.t(x + 20, y + size * 0.35, label, size, c, KR if kr else MONO, "start", 600)


def fit(txt, size, limit):
    w = sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in txt)
    assert w <= limit, (txt, round(w, 1), limit)


def draw_node(d, rect, title, sub1, sub2=None, col=INFO, focal=False, ts=None, ss=11.5):
    x, y, w, h = rect
    cx = x + w // 2
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
            f'fill="{col}1F" stroke="{col}" stroke-width="1.6"/>'
        )
    else:
        d.tone(x, y, w, h, col, r=6, op="14", sw=1.2)
    ft = KR if any("가" <= c <= "힣" for c in title) else MONO
    ts = ts or (13 if ft == KR else 12)
    fit(title, ts, w - 12)
    if sub2:
        f1 = KR if any("가" <= c <= "힣" for c in sub1) else MONO
        f2 = KR if any("가" <= c <= "힣" for c in sub2) else MONO
        s1 = 12.5 if f1 == KR else ss
        s2 = 12.5 if f2 == KR else ss
        fit(sub1, s1, w - 10)
        fit(sub2, s2, w - 10)
        ty = y + h // 2 - 15
        d.t(cx, ty, title, ts, col if focal else INK, ft, weight=600)
        d.t(cx, ty + 19, sub1, s1, MUTED, f1)
        d.t(cx, ty + 37, sub2, s2, col if focal else MUTED, f2, weight=600 if focal else 400)
    else:
        f1 = KR if any("가" <= c <= "힣" for c in sub1) else MONO
        s1 = 12.5 if f1 == KR else ss
        fit(sub1, s1, w - 10)
        d.t(cx, y + h // 2 - 3, title, ts, col if focal else INK, ft, weight=600)
        d.t(cx, y + h // 2 + 15, sub1, s1, MUTED, f1)


d = D(
    W,
    H,
    "ARCHITECTURE · 03-01 §2",
    "K8s 모니터링 5개 수집 계층 역할 지도",
    "컨트롤 플레인(etcd, kube-scheduler, kube-controller-manager, kube-apiserver), 워커 노드(node-exporter, kubelet 내장 cAdvisor), 클러스터 수집 계층(kube-state-metrics, metrics-server), 소비·저장 계층(Prometheus, Grafana, kubectl top·HPA) 네 구획 사이에서 /metrics, /metrics/cadvisor, /metrics/resource, /stats/summary, metrics.k8s.io 경로로 메트릭이 흐르는 구조를 보여준다.",
    lead="단기 소비(metrics-server → kubectl top·HPA)와 장기 저장(Prometheus → Grafana)은 별개 경로로 나뉩니다",
)

# ── 4개 구획 (모든 좌표 4의 배수, Gap 1=148px · Gap 2=152px) ────────────────
# Col 1: x=16..252 (w=236) | Gap 1: x=252..392 (w=140)
# Col 2: x=392..608 (w=216) | Gap 2: x=608..748 (w=140)
# Col 3: x=748..944 (w=196)
Z_CP = (16, 108, 236, 224)     # 컨트롤 플레인 (y=108..332)
Z_WK = (16, 356, 236, 168)     # 워커 노드 (y=356..524)
Z_CL = (392, 204, 216, 320)    # 클러스터 수집 계층 (y=204..524)
Z_CS = (748, 108, 196, 416)    # 소비·저장 계층 (y=108..524)

zone(d, *Z_CP, "컨트롤 플레인")
zone(d, *Z_WK, "워커 노드")
zone(d, *Z_CL, "클러스터 수집 계층")
zone(d, *Z_CS, "소비 · 저장 계층")

# ── 노드 좌표 ───────────────────────────────────────────────────────────────
# 컨트롤 플레인 (inner x=28..240, w=212)
N_ETCD = (28, 128, 212, 42)
N_SCHD = (28, 178, 212, 42)
N_CTRL = (28, 228, 212, 42)
N_API = (28, 278, 212, 42)

# 워커 노드 (inner x=28..240, w=212)
N_NEXP = (28, 376, 212, 52)
N_KBLT = (28, 440, 212, 72)

# 클러스터 수집 계층 (inner x=412..584, w=172)
N_KSM = (412, 236, 172, 76)
N_MS = (412, 440, 172, 72)

# 소비·저장 계층 (inner x=760..932, w=172)
N_PROM = (760, 128, 172, 168)   # focal
N_GRAF = (760, 324, 172, 60)
N_TOP = (760, 440, 172, 72)

# ── 화살표 (노드보다 먼저 그림, 직각만 사용, 교차 0건) ─────────────────────
# 1: 컨트롤 플레인 4개 컴포넌트 /metrics -> Prometheus (y=148)
BUS_CP_X = 272
d.line(N_ETCD[0] + N_ETCD[2], 148, BUS_CP_X, 148, INFO, 1.3)
d.line(N_SCHD[0] + N_SCHD[2], 200, BUS_CP_X, 200, INFO, 1.3)
d.line(N_CTRL[0] + N_CTRL[2], 248, BUS_CP_X, 248, INFO, 1.3)
d.line(N_API[0] + N_API[2], 288, BUS_CP_X, 288, INFO, 1.3)
d.line(BUS_CP_X, 148, BUS_CP_X, 288, INFO, 1.3)
d.arrow([(BUS_CP_X, 148), (N_PROM[0] - 2, 148)], INFO, m="info", sw=1.6)
for jy in (148, 200, 248):
    d.o.append(f'<circle cx="{BUS_CP_X}" cy="{jy}" r="2.6" fill="{INFO}"/>')

# 2: kube-apiserver -> kube-state-metrics (점선 watch)
Y_WATCH = 304
d.arrow(
    [(N_API[0] + N_API[2], Y_WATCH), (328, Y_WATCH), (328, 272), (N_KSM[0] - 2, 272)],
    INFO,
    m="info",
    sw=1.3,
    dash="4 3",
)

# 3: kube-state-metrics -> Prometheus (:8080 /metrics)
d.arrow(
    [(N_KSM[0] + N_KSM[2], 260), (620, 260), (620, 232), (N_PROM[0] - 2, 232)],
    INFO,
    m="info",
    sw=1.6,
)

# 4: node-exporter (:9100 /metrics) + kubelet /metrics/cadvisor -> Prometheus
BUS_WK_X = 288
d.line(N_NEXP[0] + N_NEXP[2], 392, BUS_WK_X, 392, OK, 1.4)
d.path(f"M {N_KBLT[0] + N_KBLT[2]} 456 L {BUS_WK_X} 456 L {BUS_WK_X} 392", OK, 1.4)
d.o.append(f'<circle cx="{BUS_WK_X}" cy="392" r="2.6" fill="{OK}"/>')
d.arrow(
    [(BUS_WK_X, 392), (692, 392), (692, 268), (N_PROM[0] - 2, 268)],
    OK,
    m="ok",
    sw=1.6,
)

# 5: kubelet /metrics/resource -> metrics-server (v0.6.x+)
Y_MS_IN = 484
d.arrow([(N_KBLT[0] + N_KBLT[2], Y_MS_IN), (N_MS[0] - 2, Y_MS_IN)], WARN, m="warn", sw=1.6)

# 6: metrics-server -> kubectl top · HPA (metrics.k8s.io, APIService 집계)
Y_MS_OUT = 476
d.arrow([(N_MS[0] + N_MS[2], Y_MS_OUT), (N_TOP[0] - 2, Y_MS_OUT)], WARN, m="warn", sw=1.6)

# 7: Prometheus -> Grafana (PromQL 질의)
X_PG = N_PROM[0] + N_PROM[2] // 2
d.arrow([(X_PG, N_PROM[1] + N_PROM[3]), (X_PG, N_GRAF[1] - 2)], OK, m="ok", sw=1.5)

# ── 노드 상자 ───────────────────────────────────────────────────────────────
draw_node(d, N_ETCD, "etcd", ":2381 · /metrics", col=INFO)
draw_node(d, N_SCHD, "kube-scheduler", ":10259 · /metrics", col=INFO)
draw_node(d, N_CTRL, "kube-controller-manager", ":10257 · /metrics", col=INFO)
draw_node(d, N_API, "kube-apiserver", ":6443 · /metrics", col=INFO)

draw_node(d, N_NEXP, "node-exporter", ":9100 · /metrics", col=OK)
draw_node(d, N_KBLT, "kubelet · cAdvisor", ":10250 /metrics/cadvisor", "/stats/summary (JSON)", col=OK, ss=11)

draw_node(d, N_KSM, "kube-state-metrics", ":8080 /metrics", "오브젝트 상태 전용", col=INFO)
draw_node(d, N_MS, "metrics-server", "인메모리 단기 캐시", "APIService 등록", col=WARN)

draw_node(d, N_PROM, "Prometheus", "TSDB · scrape · 룰", "시계열 장기 저장", col=ACC, focal=True, ts=14)
draw_node(d, N_GRAF, "Grafana", "대시보드 시각화", col=OK)
draw_node(d, N_TOP, "kubectl top · HPA", "CPU·메모리 단기값", "API 집계 경유", col=WARN)

# 소비·저장 계층 안의 경계선 (장기 관측 vs 단기 소비)
d.line(760, 412, 932, 412, f"{INK}33", 0.9, dash="4 3")

# ── 트리거 · 순서 번호 라벨 (마스크 없이 선 위/아래 여백에 직접 배치) ────────
# 시작 트리거 (존 테두리 밖 상단 공백)
d.t(276, 114, "시작: 주기적 scrape", 12.5, INFO, KR, "start", 600)

# 1: 컨트롤 플레인 /metrics (y=148 위)
d.t(512, 138, "1 /metrics (pull)", 11, INFO, MONO, "middle", 600)

# 2: kube-apiserver -> kube-state-metrics (watch, Gap 1 안 y=304 아래 — 개시 주체 명시)
fit("2 API watch", 11, 132)
fit("(ksm→apiserver 요청)", 11, 136)
d.t(322, 322, "2 API watch", 11, INFO, MONO, "middle", 600)
d.t(322, 338, "(ksm→apiserver 요청)", 11, INFO, KR, "middle", 400)

# 3: kube-state-metrics -> Prometheus (Gap 2 안 y=232 위)
fit("3 :8080 /metrics", 11, 136)
d.t(684, 222, "3 :8080 /metrics", 11, INFO, MONO, "middle", 600)

# 4: node-exporter + cAdvisor -> Prometheus (중앙 복도 y=392 위)
d.t(500, 380, "4 /metrics · /metrics/cadvisor", 11, OK, MONO, "middle", 600)

# 5: kubelet -> metrics-server (Gap 1 안 y=484 위)
fit("5 /metrics/resource", 11, 136)
d.t(326, 474, "5 /metrics/resource", 11, WARN, MONO, "middle", 600)

# 6: metrics-server -> kubectl top · HPA (Gap 2 안 y=476 위)
fit("6 metrics.k8s.io", 11, 136)
d.t(672, 466, "6 metrics.k8s.io", 11, WARN, MONO, "middle", 600)

# 7: Prometheus -> Grafana
d.t(X_PG + 10, 312, "7 PromQL", 11, OK, MONO, "start", 600)

# ── 범례 (y=544, H=588 -> 하단 여유 20px) ──────────────────────────────────
d.legend(
    544,
    [
        ("Prometheus (핵심 허브)", ACC),
        ("제어면 · 상태 메트릭", INFO),
        ("노드 자원 · 시각화", OK),
        ("단기 경로 (비저장)", WARN),
    ],
)

out = ASSETS / "03-01.k8s-monitoring-roles.svg"
d.save(str(out))
print(f"wrote {out.name} viewBox={W}x{H}")
