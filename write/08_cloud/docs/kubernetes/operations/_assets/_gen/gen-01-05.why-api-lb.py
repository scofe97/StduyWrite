#!/usr/bin/env python3
# 타입 스펙: type-architecture
# API 앞 L4 로드밸런서 필요성 — 단일 마스터 직결 시 장애로 조작 끊김 vs L4 LB(mode tcp) 경유 시 정상 마스터 자동 분산
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, MONO, KR, esc

d = D(1000, 424,
      "KUBERNETES · API HA · CONCEPT",
      "왜 API 앞에 L4 로드밸런서가 필요한가",
      "단일 마스터 직결과 L4 로드밸런서 경유 비교. 헬스체크로 장애 마스터를 분산 대상에서 제외한다.",
      lead=None)
d.t(12, 74, "특정 마스터 직결은 장애 시 조작이 끊기지만, L4 LB 는 정상 마스터로 연결을 넘깁니다.", 13, MUTED, KR, "start")


def has_kr(txt):
    return any('가' <= ch <= '힣' for ch in str(txt))


def text_w(txt, size):
    return sum(size if '가' <= ch <= '힣' else size * 0.62 for ch in str(txt))


def node(x, y, w, h, name, sub, fill=PAPER2, stroke=RULE, sw=0.9):
    d.box(x, y, w, h, fill, stroke, sw)
    d.t(x + w / 2, y + 22, name, 13, INK, KR if has_kr(name) else MONO, "middle", 600)
    if sub:
        d.t(x + w / 2, y + 40, sub, 13 if has_kr(sub) else 12, MUTED, KR if has_kr(sub) else MONO)


def zone(x, y, w, h, label):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
               f'fill="{PAPER2}" stroke="{RULE}" stroke-width="0.9"/>')
    d.t(x + 16, y + 24, label, 13, MUTED, KR, "start", 600)


def badge(cx, cy, txt, c=MUTED, size=13, pad=10):
    w = text_w(txt, size) + pad * 2
    d.o.append(f'<rect x="{cx - w / 2:.1f}" y="{cy - 12}" width="{w:.1f}" height="24" rx="9" '
               f'fill="{PAPER}" stroke="{c}" stroke-width="0.9"/>')
    d.t(cx, cy + 5, txt, size, c, KR if has_kr(txt) else MONO, "middle", 600)


def alabel(x, y, txt, c=MUTED, size=13):
    sz = size if has_kr(txt) else 12
    w = text_w(txt, sz) + 10
    d.o.append(f'<rect x="{x - w / 2:.1f}" y="{y - 13}" width="{w:.1f}" height="18" rx="2" fill="{PAPER}"/>')
    d.t(x, y, txt, sz, c, KR if has_kr(txt) else MONO, "middle", 600)


def legend13(y, items):
    d.line(12, y, d.w - 48, y, RULE, 0.8)
    d.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
    x = 96
    for lab, c in items:
        d.o.append(f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
        d.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
        x += 44 + int(text_w(lab, 13))


# ── 1. 구역 (Zones: bg -> zones -> arrows -> nodes) ──────────────────────────
zone(24, 96, 464, 256, "왼쪽: LB 없음 · 단일 마스터 직결")
zone(512, 96, 464, 256, "오른쪽: L4 LB 있음 · HA 분산")

# ── 2. 연결선 (Arrows) ───────────────────────────────────────────────────────
# [왼쪽 패널] 클라이언트 -> master-1 직결 (장애로 끊김)
d.arrow([(148, 168), (324, 168)], BAD, "bad", 1.5)

# [오른쪽 패널] 클라이언트 -> L4 LB
d.arrow([(616, 236), (696, 236)], MUTED, "ar", 1.5)

# [오른쪽 패널] L4 LB -> master-1 (check 실패 · 제외)
d.arrow([(824, 168), (872, 168)], BAD, "bad", 1.3, dash="4 3")

# [오른쪽 패널] L4 LB -> master-2 (정상 분산)
d.arrow([(824, 236), (872, 236)], OK, "ok", 1.6)

# [오른쪽 패널] L4 LB -> master-3 (정상 분산)
d.arrow([(824, 304), (872, 304)], OK, "ok", 1.6)

# ── 3. 노드 (Nodes) ─────────────────────────────────────────────────────────
# [왼쪽 패널] 클라이언트
node(40, 142, 108, 52, "kubectl", "kubelet")

# [왼쪽 패널] 마스터 3대
d.tone(324, 142, 148, 52, BAD, op="14", sw=1.2)
d.t(398, 164, "master-1", 13, INK, MONO, "middle", 600)
d.t(398, 182, ":6443 · 장애", 13, BAD, KR)

d.box(324, 210, 148, 52, fill=PAPER, stroke=RULE, sw=0.9)
d.t(398, 232, "master-2", 13, MUTED, MONO, "middle", 400)
d.t(398, 250, ":6443 · 미사용", 13, SOFT, KR)

d.box(324, 278, 148, 52, fill=PAPER, stroke=RULE, sw=0.9)
d.t(398, 300, "master-3", 13, MUTED, MONO, "middle", 400)
d.t(398, 318, ":6443 · 미사용", 13, SOFT, KR)

# [오른쪽 패널] 클라이언트
node(524, 210, 92, 52, "kubectl", "kubelet")

# [오른쪽 패널] L4 로드밸런서 (focal: 1곳)
d.tone(696, 142, 128, 188, ACC, op="14", sw=1.4)
d.t(760, 166, "L4 로드밸런서", 13, INK, KR, "middle", 600)
d.t(760, 186, "mode tcp", 12, MUTED, MONO)
badge(760, 214, "<LB 포트>", ACC, 13, 8)
d.t(760, 244, "예: 6443·9443", 13, MUTED, KR)
badge(760, 274, "TLS 통과", MUTED, 13, 8)
badge(760, 306, "check 감시", MUTED, 13, 8)

# [오른쪽 패널] 마스터 3대
d.tone(872, 142, 92, 52, BAD, op="14", sw=1.2)
d.t(918, 164, "master-1", 12, INK, MONO, "middle", 600)
d.t(918, 182, "check 실패", 13, BAD, KR)

d.tone(872, 210, 92, 52, OK, op="14", sw=1.2)
d.t(918, 232, "master-2", 12, INK, MONO, "middle", 600)
d.t(918, 250, ":6443 정상", 13, OK, KR)

d.tone(872, 278, 92, 52, OK, op="14", sw=1.2)
d.t(918, 300, "master-3", 12, INK, MONO, "middle", 600)
d.t(918, 318, ":6443 정상", 13, OK, KR)

# ── 4. 라벨 및 상태 칩 (Labels & Badges on top) ────────────────────────────
# [왼쪽 패널]
alabel(236, 152, "직접 :6443", BAD)
badge(236, 196, "조작 끊김", BAD, 13, 10)

# [오른쪽 패널]
alabel(656, 220, "요청", MUTED)
alabel(656, 258, "LB 포트", MUTED)
alabel(848, 152, "제외", BAD)
alabel(848, 220, "6443", OK)
alabel(848, 288, "6443", OK)

# ── 5. 범례 (Legend) ────────────────────────────────────────────────────────
legend13(372, [
    ("L4 로드밸런서 — 단일 진입점", ACC),
    ("정상 apiserver 분산", OK),
    ("장애 노드 · 제외", BAD),
])

out_path = Path(__file__).resolve().parent.parent / "01-05.why-api-lb.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
