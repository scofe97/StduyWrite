#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""운영자 kubectl exec 플러그인·클라우드 IAM/OIDC 인증·Access Entry/RBAC 인가 시퀀스.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 984, 812
assert W % 4 == 0 and H % 4 == 0


def has_kr(s):
    return any("가" <= c <= "힣" for c in str(s))


class KrSeq(Seq):
    """Seq 서브클래스: 한글은 KR 13px, ASCII·값은 MONO 11px 로 구분한다."""

    def lanes(self, names, y0=132, lane_w=168):
        self.LX = {}
        xs = [108, 300, 492, 684, 876]
        for (nm, sub), x in zip(names, xs):
            self.LX[nm] = x
            self.box(x - lane_w // 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            sz_n = 13 if has_kr(nm) else 12
            self.t(x, y0 + 20, nm, sz_n, INK, KR if has_kr(nm) else MONO, "middle", 600)
            sz_s = 13 if has_kr(sub) else 11
            self.t(x, y0 + 39, sub, sz_s, MUTED, KR if has_kr(sub) else MONO)
        self.lane_top = y0 + 48
        return self.LX

    def act(self, lane, y1, y2, c=MUTED):
        x = self.LX[lane]
        self.o.append(
            f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" rx="2" '
            f'fill="{INK}0F" stroke="{c}" stroke-width="0.9"/>'
        )

    def msg(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
        x1, x2 = self.LX[a], self.LX[b]
        sgn = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 6 * sgn} {y} L {x2 - 6 * sgn} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) // 2
        lsz = 13 if has_kr(label) else 11
        self.t(mx, y - 8, label, lsz, c, KR if has_kr(label) else MONO, "middle", 600)
        if sub:
            ssz = 13 if has_kr(sub) else 11
            self.t(mx, y + 18, sub, ssz, MUTED, KR if has_kr(sub) else MONO)


d = KrSeq(
    W,
    H,
    "SEQUENCE · HUMAN IAM & OIDC TO K8S RBAC",
    "운영자 IAM·OIDC 토큰 인증과 RBAC·Access Entry 인가 흐름",
    "운영자 kubectl 이 exec 플러그인(aws eks get-token·ncp-iam-authenticator)으로 단기 서명 토큰을 받아 "
    "kube-apiserver 에 제출하면, Webhook 이 클라우드 IAM/STS 또는 OIDC JWKS 로 검증한 뒤 "
    "Access Entry 와 RBAC 으로 인가를 결정하는 시간순 흐름이다.",
    lead="단기 서명 토큰을 exec 플러그인으로 발급해 API 서버에 넘기면, IAM·OIDC 검증 뒤 Access Entry 와 RBAC 이 인가를 결정합니다",
)

# 시작 요청 트리거 배지 (lane 1 상단 16px 여유)
d.box(24, 92, 168, 24, PAPER2, INFO, sw=1.1, r=12)
d.t(108, 109, "시작: kubectl 요청", 13, INFO, KR, "middle", 600)

lanes = [
    ("운영자 kubectl", "kubeconfig exec"),
    ("exec 플러그인", "get-token · ncp-iam"),
    ("클라우드 IAM·IdP", "STS · NCP · OIDC"),
    ("kube-apiserver", "Webhook · JWT"),
    ("RBAC·AccessEntry", "Policy · Binding"),
]
d.lanes(lanes, y0=132, lane_w=168)
d.rails(748)

# Combined fragment ALT (IAM Webhook vs OIDC JWT) — 클라우드 IAM·IdP ↔ kube-apiserver
FX, FY, FW, FH = 440, 368, 296, 212
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" '
    f'fill="{INK}0A" stroke="{INK}38" stroke-width="1"/>'
)
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="40" height="18" rx="2" '
    f'fill="{PAPER}" stroke="{INK}38" stroke-width="1"/>'
)
d.t(FX + 20, FY + 13, "ALT", 8, MUTED, MONO, "middle", 600)

# Guard 1, divider, Guard 2 (lifeline x=492 와 겹치지 않게 오른쪽 정렬·배경 마스크)
d.o.append(f'<rect x="{FX + 64}" y="{FY + 3}" width="176" height="14" rx="2" fill="{PAPER}"/>')
d.t(FX + 68, FY + 14, "[IAM Webhook · EKS/NKS]", 11, INFO, MONO, "start", 600)
DIV_Y = 496
d.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, f"{INK}33", 1.0, "4 3")
d.o.append(f'<rect x="{FX + 64}" y="{DIV_Y + 6}" width="152" height="14" rx="2" fill="{PAPER}"/>')
d.t(FX + 68, DIV_Y + 17, "[OIDC JWT · IdP/Dex]", 11, OK, MONO, "start", 600)

# Activation bars
d.act("운영자 kubectl", 204, 280, INFO)
d.act("exec 플러그인", 208, 276, INFO)
d.act("kube-apiserver", 320, 356, ACC)
d.act("kube-apiserver", 408, 484, INFO)
d.act("클라우드 IAM·IdP", 412, 480, INFO)
d.act("kube-apiserver", 536, 568, INFO)
d.act("클라우드 IAM·IdP", 536, 568, INFO)
d.act("kube-apiserver", 608, 732, OK)
d.act("RBAC·AccessEntry", 612, 680, WARN)

# 1~2. 로컬 exec 플러그인 실행 및 단기 서명 토큰 생성
d.msg("운영자 kubectl", "exec 플러그인", "1 exec 실행", 216, INFO, "info", sub="get-token · ncp-iam")
d.msg("exec 플러그인", "운영자 kubectl", "2 ExecCredential", 268, INFO, "info", dash="4 3", sub="k8s-aws-v1. (TTL 15m)")

# 3. API 서버에 Bearer 토큰 제출 (Focal 1곳: ACC)
d.msg("운영자 kubectl", "kube-apiserver", "3 Bearer 토큰 제출", 328, ACC, "acc", sub="HTTPS API + presigned/JWT")

# 4a~5a. ALT 영역 1: IAM Webhook 검증
d.msg("kube-apiserver", "클라우드 IAM·IdP", "4a GetCallerIdentity", 420, INFO, "info", sub="presigned 서명 검증")
d.msg("클라우드 IAM·IdP", "kube-apiserver", "5a IAM ARN · NRN", 472, OK, "ok", dash="4 3")

# 4b. ALT 영역 2: OIDC JWKS 검증
d.msg("kube-apiserver", "클라우드 IAM·IdP", "4b JWKS 공개키 검증", 548, INFO, "info", sub="iss · groups 클레임")

# 6~7. Access Entry 및 RBAC 인가
d.msg("kube-apiserver", "RBAC·AccessEntry", "6 신원·그룹 매핑", 616, WARN, "warn", sub="AccessEntry · groups")
d.msg("RBAC·AccessEntry", "kube-apiserver", "7 정책·RBAC 인가", 668, OK, "ok", dash="4 3", sub="Policy · RoleBinding")

# 8. 최종 API 응답
d.msg("kube-apiserver", "운영자 kubectl", "8 API 응답 (200/403)", 720, OK, "ok", dash="4 3")

LEG_Y = 764
assert H - LEG_Y == 48
d.legend(
    LEG_Y,
    [
        ("발급·검증", INFO),
        ("토큰 제출(핵심)", ACC),
        ("신원 매핑", WARN),
        ("확인·인가 완료", OK),
    ],
)

out = ASSETS / "01-03.human-iam-to-rbac-flow.svg"
d.save(str(out))
print("wrote", out)
