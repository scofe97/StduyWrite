#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""kubeadm certs renew 이후 만료 전 선제 재등록·Secret 만료일 검증 권장 경로(1~7)와 누락 시 401 장애 분기(8a~8b).

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import Seq, esc, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 888
assert W % 4 == 0 and H % 4 == 0


def has_kr(s):
    return any("가" <= c <= "힣" for c in str(s))


class KrSeq(Seq):
    """Seq 서브클래스: 한글 13px(1.35%) 이상, ASCII·값은 MONO 11px 로 구분한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def lanes(self, names, y0=132, lane_w=184):
        self.LX = {}
        xs = [120, 360, 600, 840]
        for (nm, sub), x in zip(names, xs):
            self.LX[nm] = x
            self.box(x - lane_w // 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            sz_n = 13 if has_kr(nm) else 12
            self.t(x, y0 + 21, nm, sz_n, INK, KR if has_kr(nm) else MONO, "middle", 600)
            sz_s = 13 if has_kr(sub) else 11
            self.t(x, y0 + 40, sub, sz_s, MUTED, KR if has_kr(sub) else MONO)
        self.lane_top = y0 + 48
        return self.LX

    def act(self, lane, y1, y2, c=MUTED):
        x = self.LX[lane]
        self.o.append(
            f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" rx="2" '
            f'fill="{INK}0F" stroke="{c}" stroke-width="0.9"/>'
        )

    def msg(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, mask=False):
        x1, x2 = self.LX[a], self.LX[b]
        sgn = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 6 * sgn} {y} L {x2 - 6 * sgn} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) // 2
        lsz = 13 if has_kr(label) else 11
        if mask:
            lw = sum(lsz if "가" <= ch <= "힣" else lsz * 0.62 for ch in label) + 12
            self.o.append(
                f'<rect x="{mx - lw / 2:.1f}" y="{y - 23}" width="{lw:.1f}" height="18" rx="2" fill="{PAPER}"/>'
            )
        self.t(mx, y - 9, label, lsz, c, KR if has_kr(label) else MONO, "middle", 600)
        if sub:
            ssz = 13 if has_kr(sub) else 11
            if mask:
                sw_ = sum(ssz if "가" <= ch <= "힣" else ssz * 0.62 for ch in sub) + 12
                self.o.append(
                    f'<rect x="{mx - sw_ / 2:.1f}" y="{y + 4}" width="{sw_:.1f}" height="18" rx="2" fill="{PAPER}"/>'
                )
            self.t(mx, y + 18, sub, ssz, MUTED, KR if has_kr(sub) else MONO)

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 34 + tw


d = KrSeq(
    W,
    H,
    "SEQUENCE · CERT RENEWAL & EXTERNAL REBIND",
    "인증서 갱신 뒤 만료 전 재등록과 누락 시 지연 장애",
    "운영자가 kubeadm certs renew 와 정적 파드 재시작을 마친 뒤 이전 notAfter 이전에 선제 재등록하고 "
    "cluster Secret 만료일(notAfter) 확인과 실통신 검증으로 완료하는 권장 경로(1~7)와, "
    "재등록을 누락해 notAfter 이후 401 장애가 발생하는 분기(8a~8b)를 대조한다.",
    lead="이전 notAfter 전에는 구 인증서도 통과하므로 만료 전에 재등록하고 저장된 만료일부터 확인합니다",
)

# 시작 요청 트리거 배지 (lane 1 상단 16px 여유)
d.box(16, 92, 232, 24, PAPER2, INFO, sw=1.1, r=12)
d.t(132, 109, "시작: kubeadm certs renew", 13, INFO, KR, "middle", 600)

lanes = [
    ("운영자", "kubectl · argocd"),
    ("컨트롤 플레인", "kubeadm · manifests"),
    ("외부 소비자", "Argo CD · CI 사본"),
    ("kube-apiserver", "TCP 6443 · X.509"),
]
d.lanes(lanes, y0=132, lane_w=184)
d.rails(824)

# 시간 구간 박스 1: 만료 전 권장 경로 (4a~7 포함, fill=none 으로 mask 배경과 완벽 일체화)
BX1, BY1, BW1, BH1 = 64, 360, 832, 296
d.o.append(
    f'<rect x="{BX1}" y="{BY1}" width="{BW1}" height="{BH1}" rx="4" '
    f'fill="none" stroke="{OK}88" stroke-width="1.1"/>'
)
# 레인 선(x=120, x=360) 사이에 안착하는 헤더 배지
d.o.append(
    f'<rect x="136" y="{BY1 + 4}" width="212" height="22" rx="3" fill="{PAPER}" stroke="{OK}" stroke-width="0.9"/>'
)
d.t(242, BY1 + 20, "만료 전 권장 경로 (notAfter 전)", 13, OK, KR, "middle", 600)

# 시간 구간 박스 2: 재등록 누락 시 지연 장애 분기 (8a~8b)
BX2, BY2, BW2, BH2 = 540, 672, 356, 140
d.o.append(
    f'<rect x="{BX2}" y="{BY2}" width="{BW2}" height="{BH2}" rx="4" '
    f'fill="none" stroke="{BAD}88" stroke-width="1.1"/>'
)
# 레인 선(x=600, x=840) 사이에 안착하는 헤더 배지
d.o.append(
    f'<rect x="612" y="{BY2 + 4}" width="216" height="22" rx="3" fill="{PAPER}" stroke="{BAD}" stroke-width="0.9"/>'
)
d.t(720, BY2 + 20, "재등록 누락 시 (notAfter 경과)", 13, BAD, KR, "middle", 600)

# Activation bars
d.act("운영자", 200, 276, INFO)
d.act("컨트롤 플레인", 204, 336, INFO)
d.act("kube-apiserver", 312, 340, INFO)
d.act("외부 소비자", 408, 472, WARN)
d.act("kube-apiserver", 408, 472, WARN)
d.act("운영자", 508, 584, ACC)
d.act("외부 소비자", 512, 644, OK)
d.act("kube-apiserver", 616, 644, OK)
d.act("외부 소비자", 720, 796, BAD)
d.act("kube-apiserver", 720, 796, BAD)

# 1~3. 컨트롤 플레인 갱신 및 재시작
d.msg("운영자", "컨트롤 플레인", "1 certs renew all", 212, INFO, "info", sub="admin.conf 갱신")
d.msg("운영자", "컨트롤 플레인", "2 정적 파드 재시작", 268, INFO, "info", sub="manifests 이동·복원")
d.msg("컨트롤 플레인", "kube-apiserver", "3 새 인증서 로드", 324, INFO, "info", sub="외부 사본 미변경", mask=True)

# 4a~4b. 갱신 직후 착시 (만료 전에도 구 인증서가 통과함)
d.msg("외부 소비자", "kube-apiserver", "4a 구 인증서 호출", 416, WARN, "warn", sub="X.509 폐기 미지원")
d.msg("kube-apiserver", "외부 소비자", "4b 200 OK (정상 착시)", 464, WARN, "warn", dash="4 3")

# 5~7. 만료 전 선제 재등록(Focal ACC) -> 저장 만료일 확인 -> 실통신 검증
d.msg("운영자", "외부 소비자", "5 만료 전 자격 재등록", 520, ACC, "acc", sub="--upsert · Secret 교체", mask=True)
d.msg("운영자", "외부 소비자", "6 Secret 만료일 확인", 576, OK, "ok", sub="certData notAfter 검증", mask=True)
d.msg("외부 소비자", "kube-apiserver", "7 새 인증서 실통신", 632, OK, "ok", sub="app get --refresh · OK")

# 8a~8b. 재등록 누락 시 지연 장애 분기
d.msg("외부 소비자", "kube-apiserver", "8a 만료 인증서 호출", 732, BAD, "bad", sub="재등록 누락")
d.msg("kube-apiserver", "외부 소비자", "8b 401 Unauthorized", 784, BAD, "bad", dash="4 3", sub="지연 장애 발생")

LEG_Y = 840
assert H - LEG_Y == 48
d.legend(
    LEG_Y,
    [
        ("갱신·재시작", INFO),
        ("구 인증서 착시", WARN),
        ("만료 전 재등록", ACC),
        ("만료일·통신 검증", OK),
        ("누락 시 401 장애", BAD),
    ],
)

out = ASSETS / "01-01.cert-renewal-rebind-flow.svg"
d.save(str(out))
print("wrote", out)
