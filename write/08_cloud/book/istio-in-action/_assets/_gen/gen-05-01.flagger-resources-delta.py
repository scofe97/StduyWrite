# 05-01 §3 Flagger 초기화 전후 리소스 배선 구조 변화.
# 본문 근거: 05-01 §3 Flagger 기반 카나리 자동화 ("catalog 를 복제해 catalog-primary 를 만들고 원본은 0 으로 줄입니다. Service 3개와 VirtualService 도 만듭니다").
# 값 근거: ch05 §5.3.1 + Flagger How it works (catalog-primary Deployment, 원본 catalog 복제본 0개, Service 3개, VirtualService 100/0).
# 타입 스펙: type-architecture-delta — Before(단일 Service·Deployment) · Changes(변화 원장) · After(3 Service·VirtualService·primary/원본 0) 3패널을 전역 좌표로 동기화 대조한다(SVG transform 미사용). focal 은 VirtualService.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, ACC, OK, WARN, INFO, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


class D13(D):
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, None)
        if lead:
            s.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 100
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            w = sum(13 if "가" <= ch <= "힣" else 8.1 for ch in lab)
            x += round(w) + 48


W, H = 1000, 668
d = D13(
    W, H, "ISTIO IN ACTION · 05-01 §3",
    "Flagger 초기화가 만드는 리소스 배선 변화",
    "Flagger 적용 전에는 Service catalog 가 원본 Deployment catalog 로 직접 트래픽을 보낸다. Canary 리소스를 적용하면 Flagger 가 catalog-primary Deployment 를 복제해 안정 버전을 맡기고, 원본 catalog 는 복제본 0개로 줄여 v2 배포 시 카나리로 재기동한다. Service 3개와 VirtualService(100/0)가 배선을 맡는다.",
    "원본 Deployment 를 복제본 0개로 두고 primary 와 Service 3개·VirtualService 를 세운다",
)

# 3패널 좌표 (Before 340 · Changes 264 · After 340, 좌우 16, 간격 12 -> 16+340+12+264+12+340+16 = 1000)
LX, PW = 16, 340
MX, MW = 368, 264
RX = 644

HDR_Y, HDR_H = 96, 36
BODY_Y, BODY_H = 140, 444

