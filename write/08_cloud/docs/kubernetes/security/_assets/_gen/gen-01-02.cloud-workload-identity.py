#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""클라우드 워크로드 신원 3종(AWS IRSA·EKS Pod Identity·GKE Workload Identity) 상하 3트랙 비교 흐름도.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 980, 604
assert W % 4 == 0 and H % 4 == 0


def has_kr(s):
    return any("가" <= c <= "힣" for c in str(s))


def text_w(s, size):
    return sum(size if "가" <= c <= "힣" else size * 0.62 for c in str(s))


def fit(s, size, limit):
    w = text_w(s, size)
    assert w <= limit, f"overflow: {s!r} ({w:.1f} > {limit})"


class LegibleD(D):
    """공용 dd.py 를 건드리지 않고 lead·legend 한글을 13px 로 올려 1.3% 비율을 확보한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 88
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            x += 22 + int(text_w(lab, 13)) + 28


d = LegibleD(
    W,
    H,
    "DATA FLOW · CLOUD WORKLOAD IDENTITY COMPARISON",
    "클라우드 워크로드 신원 3종 경로·경유지 비교",
    "AWS IRSA(파드 SDK→Projected JWT→AWS STS AssumeRoleWithWebIdentity→임시 자격), "
    "EKS Pod Identity(파드 SDK→노드 DaemonSet 169.254.170.23·JWT→EKS Auth API→임시 자격), "
    "GKE Workload Identity(파드→노드 메타데이터 서버 KSA JWT→Security Token Service→연합 액세스 토큰, 선택적 SA 가장) 세 트랙의 경유지·신원 증거·접근 제한 위치·예외를 대조한다.",
    lead="IRSA 는 파드가 STS 를 직접 부르고, EKS Pod Identity 와 GKE 는 노드 경유지를 통해 임시 자격을 받습니다",
)

# 결정론적 격자 좌표 (모두 4의 배수)
LEFT_PAD = 12
LANE_W = 124
LANE_GAP = 8
X0 = LEFT_PAD + LANE_W + LANE_GAP  # 144
NODE_W = 180
GAP = 36
STEP_Y, STEP_H = 132, 36
LANE_Y0, LANE_H, LANE_STRIDE = 184, 112, 120
NODE_H = 64

assert X0 + 4 * NODE_W + 3 * GAP + 8 == W

STEPS = [
    "01 · 파드 요청",
    "02 · 신원·경유지",
    "03 · 교환 API",
    "04 · 임시 자격",
]

# tracks: (lane_l1, lane_l2, prefix, nodes[(title, sub, style)], arrow_styles[3], limit_note, caveat_note)
# style: "info" | "warn" | "focal" | "ok"
TRACKS = [
    (
        "A · AWS IRSA",
        "OIDC 직접 호출",
        "A",
        [
            ("파드 AWS SDK", "AWS_ROLE_ARN", "info"),
            ("Projected JWT", "aud: sts.amazonaws.com", "info"),
            ("AWS STS", "AssumeRoleWithWebIdentity", "warn"),
            ("AWS 임시 자격", "STS 단기 키", "ok"),
        ],
        [("info", INFO), ("warn", WARN), ("ok", OK)],
        "제한: IAM 정책(sub·aud)",
        "정책당 신뢰 관계 4~8개",
    ),
    (
        "B · EKS Pod",
        "Identity",
        "B",
        [
            ("파드 AWS SDK", "URI·토큰 주입", "info"),
            ("노드 DaemonSet", "JWT · 169.254.170.23", "focal"),
            ("EKS Auth API", "AssumeRoleForPodIdentity", "info"),
            ("AWS 임시 자격", "STS 단기 키", "ok"),
        ],
        [("info", INFO), ("info", INFO), ("ok", OK)],
        "제한: EKS Association(NS·SA)",
        "Linux EC2만(Fargate·Win 불가)",
    ),
    (
        "C · GKE",
        "Workload Identity",
        "C",
        [
            ("파드 SDK", "메타데이터 요청", "info"),
            ("GKE 메타데이터", "KSA JWT · 169.254.169.254", "info"),
            ("Security Token Service", "연합 토큰(선택: SA 가장)", "info"),
            ("GCP 액세스 토큰", "연합·IAM SA 토큰", "ok"),
        ],
        [("info", INFO), ("info", INFO), ("ok", OK)],
        "제한: IAM 주체 URI(풀 공유)",
        "예외: hostNetwork 제외",
    ),
]


def col_x(j):
    return X0 + j * (NODE_W + GAP)


# 0) Alternating lane bands (width=956 >= BG_MIN_W=760 -> background, no shape-overlap)
for k in range(len(TRACKS)):
    ly = LANE_Y0 + k * LANE_STRIDE
    if k % 2 == 0:
        d.o.append(f'<rect x="12" y="{ly}" width="{W - 24}" height="{LANE_H}" rx="4" fill="{INK}05"/>')
    if k > 0:
        # x1=16 으로 두어 dd.legend 구분선 패턴(x1="12" ... stroke-width="0.8")과 분리한다
        d.line(16, ly - 4, W - 16, ly - 4, RULE, 0.9, "4 4")

# Trigger badge above Col 0 (16px 여유 above STEP_Y=132)
cx0 = col_x(0) + NODE_W // 2
d.box(col_x(0), 92, NODE_W, 24, PAPER2, INFO, sw=1.1, r=12)
fit("시작: 파드 SDK 호출", 13, NODE_W - 12)
d.t(cx0, 109, "시작: 파드 SDK 호출", 13, INFO, KR, "middle", 600)

# Step headers
d.box(LEFT_PAD, STEP_Y, LANE_W, STEP_H, PAPER2, RULE, sw=0.9, r=6)
d.t(LEFT_PAD + LANE_W // 2, STEP_Y + 23, "연동 방식", 13, MUTED, KR, "middle", 600)
for j, stitle in enumerate(STEPS):
    sx = col_x(j)
    d.box(sx, STEP_Y, NODE_W, STEP_H, PAPER2, RULE, sw=0.9, r=6)
    fit(stitle, 13, NODE_W - 12)
    d.t(sx + NODE_W // 2, STEP_Y + 23, stitle, 13, INK, KR, "middle", 600)

# 1) Connectors FIRST (z-order rule: arrows before node rects)
for k, (_, _, prefix, _, astyles, _, _) in enumerate(TRACKS):
    ly = LANE_Y0 + k * LANE_STRIDE
    ny = ly + 8
    cy = ny + NODE_H // 2
    for j in range(3):
        x1 = col_x(j) + NODE_W + 2
        x2 = col_x(j + 1) - 2
        mk, col = astyles[j]
        d.arrow([(x1, cy), (x2, cy)], col, mk, 1.5)
        mx = (x1 + x2) // 2
        d.t(mx, cy - 10, f"{prefix}{j + 1}", 11, col, MONO, "middle", 700)

# 2) Lane labels, node cards, and bottom access-restriction / caveat strip
STYLE_MAP = {
    "focal": (ACC, "18", 1.4),
    "ok": (OK, "12", 1.0),
    "warn": (WARN, "12", 1.1),
    "info": (INFO, "12", 1.0),
}

for k, (l1, l2, _, nodes, _, lim, cav) in enumerate(TRACKS):
    ly = LANE_Y0 + k * LANE_STRIDE
    ny = ly + 8

    # Lane label box
    d.box(LEFT_PAD, ny, LANE_W, NODE_H, PAPER2, RULE, sw=0.9, r=6)
    f1 = KR if has_kr(l1) else MONO
    f2 = KR if has_kr(l2) else MONO
    s1 = 13 if f1 == KR else 12
    s2 = 13 if f2 == KR else 11
    fit(l1, s1, LANE_W - 8)
    fit(l2, s2, LANE_W - 8)
    d.t(LEFT_PAD + LANE_W // 2, ny + 26, l1, s1, INK, f1, "middle", 600)
    d.t(LEFT_PAD + LANE_W // 2, ny + 47, l2, s2, MUTED, f2, "middle", 400)

    # 4 step nodes
    for j, (ntitle, nsub, st) in enumerate(nodes):
        nx = col_x(j)
        ncx = nx + NODE_W // 2
        col, op, sw = STYLE_MAP[st]
        d.tone(nx, ny, NODE_W, NODE_H, col, r=6, op=op, sw=sw)

        tf = KR if has_kr(ntitle) else MONO
        sf = KR if has_kr(nsub) else MONO
        ts = 13 if tf == KR else 11
        ss = 13 if sf == KR else 11
        fit(ntitle, ts, NODE_W - 8)
        fit(nsub, ss, NODE_W - 8)
        title_col = ACC if st == "focal" else (WARN if st == "warn" else (OK if st == "ok" else INK))
        d.t(ncx, ny + 26, ntitle, ts, title_col, tf, "middle", 600)
        d.t(ncx, ny + 47, nsub, ss, ACC if st == "focal" else MUTED, sf, "middle", 400)

    # Bottom strip (24px below node boxes: separated from result box)
    note_y = ly + 98
    fit(lim, 13, 2 * NODE_W + GAP - 12)
    fit(cav, 13, 2 * NODE_W + GAP - 12)
    d.t(col_x(0), note_y, lim, 13, MUTED, KR, "start", 400)
    d.t(col_x(2), note_y, cav, 13, MUTED, KR, "start", 400)

LEG_Y = LANE_Y0 + len(TRACKS) * LANE_STRIDE + 12  # 556
assert H - LEG_Y == 48
d.legend(
    LEG_Y,
    [
        ("노드 에이전트(핵심)", ACC),
        ("요청·교환 경로", INFO),
        ("OIDC 정책 제약", WARN),
        ("임시 자격 획득", OK),
    ],
)

out = ASSETS / "01-02.cloud-workload-identity.svg"
d.save(str(out))
print("wrote", out)
