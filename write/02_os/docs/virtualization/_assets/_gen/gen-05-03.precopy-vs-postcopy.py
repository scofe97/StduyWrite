#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-gantt
"""05-03. Pre-copy 와 Post-copy 메모리 이전 시간축 및 정지 구간 비교."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


class D2(D):
    """공용 dd.py 수정 없이 13px 가독성과 트랙 구획을 맞춘다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def track_zone(self, x, y, w, h, label):
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
            f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
        )
        self.t(x + 14, y + 22, label, 13, MUTED, KR, "start", 600)

    def bar(self, x, y, w, h, col, label, op="18", sw=1.2, txt_col=INK, fam=KR, size=13):
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{PAPER}"/>')
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" '
            f'fill="{col}{op}" stroke="{col}" stroke-width="{sw}"/>'
        )
        if label:
            self.t(x + w / 2, y + h / 2 + 5, label, size, txt_col, fam, "middle", 600)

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


W, H = 960, 560
assert W % 4 == 0 and H % 4 == 0

d = D2(
    W,
    H,
    "GANTT · 05-03",
    "Pre-copy와 Post-copy 메모리 이전과 정지 구간",
    "예시 8 GiB VM 기준으로 Pre-copy는 R1 전체 8 GiB, R2 변경 1.2 GiB, R3 변경 200 MiB 반복 복사 뒤 잔여량이 downtime-limit(QEMU 기본 300ms) 이내가 될 때 정지 구간에서 잔여 메모리와 장치 상태를 옮기고 대상에서 재개하며, Post-copy는 전환을 명령한 시점(예: 1차 복사 뒤)의 짧은 정지 구간에서 장치 상태만 보내고 대상 vCPU를 먼저 켠 채 userfaultfd 폴트와 백그라운드 전송을 병행한다.",
    lead="Pre-copy는 변경량이 임계치 이하로 줄어든 끝에 정지하고, Post-copy는 전환을 명령한 시점에 정지해 미도착 페이지를 폴트로 당깁니다",
)

# 시간축 헤더 (x=208..936, 진행 방향 좌→우)
X0, X1 = 208, 936
AXIS_Y = 104
RULE_Y = 116
d.t(16, AXIS_Y, "예시 8 GiB VM · 시간 →", 13, INFO, KR, "start", 600)
d.line(16, RULE_Y, X1, RULE_Y, RULE, 1.0)

TICKS = [
    (208, "이전 시작"),
    (444, "전환 시점(예: 1차 복사 뒤)"),
    (668, "수렴·전환"),
    (756, "대상 재개"),
    (932, "완료"),
]
for tx, lab in TICKS:
    d.t(tx, AXIS_Y, lab, 13, MUTED, KR, "middle" if tx < 920 else "end", 500)
    d.line(tx, RULE_Y + 2, tx, 488, RULE, 0.8, "2 6")

# Zone 1: Pre-copy (y=128..300)
d.track_zone(16, 128, X1 - 16, 172, "Pre-copy · 반복 복사 후 정지·전환")

BH = 32
R1 = 164
d.t(196, R1 + 21, "vCPU 상태", 13, INK, KR, "end", 600)
d.bar(208, R1, 456, BH, OK, "출발 호스트 실행")
# Focal 1곳: Pre-copy 정지 구간 (ACC)
d.bar(668, R1, 84, BH, ACC, "정지", op="24", sw=1.6, txt_col=ACC)
d.bar(756, R1, 176, BH, OK, "대상 호스트 실행")

R2 = 212
d.t(196, R2 + 21, "전송 데이터", 13, INK, KR, "end", 600)
d.bar(208, R2, 232, BH, INFO, "R1 전체 8 GiB")
d.bar(444, R2, 120, BH, WARN, "R2 1.2 GiB")
d.bar(568, R2, 96, BH, WARN, "R3 200 MiB")
d.bar(668, R2, 84, BH, INFO, "잔여·장치")
d.t(764, R2 + 21, "RARP 송신 · 완료", 13, MUTED, KR, "start", 500)

d.t(208, 276, "전환 조건: 잔여량 ÷ 대역폭 ≤ 300ms (QEMU 기본)", 13, ACC, KR, "start", 600)

# Zone 2: Post-copy (y=316..488)
d.track_zone(16, 316, X1 - 16, 172, "Post-copy · 조기 전환 후 폴트·백그라운드 복사")

R3 = 352
d.t(196, R3 + 21, "vCPU 상태", 13, INK, KR, "end", 600)
d.bar(208, R3, 232, BH, OK, "출발 호스트 실행")
d.bar(444, R3, 52, BH, BAD, "정지", op="22", sw=1.3, txt_col=BAD)
d.bar(500, R3, 432, BH, OK, "대상 호스트 즉시 재개 (폴트 시 대기)")

R4 = 400
d.t(196, R4 + 21, "전송 데이터", 13, INK, KR, "end", 600)
d.bar(208, R4, 232, BH, INFO, "전환 전 Pre-copy 복사")
d.bar(444, R4, 52, BH, INFO, "장치")
d.bar(500, R4, 352, BH, WARN, "userfaultfd 폴트 요청 + 백그라운드")
d.t(860, R4 + 21, "전송 끝", 13, MUTED, KR, "start", 500)

d.t(208, 464, "주의: 전환 뒤 망 단절 시 출발·대상 상태 분할", 13, BAD, KR, "start", 600)

# 범례 (하단 여유 28px >= 16px)
d.legend(
    508,
    [
        ("vCPU 실행", OK),
        ("초기·장치 전송", INFO),
        ("재전송·폴트", WARN),
        ("Pre-copy 정지(초점)", ACC),
        ("조기 정지·위험", BAD),
    ],
)

out = d.save("05-03.precopy-vs-postcopy.svg")
print("saved:", out)
