#!/usr/bin/env python3
# HAProxy 단일 PEM(site.pem) 내부의 세 블록, 원본 파일, bind 줄의 연결
# 타입 스펙: type-exploded
# 사실 출처: 01-04.SSL certificate chains·crt.md §3 ([^haproxy-cfg], [^haproxy-src] HAProxy 2.8.0 src/ssl_ckch.c)
# 축약: 연결선 없는 타입이지만 bind 줄이 파일 하나(블록 셋 전체)를 읽는 관계만 화살촉 없는 묶음선으로 더했다.
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, INFO, MONO, KR

W, H = 1000, 584
d = D(
    W, H,
    "02_OS / REVERSE-PROXY · 01-04 §3",
    "HAProxy 단일 PEM 파일 site.pem 의 블록 배치",
    "bind 줄의 crt 가 읽는 site.pem 한 파일을 위에서부터 서버 인증서, 중간 CA 체인, 비밀키 세 블록으로 벌린 분해도. 블록마다 원본 파일과 HAProxy 가 읽는 방식을 적는다.",
    lead="블록 위치 = 파일 안 위아래 순서 · 읽는 방식은 HAProxy 2.8.0 소스 src/ssl_ckch.c 기준",
)

# 투영 iso. 모델 좌표는 4의 배수
OX, OY = 448, 360
BW, BD, T = 192, 128, 24          # footprint, thickness
GAP = 80                          # max(0.5 * (BW + BD) / 2, 3 * T)
STEP = T + GAP
COL = 700                         # 라벨 열


def iso(x, y, z):
    return OX + x - y, OY + (x + y) // 2 - z


def pts(*ps):
    return " ".join(("M" if i == 0 else "L") + f" {x} {y}" for i, (x, y) in enumerate(ps)) + " Z"


def face(path, base, overlay=None, stroke="none", sw=0, role=None):
    r = f' data-role="{role}"' if role else ""
    d.o.append(f'<path{r} d="{path}" fill="{base}" stroke="none"/>')
    if overlay:
        d.o.append(f'<path d="{path}" fill="{overlay}" stroke="{stroke}" stroke-width="{sw}"/>')


# 아래 → 위 (level 0 = 파일 맨 아래 블록)
PARTS = [
    ("key", "3 · 비밀키", "site.key · BEGIN PRIVATE KEY", "처음에 먼저 찾아 읽음 · 위치 무관", False),
    ("chain", "2 · 중간 CA 체인", "intermediate.crt · BEGIN CERTIFICATE", "뒤의 인증서 → 체인 목록", False),
    ("leaf", "1 · 서버 인증서", "site.crt · BEGIN CERTIFICATE", "파일의 첫 인증서 → 서버 인증서", True),
]

# trace lines (부품보다 먼저)
for x, y in ((BW, 0), (0, BD)):
    (x1, y1), (x2, y2) = iso(x, y, T), iso(x, y, 2 * STEP)
    d.line(x1, y1, x2, y2, "#F5F5F34D", 0.8, "4,3")

d.o.append(f'<g data-exploded="" data-origin="{OX} {OY}" data-gap="{GAP}">')
for level, (key, name, src, how, focal) in enumerate(PARTS):
    z0 = level * STEP
    z1 = z0 + T
    A, B, C, Dt = iso(0, 0, z1), iso(BW, 0, z1), iso(BW, BD, z1), iso(0, BD, z1)
    B0, C0, D0 = iso(BW, 0, z0), iso(BW, BD, z0), iso(0, BD, z0)
    sil = pts(A, B, B0, C0, D0, Dt)
    foc = ' data-focal=""' if focal else ""
    d.o.append(
        f'<g data-part="{key}" data-name="{name}" data-rect="0 0 {BW} {BD} 0" '
        f'data-z="{z0}" data-t="{T}" data-level="{level}"{foc}>'
    )
    face(sil, PAPER2, role="silhouette")
    face(pts(A, B, C, Dt), PAPER2, f"{ACC}2E" if focal else "#F5F5F31A")
    face(pts(Dt, C, C0, D0), PAPER2)
    face(pts(B, C, C0, B0), PAPER2, f"{PAPER}73")
    d.o.append(f'<path d="{sil}" fill="none" stroke="{INK}" stroke-width="1.2"/>')
    for p, q in ((Dt, C), (C, B), (C, C0)):
        d.line(*p, *q, "#F5F5F373", 0.8)
    # 윗면 디테일: PEM 본문 줄
    for y in (32, 56, 80, 104):
        d.line(*iso(24, y, z1), *iso(BW - (24 if y < 104 else 80), y, z1), "#F5F5F38C", 0.8)
    # 라벨 + leader
    rx, ry = iso(BW, 0, z0 + T // 2)
    col = ACC if focal else "#F5F5F366"
    d.o.append('<g data-role="label">')
    d.o.append(f'<circle cx="{rx}" cy="{ry}" r="2" fill="{ACC if focal else MUTED}"/>')
    d.o.append(f'<line data-role="leader" x1="{rx + 6}" y1="{ry}" x2="{COL - 12}" y2="{ry}" stroke="{col}" stroke-width="0.8"/>')
    d.o.append(f'<text data-role="name" x="{COL}" y="{ry - 12}" font-family="{KR}" font-size="16" font-weight="600" fill="{INK}">{name}</text>')
    d.t(COL, ry + 8, src, 12, ACC if focal else MUTED, MONO, "start")
    d.t(COL, ry + 28, how, 13, MUTED, KR, "start")
    d.o.append("</g></g>")
d.o.append("</g>")

# bind 줄 → site.pem 하나 (세 블록 전체를 묶는 선, 화살촉 없음)
BX = 296
ys = [iso(0, BD, level * STEP + T // 2)[1] for level in range(3)]
lx = iso(0, BD, 0)[0]
d.line(BX, ys[2], BX, ys[0], INFO, 1.4)
for y in ys:
    d.line(BX, y, lx - 8, y, INFO, 1.4)
d.line(264, ys[1], BX, ys[1], INFO, 1.4)
d.t(BX + 4, ys[2] - 16, "site.pem", 14, INFO, MONO, "end", 600)

d.box(16, ys[1] - 52, 248, 104, PAPER2, INFO, 1.1, 6)
d.t(140, ys[1] - 28, "haproxy.cfg · frontend https_in", 11, MUTED, MONO)
d.t(140, ys[1] - 2, "bind *:443 ssl crt", 14, INK, MONO, "middle", 600)
d.t(140, ys[1] + 20, "/etc/haproxy/certs/site.pem", 12, INK, MONO)
d.t(140, ys[1] + 40, "파일 하나를 읽음", 13, INFO, KR)

# 결합 명령 (본문 원문)
d.box(176, 536, 648, 32, PAPER, RULE, 0.9, 6)
d.t(500, 557, "cat site.crt intermediate.crt site.key > /etc/haproxy/certs/site.pem", 13, INK, MONO)

d.save(str(Path(__file__).resolve().parent.parent / "01-04.haproxy-pem.svg"))
print("ok generated 01-04.haproxy-pem.svg")
