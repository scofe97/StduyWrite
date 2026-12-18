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

W, H = 984, 816
assert W % 4 == 0 and H % 4 == 0


def has_kr(s):
    return any("가" <= c <= "힣" for c in str(s))


class KrSeq(Seq):
    """Seq 서브클래스: 한글은 KR 13px, ASCII·값은 MONO 11px 로 구분한다."""

    def lanes(self, names, y0=104, lane_w=188):
        self.LX = {}
        xs = [124, 368, 612, 856]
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
    "kubelet 이 TokenRequest API 로 aud 와 exp=3600s 를 지정한 JWT 를 받아 파드에 마운트하고, "
    "TTL 80% 또는 24시간에 선제 갱신하며, 외부 서비스나 STS 가 TokenReview 또는 OIDC JWKS 로 토큰을 검증하는 시간순 교환이다.",
    lead="kubelet 이 단기 JWT 를 투사·갱신하고, 외부 검증자는 온라인 TokenReview 또는 오프라인 JWKS 를 선택합니다",
)

lanes = [
    ("Pod 앱", "ns=app · sa=api"),
    ("kubelet", "projected 볼륨"),
    ("kube-apiserver", "TokenRequest·Review"),
    ("외부 서비스·STS", "Istio CA · AWS STS"),
]
d.lanes(lanes, y0=104, lane_w=188)
d.rails(748)

# Combined fragment ALT (TokenReview vs OIDC JWKS) — kube-apiserver ↔ 외부 서비스·STS
FX, FY, FW, FH = 576, 468, 384, 224
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" '
    f'fill="{INK}0A" stroke="{INK}38" stroke-width="1"/>'
)
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="44" height="18" rx="2" '
    f'fill="{PAPER}" stroke="{INK}38" stroke-width="1"/>'
)
d.t(FX + 22, FY + 13, "ALT", 8, MUTED, MONO, "middle", 600)

# Guard 1 & divider & Guard 2 (13px 한글로 가독성 1.3% 이상 확보)
d.t(FX + 52, FY + 15, "[TokenReview · 실시간 검증]", 13, INFO, KR, "start", 600)
DIV_Y = 604
d.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, f"{INK}33", 1.0, "4 3")
d.t(FX + 12, DIV_Y + 20, "[OIDC JWKS · 오프라인 검증]", 13, OK, KR, "start", 600)

# Activation bars (ALT 프레임 경계와 겹치지 않게 구간별 분리)
d.act("kubelet", 176, 296, INFO)
d.act("kube-apiserver", 180, 244, INFO)
d.act("kubelet", 328, 396, WARN)
d.act("kube-apiserver", 332, 356, WARN)
d.act("외부 서비스·STS", 428, 456, ACC)
d.act("외부 서비스·STS", 512, 580, INFO)
d.act("kube-apiserver", 512, 580, INFO)
d.act("외부 서비스·STS", 644, 676, INFO)
d.act("kube-apiserver", 644, 676, INFO)
d.act("외부 서비스·STS", 708, 736, OK)

# 1~3. 초기 투사 토큰 발급 및 마운트
d.msg("kubelet", "kube-apiserver", "TokenRequest", 188, INFO, "info", sub="aud · exp=3600s")
d.msg("kube-apiserver", "kubelet", "Signed JWT", 236, INFO, "info", dash="4 3", sub="pod UID 바인딩")
d.msg("kubelet", "Pod 앱", "projected 마운트", 284, OK, "ok", sub=".../serviceaccount/token")

# 4~5. TTL 80% (48m) 또는 24h 선제 갱신
d.msg("kubelet", "kube-apiserver", "선제 재발급", 340, WARN, "warn", sub="TTL 80%(48m) · 24h")
d.msg("kubelet", "Pod 앱", "원자적 파일 교체", 388, WARN, "warn", sub="앱 주기적 재로딩")

# 6. 핵심 호출 (Focal 1곳: ACC)
d.msg("Pod 앱", "외부 서비스·STS", "Bearer JWT 제시", 436, ACC, "acc", sub="aud=istio-ca | sts")

# 7a~7b. ALT 영역 1: TokenReview 온라인 검증
d.msg("외부 서비스·STS", "kube-apiserver", "POST TokenReview", 520, INFO, "info", sub="aud · Pod 생존 확인")
d.msg("kube-apiserver", "외부 서비스·STS", "authenticated: true", 572, OK, "ok", dash="4 3", sub="sub · pod-uid 반환")

# 8. ALT 영역 2: OIDC JWKS 오프라인 검증
d.msg("외부 서비스·STS", "kube-apiserver", "GET /openid/v1/jwks", 656, INFO, "info", sub="공개키 캐시 · 로컬 검증")

# 9. 최종 자격 발급 응답
d.msg("외부 서비스·STS", "Pod 앱", "임시 자격 · SVID 발급", 720, OK, "ok", dash="4 3", sub="STS 키 · X.509 인증서")

LEG_Y = 768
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
