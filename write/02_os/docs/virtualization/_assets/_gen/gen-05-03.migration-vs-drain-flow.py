#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
"""05-03. 노드 역할과 조건에 따른 라이브 마이그레이션 vs kubectl drain 선택 흐름도."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO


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


W, H = 960, 680
assert W % 4 == 0 and H % 4 == 0

d = D2(
    W,
    H,
    "FLOWCHART · 05-03",
    "노드 역할과 조건별 마이그레이션·drain 선택",
    "호스트 점검이나 노드 이전이 필요할 때 1단계 게스트 커널·kubelet 교체나 패스스루 장치 여부, 2단계 컨트롤 플레인(etcd) 여부(초점, 전원 정상 확인 뒤 3단계 조건으로 합류), 3단계 공유 디스크·CPU 호환·낮은 메모리 변경률 충족 여부에 따라 Pre-copy 라이브 마이그레이션과 kubectl drain 중 안전한 수단을 가르는 순서도.",
    lead="패스스루·게스트 커널·kubelet 교체는 drain으로 보내고, 컨트롤 플레인도 3번 조건을 거쳐 1대씩 옮깁니다",
)


def badge(x, y, txt, col):
    w = 24 if len(txt) == 1 else 28
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="18" rx="9" '
        f'fill="{col}24" stroke="{col}" stroke-width="1.1"/>'
    )
    d.t(x + w / 2, y + 13, txt, 11, col, MONO, "middle", 700)


def diamond(cx, cy, hw, hh, line1, line2, stroke_col, fill_col=PAPER2, sw=1.2, sub_col=MUTED):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{fill_col}" stroke="{stroke_col}" stroke-width="{sw}"/>')
    d.t(cx, cy - 2, line1, 13, INK, KR, "middle", 600)
    d.t(cx, cy + 17, line2, 13, sub_col, KR, "middle", 500)


CX = 256
RX = 564
RW = 360

# 1. 직각 화살표 (선 먼저 그리기, 모든 연결선 >= 36px)
# Start -> D1
d.arrow([(CX, 136), (CX, 172)], INFO, "info", 1.5)
# D1 (예 -> 우측 drain)
d.arrow([(CX + 172, 216), (RX, 216)], INFO, "info", 1.5)
d.t(492, 204, "1a 예", 13, INFO, KR, "middle", 600)
# D1 (아니오 -> D2)
d.arrow([(CX, 260), (CX, 300)], MUTED, "ar", 1.5)
d.t(CX + 12, 284, "1b 아니오", 13, MUTED, KR, "start", 600)

# D2 (예 -> 우측 컨트롤 플레인 사전 확인 -> 3단계 조건 합류)
d.arrow([(CX + 172, 344), (RX, 344)], WARN, "warn", 1.5)
d.t(492, 332, "2a 예", 13, WARN, KR, "middle", 600)
# 2a -> D3 합류 (전원 정상 시 3번 조건 통과)
d.arrow([(RX + RW // 2, 376), (RX + RW // 2, 420), (CX + 4, 420)], WARN, "warn", 1.5)
d.t(520, 410, "전원 정상 시 3번 확인", 13, WARN, KR, "middle", 600)
# D2 (아니오 -> D3)
d.arrow([(CX, 388), (CX, 452)], MUTED, "ar", 1.5)
d.t(CX - 12, 418, "2b 아니오", 13, MUTED, KR, "end", 600)

# D3 (예 -> 우측 Pre-copy)
d.arrow([(CX + 172, 496), (RX, 496)], OK, "ok", 1.5)
d.t(492, 484, "3a 예", 13, OK, KR, "middle", 600)
# D3 (아니오 -> 하단 drain)
d.arrow([(CX, 540), (CX, 576)], INFO, "info", 1.5)
d.t(CX + 12, 562, "3b 아니오", 13, INFO, KR, "start", 600)

# 2. 노드 도형 (Flowchart 규약: Oval 시작, Diamond 분기, Rect 조치)
# Start Oval
d.tone(128, 96, 256, 40, INFO, 20, "14", 1.3)
d.t(CX, 121, "시작: 호스트 점검 · 노드 이전", 13, INK, KR, "middle", 600)

# Decision 1
badge(60, 176, "1", MUTED)
diamond(CX, 216, 172, 44, "게스트 커널·kubelet 교체", "또는 VFIO · SR-IOV?", MUTED)
d.tone(RX, 184, RW, 64, INFO, 6, "14", 1.2)
d.t(RX + RW / 2, 210, "kubectl drain 후 재부팅·교체", 13, INK, KR, "middle", 600)
d.t(RX + RW / 2, 232, "패스스루·게스트 커널 교체는 재시작 전제", 13, MUTED, KR, "middle", 500)

# Decision 2 (Focal 1곳: ACC)
badge(60, 304, "2", ACC)
diamond(CX, 344, 172, 44, "컨트롤 플레인", "(etcd 포함)?", ACC, fill_col=f"{ACC}14", sw=1.5, sub_col=ACC)
d.tone(RX, 312, RW, 64, WARN, 6, "14", 1.2)
d.t(RX + RW / 2, 338, "etcd 전원 정상 확인 · 1대씩 진행", 13, INK, KR, "middle", 600)
d.t(RX + RW / 2, 360, "리더 후순위 · 비정상 시 교체 권장", 13, MUTED, KR, "middle", 500)

# Decision 3
badge(60, 456, "3", MUTED)
diamond(CX, 496, 172, 44, "공유 디스크 · CPU 호환", "낮은 변경률?", MUTED)
d.tone(RX, 464, RW, 64, OK, 6, "14", 1.2)
d.t(RX + RW / 2, 490, "Pre-copy 라이브 마이그레이션", 13, INK, KR, "middle", 600)
d.t(RX + RW / 2, 512, "파드·TCP 유지 (컨트롤 플레인은 1대씩)", 13, MUTED, KR, "middle", 500)

# Bottom Action (조건 미충족)
d.tone(76, 576, 360, 40, INFO, 6, "14", 1.2)
d.t(CX, 601, "kubectl drain·교체 권장 (불가 시 튜닝 검토)", 13, INK, KR, "middle", 600)

# 3. 범례 (하단 여유 22px >= 16px)
d.legend(
    636,
    [
        ("drain·교체 경로", INFO),
        ("핵심 분기(초점)", ACC),
        ("1대씩 신중 이전", WARN),
        ("라이브 마이그레이션", OK),
    ],
)

out = d.save("05-03.migration-vs-drain-flow.svg")
print("saved:", out)
