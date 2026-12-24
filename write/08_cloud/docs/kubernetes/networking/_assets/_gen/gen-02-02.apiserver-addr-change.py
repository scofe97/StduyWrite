#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart — 운영 중 API 서버 주소(IP/FQDN) 변경 시 백업, 구+신 주소 SAN 인증서 선반영(focal), apiserver 재기동과 새 VIP LB 병행 생성, 사전 TLS 검증 게이트(실패 시 무중단 중단), 컨트롤 플레인·ConfigMap·워커 kubelet 순차 갱신, 최종 헬스 게이트(실패 시 백업 인증서·kubeconfig·ConfigMap 3종 재적용), 구 VIP LB 회수 흐름을 보인다.
"""운영 중 API 서버 주소 변경 순차 갱신과 실패 시 롤백 흐름 도식.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 1024
d = D(
    W,
    H,
    "KUBERNETES · API SERVER ADDRESS MIGRATION FLOW",
    "운영 중 API 서버 주소 변경과 실패 시 롤백 흐름",
    "운영 중 API 서버 주소를 변경할 때 PKI·ConfigMap 3종·etcd 스냅샷 백업 뒤 구 주소와 신 주소를 함께 담은 SAN 인증서를 먼저 반영하고, apiserver 순차 재기동과 새 VIP LB 병행 생성 뒤 신규 주소 TLS 검증을 통과하면 컨트롤 플레인 kubeconfig·ConfigMap·워커 kubelet을 순차 갱신하며 각 게이트 실패 시 중단 또는 백업 인증서·kubeconfig·ConfigMap 재적용으로 분기하는 절차.",
    lead=None,
)
d.t(
    12,
    74,
    "구·신 주소를 함께 담은 SAN 인증서와 새 VIP LB를 먼저 준비하고 검증 게이트를 거쳐 클러스터 단절을 막습니다",
    13,
    MUTED,
    KR,
    "start",
)


def has_kr(text):
    return any("가" <= ch <= "힣" for ch in str(text))


def text_w(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


def fit(txt, size, limit):
    w = text_w(txt, size)
    assert w <= limit, (txt, round(w, 1), limit)


def draw_legend(y, items, size=13):
    d.line(12, y, W - 24, y, RULE, 0.8)
    d.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
    x = 96
    for lab, c in items:
        d.o.append(
            f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
            f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
        )
        d.t(x + 22, y + 22, lab, size, MUTED, KR, "start")
        x += int(text_w(lab, size)) + 40


def draw_step(x, y, w, h, title, sub, col, op="14", sw=1.2, is_focal=False):
    cx = x + w // 2
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
    d.tone(x, y, w, h, col, r=6, op=op, sw=sw)
    fit(title, 13, w - 16)
    f_sub = KR if has_kr(sub) else MONO
    s_sub = 13 if f_sub == KR else 12
    fit(sub, s_sub, w - 16)
    d.t(cx, y + 24, title, 13, col if is_focal else INK, KR, weight=600)
    d.t(cx, y + 46, sub, s_sub, INK if is_focal else MUTED, f_sub)


def draw_diamond(cx, cy, hw, hh, label, col):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{col}" stroke-width="1.3"/>')
    fit(label, 13, int(hw * 1.45))
    d.t(cx, cy + 5, label, 13, INK, KR, weight=600)


# Left main column (x=56..472, w=416, cx=264)
LX, LW = 56, 416
LCX = LX + LW // 2  # 264
# Right rollback/abort column (x=576..920, w=344, cx=748)
RX, RW = 576, 344
RCX = RX + RW // 2  # 748

# Diamond half-width=200 (left=64, right=464), half-height=40
# Horizontal arrow from diamond tip 464 to RX-4=572 -> length 108px
# Vertical arrow gap=40 (arrow length 36px; 36*4=144 >= 108 -> zero short advice)
DHW, DHH = 200, 40

# Start Oval
SY, SH = 96, 36
d.box(LCX - 136, SY, 272, SH, PAPER2, RULE, sw=1.2, r=18)
d.t(LCX, SY + 23, "시작: API 서버 주소 변경", 13, INK, KR, weight=600)

# Step 1: Backup
S1Y, S_H = 172, 60
draw_step(LX, S1Y, LW, S_H, "1. PKI · ConfigMap · etcd 백업", "/etc/kubernetes · ConfigMap 3종 · 스냅샷", INFO)

# Step 2: SAN cert (focal)
S2Y = 272
draw_step(
    LX,
    S2Y,
    LW,
    S_H,
    "2. 구+신 주소 SAN 인증서 선반영",
    "apiserver.crt 재발급 · 기존 연결 유지",
    ACC,
    op="1E",
    sw=1.6,
    is_focal=True,
)

# Step 3: apiserver restart & parallel new VIP LB
S3Y = 372
draw_step(
    LX,
    S3Y,
    LW,
    S_H,
    "3. apiserver 재기동 · 새 VIP LB 생성",
    "static Pod 순차 재기동 · 기존 멤버 등록",
    INFO,
)

# Decision 1 (Pre-cutover TLS verify)
D1_CY = 512  # top=472, bottom=552
draw_diamond(LCX, D1_CY, DHW, DHH, "4. 신규 주소 TLS · /readyz?", WARN)

# Abort Box 1 (Right of D1)
draw_step(
    RX,
    D1_CY - 30,
    RW,
    60,
    "4b. 전환 중단 · 구 인증서 복원",
    "PKI 백업 복구 · 구 VIP LB 유지",
    WARN,
)

# Step 5: Control plane & ConfigMap update
S5Y = 592
draw_step(
    LX,
    S5Y,
    LW,
    S_H,
    "5. 컨트롤 플레인 · ConfigMap 갱신",
    "kubeadm-config · cluster-info · kubeconfig",
    INFO,
)

# Step 6: Worker & Add-on cutover
S6Y = 692
draw_step(
    LX,
    S6Y,
    LW,
    S_H,
    "6. 워커 kubelet · kube-proxy 전환",
    "kubelet.conf · CNI · 외부 kubectl",
    INFO,
)

# Decision 2 (Post-cutover health verify)
D2_CY = 832  # top=792, bottom=872
draw_diamond(LCX, D2_CY, DHW, DHH, "7. 노드 Ready · etcd 헬스?", BAD)

# Rollback Box 2 (Right of D2)
draw_step(
    RX,
    D2_CY - 30,
    RW,
    60,
    "7b. 백업 인증서 · 설정 재적용",
    "인증서 · kubeconfig · ConfigMap 3종",
    BAD,
)

# End Oval (Complete)
EY, EH = 912, 48
d.o.append(f'<rect x="{LCX - 168}" y="{EY}" width="336" height="{EH}" rx="24" fill="{PAPER}"/>')
d.tone(LCX - 168, EY, 336, EH, OK, r=24, op="16", sw=1.3)
d.t(LCX, EY + 20, "8. 완료: 구 VIP LB · 구 SAN 회수", 13, OK, KR, weight=600)
d.t(LCX, EY + 39, "신규 FQDN · VIP 단독 운영", 13, MUTED, KR)

# Vertical Arrows (x = LCX = 264, length = 36px each)
d.arrow([(LCX, SY + SH), (LCX, S1Y - 4)], INFO, "info", 1.4)
d.arrow([(LCX, S1Y + S_H), (LCX, S2Y - 4)], ACC, "acc", 1.6)
d.arrow([(LCX, S2Y + S_H), (LCX, S3Y - 4)], ACC, "acc", 1.6)
d.arrow([(LCX, S3Y + S_H), (LCX, D1_CY - DHH - 4)], INFO, "info", 1.4)

d.arrow([(LCX, D1_CY + DHH), (LCX, S5Y - 4)], OK, "ok", 1.4)
d.t(LCX + 12, D1_CY + DHH + 23, "4a 통과", 13, OK, KR, "start", 600)

d.arrow([(LCX, S5Y + S_H), (LCX, S6Y - 4)], INFO, "info", 1.4)
d.arrow([(LCX, S6Y + S_H), (LCX, D2_CY - DHH - 4)], INFO, "info", 1.4)

d.arrow([(LCX, D2_CY + DHH), (LCX, EY - 4)], OK, "ok", 1.4)
d.t(LCX + 12, D2_CY + DHH + 23, "7a 통과", 13, OK, KR, "start", 600)

# Horizontal Arrows (from diamond right tip x=464 to RX-4=572, length=108px)
mid_x = (LCX + DHW + RX) // 2  # 520
d.arrow([(LCX + DHW, D1_CY), (RX - 4, D1_CY)], WARN, "warn", 1.4)
d.t(mid_x, D1_CY - 12, "4b 실패", 13, WARN, KR, "middle", 600)

d.arrow([(LCX + DHW, D2_CY), (RX - 4, D2_CY)], BAD, "bad", 1.4)
d.t(mid_x, D2_CY - 12, "7b 실패", 13, BAD, KR, "middle", 600)

# Legend (y=976, H=1024 -> bottom margin 1024 - (976 + 22) = 26px >= 16px)
draw_legend(
    976,
    [
        ("핵심 선행 (SAN)", ACC),
        ("백업·순차 갱신", INFO),
        ("사전 중단", WARN),
        ("설정 재적용 롤백", BAD),
        ("검증 통과·완료", OK),
    ],
)

out = ASSETS / "02-02.apiserver-addr-change.svg"
d.save(str(out))
print(f"wrote {out.name} viewBox={W}x{H}")
