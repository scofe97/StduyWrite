#!/usr/bin/env python3
# 타입 스펙: type-flowchart
# 재사용 체크리스트 — 계층 1·2·3 질문 순서로 갈라지는 컴포넌트 선택 분기
# Q1: 존 라벨·아니오 분리, 둘째 마름모 직관 분기. Q2: nginx·Istio 모두 NodePort 로 머지. Q3: 명사구 축약.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, MONO, KR

d = D(1000, 560,
      "PROXY · DECISION · REUSE CHECKLIST",
      "다른 환경에 설치할 때 — 계층별 재사용 체크리스트",
      "새 환경에 프록시를 세울 때 계층 순서(API LB → 진입 프록시 → 아웃바운드)로 묻는 결정 트리.",
      "각 계층은 하나의 핵심 질문으로 갈리며, 환경 제약에 따라 최적 구현을 결정합니다.")


def diamond(cx, cy, w, h, t1, t2=None):
    pts = f"{cx},{cy - h / 2} {cx + w / 2},{cy} {cx},{cy + h / 2} {cx - w / 2},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{RULE}" stroke-width="1.0"/>')
    if t2:
        d.t(cx, cy - 3, t1, 12, INK, KR, "middle", 600)
        d.t(cx, cy + 13, t2, 10, MUTED, KR, "middle")
    else:
        d.t(cx, cy + 4, t1, 12, INK, KR, "middle", 600)


def fbox(x, y, w, h, title, sub=None, is_focal=False):
    if is_focal:
        d.tone(x, y, w, h, ACC, op="14", sw=1.4)
        d.t(x + w / 2, y + 19, title, 13, INK, KR, "middle", 600)
        if sub:
            d.t(x + w / 2, y + 33, sub, 10, ACC, MONO if any(c.isascii() and c.isalnum() for c in sub) else KR)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 0.9)
        d.t(x + w / 2, y + 19, title, 13, INK, KR, "middle", 600)
        if sub:
            d.t(x + w / 2, y + 33, sub, 10, MUTED, MONO if any(c.isascii() and c.isalnum() for c in sub) else KR)


def flabel(x, y, txt, c=MUTED):
    is_ko = any('가' <= ch <= '힣' for ch in txt)
    w = len(txt) * (9.5 if is_ko else 6.5) + 8
    d.o.append(f'<rect x="{x - w / 2}" y="{y - 8}" width="{w}" height="14" rx="2" fill="{PAPER}"/>')
    d.t(x, y + 2, txt, 10, c, KR if is_ko else MONO, "middle", 600)


def sec_header(x, y, tag):
    w = len(tag) * 9.5 + 16
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="18" rx="3" fill="{PAPER2}" stroke="{RULE}" stroke-width="0.8"/>')
    d.t(x + w / 2, y + 13, tag, 10, SOFT, KR, "middle", 600)


# 1. Background panels for the 3 questions
d.box(24, 92, 952, 132, fill=f"{PAPER2}33", stroke=RULE, sw=0.6, r=6)
d.box(24, 234, 952, 124, fill=f"{PAPER2}33", stroke=RULE, sw=0.6, r=6)
d.box(24, 368, 952, 128, fill=f"{PAPER2}33", stroke=RULE, sw=0.6, r=6)

# Section Headers (간결한 명사구로 라벨 충돌 방지)
sec_header(36, 100, "Q1 · 계층 1 API LB")
sec_header(36, 242, "Q2 · 계층 2 진입 프록시")
sec_header(36, 376, "Q3 · 계층 3 아웃바운드")

# ── Section 1 (계층 1) ───────────────────────────
# Arrows
# D1 아니오: D1 상단 -> Box 1 (y=132)
d.arrow([(110, 148), (110, 132), (232, 132)], MUTED, "ar", 1.4)
# D1 예: D1 우측 -> D2 좌측 (y=172)
d.arrow([(175, 172), (366, 172)], MUTED, "ar", 1.4)
# D2 예: D2 상단 -> Box 2 (y=132)
d.arrow([(450, 148), (450, 132), (580, 132)], MUTED, "ar", 1.4)
# D2 아니오: D2 하단 -> Box 3 직선 (y=196)
d.arrow([(450, 196), (450, 196), (580, 196)], ACC, "acc", 1.5)

