# 타입 스펙: type-sequence
# 07-01 §3 동적 Pod Agent 생성과 Agent → Controller 역연결 시퀀스
"""07-01 동적 Pod Agent 생성 흐름 — 도식 생성기.

실행: cd ~/runners-high/write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-01.dynamic-pod-flow.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import Seq, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO


def fam(txt):
    return KR if any("가" <= c <= "힣" for c in str(txt)) else MONO


def est_w(txt, size):
    return sum(size * (1.0 if "가" <= ch <= "힣" else 0.62) for ch in str(txt)) + 12


class KrSeq(Seq):
    """Seq 서브클래스: 한글 라벨은 KR 스택 13px 로, 코드·포트는 MONO 로 출력."""

    def lanes(s, names, y0=100, lane_w=192):
        s.LX = {}
        n = len(names)
        span = (s.w - 48) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = 24 + lane_w / 2 + (span * i / (n - 1) if n > 1 else 0)
            s.LX[nm] = x
            s.box(x - lane_w / 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            s.t(x, y0 + 21, nm, 14, INK, fam(nm), "middle", 600)
            s.t(x, y0 + 40, sub, 13 if fam(sub) == KR else 12, MUTED, fam(sub))
        s.lane_top = y0 + 48
        return s.LX

    def msg(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
        x1, x2 = s.LX[a], s.LX[b]
        d = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 8 * d} {y} L {x2 - 10 * d} {y}", c, 1.6, m=mk, dash=dash)
        mx = (x1 + x2) / 2
        if abs(x2 - x1) > 300:
            lw = est_w(label, 13)
            s.o.append(f'<rect x="{mx - lw / 2:.0f}" y="{y - 23}" width="{lw:.0f}" height="18" rx="3" fill="{PAPER}"/>')
        s.t(mx, y - 9, label, 13, c, fam(label), "middle", 600)
        if sub:
            ss = 13 if fam(sub) == KR else 12
            if abs(x2 - x1) > 300:
                sw = est_w(sub, ss)
                s.o.append(f'<rect x="{mx - sw / 2:.0f}" y="{y + 5}" width="{sw:.0f}" height="18" rx="3" fill="{PAPER}"/>')
            s.t(mx, y + 18, sub, ss, MUTED, fam(sub))


W, H = 960, 540
d = KrSeq(
    W,
    H,
    "JENKINS · DYNAMIC POD AGENT SEQUENCE",
    "동적 Pod Agent 생성과 역연결 흐름",
    "Controller 의 Pod 생성 요청부터 Worker 노드의 Pod 기동, Agent 에서 Controller 로의 역연결, 도구 컨테이너 실행, Pod 정리까지의 순서",
    lead="Controller 가 Pod 에 들어가지 않고, Pod 안의 Agent 컨테이너(jnlp)가 Controller 로 먼저 역연결합니다",
)

d.lanes(
    [
        ("Controller", "Kubernetes Plugin"),
        ("K8s API", "Scheduler · Node"),
        ("Agent Pod", "jnlp (inbound)"),
        ("Tool Container", "emptyDir 공유"),
    ],
    y0=100,
    lane_w=192,
)

d.rails(472)

# Activation bars (4px grid)
def act(lane, y1, y2, stroke=MUTED):
    cx = d.LX[lane]
    d.o.append(
        f'<rect x="{cx - 4}" y="{y1}" width="8" height="{y2 - y1}" '
        f'fill="{INK}0F" stroke="{stroke}" stroke-width="0.8"/>'
    )


act("Controller", 172, 460, INFO)
act("K8s API", 180, 240, INFO)
act("Agent Pod", 232, 444, ACC)
act("Tool Container", 392, 432, OK)

# Messages (stride 52px)
d.msg("Controller", "K8s API", "1. Pod 생성 요청", 184, INFO, "info", sub="PodTemplate 명세")
d.msg("K8s API", "Agent Pod", "2. 스케줄링 · 기동", 236, INFO, "info", sub="jnlp + 도구 컨테이너")
d.msg("Agent Pod", "Controller", "3. Agent 역연결", 292, ACC, "acc", sub="TCP 50000 · WebSocket")
d.msg("Controller", "Agent Pod", "4. 단계 실행 지시", 344, OK, "ok", sub="Executor 배정")
d.msg("Agent Pod", "Tool Container", "5. container() 실행", 396, OK, "ok", sub="emptyDir 작업 공유")
d.msg("Controller", "K8s API", "6. Pod 정리", 448, WARN, "warn", dash="4 3", sub="podRetention 정책")

d.legend(
    492,
    [
        ("Pod 프로비저닝", INFO),
        ("Agent 역연결 (핵심)", ACC),
        ("빌드 단계 실행", OK),
        ("완료 후 정리", WARN),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-01.dynamic-pod-flow.svg"
d.save(str(out_path))
print("saved", out_path)
