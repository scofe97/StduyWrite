#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: GCP IAP TCP forwarding(using-tcp-forwarding), AWS SSM Session Manager(session-manager, setup-create-vpc)
# 타입 스펙: type-data-flow
"""퍼블릭 직접 SSH(0.0.0.0/0:22) 대 GCP IAP(35.235.240.0/20 → :22) 대 AWS SSM(Agent → :443 아웃바운드) 접속 흐름 대조.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 1000, 560
LABEL_W = 104
STEP_W = 220
RIGHT_PAD = 16
N_STEPS = 4
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 100
HEADER_H = 40
Y_LANES = Y_START + HEADER_H  # 140
LANE_H = 116
NODE_W = 164
NODE_H = 84
NODE_PAD = (LANE_H - NODE_H) // 2  # 16
Y_END = Y_LANES + N_LANES * LANE_H  # 488
LEG_Y = 512
assert all(
    v % 4 == 0
    for v in (W, H, LABEL_W, STEP_W, RIGHT_PAD, Y_START, HEADER_H, Y_LANES, LANE_H, NODE_W, NODE_H, NODE_PAD, Y_END, LEG_Y)
)
assert H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_cy(k):
    return Y_LANES + k * LANE_H + LANE_H // 2


def node_rect(k, j):
    return step_cx(j) - NODE_W // 2, Y_LANES + k * LANE_H + NODE_PAD, NODE_W, NODE_H


d = D(
    W,
    H,
    "CLOUD ACCESS DATA FLOW · PUBLIC SSH VS IAP VS SSM",
    "직접 SSH 대 GCP IAP·AWS SSM 프록시 터널 흐름",
    "상단 직접 SSH 경로(A1~A3)는 0.0.0.0/0에서 외부 IP VM의 22번 포트로 직결되어 노출된다. "
    "중단 GCP IAP 경로(B1~B3)는 Cloud IAM 검증 뒤 IAP 프록시(35.235.240.0/20)가 사설 VM의 22번 인바운드로 중계한다. "
    "하단 AWS SSM 경로(C1~C3)는 사설 EC2의 SSM Agent가 HTTPS 443 아웃바운드로 먼저 연결해 22번 인바운드 규칙을 0개로 유지한다.",
    lead="외부 IP와 0.0.0.0/0:22 개방을 없애고 IAM 중계로 전환하되, GCP IAP는 인바운드 :22 허용·AWS SSM은 아웃바운드 :443 연결로 갈립니다",
)

# 1. 단계 헤더 (03 PROXY 가 유일한 Focal)
steps = [
    ("01", "CLIENT", False),
    ("02", "IAM AUTH", False),
    ("03", "PROXY", True),
    ("04", "TARGET VM", False),
]
for j, (num, lab, focal) in enumerate(steps):
    cx = step_cx(j)
    c = ACC if focal else MUTED
    fill = f"{ACC}28" if focal else f"{INK}14"
    d.o.append(
        f'<rect x="{cx - 18}" y="{Y_START + 2}" width="36" height="16" rx="8" '
        f'fill="{fill}" stroke="{c}" stroke-width="0.9"/>'
    )
    d.t(cx, Y_START + 13, num, 10, ACC if focal else INK, MONO, "middle", 600)
    d.t(cx, Y_START + 31, lab, 10, ACC if focal else MUTED, MONO, "middle", 600)

# 2. 레인 배경 및 라벨
lanes = [
    ("LEGACY", "직접 SSH", BAD),
    ("GCP IAP", "인바운드 중계", WARN),
    ("AWS SSM", "아웃바운드", OK),
]
for k, (code, name, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - 12}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - 16, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 46, code, 10, col, MONO, "middle", 600)
    d.t(LABEL_W // 2, ly + 68, name, 13, INK, KR, "middle", 600)

d.line(16, Y_END, W - 16, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# 3. 화살표 먼저 그림 (z-order 규칙, 모든 수평 화살표 동일 길이 56px)
arrows = [
    # Lane 0: 직접 SSH (A1 -> A2 -> A3)
    (0, 0, 1, "A1", BAD, "bad", 1.4, True),
    (0, 1, 2, "A2", BAD, "bad", 1.4, True),
    (0, 2, 3, "A3 :22", BAD, "bad", 1.4, True),
    # Lane 1: GCP IAP (B1 -> B2(Focal) -> B3 :22 인바운드)
    (1, 0, 1, "B1", INFO, "info", 1.4, True),
    (1, 1, 2, "B2", ACC, "acc", 1.8, True),
    (1, 2, 3, "B3 :22", WARN, "warn", 1.6, True),
    # Lane 2: AWS SSM (C1 -> C2 <- C3 :443 아웃바운드)
    (2, 0, 1, "C1", INFO, "info", 1.4, True),
    (2, 1, 2, "C2", OK, "ok", 1.4, True),
    (2, 2, 3, "C3 :443", OK, "ok", 1.6, False),  # EC2 Agent -> SSM Endpoint
]

for k, j1, j2, lbl, col, mk, sw, ltr in arrows:
    x1, _, w1, _ = node_rect(k, j1)
    x2, _, _, _ = node_rect(k, j2)
    cy = lane_cy(k)
    if ltr:
        d.arrow([(x1 + w1, cy), (x2, cy)], col, mk, sw)
    else:
        d.arrow([(x2, cy), (x1 + w1, cy)], col, mk, sw)
    mx = (x1 + w1 + x2) // 2
    d.t(mx, cy - 14, lbl, 10, col, MONO, "middle", 700)

# 4. 노드 정의: (lane, step, title, line1, line2, focal, col)
nodes = [
    # Lane 0: 직접 SSH
    (0, 0, "시작: ssh :22", "로컬 PC", "키·고정 IP", False, BAD),
    (0, 1, "IAM 검증 없음", "고정 IP ACL", "수동 변경", False, BAD),
    (0, 2, "인터넷 직통", "0.0.0.0/0 → :22", "포트 스캔 노출", False, BAD),
    (0, 3, "Public VM", "외부 IP 필수", "인바운드 :22", False, BAD),
    # Lane 1: GCP IAP (IAP 프록시 = Focal)
    (1, 0, "시작: 로컬 PC", "gcloud compute ssh", "--tunnel-through-iap", False, INFO),
    (1, 1, "Cloud IAM", "roles/iap.", "tunnelResourceAccessor", False, INFO),
    (1, 2, "IAP 프록시", "35.235.240.0/20", "tunnel.cloudproxy.app", True, ACC),
    (1, 3, "Private VM", "외부 IP 0", "IAP :22 허용", False, WARN),
    # Lane 2: AWS SSM
    (2, 0, "시작: aws ssm", "로컬 PC", "start-session", False, INFO),
    (2, 1, "AWS IAM", "ssm:StartSession", "Instance Profile", False, INFO),
    (2, 2, "SSM 엔드포인트", "ssmmessages :443", "PrivateLink 가능", False, OK),
    (2, 3, "Private EC2", "SSM Agent", "인바운드 :22 0개", False, OK),
]

for k, j, title, l1, l2, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    elif col == BAD:
        d.tone(x, y, w, h, BAD, r=6, op="12", sw=1.1)
        t_col = BAD
    elif col == WARN:
        d.tone(x, y, w, h, WARN, r=6, op="12", sw=1.1)
        t_col = WARN
    elif col == OK:
        d.tone(x, y, w, h, OK, r=6, op="10", sw=1.1)
        t_col = OK
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.0, r=6)
        t_col = INK

    t_sz = 13 if has_kr(title) else 12
    d.t(cx, y + 24, title, t_sz, t_col, KR if has_kr(title) else MONO, "middle", 600)

    s1_sz = 13 if has_kr(l1) else 10
    d.t(cx, y + 48, l1, s1_sz, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle")

    s2_sz = 13 if has_kr(l2) else 10
    s2_col = BAD if col == BAD else (ACC if focal else (WARN if col == WARN else (OK if col == OK else MUTED)))
    d.t(cx, y + 70, l2, s2_sz, s2_col, KR if has_kr(l2) else MONO, "middle", 600 if col in (BAD, ACC, WARN, OK) else 400)

d.legend(
    LEG_Y,
    [
        ("직접 SSH 노출", BAD),
        ("클라이언트·IAM", INFO),
        ("IAP 프록시(Focal)", ACC),
        ("IAP 인바운드", WARN),
        ("SSM 아웃바운드", OK),
    ],
)

out = ASSETS / "GCP IAP·AWS SSM 프록시 터널 접속.tunnel-flow.svg"
d.save(str(out))
print(f"wrote {out.name}")
