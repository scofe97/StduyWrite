#!/usr/bin/env python3
# 타입 스펙: type-process
# 자가구축 vs 플랫폼 관리 프로세스 비교 — 관리 지점(노드 systemd vs 클러스터 안 오퍼레이터) focal
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, MONO, KR

d = D(1000, 376,
      "PROXY · MANAGEMENT · SELF-BUILT VS PLATFORM",
      "자가구축과 플랫폼 관리의 프록시 운영 차이",
      "자가구축(환경 X·Y)은 사람이 apt와 systemd, 설정 파일과 reload를 수동 관리하고, 플랫폼(환경 Z)은 설치 과정이 static pod를 자동 생성하고 오퍼레이터가 관리해 사람은 조회만 한다.",
      "자가구축은 노드의 systemd 가, 플랫폼은 클러스터 안 오퍼레이터가 관리 지점입니다.")


def lane_card(x, y, w, h, title, sub, tag):
    d.box(x, y, w, h, PAPER2, RULE, 1.0)
    d.t(x + w / 2, y + 26, title, 14, INK, KR, "middle", 600)
    d.t(x + w / 2, y + 46, sub, 12, MUTED, KR)
    d.chip(x + w / 2, y + 68, tag, SOFT, size=10)


def step_header(cx, y, step_num, label, is_focal=False):
    c = ACC if is_focal else MUTED
    bg = PAPER2
    d.o.append(f'<rect x="{cx - 40}" y="{y}" width="80" height="20" rx="10" '
               f'fill="{ACC}18" stroke="{ACC}" stroke-width="1.1"/>' if is_focal else
               f'<rect x="{cx - 36}" y="{y}" width="72" height="20" rx="10" '
               f'fill="{bg}" stroke="{RULE}" stroke-width="0.8"/>')
    d.t(cx, y + 14, f"{step_num} · {label}", 10, c, KR, "middle", 600 if is_focal else 400)


def proc_node(x, y, w, h, title, sub=None, is_focal=False):
    if is_focal:
        d.tone(x, y, w, h, ACC, op="14", sw=1.4)
        d.t(x + w / 2, y + 24, title, 13, INK, KR, "middle", 600)
        if sub:
            d.t(x + w / 2, y + 43, sub, 11, ACC, MONO if any(c.isascii() and c.isalnum() for c in sub) else KR)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 0.9)
        d.t(x + w / 2, y + 24, title, 13, INK, KR, "middle", 600)
        if sub:
            d.t(x + w / 2, y + 43, sub, 10, MUTED, MONO if any(c.isascii() and c.isalnum() for c in sub) else KR)


# 1. Swimlane tracks
d.box(24, 118, 952, 92, fill=f"{PAPER2}44", stroke=RULE, sw=0.6, r=6)
d.box(24, 222, 952, 92, fill=f"{PAPER2}44", stroke=RULE, sw=0.6, r=6)

# 2. Step headers (columns)
step_header(240, 90, "1", "주체")
step_header(394, 90, "2", "배포 형태")
step_header(560, 90, "3", "관리 지점", is_focal=True)
step_header(736, 90, "4", "설정 관리")
step_header(904, 90, "5", "반영")

# 3. Left lane cards
lane_card(32, 124, 132, 80, "자가구축", "환경 X · Y", "kubeadm")
lane_card(32, 228, 132, 80, "플랫폼 관리", "환경 Z", "OpenShift")

# 4. Arrows (behind nodes)
# Top row: 184 -> 336 -> 490 -> 664 -> 840
d.arrow([(296, 164), (336, 164)], MUTED, "ar", 1.4)
d.arrow([(452, 164), (490, 164)], ACC, "acc", 1.5)
d.arrow([(630, 164), (664, 164)], ACC, "acc", 1.5)
d.arrow([(808, 164), (840, 164)], MUTED, "ar", 1.4)

# Bottom row: 184 -> 336 -> 490 -> 664
d.arrow([(296, 268), (336, 268)], MUTED, "ar", 1.4)
d.arrow([(452, 268), (490, 268)], ACC, "acc", 1.5)
d.arrow([(630, 268), (664, 268)], ACC, "acc", 1.5)

# 5. Nodes
# Top row (자가구축)
proc_node(184, 136, 112, 56, "사람", "관리자 수동")
proc_node(336, 136, 116, 56, "apt 설치", "HAProxy 패키지")
proc_node(490, 136, 140, 56, "노드 systemd", "서비스 관리 지점", is_focal=True)
proc_node(664, 136, 144, 56, "손 편집", "haproxy.cfg")
proc_node(840, 136, 128, 56, "재로드", "systemctl reload")

# Bottom row (플랫폼 관리)
proc_node(184, 240, 112, 56, "설치 과정", "자동화 인스톨러")
proc_node(336, 240, 116, 56, "static pod", "마스터마다 배치")
proc_node(490, 240, 140, 56, "오퍼레이터 관리", "클러스터 안 관리 지점", is_focal=True)
proc_node(664, 240, 144, 56, "사람은 조회만", "직접 고치지 않음")

# 6. Legend
d.legend(328, [("focal — 핵심 관리 지점 (노드 systemd vs 클러스터 안 오퍼레이터)", ACC), ("일반 절차 단계", MUTED)])

out_path = Path(__file__).resolve().parent.parent / "02-00.self-built-vs-platform.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
