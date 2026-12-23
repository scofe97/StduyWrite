#!/usr/bin/env python3
# 타입 스펙: type-deployment
# 노드가 apiserver 주소를 하나만 적는 문제의 세 해결 배치 비교 — A 노드 밖 LB / B 컨트롤 플레인 VIP+keepalived / C 워커별 localhost LB.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, WARN, INFO, MONO, KR

d = D(1000, 560,
      "KUBERNETES · API HA · DEPLOYMENT",
      "kubeconfig 주소 하나 — 세 가지 배치 해결 비교",
      "세 해결의 실제 배치 위치 비교. A 는 노드 밖 전용 LB, B 는 컨트롤 플레인 노드 위 VIP·keepalived, C 는 각 워커 안 localhost LB.",
      lead=None)
d.t(12, 74, "적는 주소는 셋 다 하나지만, 뒤의 프록시가 어느 노드에 배치되는지가 다릅니다.", 13, MUTED, KR, "start")


def has_kr(txt):
    return any('가' <= ch <= '힣' for ch in str(txt))


def text_w(txt, size):
    return sum(size if '가' <= ch <= '힣' else size * 0.62 for ch in str(txt))


def badge(cx, cy, txt, c=MUTED, size=13, pad=10):
    w = text_w(txt, size) + pad * 2
    d.o.append(f'<rect x="{cx - w / 2:.1f}" y="{cy - 12}" width="{w:.1f}" height="24" rx="9" '
               f'fill="{PAPER}" stroke="{c}" stroke-width="0.9"/>')
    d.t(cx, cy + 5, txt, size, c, KR if has_kr(txt) else MONO, "middle", 600)


def inner_zone(x, y, w, h, label, c=WARN, lx=None):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
               f'fill="{c}0A" stroke="{c}" stroke-width="0.9" stroke-dasharray="4 4"/>')
    d.t(lx if lx is not None else x + 12, y + 20, label, 13, c, KR, "start", 600)