for px, pw, title, col in (
    (LX, PW, "BEFORE · 단일 구성", MUTED),
    (MX, MW, "CHANGES · 변화 원장", INK),
    (RX, PW, "AFTER · Flagger 초기화 후", OK),
):
    d.box(px, HDR_Y, pw, HDR_H, PAPER2, RULE, 1.0, 6)
    d.t(px + pw // 2, HDR_Y + 23, title, 13, col, KR, "middle", 600)

for px, pw in ((LX, PW), (MX, MW), (RX, PW)):
    d.box(px, BODY_Y, pw, BODY_H, "#ffffff04", RULE, 1.0, 8)

# 동기화 Tier Y 좌표 (Before · After 동일 local Y 유지)
Y1, H1 = 156, 60    # Tier 1: 클라이언트 진입점 (Service: catalog)
Y2, H2 = 252, 64    # Tier 2: 라우팅 (VirtualService: catalog)
Y3, H3 = 352, 64    # Tier 3: 내부 분기 Service (-primary / -canary)
Y4, H4 = 452, 112   # Tier 4: Deployment (-primary / 원본 catalog)

FULL_W = PW - 24    # 316
HALF_W = 152        # 12 + 152 + 12 + 152 + 12 = 340

BX_FULL = LX + 12
BX_R = LX + 176
BCX_MID = LX + PW // 2
BCX_R = BX_R + HALF_W // 2

AX_FULL = RX + 12
AX_L = RX + 12
AX_R = RX + 176
ACX_MID = RX + PW // 2
ACX_L = AX_L + HALF_W // 2
ACX_R = AX_R + HALF_W // 2

# ── 화살표 (노드보다 먼저, 직각만) ─────────────────────────────────────────
# Before: Service catalog -> Deployment catalog (우측 동일 좌표 유지)
d.arrow([(BCX_R, Y1 + H1), (BCX_R, Y4 - 2)], MUTED, "ar", 1.5)
d.t(BCX_R - 12, Y2 + 44, "직접 분산 (100%)", 13, MUTED, KR, "end")

# After: Service catalog -> VirtualService -> -primary / -canary -> Deployments
d.arrow([(ACX_MID, Y1 + H1), (ACX_MID, Y2 - 2)], INFO, "info", 1.4)
d.t(ACX_MID + 10, Y1 + H1 + 22, "host: catalog", 11, INFO, MONO, "start")

# VirtualService -> primary (100%) / canary (0%)
d.arrow([(ACX_L, Y2 + H2), (ACX_L, Y3 - 2)], OK, "ok", 1.5)
d.t(ACX_L - 8, Y2 + H2 + 22, "100%", 12, OK, MONO, "end", 600)

d.arrow([(ACX_R, Y2 + H2), (ACX_R, Y3 - 2)], WARN, "warn", 1.4, "4 3")
d.t(ACX_R + 8, Y2 + H2 + 22, "0%", 12, WARN, MONO, "start", 600)

# -primary / -canary Service -> Deployment
d.arrow([(ACX_L, Y3 + H3), (ACX_L, Y4 - 2)], OK, "ok", 1.5)
d.arrow([(ACX_R, Y3 + H3), (ACX_R, Y4 - 2)], WARN, "warn", 1.4, "4 3")

# ── BEFORE 패널 노드 ───────────────────────────────────────────────────────
d.box(BX_FULL, Y1, FULL_W, H1, PAPER2, RULE, 1.0, 6)
d.t(BCX_MID, Y1 + 25, "Service: catalog", 13, INK, MONO, "middle", 600)
d.t(BCX_MID, Y1 + 46, "selector: app=catalog", 12, MUTED, MONO)

# 원본 Deployment catalog (After 와 동일한 우측 위치에 배치해 정체성 유지)
d.box(BX_R, Y4, HALF_W, H4, PAPER2, RULE, 1.0, 6)
d.t(BCX_R, Y4 + 26, "Deployment", 11, MUTED, MONO)
d.t(BCX_R, Y4 + 48, "catalog", 13, INK, MONO, "middle", 600)
d.t(BCX_R, Y4 + 74, "v1 실행 중", 13, MUTED, KR)
d.t(BCX_R, Y4 + 96, "트래픽 100%", 13, MUTED, KR)

# ── AFTER 패널 노드 ────────────────────────────────────────────────────────
d.tone(AX_FULL, Y1, FULL_W, H1, INFO, 6, "12", 1.2)
d.t(ACX_MID, Y1 + 25, "Δ Service: catalog", 13, INFO, MONO, "middle", 600)
d.t(ACX_MID, Y1 + 46, "호출 진입점 · selector→primary", 13, MUTED, KR)

# VirtualService (focal ACC)
d.o.append(f'<rect x="{AX_FULL}" y="{Y2}" width="{FULL_W}" height="{H2}" rx="6" fill="{ACC}18" stroke="{ACC}" stroke-width="1.6"/>')
d.t(ACX_MID, Y2 + 26, "+ VirtualService: catalog", 13, ACC, MONO, "middle", 600)
d.t(ACX_MID, Y2 + 48, "초기 가중치 primary 100 · canary 0", 13, INK, KR)

# 내부 Service 2개
d.tone(AX_L, Y3, HALF_W, H3, OK, 6, "12", 1.2)
d.t(ACX_L, Y3 + 25, "+ Service", 11, OK, MONO)
d.t(ACX_L, Y3 + 46, "catalog-primary", 12, OK, MONO, "middle", 600)

d.tone(AX_R, Y3, HALF_W, H3, INFO, 6, "12", 1.2)
d.t(ACX_R, Y3 + 25, "+ Service", 11, INFO, MONO)
d.t(ACX_R, Y3 + 46, "catalog-canary", 12, INFO, MONO, "middle", 600)

# Deployment 2개 (좌: 추가 primary, 우: 원본 catalog 유지·0개 대기)
d.tone(AX_L, Y4, HALF_W, H4, OK, 6, "12", 1.2)
d.t(ACX_L, Y4 + 26, "+ Deployment", 11, OK, MONO)
d.t(ACX_L, Y4 + 48, "catalog-primary", 12, OK, MONO, "middle", 600)
d.t(ACX_L, Y4 + 74, "원본 복제 (v1)", 13, INK, KR)
d.t(ACX_L, Y4 + 96, "안정 버전 실행", 13, OK, KR)

d.o.append(f'<rect x="{AX_R}" y="{Y4}" width="{HALF_W}" height="{H4}" rx="6" fill="{WARN}12" stroke="{WARN}" stroke-width="1.2" stroke-dasharray="5 4"/>')
d.t(ACX_R, Y4 + 26, "Δ Deployment", 11, WARN, MONO)
d.t(ACX_R, Y4 + 48, "catalog (원본)", 13, WARN, KR, "middle", 600)
d.t(ACX_R, Y4 + 74, "Pod 복제본 0개", 13, INK, KR)
d.t(ACX_R, Y4 + 96, "v2 시 카나리 기동", 13, WARN, KR)

# ── 중앙 패널: 변화 원장 ───────────────────────────────────────────────────
CX = MX + 12
CW = MW - 24    # 240
CM = CX + CW // 2

ENTRIES = [
    ("ADDED · catalog-primary", "원본 복제 · 안정 v1 실행", OK, 156, 72, False),
    ("CHANGED · catalog (원본)", "Pod 복제본 0개 · v2 시 재기동", WARN, 240, 72, False),
    ("ADDED · Service 2개", "-primary · -canary 분리 생성", INFO, 324, 72, False),
    ("CHANGED · Service catalog", "진입점 유지 · selector 전환", INFO, 408, 72, False),
    ("ADDED · VirtualService", "100/0 초기 배선 · 자동 전환", ACC, 492, 72, True),
]
for head, sub, col, ey, eh, focal in ENTRIES:
    d.tone(CX, ey, CW, eh, col, 6, "1A" if focal else "10", 1.5 if focal else 1.1)
    d.t(CM, ey + 28, head, 13 if is_kr(head) else 12, col, KR if is_kr(head) else MONO, "middle", 600)
    d.t(CM, ey + 52, sub, 13, MUTED, KR, "middle")

LGY = 612
d.legend(LGY, [
    ("VirtualService 배선 (focal)", ACC),
    ("안정 primary 경로", OK),
    ("원본 0개 · 카나리 대기", WARN),
    ("Service 진입·분기", INFO),
])
assert LGY + 24 + 16 <= H, (LGY, H)
d.save(os.path.join(ASSETS, "05-01.flagger-resources-delta.svg"))
