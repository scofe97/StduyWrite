#!/usr/bin/env python3
# 타입 스펙: type-architecture
# API 앞 L4 로드밸런서 필요성 — 단일 마스터 직결 시 장애로 조작 끊김 vs L4 LB(mode tcp) 경유 시 정상 마스터 자동 분산
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, MONO, KR

d = D(1000, 408,
      "PROXY · LAYER 1 · CONCEPT",
      "왜 API 앞에 L4 로드밸런서가 필요한가",
      "단일 마스터 직결과 L4 로드밸런서 경유 비교. 헬스체크로 장애 마스터를 분산 대상에서 제외한다.",
      "특정 마스터 직결은 장애 시 조작이 끊기지만, L4 LB 는 정상 마스터로 연결을 넘깁니다.")


def node(x, y, w, h, name, sub, fill=PAPER2, stroke=RULE, sw=0.9):
    d.box(x, y, w, h, fill, stroke, sw)
    d.t(x + w / 2, y + 20, name, 13, INK, KR, "middle", 600)
    if sub:
        d.t(x + w / 2, y + 36, sub, 12, MUTED, MONO)


def zone(x, y, w, h, label):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
               f'fill="{PAPER2}" stroke="{RULE}" stroke-width="0.9"/>')
    lw = sum(13 if '가' <= ch <= '힣' else 8 for ch in label) + 16
    d.o.append(f'<rect x="{x + 16}" y="{y + 8}" width="{lw}" height="20" rx="4" fill="{PAPER}" stroke="{RULE}" stroke-width="0.8"/>')
    d.t(x + 16 + lw / 2, y + 22, label, 11, SOFT, KR, "middle", 600)


def alabel(x, y, txt, c=MUTED):
    w = sum(13 if '가' <= ch <= '힣' else 7.6 for ch in str(txt)) + 12
    d.o.append(f'<rect x="{x - w / 2}" y="{y - 11}" width="{w}" height="15" rx="2" fill="{PAPER}"/>')
    d.t(x, y + 1, txt, 11, c, KR if any('가' <= ch <= '힣' for ch in str(txt)) else MONO, "middle", 600)


# ── 1. 구역 (Zones: bg -> zones -> arrows -> nodes) ──────────────────────────
zone(28, 96, 456, 248, "LB 없음 · 단일 마스터 직결")
zone(516, 96, 456, 248, "L4 LB 있음 · HA 분산")

# ── 2. 연결선 (Arrows) ───────────────────────────────────────────────────────
# [왼쪽 패널] 클라이언트 -> master-1 직접 연결 (장애로 끊김)
d.arrow([(160, 160), (336, 160)], BAD, "bad", 1.5)

# [오른쪽 패널] 클라이언트 -> L4 LB
d.arrow([(640, 224), (688, 224)], MUTED, "ar", 1.4)

# [오른쪽 패널] L4 LB -> master-1 (check 실패 · 제외)
d.arrow([(808, 160), (852, 160)], BAD, "bad", 1.2, dash="4 3")

# [오른쪽 패널] L4 LB -> master-2 (정상 분산)
d.arrow([(808, 224), (852, 224)], OK, "ok", 1.5)

# [오른쪽 패널] L4 LB -> master-3 (정상 분산)
d.arrow([(808, 288), (852, 288)], OK, "ok", 1.5)

# ── 3. 노드 (Nodes) ─────────────────────────────────────────────────────────
# [왼쪽 패널] 클라이언트
node(44, 136, 116, 48, "kubectl", "kubelet")

# [왼쪽 패널] 마스터 3대
d.tone(336, 136, 132, 48, BAD, op="14", sw=1.2)
d.t(402, 156, "master-1", 13, INK, KR, "middle", 600)
d.t(402, 172, ":6443 · 장애", 11, BAD, MONO)

d.box(336, 200, 132, 48, fill=PAPER, stroke=RULE, sw=0.9)
d.t(402, 220, "master-2", 13, MUTED, KR, "middle", 400)
d.t(402, 236, ":6443 · 미사용", 11, SOFT, MONO)

d.box(336, 264, 132, 48, fill=PAPER, stroke=RULE, sw=0.9)
d.t(402, 284, "master-3", 13, MUTED, KR, "middle", 400)
d.t(402, 300, ":6443 · 미사용", 11, SOFT, MONO)

# [오른쪽 패널] 클라이언트
node(532, 200, 108, 48, "kubectl", "kubelet")

# [오른쪽 패널] L4 로드밸런서 (focal: 1곳)
d.tone(688, 136, 120, 176, ACC, op="14", sw=1.4)
d.t(748, 160, "L4 로드밸런서", 13, INK, KR, "middle", 600)
d.t(748, 178, "mode tcp", 11, MUTED, MONO)
d.chip(748, 208, ":9443", ACC)
d.chip(748, 240, "TLS 통과", MUTED)
d.chip(748, 272, "check 감시", MUTED)

# [오른쪽 패널] 마스터 3대
d.tone(852, 136, 104, 48, BAD, op="14", sw=1.2)
d.t(904, 156, "master-1", 13, INK, KR, "middle", 600)
d.t(904, 172, "check 실패", 11, BAD, MONO)

d.tone(852, 200, 104, 48, OK, op="14", sw=1.2)
d.t(904, 220, "master-2", 13, INK, KR, "middle", 600)
d.t(904, 236, ":6443 · 정상", 11, OK, MONO)

d.tone(852, 264, 104, 48, OK, op="14", sw=1.2)
d.t(904, 284, "master-3", 13, INK, KR, "middle", 600)
d.t(904, 300, ":6443 · 정상", 11, OK, MONO)

# ── 4. 라벨 및 상태 칩 (Labels & Chips on top) ──────────────────────────────
# [왼쪽 패널]
alabel(248, 146, "직접 :6443", BAD)
d.chip(248, 180, "× 조작 끊김", BAD)

# [오른쪽 패널]
alabel(664, 212, "요청", MUTED)
alabel(830, 148, "제외", BAD)
alabel(830, 212, "6443", OK)
alabel(830, 276, "6443", OK)

# ── 5. 범례 (Legend) ────────────────────────────────────────────────────────
d.legend(360, [
    ("L4 로드밸런서 — 단일 진입점·mode tcp", ACC),
    ("정상 apiserver — 트래픽 분산", OK),
    ("장애 노드 — 조작 끊김·분산 제외", BAD),
])

out_path = Path(__file__).resolve().parent.parent / "02-01.why-api-lb.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
