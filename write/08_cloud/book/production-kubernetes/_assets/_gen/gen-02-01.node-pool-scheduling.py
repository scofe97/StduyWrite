# 타입 스펙: type-flowchart
# 02-01.node-pool-scheduling — nodeSelector 와 taint/toleration 실제 값에 따른 노드 풀 배치 갈림길
# 선언: 실제 입력 값(nodeSelector·toleration 유무)에 따라 배치 성공·거부로 갈리는 판단 흐름이라 flowchart 다.
# 모양 규약: 둥근 시작(rx=20), 조건 마름모(출구 3개 이하), 결과 사각형(rx=6). focal 은 핵심 분기인 toleration 검사 1곳.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dd import D, PAPER, INK, MUTED, SOFT, ACC, OK, BAD, INFO, RULE, KR, MONO


class D13(D):
    """dd.py 수정 없이 13px 한글 가독성(kr-ratio >= 1.3%)을 맞추는 로컬 래퍼."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            x += 34 + sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)


W, H = 1000, 672

d = D13(
    W, H, "NODE POOL FLOW · 02-01",
    "nodeSelector 와 테인트·톨러레이션에 따른 파드 배치",
    "파드의 nodeSelector 값과 toleration 일치 여부에 따라 일반 풀, GPU 풀, 인그레스 풀 배치 또는 Pending 거부가 갈린다.",
    lead="셀렉터로 대상 풀을 고르고, 테인트·톨러레이션으로 엉뚱한 파드의 유입을 막는다",
)


def oval(cx, cy, w, h, l1, l2, c=INFO):
    d.o.append(
        f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" '
        f'rx="22" fill="{c}14" stroke="{c}" stroke-width="1.2"/>'
    )
    d.t(cx, cy - 3, l1, 14, c, KR, "middle", 600)
    d.t(cx, cy + 15, l2, 13, MUTED, KR)


def diamond(cx, cy, hw, hh, l1, l2, c=INFO, focal=False):
    sw = 1.6 if focal else 1.2
    op = "18" if focal else "12"
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    d.o.append(
        f'<polygon points="{pts}" fill="{c}{op}" stroke="{c}" stroke-width="{sw}"/>'
    )
    d.t(cx, cy - 4, l1, 13, c, KR, "middle", 600)
    d.t(cx, cy + 16, l2, 13, MUTED, MONO)


def outcome(cx, y, w, h, title, l2, l3, c):
    x = cx - w / 2
    d.tone(x, y, w, h, c, 6, "12", 1.2)
    d.t(cx, y + 24, title, 14, c, KR, "middle", 600)
    d.t(cx, y + 48, l2, 13, INK, KR)
    is_mono = ":" in l3 or "=" in l3
    d.t(cx, y + 70, l3, 13, MUTED, MONO if is_mono else KR)


# 1. 시작 (Oval)
CX = 484
oval(CX, 120, 260, 48, "시작: 파드 스케줄링 요청", "kube-scheduler 평가", INFO)
d.path(f"M {CX} 148 L {CX} 188", MUTED, 1.5, m="ar")

# 2. 분기 1: nodeSelector 지정 여부 (출구 3개: 좌/하/우)
D1_Y = 232
diamond(CX, D1_Y, 132, 40, "nodeSelector 지정?", "label key=value", INFO)

# 좌측 갈래: 없음 (일반 파드) → 일반 풀 배치
L_CX = 152
d.path(f"M {CX - 136} {D1_Y} L {L_CX} {D1_Y} L {L_CX} 292", OK, 1.5, m="ok")
d.t(252, D1_Y - 12, "지정 없음 (일반 파드)", 13, OK, KR, "middle", 600)
outcome(L_CX, 296, 256, 84, "일반 풀 배치", "테인트 없는 일반 노드", "특수 풀은 테인트로 유입 차단", OK)

# 우측 갈래: role=ingress → 인그레스 풀 배치
R_CX = 824
d.path(f"M {CX + 136} {D1_Y} L {R_CX} {D1_Y} L {R_CX} 292", INFO, 1.5, m="info")
d.t(724, D1_Y - 12, "role=ingress + toleration", 13, INFO, MONO, "middle", 600)
outcome(R_CX, 296, 264, 84, "인그레스 풀 배치", "역할 기반 · 트래픽 관문", "role=ingress:NoSchedule", INFO)

# 중앙 하단 갈래: accelerator=gpu → 분기 2 (toleration 일치?)
D2_Y = 428
d.path(f"M {CX} {D1_Y + 44} L {CX} {D2_Y - 46}", ACC, 1.6, m="acc")
d.t(CX + 12, (D1_Y + 44 + D2_Y - 46) / 2 + 4, "accelerator=gpu", 13, ACC, MONO, "start", 600)

# 분기 2 (Focal): GPU 풀 테인트 허용 여부 (출구 2개: 좌/우)
diamond(CX, D2_Y, 160, 44, "toleration 일치?", "gpu=true:NoSchedule", ACC, focal=True)

# 분기 2 좌측: 일치 → GPU 풀 배치 성공
G_CX = 264
d.path(f"M {CX - 164} {D2_Y} L {G_CX} {D2_Y} L {G_CX} 508", OK, 1.6, m="ok")
d.t(256, D2_Y - 14, "일치 (GPU 파드)", 13, OK, KR, "middle", 600)
outcome(G_CX, 512, 260, 84, "GPU 풀 배치 성공", "특성 기반 · GPU 노드", "라벨 + toleration 일치", OK)

# 분기 2 우측: 누락 → 배치 거부 (Pending)
P_CX = 704
d.path(f"M {CX + 164} {D2_Y} L {P_CX} {D2_Y} L {P_CX} 508", BAD, 1.6, m="bad")
d.t(712, D2_Y - 14, "누락 (설정 실수)", 13, BAD, KR, "middle", 600)
outcome(P_CX, 512, 264, 84, "배치 거부 · Pending", "GPU 풀 테인트 차단", "gpu=true:NoSchedule", BAD)

d.legend(
    628,
    [
        ("평가 · 역할 기반 배치", INFO),
        ("배치 성공", OK),
        ("핵심 관문 (toleration)", ACC),
        ("테인트 차단 · Pending", BAD),
    ],
)
d.save(str(Path(__file__).resolve().parent.parent / "02-01.node-pool-scheduling.svg"))
print("ok 02-01.node-pool-scheduling")
