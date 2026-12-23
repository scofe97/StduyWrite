# 타입 스펙: type-architecture
# 02-01.management-cluster-control — 관리 클러스터가 워크로드 클러스터를 만드는 제어 방향과 증설 요청의 의존
# 선언: 클러스터 경계 안팎에서 어느 컨트롤러가 어느 클러스터를 건드리는지가 논지라 존으로 묶은 architecture 다.
# 방향: 실선은 프로비저닝 제어(관리 클러스터 → 워크로드 클러스터), 점선은 외부 의존 증설 요청, 초록 실선은 로컬 자립 증설 흐름이다.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dd import D, PAPER, INK, MUTED, SOFT, ACC, OK, BAD, INFO, RULE, KR, MONO


class D13(D):
    """dd.py 수정 없이 13px 한글 가독성(kr-ratio >= 1.3%)을 맞추는 로컬 래퍼."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.t(12, 74, lead, 13, MUTED, KR, "start")

    def chip(s, cx, cy, txt, c=MUTED, size=13, pad=7):
        is_kr = any("가" <= ch <= "힣" for ch in str(txt))
        w = sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt)) + pad * 2
        s.o.append(
            f'<rect x="{cx - w / 2:.1f}" y="{cy - 11}" width="{w:.1f}" height="22" '
            f'rx="4" fill="{PAPER}" stroke="{c}" stroke-width="0.9"/>'
        )
        s.t(cx, cy + 4.5, txt, size, c, KR if is_kr else MONO)

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            x += 36 + sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)


W, H = 1000, 740
NODE_H = 48
MX, MW = 44, 272                 # 관리 클러스터 노드 x, 폭 (존 24~336)
WX, WW = 636, 300                # 워크로드 클러스터 노드 x, 폭 (존 612~960)
WCX = WX + WW / 2                # 786
ZL, ZR = 340, 608                # 가로 화살표 길이 268px (268/4 = 67px)
MIDX = (ZL + ZR) / 2             # 474

d = D13(
    W, H, "CONTROL DIRECTION · 02-01",
    "관리 클러스터가 워크로드 클러스터를 다루는 방향",
    "윗줄은 증설 요청이 관리 클러스터에 기대는 기본 구성, 아랫줄은 로컬 Cluster API 가 일상 증설을 맡고 워커 노드에 반영하는 자립 구성이다.",
    lead="초기 생성과 삭제는 두 구성 모두 관리 클러스터가 맡고, 일상 증설 경로만 갈린다",
)


def node(x, y, w, lines, c=INFO, focal=False):
    if focal:
        d.tone(x, y, w, NODE_H, ACC, 6, "12", 1.4)
        c = ACC
    else:
        d.tone(x, y, w, NODE_H, c, 6, "10", 1.1)
    if len(lines) == 1:
        d.t(x + w / 2, y + 29, lines[0], 13, c, KR, "middle", 600)
    else:
        d.t(x + w / 2, y + 20, lines[0], 13, c, KR, "middle", 600)
        d.t(x + w / 2, y + 39, lines[1], 13, MUTED, KR)


def zone(x, y, w, h, label):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="#F5F5F3" fill-opacity="0.02" stroke="#F5F5F3" stroke-opacity="0.22" '
        f'stroke-width="0.9" stroke-dasharray="5 4"/>'
    )
    d.t(x + 12, y + 20, label, 13, MUTED, KR, "start", 600)


# ---- 윗줄: 기본 구성 ----
h0 = 104
n1 = h0 + 44
n2 = h0 + 120
d.t(12, h0, "기본 구성 — 증설까지 관리 클러스터에 의존", 14, INK, KR, "start", 600)
zone(24, h0 + 12, 312, 176, "관리 클러스터")
zone(612, h0 + 12, 348, 176, "워크로드 클러스터")

node(MX, n1, MW, ("Cluster API 컨트롤러", "생성 · 삭제 · 증설 관제"))
node(MX, n2, MW, ("Cluster · Machine", "클러스터 메타데이터"))
node(WX, n1, WW, ("워커 노드", "애플리케이션 실행"))
node(WX, n2, WW, ("Cluster Autoscaler", "노드 부족 감지"))

d.path(f"M {ZL} {n1 + NODE_H / 2} L {ZR} {n1 + NODE_H / 2}", INFO, 1.6, m="info")
d.chip(MIDX, n1 + NODE_H / 2 - 22, "클러스터 생성 · 삭제", INFO, 13)
d.path(f"M {ZR} {n2 + NODE_H / 2} L {ZL} {n2 + NODE_H / 2}", BAD, 1.6, m="bad", dash="6 4")
d.chip(MIDX, n2 + NODE_H / 2 - 22, "증설 요청 · 외부 의존", BAD, 13)

# ---- 아랫줄: 자립 구성 ----
h1 = 316
m1 = h1 + 44      # 360 (워커 노드)
m2 = m1 + 124     # 484 (로컬 Cluster API) — 세로 화살표 길이 70px
m3 = m2 + 124     # 608 (Cluster Autoscaler) — 세로 화살표 길이 70px
d.t(12, h1, "자립 구성 — 로컬 Cluster API 가 일상 증설을 처리", 14, INK, KR, "start", 600)
zone(24, h1 + 12, 312, 100, "관리 클러스터")
zone(612, h1 + 12, 348, 340, "워크로드 클러스터")

node(MX, m1, MW, ("Cluster API 컨트롤러", "초기 생성 · 삭제만 담당"))
node(WX, m1, WW, ("워커 노드", "애플리케이션 실행"))
node(WX, m2, WW, ("로컬 Cluster API (자립)", "일상 증설 · 메타데이터"), focal=True)
node(WX, m3, WW, ("Cluster Autoscaler", "노드 부족 감지"))

# 프로비저닝 제어: 워커 노드(클러스터 전체) 레벨로 도착 분리
d.path(f"M {ZL} {m1 + NODE_H / 2} L {ZR} {m1 + NODE_H / 2}", INFO, 1.6, m="info")
d.chip(MIDX, m1 + NODE_H / 2 - 22, "클러스터 생성 · 삭제", INFO, 13)

# 자립 증설 경로: 세로 화살표 70px (≥ 67px → short 해소) + 칩 중앙 정렬
d.path(f"M {WCX} {m3 - 4} L {WCX} {m2 + NODE_H + 4}", OK, 1.6, m="ok")
d.chip(WCX, (m2 + NODE_H + m3) / 2, "증설 요청 · 로컬", OK, 13)

d.path(f"M {WCX} {m2 - 4} L {WCX} {m1 + NODE_H + 4}", OK, 1.6, m="ok")
d.chip(WCX, (m1 + NODE_H + m2) / 2, "워커 노드 증설", OK, 13)

d.legend(
    696,
    [
        ("생성 · 삭제 제어", INFO),
        ("외부 의존 요청", BAD),
        ("로컬 자립 증설", OK),
        ("자립 Cluster API", ACC),
    ],
)
d.save(str(Path(__file__).resolve().parent.parent / "02-01.management-cluster-control.svg"))
print("ok 02-01.management-cluster-control")
