#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""kubectl exec credential plugin (ExecCredential) 토큰 발급·캐시·API 인증 시퀀스.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import Seq, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import Seq, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 760
assert W % 4 == 0 and H % 4 == 0


def has_kr(s):
    return any("가" <= c <= "힣" for c in str(s))


class KrSeq(Seq):
    """Seq 서브클래스: 한글은 KR 13px, ASCII·값은 MONO 11px 로 구분한다."""

    def lanes(self, names, y0=132, lane_w=192):
        self.LX = {}
        xs = [116, 352, 588, 824]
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

    def selfmsg(self, a, label, y, c=MUTED, mk="info", sub=None):
        x = self.LX[a]
        self.path(f"M {x + 4} {y - 10} L {x + 44} {y - 10} L {x + 44} {y + 10} L {x + 8} {y + 10}", c, 1.4, m=mk)
        lsz = 13 if has_kr(label) else 11
        self.t(x + 56, y - 3, label, lsz, c, KR if has_kr(label) else MONO, "start", 600)
        if sub:
            ssz = 13 if has_kr(sub) else 11
            self.t(x + 56, y + 16, sub, ssz, MUTED, KR if has_kr(sub) else MONO, "start")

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
    "SEQUENCE · EXEC CREDENTIAL PLUGIN FLOW",
    "exec 플러그인 토큰 발급과 API 인증 흐름",
    "kubectl 이 kubeconfig 의 users[*].user.exec 블록을 읽고, 캐시가 없거나 만료되면 "
    "플러그인 바이너리를 실행해 ExecCredential JSON(status.token, status.expirationTimestamp)을 받습니다. "
    "이후 Authorization: Bearer 헤더로 kube-apiserver 에 요청하고, 서버가 클라우드 IAM·STS 검증 후 응답합니다.",
    lead="client-go 는 ExecCredential JSON 의 단기 토큰을 캐시하고 Authorization: Bearer 헤더로 요청합니다",
)

# 시작 요청 트리거 배지 (lane 1 상단 16px 여유)
d.box(20, 92, 192, 24, PAPER2, INFO, sw=1.1, r=12)
d.t(116, 109, "시작: kubectl get pods", 13, INFO, KR, "middle", 600)

lanes = [
    ("kubectl", "client-go exec"),
    ("exec 플러그인", "aws · ncp-iam"),
    ("클라우드 IAM·STS", "STS · NCP IAM"),
    ("kube-apiserver", "Webhook · AuthN"),
]
d.lanes(lanes, y0=132, lane_w=192)
d.rails(692)

# Combined fragment OPT (토큰 캐시 없음 또는 만료) — kubectl ↔ exec 플러그인 ↔ 클라우드 IAM·STS
FX, FY, FW, FH = 68, 252, 568, 232
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" '
    f'fill="{INK}0A" stroke="{INK}38" stroke-width="1"/>'
)
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="40" height="16" rx="2" '
    f'fill="{PAPER}" stroke="{INK}38" stroke-width="1"/>'
)
d.t(FX + 20, FY + 12, "OPT", 8, MUTED, MONO, "middle", 600)

# Guard (lifeline x=116 과 겹치지 않게 오른쪽 16px 띄움)
d.o.append(f'<rect x="{FX + 64}" y="{FY + 4}" width="136" height="18" rx="2" fill="{PAPER}"/>')
d.t(FX + 68, FY + 17, "[토큰 캐시 없음·만료]", 13, INFO, KR, "start", 600)

# Activation bars
d.act("kubectl", 196, 240, INFO)
d.act("kubectl", 292, 464, INFO)
d.act("exec 플러그인", 296, 460, INFO)
d.act("클라우드 IAM·STS", 344, 412, INFO)
d.act("kube-apiserver", 516, 676, ACC)
d.act("클라우드 IAM·STS", 560, 632, WARN)

# 1. kubeconfig 읽기 (self-message)
d.selfmsg("kubectl", "1 kubeconfig 읽기", 216, INFO, "info", sub="users[*].user.exec")

# 2~5. OPT 영역: 플러그인 실행 → (선택) 임시 자격 → ExecCredential JSON 반환
d.msg("kubectl", "exec 플러그인", "2 exec 실행", 304, INFO, "info", sub="KUBERNETES_EXEC_INFO")
d.msg("exec 플러그인", "클라우드 IAM·STS", "3 임시 자격 요청(선택)", 352, INFO, "info", sub="AssumeRole · SSO 갱신")
d.msg("클라우드 IAM·STS", "exec 플러그인", "4 임시 자격 응답", 400, INFO, "info", dash="4 3", sub="키 보유 시 3·4 생략")
d.msg("exec 플러그인", "kubectl", "5 ExecCredential JSON", 448, INFO, "info", dash="4 3", sub="token · expirationTimestamp")

# 6. API 서버에 Bearer 토큰 제출 (단일 Focal: ACC)
d.msg("kubectl", "kube-apiserver", "6 Authorization: Bearer", 524, ACC, "acc", sub="k8s-aws-v1. · k8s-ncp-v1.")

# 7~8. API 서버 검증 웹훅 → IAM/STS
d.msg("kube-apiserver", "클라우드 IAM·STS", "7 토큰 서명 검증", 572, WARN, "warn", sub="STS · NCP 검증 웹훅")
d.msg("클라우드 IAM·STS", "kube-apiserver", "8 호출자 신원 응답", 624, OK, "ok", dash="4 3", sub="ARN · NRN")

# 9. 최종 API 응답
d.msg("kube-apiserver", "kubectl", "9 API 응답 (200 / 401)", 668, OK, "ok", dash="4 3", sub="401 시 캐시 갱신")

LEG_Y = 712
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("발급·로컬 실행", INFO),
        ("Bearer 제출(핵심)", ACC),
        ("토큰 검증", WARN),
        ("신원·응답", OK),
    ],
)

out = ASSETS / "01-01.exec-credential-flow.svg"
d.save(str(out))
print(f"wrote {out.name}  viewBox={W}x{H}")
