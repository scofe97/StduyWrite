#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-nested — 단일 /var 파티션 안에 /var/lib/{etcd, kubelet, containerd} 가 함께 놓여 nodefs 와 imagefs 여유를 공유하는 구조(왼쪽)와 세 경로를 별도 마운트 파티션으로 분리해 장애 반경을 격리한 구조(오른쪽)를 중첩 포함으로 대조한다. focal 은 공유 파티션에서 이미지 급증 영향을 직접 받는 /var/lib/etcd.
"""/var 단일 파티션 공존 위험 대 별도 마운트 분리 중첩 도식.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 544
assert W % 4 == 0 and H % 4 == 0


def text_w(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


def fit(txt, size, limit):
    w = text_w(txt, size)
    assert w <= limit, (txt, round(w, 1), limit)


class Canvas(D):
    """dd.py 를 수정하지 않고 lead·legend 한글 가독성(>=13px)을 맞춘 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 84
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            x += 22 + int(text_w(lab, 13)) + 26


def ring(d, x, y, w, h, title, sub, col, op="0A", sw=1.1, r=8):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{PAPER}"/>')
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" '
        f'fill="{col}{op}" stroke="{col}" stroke-width="{sw}"/>'
    )
    fit(title, 13.5, w - 28)
    d.t(x + 16, y + 24, title, 13.5, col, KR, "start", 600)
    if sub:
        fit(sub, 13, w - 28)
        d.t(x + 16, y + 44, sub, 13, MUTED, KR, "start")


def leaf(d, x, y, w, h, title, sub, col, focal=False):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, w, h, col, r=6, op="1F", sw=1.6)
    else:
        d.tone(x, y, w, h, col, r=6, op="14", sw=1.0)
    fit(title, 13, w - 24)
    fit(sub, 13, w - 24)
    d.t(x + 14, y + 24, title, 13, col if focal else INK, KR, "start", 600)
    d.t(x + 14, y + 46, sub, 13, INK if focal else MUTED, KR, "start")


d = Canvas(
    W,
    H,
    "KUBERNETES · DISK CONTAINMENT",
    "/var 단일 파티션 공존 위험과 별도 마운트 격리",
    "왼쪽은 /var 단일 파티션 안에 /var/lib/etcd, /var/lib/kubelet, /var/lib/containerd 가 함께 들어 nodefs 와 imagefs 여유를 공유해 etcd 장애 위험이 커지는 구조를, 오른쪽은 세 경로를 별도 마운트로 분리해 축출 신호와 장애 반경을 격리한 구조를 중첩 포함으로 보인다.",
    lead="kubelet 기본 축출 임계값: nodefs.available < 10% · imagefs.available < 15% · inode < 5%",
)

# ── 왼쪽: 단일 /var 파티션 공존 (중첩 3단: /var → /var/lib → 3개 경로) ──────
ring(
    d, 16, 100, 452, 376,
    "단일 파티션 · /var (공유 디스크)",
    "nodefs · imagefs 동일 파일시스템 공유",
    WARN, op="0B", sw=1.2, r=8,
)
ring(
    d, 36, 156, 412, 304,
    "/var/lib  (xfs 시 ftype=1 필수)",
    None,
    INFO, op="0D", sw=1.0, r=8,
)
leaf(
    d, 56, 196, 372, 72,
    "/var/lib/etcd · 컨트롤 플레인 DB",
    "이미지 · 로그 급증 시 함께 고갈 (쓰기 중단)",
    ACC, focal=True,
)
leaf(
    d, 56, 280, 372, 72,
    "/var/lib/kubelet · emptyDir · 볼륨",
    "nodefs < 10% · inode < 5% 도달 시 축출",
    WARN,
)
leaf(
    d, 56, 364, 372, 72,
    "/var/lib/containerd · 이미지 · overlayfs",
    "imagefs < 15% · inode < 5% 도달 시 축출",
    WARN,
)

# ── 오른쪽: 별도 마운트 파티션 분리 (중첩 2단: 호스트 → 3개 독립 마운트) ────
ring(
    d, 492, 100, 452, 376,
    "별도 마운트 분리 · 격리 파티션",
    "경로별 독립 파일시스템 · 장애 반경 차단",
    OK, op="0A", sw=1.2, r=8,
)

# 독립 마운트 1: etcd
ring(
    d, 512, 156, 412, 84,
    "마운트 1 · /var/lib/etcd (전용 디스크)",
    None,
    OK, op="0E", sw=1.0, r=6,
)
d.tone(528, 192, 380, 36, INFO, r=4, op="14", sw=0.9)
fit("독립 디스크 IO 확보 · 이미지 증가와 완전 격리", 13, 360)
d.t(540, 215, "독립 디스크 IO 확보 · 이미지 증가와 완전 격리", 13, INK, KR, "start")

# 독립 마운트 2: kubelet
ring(
    d, 512, 252, 412, 104,
    "마운트 2 · /var/lib/kubelet (nodefs)",
    None,
    OK, op="0E", sw=1.0, r=6,
)
d.tone(528, 288, 380, 56, INFO, r=4, op="14", sw=0.9)
fit("emptyDir·볼륨 독립 집계 (<10%·inode <5%)", 13, 360)
d.t(540, 310, "emptyDir·볼륨 독립 집계 (<10%·inode <5%)", 13, INK, KR, "start")
fit("/var/log 와 같은 파일시스템 권장", 13, 360)
d.t(540, 330, "/var/log 와 같은 파일시스템 권장", 13, MUTED, KR, "start")

# 독립 마운트 3: containerd
ring(
    d, 512, 368, 412, 88,
    "마운트 3 · /var/lib/containerd (imagefs)",
    None,
    OK, op="0E", sw=1.0, r=6,
)
d.tone(528, 404, 380, 40, INFO, r=4, op="14", sw=0.9)
fit("컨테이너 이미지 독립 집계 (<15% · xfs ftype=1)", 13, 360)
d.t(540, 429, "컨테이너 이미지 독립 집계 (<15% · xfs ftype=1)", 13, INK, KR, "start")

# ── 범례 (y=496, H=544 → 하단 여유 24px) ────────────────────────────────────
d.legend(
    496,
    [
        ("공유 시 핵심 위험 (etcd)", ACC),
        ("공유 파티션 · 압박 영향", WARN),
        ("별도 마운트 · 격리 구성", OK),
        ("경로 · 축출 집계 단위", INFO),
    ],
)

out = ASSETS / "01-01.disk-partition-layout.svg"
d.save(str(out))
print(f"wrote {out.name} viewBox={W}x{H}")
