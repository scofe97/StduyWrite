#!/usr/bin/env python3
# 타입 스펙: type-flowchart
# 중간 인증서 누락: 같은 서버, 클라이언트마다 다른 판정 (nginx 문서 · OpenSSL 오류)
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, BAD, INFO, MONO, KR

W, H = 920, 736
d = D(
    W, H,
    "02_OS / REVERSE-PROXY · 01-04 · MISSING INTERMEDIATE",
    "중간 인증서 누락과 클라이언트 편차",
    "서버가 leaf 인증서만 보내면 클라이언트는 발급자인 중간 CA 를 찾는다. 예전에 받은 중간 인증서를 저장해 둔 브라우저는 통과할 수 있고, 저장소가 없는 OpenSSL 은 unable to get local issuer certificate 로 거부한다.",
    lead="같은 서버 · 클라이언트마다 다른 결과",
)

CX = 300          # 주 경로 중심
RX = 692          # 통과 경로 중심
NW = 320          # 노드 폭
L = CX - NW // 2  # 140

# 연결선 (박스보다 먼저)
d.arrow([(CX, 172), (CX, 220)], MUTED, "ar", 1.5)              # 전송 → 발급자 찾기
d.arrow([(CX, 272), (CX, 308)], MUTED, "ar", 1.5)              # → 판단
d.arrow([(CX, 404), (CX, 448)], BAD, "bad", 1.5)               # 없음
d.arrow([(CX, 504), (CX, 540)], BAD, "bad", 1.5)
d.arrow([(CX, 596), (CX, 624)], BAD, "bad", 1.5)
d.arrow([(CX + 132, 356), (RX, 356), (RX, 448)], OK, "ok", 1.5)  # 있음
d.arrow([(RX, 504), (RX, 624)], OK, "ok", 1.5)
d.t(CX + 16, 430, "없음", 13, BAD, KR, "start", 600)
d.t(CX + 148, 344, "있음", 13, OK, KR, "start", 600)

# 시작: 서버가 보내는 인증서 블록
d.box(L, 92, NW, 80, PAPER2, RULE, 1.0, 20)
d.t(CX, 116, "서버 전송", 13, INK, KR, "middle", 600)
d.tone(L + 24, 128, 128, 32, INFO, r=4, op="18")
d.t(L + 88, 149, "[0] Leaf", 13, INFO, MONO, "middle", 600)
d.o.append(f'<rect x="{L + 168}" y="128" width="128" height="32" rx="4" fill="{PAPER}" stroke="{BAD}" stroke-width="1.1" stroke-dasharray="5 4"/>')
d.t(L + 232, 149, "중간 CA 누락", 12, BAD, KR, "middle", 600)


def node(cx, y, h, main, sub=None, c=RULE, w=NW, fam=KR, mc=INK):
    d.box(cx - w // 2, y, w, h, PAPER2, c, 1.0, 6)
    if sub:
        d.t(cx, y + 23, main, 14, mc, fam, "middle", 600)
        d.t(cx, y + 43, sub, 12, MUTED, KR)
    else:
        d.t(cx, y + h / 2 + 5, main, 13, mc, fam, "middle", 600)


node(CX, 220, 52, "클라이언트", "발급자(중간 CA) 인증서 찾기")

# 판단 마름모 (focal)
d.o.append(f'<path d="M {CX} 308 L {CX + 132} 356 L {CX} 404 L {CX - 132} 356 Z" fill="{ACC}18" stroke="{ACC}" stroke-width="1.4"/>')
d.t(CX, 352, "저장해 둔", 14, ACC, KR, "middle", 600)
d.t(CX, 372, "중간 CA?", 14, ACC, KR, "middle", 600)

node(CX, 448, 56, "OpenSSL", "중간 인증서 저장소 없음", BAD)
node(RX, 448, 56, "자주 쓰는 브라우저", "예전에 받은 중간 인증서", OK, w=280)
node(CX, 540, 56, "unable to get local issuer certificate", None, BAD, fam=MONO, mc=BAD)

for cx, txt, c in ((CX, "거부", BAD), (RX, "통과 가능", OK)):
    d.tone(cx - 80, 624, 160, 40, c, r=20, op="18")
    d.t(cx, 649, txt, 14, c, KR, "middle", 600)

d.legend(688, [("판단 지점", ACC), ("통과 경로", OK), ("거부 경로", BAD)])

d.save(str(Path(__file__).resolve().parent.parent / "01-04.missing-intermediate.svg"))
print("ok generated 01-04.missing-intermediate.svg")
