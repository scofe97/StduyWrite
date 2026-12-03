#!/usr/bin/env python3
# 타입 스펙: type-architecture
# L4 로드밸런서와 L7 진입 프록시 차이 — L4는 연결 단위(TLS 유지), L7은 HTTP 해석(TLS 종료·경로 분기).
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, MONO, KR

d = D(1000, 496,
      "PROXY · LAYER 2 · CONCEPT",
      "L4 로드밸런서 vs L7 진입 프록시",
      "L4는 연결 단위로 넘겨 내용을 보지 않고, L7은 HTTP 요청을 열어 Host와 경로를 보고 백엔드로 분기하며 TLS를 종료한다.",
      "계층 1은 연결만 전달하고, 계층 2는 HTTP 요청을 해석해 서비스로 분기한다.")


def node(x, y, w, h, name, sub=None, fill=PAPER2, stroke=RULE, sw=0.9):
    d.box(x, y, w, h, fill, stroke, sw)
    if sub:
        d.t(x + w / 2, y + 22, name, 13, INK, KR, "middle", 600)
        d.t(x + w / 2, y + 40, sub, 12, MUTED, MONO if any(c.isascii() and c.isalnum() for c in sub) else KR)
    else:
        d.t(x + w / 2, y + 31, name, 13, INK, KR, "middle", 600)


def zone(x, y, w, h, label):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
               f'fill="{INFO}08" stroke="{INFO}" stroke-width="0.8" stroke-dasharray="5 4"/>')
    lw = len(label) * 11 + 20
    d.o.append(f'<rect x="{x + 16}" y="{y + 4}" width="{lw}" height="16" rx="2" fill="{PAPER}"/>')
    d.t(x + 16 + lw / 2, y + 16, label, 11, SOFT, KR, "middle")


def alabel(x, y, txt, c=MUTED):
    is_ko = any('가' <= ch <= '힣' for ch in txt)
    w = len(txt) * (11.0 if is_ko else 7.2) + 14
    d.o.append(f'<rect x="{x - w / 2}" y="{y - 11}" width="{w}" height="15" rx="2" fill="{PAPER}"/>')
    d.t(x, y + 1, txt, 11, c, KR if is_ko else MONO, "middle", 600)


# zones first (z-order)
zone(24, 100, 952, 136, "계층 1 · L4 로드밸런서 (연결 전달)")
zone(24, 252, 952, 168, "계층 2 · L7 진입 프록시 (내용 해석)")

# arrows (behind boxes)
# Top panel (L4)
d.arrow([(196, 168), (380, 168)], MUTED, "ar", 1.5)
d.arrow([(588, 168), (744, 168)], MUTED, "ar", 1.5)

# Bottom panel (L7)
d.arrow([(196, 336), (380, 336)], MUTED, "ar", 1.5)
d.arrow([(588, 316), (664, 316), (664, 296), (744, 296)], MUTED, "ar", 1.5)
d.arrow([(588, 356), (664, 356), (664, 376), (744, 376)], MUTED, "ar", 1.5)

# Top panel nodes
node(52, 142, 144, 52, "요청", "클라이언트")
node(380, 142, 208, 52, "L4 로드밸런서", "내용 미확인 · TLS 유지")
node(744, 142, 180, 52, "백엔드 서비스", "TLS 유지 전달")

# Bottom panel nodes
node(52, 310, 144, 52, "요청", "HTTP 요청")

# Focal: L7 진입 프록시
d.tone(380, 276, 208, 120, ACC, op="14", sw=1.4)
d.t(484, 304, "L7 진입 프록시", 13, INK, KR, "middle", 600)
d.t(484, 326, "HTTP 열람 · TLS 종료", 12, MUTED, KR)
d.chip(484, 356, "Host 헤더 · 경로 확인", ACC, 11)
d.chip(484, 380, "평문 분기 전달", MUTED, 11)

node(744, 272, 180, 48, "서비스 A", "/api 경로 (평문)")
node(744, 352, 180, 48, "서비스 B", "/static 경로 (평문)")

# arrow labels
alabel(288, 156, "연결 전달")
alabel(666, 156, "TLS 그대로")
alabel(288, 324, "HTTP 전달")
alabel(664, 284, "/api")
alabel(664, 392, "/static")

# legend
d.legend(440, [("L7 진입 프록시 — HTTP 내용 열람 · TLS 종료 · 경로 분기", ACC), ("계층 경계", INFO)])

out_path = Path(__file__).resolve().parent.parent / "02-02.l4-vs-l7.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
