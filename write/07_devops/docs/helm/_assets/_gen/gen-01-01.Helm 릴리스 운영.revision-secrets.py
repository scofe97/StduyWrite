# 타입 스펙: type-timeline
# 1절 릴리스와 리비전 저장 구조 — 배포별 Secret 누적과 status 전이 시간선
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, INFO, PAPER, PAPER2, KR, MONO

W, H = 920, 444

d = D(W, H, "HELM · REVISION SECRETS TIMELINE",
      "hl-rel-app 리비전 1~3 Secret 누적과 상태 변화",
      "배포마다 sh.helm.release.v1.hl-rel-app.vN Secret 이 추가되고 이전 리비전이 superseded 로 바뀌는 시간선",
      lead="배포마다 새 Secret 이 쌓이고 이전 리비전 status 는 superseded, 최신 리비전만 deployed 로 유지")

# ── 시간축 기준선 (가로) ────────────────────────────────
AXIS_Y = 160
d.arrow([(36, AXIS_Y), (892, AXIS_Y)], MUTED, "ar", 1.2)

EVENTS = [
    {
        "x": 164,
        "meta": "배포 1 · 04:10:01",
        "cmd": "helm install",
        "desc": "Install complete",
        "dot_col": OK,
        "dot_r": 5,
        "focal": False,
        "secrets": [
            ("hl-rel-app.v1", "deployed", OK, False),
        ],
    },
    {
        "x": 460,
        "meta": "배포 2 · 04:10:01",
        "cmd": "upgrade --install",
        "desc": "replicaCount=2",
        "dot_col": OK,
        "dot_r": 5,
        "focal": False,
        "secrets": [
            ("hl-rel-app.v1", "superseded", INFO, False),
            ("hl-rel-app.v2", "deployed", OK, False),
        ],
    },
    {
        "x": 756,
        "meta": "배포 3 · 04:10:02",
        "cmd": "upgrade --wait",
        "desc": "Upgrade complete",
        "dot_col": ACC,
        "dot_r": 6,
        "focal": True,
        "secrets": [
            ("hl-rel-app.v1", "superseded", INFO, False),
            ("hl-rel-app.v2", "superseded", INFO, False),
            ("hl-rel-app.v3", "deployed", ACC, True),
        ],
    },
]

CARD_W = 264
CARD_Y = 192
CARD_H = 188

for ev in EVENTS:
    cx = ev["x"]
    # 위쪽 연결선 + 명령/시각
    d.line(cx, 140, cx, AXIS_Y - ev["dot_r"], RULE, 1.0)
    d.t(cx, 112, ev["meta"], 12, ACC if ev["focal"] else MUTED, KR, "middle", 600 if ev["focal"] else 400)
    d.t(cx, 132, ev["cmd"], 12, ACC if ev["focal"] else INK, MONO, "middle", 600)

    # 기준선 마커 점
    d.o.append(f'<circle cx="{cx}" cy="{AXIS_Y}" r="{ev["dot_r"]}" fill="{ev["dot_col"]}"/>')

    # 아래쪽 연결선 + Secret 스택 카드
    d.line(cx, AXIS_Y + ev["dot_r"], cx, CARD_Y, RULE, 1.0)
    bx = cx - CARD_W // 2
    d.box(bx, CARD_Y, CARD_W, CARD_H, PAPER2, RULE, 1.0, 6)
    d.t(cx, CARD_Y + 22, "sh.helm.release.v1.* (-n hl-rel)", 11, MUTED, MONO, "middle")
    d.line(bx + 12, CARD_Y + 32, bx + CARD_W - 12, CARD_Y + 32, RULE, 0.8)

    # Secret 행 (v1, v2, v3)
    ry0 = CARD_Y + 44
    r_stride = 40
    for idx, (sec_name, st, col, is_focal) in enumerate(ev["secrets"]):
        ry = ry0 + idx * r_stride
        d.tone(bx + 12, ry, CARD_W - 24, 32, col, 4, "14", 1.4 if is_focal else 1.0)
        d.t(bx + 22, ry + 20, sec_name, 11, INK, MONO, "start", 600 if is_focal else 400)
        d.t(bx + CARD_W - 22, ry + 20, st, 11, col, MONO, "end", 600)

    # 하단 상태 메모
    d.t(cx, CARD_Y + CARD_H - 12, ev["desc"], 11, MUTED, MONO, "middle")

# ── 범례 ────────────────────────────────────────────────
LEG_Y = 396
d.legend(LEG_Y, [
    ("활성 (deployed)", OK),
    ("최신 추가 (Rev 3)", ACC),
    ("이전 보존 (superseded)", INFO),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "01-01.Helm 릴리스 운영.revision-secrets.svg")
d.save(out_path)
print("ok gen-01-01.Helm 릴리스 운영.revision-secrets")
