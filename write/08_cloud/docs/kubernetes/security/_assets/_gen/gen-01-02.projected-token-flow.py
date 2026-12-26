#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""Bound Projected ServiceAccount 토큰 발급·80% 선제 갱신·외부 검증(TokenReview vs OIDC JWKS) 시퀀스.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 976, 892
assert W % 4 == 0 and H % 4 == 0


def has_kr(s):
    return any("가" <= c <= "힣" for c in str(s))


def text_w(s, size):
    return sum(size if "가" <= c <= "힣" else size * 0.62 for c in str(s))


class KrSeq(Seq):
    """Seq 서브클래스: 한글은 KR 13px, ASCII·값은 MONO 11~12px 로 구분하고 lead·legend 도 13px 로 확보한다."""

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

    def lanes(self, names, y0=132, lane_w=184):
        self.LX = {}
        xs = [120, 364, 608, 852]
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
    "SEQUENCE · BOUND PROJECTED TOKEN LIFECYCLE",
    "투사 토큰 발급·80% 선제 갱신과 외부 신원 검증 흐름",
    "kubelet 이 TokenRequest API 로 전용 aud 와 exp=3600s 를 지정한 JWT 를 받아 전용 projected 경로에 마운트하고, "
    "TTL 80% 또는 24시간 중 빠른 시점에 선제 재발급하며, Istio CA 는 TokenReview 로, AWS STS 는 발급자 OIDC JWKS 로 검증하는 시간순 교환이다.",
    lead="kubelet 이 전용 aud JWT 를 투사·갱신하고, Istio CA 는 TokenReview, AWS STS 는 OIDC JWKS 로 검증합니다",
)

# 시작 요청 트리거 배지 (kubelet 레인 상단, 16px 여유)
d.box(364 - 84, 92, 168, 24, PAPER2, INFO, sw=1.1, r=12)
d.t(364, 109, "시작: Pod 기동", 13, INFO, KR, "middle", 600)

lanes = [
    ("Pod 앱", "ns=app · sa=api"),
    ("kubelet", "projected 볼륨"),
    ("API 서버 · OIDC", "TokenRequest · JWKS"),
    ("외부 서비스·STS", "Istio CA · AWS STS"),
]
d.lanes(lanes, y0=132, lane_w=184)
d.rails(824)

# Combined fragment ALT (TokenReview vs OIDC JWKS) — API 서버·OIDC ↔ 외부 서비스·STS
FX, FY, FW, FH = 548, 544, 396, 224
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" '
    f'fill="{INK}0A" stroke="{INK}38" stroke-width="1"/>'
)
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="44" height="18" rx="2" '
    f'fill="{PAPER}" stroke="{INK}38" stroke-width="1"/>'
)
d.t(FX + 22, FY + 13, "ALT", 8, MUTED, MONO, "middle", 600)

# Guard 1 & divider & Guard 2 (lifeline x=608·x=852 와 겹치지 않게 x=620 배치, 13px 한글)
d.t(620, FY + 16, "[Istio CA · 온라인 TokenReview]", 13, INFO, KR, "start", 600)
DIV_Y = 680
d.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, f"{INK}33", 1.0, "4 3")
d.t(620, DIV_Y + 20, "[AWS STS · 오프라인 OIDC JWKS]", 13, OK, KR, "start", 600)

# Activation bars (ALT 프레임 경계와 겹치지 않게 구간별 분리)
d.act("kubelet", 204, 324, INFO)
d.act("API 서버 · OIDC", 208, 272, INFO)
d.act("kubelet", 356, 472, WARN)
d.act("API 서버 · OIDC", 360, 424, WARN)
d.act("외부 서비스·STS", 504, 532, ACC)
d.act("외부 서비스·STS", 588, 656, INFO)
d.act("API 서버 · OIDC", 588, 656, INFO)
d.act("외부 서비스·STS", 720, 752, INFO)
d.act("API 서버 · OIDC", 720, 752, INFO)
d.act("외부 서비스·STS", 784, 812, OK)

# 1~3. 초기 투사 토큰 발급 및 전용 경로 마운트
d.msg("kubelet", "API 서버 · OIDC", "1 TokenRequest", 216, INFO, "info", sub="전용 aud · exp=3600s")
d.msg("API 서버 · OIDC", "kubelet", "2 Signed JWT", 264, INFO, "info", dash="4 3", sub="pod UID 바인딩")
d.msg("kubelet", "Pod 앱", "3 전용 경로 마운트", 312, OK, "ok", sub="/var/run/secrets/tokens/...")

# 4a~4b~5. TTL 80%(48m) 또는 24h 중 빠른 시점 선제 갱신
d.msg("kubelet", "API 서버 · OIDC", "4a 선제 재발급 요청", 368, WARN, "warn", sub="TTL 80%(48m) · 24h 중 먼저")
d.msg("API 서버 · OIDC", "kubelet", "4b 새 Signed JWT", 416, WARN, "warn", dash="4 3", sub="갱신 토큰 반환")
d.msg("kubelet", "Pod 앱", "5 원자적 파일 교체", 464, WARN, "warn", sub="심볼릭 링크 · 앱 재로딩")

# 6. 핵심 호출 (Focal 1곳: ACC)
d.msg("Pod 앱", "외부 서비스·STS", "6 전용 aud JWT 제시", 512, ACC, "acc", sub="istio-ca | sts.amazonaws.com")

# 7a~8a. ALT 영역 1: 온라인 TokenReview (Istio CA 등)
d.msg("외부 서비스·STS", "API 서버 · OIDC", "7a POST TokenReview", 596, INFO, "info", sub="aud · Pod 생존 확인")
d.msg("API 서버 · OIDC", "외부 서비스·STS", "8a authenticated: true", 648, OK, "ok", dash="4 3", sub="sub · pod-uid 반환")

# 7b. ALT 영역 2: 오프라인 OIDC JWKS (AWS STS 등)
d.msg("외부 서비스·STS", "API 서버 · OIDC", "7b GET OIDC /jwks", 732, INFO, "info", sub="발급자 공개키 캐시 · 로컬 검증")

# 9. 최종 자격 발급 응답
d.msg("외부 서비스·STS", "Pod 앱", "9 임시 자격 · SVID 발급", 796, OK, "ok", dash="4 3", sub="STS 키 · X.509 인증서")

LEG_Y = 844
assert H - LEG_Y == 48
d.legend(
    LEG_Y,
    [
        ("발급·API 조회", INFO),
        ("80%·24h 선제 갱신", WARN),
        ("토큰 제시(핵심)", ACC),
        ("마운트·검증 완료", OK),
    ],
)

out = ASSETS / "01-02.projected-token-flow.svg"
d.save(str(out))
print("wrote", out)
