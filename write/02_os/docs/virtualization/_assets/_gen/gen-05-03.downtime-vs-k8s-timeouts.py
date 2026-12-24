#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-timeline
"""05-03. 라이브 마이그레이션 정지 구간과 etcd·쿠버네티스 기본 타임아웃 타임라인."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


class D2(D):
    """공용 dd.py 수정 없이 13px 한글 가독성과 범례 간격을 맞춘다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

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
            x += 40 + tw


W, H = 960, 444
assert W % 4 == 0 and H % 4 == 0

d = D2(
    W,
    H,
    "TIMELINE · 05-03",
    "정지 구간과 etcd·쿠버네티스 기본 시한 비교",
    "공식 기본값을 세 구간(0~1200ms, 축 단절 후 0~60s, 축 단절 후 taint 뒤 +300s)의 수평 타임라인에 놓아 etcd heartbeat 100ms, QEMU downtime-limit 300ms, Nova live_migration_downtime 500ms, etcd election-timeout 1000ms(초점)와 kubelet lease 갱신 10s, lease 유효 40s, NotReady 유예 50s, taint 뒤 +300s 파드 기본 축출(합계 약 350s 이상)의 여유 차이를 대조한다.",
    lead="컨트롤 플레인 etcd 선출 시한(1s)은 워커 NotReady 유예(50s)보다 50배 좁아 짧은 정지 지연에도 민감합니다",
)

# 구간 구획 (상단 띠로 ms / s 영역 구분)
# Seg 1: 0..1200ms -> x=48..480 (0.36 px/ms)
# Break 1: x=492..508
# Seg 2: 0..60s   -> x=520..760 (4.0 px/s)
# Break 2: x=772..788
# Seg 3: 300s     -> x=804..928 (300s at x=868)
AY = 240

d.o.append(
    f'<rect x="36" y="100" width="452" height="272" rx="8" '
    f'fill="{ACC}06" stroke="{ACC}44" stroke-width="1" stroke-dasharray="4 4"/>'
)
d.t(52, 122, "밀리초 구간 · 컨트롤 플레인(etcd) 민감", 13, ACC, KR, "start", 600)

d.o.append(
    f'<rect x="516" y="100" width="420" height="272" rx="8" '
    f'fill="{INFO}06" stroke="{INFO}44" stroke-width="1" stroke-dasharray="4 4"/>'
)
d.t(532, 122, "초 구간 · 워커 노드 lease·축출 여유", 13, INFO, KR, "start", 600)

# 수평 기준선 (축 단절 표시 // 포함)
d.line(48, AY, 480, AY, MUTED, 1.4)
d.line(520, AY, 760, AY, MUTED, 1.4)
d.line(804, AY, 920, AY, MUTED, 1.4)

# 축 단절 기호 (명시적 스케일 전환 표시)
for bx in (494, 774):
    d.t(bx + 6, AY + 5, "//", 13, MUTED, MONO, "middle", 700)

# 기준 눈금 (0ms, 10s..50s)
d.line(48, AY - 6, 48, AY + 6, MUTED, 1.2)
d.t(48, AY + 22, "0", 12, MUTED, MONO, "middle", 500)


def x_ms(ms):
    return round(48 + ms * 0.36)


def x_s(sec):
    return round(520 + sec * 4.0)


def event(x, above, dy, val_lbl, desc_lbl, col, focal=False, anchor="middle"):
    r = 6 if focal else 4
    y_end = AY - dy if above else AY + dy
    d.line(x, AY - r if above else AY + r, x, y_end, col, 1.4 if focal else 1.0)
    d.o.append(
        f'<circle cx="{x}" cy="{AY}" r="{r}" fill="{col}" stroke="{PAPER}" stroke-width="1.5"/>'
    )
    has_kr = any("가" <= ch <= "힣" for ch in val_lbl)
    val_fam = KR if has_kr else MONO
    val_sz = 13 if (focal or has_kr) else 12
    if above:
        d.t(x, y_end - 22, val_lbl, val_sz, col, val_fam, anchor, 700)
        d.t(x, y_end - 6, desc_lbl, 13, INK if focal else MUTED, KR, anchor, 700 if focal else 500)
    else:
        d.t(x, y_end + 16, val_lbl, val_sz, col, val_fam, anchor, 700)
        d.t(x, y_end + 34, desc_lbl, 13, INK if focal else MUTED, KR, anchor, 700 if focal else 500)


# Seg 1 사건 (0~1200ms 선형 비례)
# 100ms -> x=84
event(x_ms(100), False, 32, "100ms", "etcd heartbeat", INFO, anchor="start")
# 300ms -> x=156
event(x_ms(300), True, 36, "300ms", "QEMU 기본 한도", OK, anchor="middle")
# 500ms -> x=228
event(x_ms(500), False, 68, "500ms", "Nova 목표 한도", WARN, anchor="middle")
# 1000ms -> x=408 (Focal 1곳: ACC)
event(x_ms(1000), True, 48, "1000ms (1s)", "etcd 선출 시한", ACC, focal=True, anchor="middle")

# Seg 2 사건 (0~60s 선형 비례)
# 10s -> x=560
event(x_s(10), True, 36, "10s", "lease 갱신", INFO, anchor="middle")
# 40s -> x=680
event(x_s(40), False, 40, "40s", "lease 유효", WARN, anchor="middle")
# 50s -> x=720
event(x_s(50), True, 64, "50s", "NotReady 유예", BAD, anchor="middle")

# Seg 3 사건 (축 단절 뒤 taint 부여 후 +300s)
event(864, False, 40, "taint 뒤 +300s", "파드 기본 축출", BAD, anchor="middle")
d.t(864, AY + 40 + 52, "(합계 약 350s+)", 13, MUTED, KR, "middle", 500)

# 범례 (하단 여유 28px >= 16px)
d.legend(
    392,
    [
        ("주기·전송", INFO),
        ("QEMU 기본 한도", OK),
        ("임계·만료", WARN),
        ("etcd 선출(초점)", ACC),
        ("NotReady·축출", BAD),
    ],
)

out = d.save("05-03.downtime-vs-k8s-timeouts.svg")
print("saved:", out)