def legend13(y, items):
    d.line(12, y, d.w - 48, y, RULE, 0.8)
    d.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
    x = 96
    for lab, c in items:
        d.o.append(f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
        d.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
        x += 44 + int(text_w(lab, 13))


COLS = [24, 348, 672]
CW = 304
HEAD = [("A", "노드 밖 전용 LB", ACC), ("B", "VIP + keepalived", INFO), ("C", "워커별 localhost LB", WARN)]


def cx(i):
    return COLS[i] + CW / 2


# 1. 외부 칸 틀 + 타입 태그
for i, (tag, name, c) in enumerate(HEAD):
    x = COLS[i]
    d.box(x, 92, CW, 400, PAPER2, RULE, 0.9)
    d.o.append(f'<rect x="{x + 14}" y="106" width="24" height="22" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.0"/>')
    d.t(x + 26, 122, tag, 12, c, MONO, "middle", 600)
    d.t(x + 48, 122, name, 14, INK, KR, "start", 600)

# 2. 물리 배치 점선 존 (Deployment zones)
inner_zone(COLS[0] + 14, 264, CW - 28, 92, "노드 밖 전용 서버", ACC)
inner_zone(COLS[1] + 10, 264, CW - 20, 216, "컨트롤 플레인 (VIP 이동)", INFO, lx=456)
inner_zone(COLS[2] + 14, 140, CW - 28, 216, "같은 워커 노드", WARN)

# 3. 연결선 (Arrows behind boxes — B 수평 꺾임을 존 윗변 y=264 위쪽 y=254 에 배치)
for i in range(3):
    d.arrow([(cx(i), 202), (cx(i), 220)], MUTED, "ar", 1.4)
    if i == 1:
        d.arrow([(cx(1), 244), (cx(1), 254), (438, 254), (438, 294)], INFO, "info", 1.4)
    else:
        d.arrow([(cx(i), 244), (cx(i), 294)], MUTED, "ar", 1.4)

# B 내부 좌측: master-1 haproxy -> master-2·3 apiserver(:6443) 분산 버스
d.line(384, 316, 370, 316, INFO, 1.4)
d.line(370, 316, 370, 424, INFO, 1.4)
d.arrow([(370, 370), (384, 370)], INFO, "info", 1.4)
d.arrow([(370, 424), (384, 424)], INFO, "info", 1.4)

# B 내부 우측: master-1 -> master-2·3 VIP 이동 점선 화살표
d.line(588, 316, 602, 316, INFO, 1.3, dash="4 3")
d.line(602, 316, 602, 424, INFO, 1.3, dash="4 3")
d.arrow([(602, 370), (588, 370)], INFO, "info", 1.3, dash="4 3")
d.arrow([(602, 424), (588, 424)], INFO, "info", 1.3, dash="4 3")

# 1-to-3 직각 분산 버스 (A·C 패널)
MK = ["acc", "info", "warn"]
COLS_C = [ACC, INFO, WARN]
for i in (0, 2):
    c = COLS_C[i]
    sx = cx(i)
    xs = [COLS[i] + 58, COLS[i] + 152, COLS[i] + 246]
    d.line(sx, 350, sx, 372, c, 1.5)
    d.line(xs[0], 372, xs[2], 372, c, 1.5)
    for tx in xs:
        d.arrow([(tx, 372), (tx, 396)], c, MK[i], 1.5)

# 4. 행 1: 요청 노드
CALLERS = ["클라이언트 · 워커 kubelet", "클라이언트 · 워커 kubelet", "워커 kubelet · kube-proxy"]
for i in range(3):
    d.box(COLS[i] + 32, 166, 240, 36, PAPER, RULE, 0.9)
    d.t(cx(i), 189, CALLERS[i], 13, INK, KR, "middle", 600)

# 5. 행 2: kubeconfig server: 단일 주소 배지 (A/B 포트 표기 대칭)
ADDR = ["외부 LB :<LB 포트>", "API VIP :<포트>", "localhost:6443"]
for i in range(3):
    badge(cx(i), 232, ADDR[i], COLS_C[i], 13, 10)

# 6. 행 3: 프록시 배치 상자
# A: 외부 HAProxy (focal 1곳)
d.tone(COLS[0] + 28, 294, 248, 56, ACC, op="14", sw=1.4)
d.t(cx(0), 316, "HAProxy 한 대", 13, INK, KR, "middle", 600)
d.t(cx(0), 336, "노드 밖 · 1대면 SPOF", 13, MUTED, KR)

# B: 마스터 3대에 MASTER·BACKUP·haproxy·keepalived·apiserver 통합 (5대처럼 보이지 않도록 3장)
B_MASTERS = [
    ("master-1 (MASTER·VIP)", "haproxy·keepalived · :6443", True),
    ("master-2 (BACKUP)", "haproxy·keepalived · :6443", False),
    ("master-3 (BACKUP)", "haproxy·keepalived · :6443", False),
]
for k, (title, sub, active) in enumerate(B_MASTERS):
    y = 294 + k * 54
    if active:
        d.tone(384, y, 204, 44, INFO, op="16", sw=1.3)
        d.t(486, y + 18, title, 12, INK, MONO, "middle", 600)
        d.t(486, y + 35, sub, 11, MUTED, MONO, "middle")
    else:
        d.box(384, y, 204, 44, PAPER, RULE, 0.9)
        d.t(486, y + 18, title, 12, MUTED, MONO, "middle", 600)
        d.t(486, y + 35, sub, 11, SOFT, MONO, "middle")

# VIP 이동 라벨 (우측 점선 화살표 옆)
d.t(622, 366, "VIP", 11, INFO, MONO, "middle", 600)
d.t(622, 384, "이동", 13, INFO, KR, "middle", 600)

# C: 워커 안 nginx-proxy
d.tone(COLS[2] + 28, 294, 248, 56, WARN, op="14", sw=1.2)
d.t(cx(2), 316, "nginx-proxy", 13, INK, MONO, "middle", 600)
d.t(cx(2), 336, "static pod · 워커별", 13, MUTED, KR)

# 7. 행 4: 컨트롤 플레인 apiserver 3대 (A·C 패널)
for i in (0, 2):
    for k in range(3):
        x = COLS[i] + 22 + k * 94
        d.box(x, 396, 72, 42, PAPER, RULE, 0.9)
        d.t(x + 36, 415, f"master-{k + 1}", 11, MUTED, MONO, "middle", 600)
        d.t(x + 36, 431, ":6443", 11, INK, MONO, "middle", 600)

d.t(cx(0), 466, "컨트롤 플레인 3대 · apiserver", 13, MUTED, KR)
d.t(cx(1), 468, "마스터 3대 · 역할·프록시 통합", 13, MUTED, KR)
d.t(cx(2), 466, "마스터는 자기 apiserver 직결", 13, WARN, KR, "middle", 600)

# 8. 범례
legend13(508, [
    ("A — 노드 밖 LB", ACC),
    ("B — VIP·keepalived", INFO),
    ("C — 워커 localhost LB", WARN),
])

out_path = Path(__file__).resolve().parent.parent / "01-05.api-address-three-solutions.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
