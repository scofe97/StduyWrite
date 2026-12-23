#!/usr/bin/env python3
# 타입 스펙: type-deployment
# 환경 Z(OpenShift 4.20 IPI) 마스터 내부 static pod 배치 — API VIP 는 MASTER 마스터 위 배지로 통합,
# 마스터 3대 각 상자 안에 haproxy+keepalived static pod(:6443→lb-port 9445→apiserver :6443) 배치,
# localhost kubeconfig 는 master-2 경계 박스 내부에 배치해 VIP 우회 직결을 표현한다.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, INFO, MONO, KR

d = D(1000, 564,
      "KUBERNETES · OPENSHIFT IPI · DEPLOYMENT",
      "환경 Z — 마스터 안 static pod LB 와 localhost VIP 우회",
      "OpenShift 4.20 IPI 배치. 마스터 3대 내부에 haproxy·keepalived static pod 가 떠 있고, MASTER 가 API VIP(:6443→9445)를 받아 분산하며, master-2 내부 localhost kubeconfig 는 VIP 를 우회한다.",
      lead=None)
d.t(12, 74, "API VIP 는 MASTER 마스터 위 배지로 붙고, lb-port 9445 로 받아 분산하며, localhost 는 VIP 를 우회합니다.", 13, MUTED, KR, "start")


def has_kr(txt):
    return any('가' <= ch <= '힣' for ch in str(txt))


def text_w(txt, size):
    return sum(size if '가' <= ch <= '힣' else size * 0.62 for ch in str(txt))


def alabel(x, y, txt, c=MUTED, bg=PAPER):
    sz = 13 if has_kr(txt) else 12
    w = text_w(txt, sz) + 10
    d.o.append(f'<rect x="{x - w / 2:.1f}" y="{y - 13}" width="{w:.1f}" height="18" rx="2" fill="{bg}"/>')
    d.t(x, y, txt, sz, c, KR if has_kr(txt) else MONO, "middle", 600)


def legend13(y, items):
    d.line(12, y, d.w - 48, y, RULE, 0.8)
    d.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
    x = 96
    for lab, c in items:
        d.o.append(f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
        d.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
        x += 44 + int(text_w(lab, 13))


# 1. 클러스터 외부 존 (왼쪽 통로 x=156..264 확보)
d.o.append(f'<rect x="264" y="96" width="712" height="404" rx="8" '
           f'fill="{INFO}08" stroke="{INFO}" stroke-width="0.9" stroke-dasharray="5 4"/>')
d.t(280, 118, "OpenShift 컨트롤 플레인 (MCO 자동 관리 · static pod)", 13, INFO, KR, "start", 600)

# 2. 마스터 3대 호스트 경계 박스
# master-0 (focal: API VIP 보유 MASTER)
d.tone(276, 132, 688, 108, ACC, op="10", sw=1.4)
d.t(292, 154, "master-0", 14, INK, MONO, "start", 600)
d.o.append(f'<rect x="380" y="138" width="212" height="22" rx="9" fill="{PAPER}" stroke="{ACC}" stroke-width="1.1"/>')
d.t(486, 154, "MASTER · API VIP :6443", 12, ACC, MONO, "middle", 600)

# master-1 (BACKUP)
d.box(276, 252, 688, 96, PAPER2, RULE, 0.9)
d.t(292, 274, "master-1 · BACKUP (대기)", 13, MUTED, KR, "start", 600)

# master-2 (BACKUP + 내부 localhost kubeconfig 포함)
d.box(276, 360, 688, 128, PAPER2, RULE, 0.9)
d.t(292, 382, "master-2 · BACKUP (대기)", 13, MUTED, KR, "start", 600)

# 3. 연결선 (Arrows — orthogonal, zero crossing)
d.arrow([(156, 200), (292, 200)], ACC, "acc", 1.7)

# master-0 haproxy(:9445) -> 3대 apiserver(:6443) 1-to-3 직각 분산 버스 (trunk x=686)
d.line(556, 200, 686, 200, OK, 1.6)
d.line(686, 200, 686, 412, OK, 1.6)
d.arrow([(686, 200), (768, 200)], OK, "ok", 1.6)
d.arrow([(686, 308), (768, 308)], OK, "ok", 1.6)
d.arrow([(686, 412), (768, 412)], OK, "ok", 1.6)

# master-2 내부 localhost kubeconfig -> master-2 apiserver 직결 (y=444, 트렁크 끝 y=412 아래로 교차 없음)
d.arrow([(662, 444), (768, 444)], INFO, "info", 1.6, dash="5 4")

# 4. 외부 클라이언트 노드
d.box(24, 172, 132, 56, PAPER2, RULE, 0.9)
d.t(90, 195, "kubectl · 워커", 13, INK, KR, "middle", 600)
d.t(90, 215, "컨트롤 플레인 밖", 13, MUTED, KR)

# 5. 마스터 내부 아티팩트(static pod) + apiserver 박스
# master-0 내부
d.tone(292, 172, 264, 56, ACC, op="18", sw=1.2)
d.t(424, 195, "haproxy + keepalived", 13, INK, MONO, "middle", 600)
d.t(424, 215, "static pod · lb-port 9445", 13, MUTED, KR)

d.box(768, 172, 180, 56, PAPER, OK, 1.2)
d.t(858, 195, "apiserver :6443", 13, INK, MONO, "middle", 600)
d.t(858, 215, "master-0 백엔드", 13, OK, KR)

# master-1 내부
d.box(292, 282, 264, 52, PAPER, RULE, 0.9)
d.t(424, 303, "haproxy + keepalived", 13, MUTED, MONO, "middle", 600)
d.t(424, 323, "static pod · 대기", 13, SOFT, KR)

d.box(768, 282, 180, 52, PAPER, OK, 1.2)
d.t(858, 303, "apiserver :6443", 13, INK, MONO, "middle", 600)
d.t(858, 323, "master-1 백엔드", 13, OK, KR)

# master-2 내부: 좌측 static pod + 중앙 localhost kubeconfig + 우측 apiserver
d.box(292, 396, 178, 68, PAPER, RULE, 0.9)
d.t(381, 422, "haproxy + keepalived", 12, MUTED, MONO, "middle", 600)
d.t(381, 444, "static pod · 대기", 13, SOFT, KR)

d.tone(482, 396, 180, 68, INFO, op="16", sw=1.2)
d.t(572, 422, "localhost kubeconfig", 12, INK, MONO, "middle", 600)
d.t(572, 444, "localhost:6443", 12, INFO, MONO)

d.box(768, 396, 180, 68, PAPER, OK, 1.2)
d.t(858, 422, "apiserver :6443", 13, INK, MONO, "middle", 600)
d.t(858, 444, "master-2 백엔드", 13, OK, KR)

# 6. 화살표 라벨 (외부 통로 x=156..264 중앙 x=210, 모든 경계에서 18px+ 여유)
alabel(210, 186, "VIP :6443", ACC)
alabel(210, 222, "→ 9445", MUTED)

alabel(726, 186, ":6443", OK, PAPER2)
alabel(726, 294, ":6443", OK, PAPER2)
alabel(726, 398, ":6443", OK, PAPER2)
alabel(714, 468, "VIP 우회", INFO, PAPER2)

# 7. 범례
legend13(516, [
    ("MASTER · API VIP (static pod)", ACC),
    ("apiserver 분산 (:6443)", OK),
    ("localhost 직결 (VIP 우회)", INFO),
])

out_path = Path(__file__).resolve().parent.parent / "01-05.static-pod-lb.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
