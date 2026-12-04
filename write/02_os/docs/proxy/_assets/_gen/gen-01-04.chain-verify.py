#!/usr/bin/env python3
# 타입 스펙: type-process
# 패턴: Stage framework with semantic slots (대상 인증서 | 쓰는 공개키 | 확인하는 것)
# 축약: 스펙의 lane×step 가로 배치를 전치했다. 단계가 행이고 아래(①)에서 위(③)로 거슬러 오른다.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, INFO, MONO, KR

W, H = 920, 524
d = D(
    W, H,
    "02_OS / REVERSE-PROXY · 01-04 · TRUST CHAIN",
    "신뢰 사슬 검증 경로와 서명 확인",
    "클라이언트가 아래에서 위로 거슬러 검증한다. 1 서버 인증서의 도메인 이름과 유효기간, 2 서버 인증서 서명을 중간 CA 공개키로, 3 중간 CA 서명을 로컬 신뢰 저장소의 루트 CA 공개키로 확인하면 사슬이 완성된다.",
    lead="클라이언트 검증 · 아래 → 위",
)

NX = 76                    # 단계 번호 중심
CX = [104, 424, 672]       # 칸 x: 대상 / 공개키 / 확인 (대상·공개키 사이는 「서명 확인」 통로)
CW, CH = 224, 60
STRIDE = 92
TOP = 120                  # 루트 CA 행
ROWS = [TOP + STRIDE * i for i in range(4)]   # root, ③, ②, ①

for x, lab in zip(CX, ("대상 인증서", "쓰는 공개키", "확인하는 것")):
    d.t(x + CW / 2, 104, lab, 13, MUTED, KR, "middle", 600)

AX = CX[0] + CW / 2
# 서명 확인: 발급자 공개키 → 확인받는 인증서 (②·③ 행). 박스보다 먼저 그린다.
for row in (2, 1):
    y = ROWS[row] + CH / 2
    d.arrow([(CX[1], y), (CX[0] + CW + 2, y)], INFO, "info", 1.5)
    d.t((CX[0] + CW + CX[1]) / 2, y - 8, "서명 확인", 12, INFO, KR)
d.t(32, ROWS[2] + CH / 2 + 4, "▲", 12, MUTED, KR, "middle")
d.t(32, ROWS[2] + CH / 2 + 24, "순서", 12, MUTED, KR, "middle", 600)


def cell(col, row, main, sub=None, c=RULE, focal=False):
    x, y = CX[col], ROWS[row]
    if focal:
        d.tone(x, y, CW, CH, ACC, r=6, op="18", sw=1.4)
    else:
        d.box(x, y, CW, CH, PAPER2, c, 1.0, 6)
    mc = ACC if focal else INK
    if sub:
        d.t(x + CW / 2, y + 26, main, 14, mc, KR, "middle", 600)
        d.t(x + CW / 2, y + 46, sub, 12, MUTED, KR)
    else:
        d.t(x + CW / 2, y + 35, main, 14, mc, KR, "middle", 600)


def num(row, txt, c):
    y = ROWS[row] + CH / 2
    d.o.append(f'<rect x="{NX - 16}" y="{y - 12}" width="32" height="24" rx="12" fill="{c}22" stroke="{c}" stroke-width="1.0"/>')
    d.t(NX, y + 4, txt, 12, c, MONO, "middle", 600)


# ① 아래
num(3, "①", INFO)
cell(0, 3, "서버 인증서 (Leaf)", "수신한 인증서 목록", INFO)
cell(1, 3, "—")
cell(2, 3, "도메인 이름 · 유효기간")
# ②
num(2, "②", INFO)
cell(0, 2, "서버 인증서 (Leaf)", "디지털 서명", INFO)
cell(1, 2, "중간 CA 공개키", "Intermediate", INFO)
cell(2, 2, "서명 검증", "중간 CA 개인키 서명 · 위변조 없음")
# ③
num(1, "③", INFO)
cell(0, 1, "중간 CA 인증서", "Intermediate · 디지털 서명", INFO)
cell(1, 1, "루트 CA 공개키", "OS 내장 · 로컬 신뢰 저장소", focal=True)
cell(2, 1, "서명 검증", "루트 CA 공개키로 확인")
# 도착
num(0, "OK", OK)
d.tone(CX[0], ROWS[0], CW, CH, OK, r=6, op="14", sw=1.4)
d.t(AX, ROWS[0] + 26, "루트 CA 인증서 (Root)", 14, OK, KR, "middle", 600)
d.t(AX, ROWS[0] + 46, "로컬 신뢰 저장소에 기설치", 12, MUTED, KR)
d.t(CX[1], ROWS[0] + 35, "→ 사슬 완성 · 안전한 연결 인정", 14, OK, KR, "start", 600)

d.legend(472, [("수신 인증서 · 중간 CA", INFO), ("로컬 신뢰 앵커의 키", ACC), ("사슬 완성", OK)])

d.save(str(Path(__file__).resolve().parent.parent / "01-04.chain-verify.svg"))
print("ok generated 01-04.chain-verify.svg")