# Diamonds
diamond(110, 172, 130, 48, "마스터가 여럿인가?")
diamond(450, 172, 168, 48, "설치가 LB 까는 배포판?", "OpenShift 등")

# Output Boxes
fbox(232, 112, 136, 40, "API LB 불필요", "단일 마스터 직결")
fbox(580, 112, 148, 40, "직접 세우지 않음", "플랫폼 자동 관리")
fbox(580, 174, 380, 42, "바스티온 HAProxy (자가구축)", "mode tcp · 9443→6443 · keepalived VIP/kube-vip", is_focal=True)

# Arrow labels (존 라벨 및 꺾인 선과 충분한 간격 확보)
flabel(172, 140, "아니오")
flabel(270, 160, "예")
flabel(515, 120, "예")
flabel(515, 184, "아니오", ACC)


# ── Section 2 (계층 2) ───────────────────────────
# Arrows
# D -> nginx
d.arrow([(210, 302), (240, 302), (240, 272), (276, 272)], MUTED, "ar", 1.4)
# D -> Istio
d.arrow([(210, 302), (240, 302), (240, 328), (276, 328)], ACC, "acc", 1.5)

# (4) nginx 와 Istio 두 상자 모두에서 NodePort 로 모이게 연결 (머지 도트)
d.path("M 476 272 H 506 V 300", MUTED, 1.4)
d.path("M 476 328 H 506 V 300", MUTED, 1.4)
# 머지 포인트 점
d.o.append(f'<circle cx="506" cy="300" r="3.5" fill="{INK}"/>')
# 머지 점 -> NodePort 상자 (dx = 78px 로 short advice 및 text-box 방지)
d.arrow([(506, 300), (600, 300)], MUTED, "ar", 1.4)

# Diamond
diamond(130, 302, 160, 48, "진입 라우팅 수준은?", "host·경로 vs 메시")

# Output Boxes
fbox(276, 252, 200, 40, "nginx ingress controller", "단순 host · 경로 라우팅")
fbox(276, 308, 200, 40, "Istio", "서비스 간 통신 메시", is_focal=True)
# (5) NodePort 부제 축약: '온프렘 노출'
fbox(600, 280, 360, 42, "NodePort · MetalLB 노출", "온프렘 노출")

# Arrow labels
flabel(240, 258, "host·경로")
flabel(240, 342, "메시 필요", ACC)
flabel(542, 288, "클라우드 LB 없음")


# ── Section 3 (계층 3) ───────────────────────────
# Arrows
d.arrow([(210, 436), (250, 436), (250, 406), (290, 406)], MUTED, "ar", 1.4)
d.arrow([(210, 436), (250, 436), (250, 460), (290, 460)], ACC, "acc", 1.5)
d.arrow([(590, 460), (664, 460)], MUTED, "ar", 1.4)

# Diamond
diamond(125, 436, 170, 48, "외부로 나갈 수 있는 망인가?", "아웃바운드 격리")

# Output Boxes
fbox(290, 386, 300, 40, "forward proxy", "통제된 문을 두어 외부 진출")
fbox(290, 440, 300, 40, "내부 미러 (Nexus · Harbor)", "필요한 것을 클러스터/망 안에 복제", is_focal=True)
# (5) 상자 축약: '폐쇄망 환경' / '자주 택하는 전략 · 환경 X'
fbox(664, 440, 296, 40, "폐쇄망 환경", "자주 택하는 전략 · 환경 X")

# Arrow labels
flabel(250, 392, "통제된 문")
flabel(250, 474, "내부 복제", ACC)
flabel(627, 448, "환경 X 실측")


# ── Legend ────────────────────────────────────────
d.legend(508, [("focal — 핵심 구성 선택지", ACC), ("판단 분기 및 일반 결과", MUTED)])

out_path = Path(__file__).resolve().parent.parent / "02-00.reuse-checklist.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
