# 04-01 §6 게이트웨이 주입으로 권한 분리 — IstioOperator 전역 권한 vs 팀별 뼈대 Deployment 주입.
# 본문 요구(04-01 「게이트웨이 주입으로 권한 분리」): IstioOperator 권한은 메시 설치 전체를 바꿀 수 있어 팀에 위임하기 위험하다.
#           게이트웨이 주입은 팀 네임스페이스에 뼈대 Deployment·전용 라벨·전용 SA/Role 만 배포해 webhook 이 Envoy 를 채운다.
# 값 근거: 04-01 §6 및 ch4/my-user-gw-injection.yaml (inject.istio.io/templates: gateway, image: auto, ingress: my-user-gateway-injected).
# 타입 스펙: type-architecture-delta — Before(전역 IstioOperator) · Changes(변화 원장) · After(팀별 주입 격리) 3패널 동기화 대조.
#           dd-overflow-check 준수를 위해 SVG transform 대신 전역 좌표를 직접 산출한다.
import sys; sys.path.insert(0, ".")
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 960, 628


def text_w(t, size):
    return sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)


class D13(D):
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            x += int(text_w(lab, 13)) + 36


d = D13(
    W, H, "ARCHITECTURE DELTA · 04-01 §6",
    "IstioOperator 전역 권한에서 팀별 게이트웨이 주입으로 격리",
    "이전에는 IstioOperator 편집 권한이 메시 설치 전체에 미쳐 팀 위임이 위험했다. "
    "게이트웨이 주입으로 바꾸면 팀은 자기 네임스페이스에 뼈대 Deployment와 전용 라벨·전용 ServiceAccount·Role만 배포하고 webhook이 Envoy를 채운다.",
    lead="전역 설치 권한(빨강)을 없애고 팀 네임스페이스 뼈대 주입(코랄)과 전용 라벨·SA(파랑)로 분리",
)

# 3패널 좌표 (좌 304 · 중 288 · 우 304 · 간격 16 · 좌우 여백 16 -> 합 960)
LX, PW = 16, 304
MX, MW = 336, 288
RX = 640
HDR_Y, HDR_H = 96, 36
BODY_Y, BODY_H = 140, 420
Y1, H1 = 156, 60
Y2, H2 = 256, 120
Y3, H3 = 416, 68
Y4, H4 = 500, 44

# 상단 3패널 헤더
for px, pw, title, col in (
    (LX, PW, "BEFORE · IstioOperator", BAD),
    (MX, MW, "CHANGES · 변화 원장", INK),
    (RX, PW, "AFTER · 게이트웨이 주입", OK),
):
    d.box(px, HDR_Y, pw, HDR_H, PAPER2)
    d.t(px + pw // 2, HDR_Y + 23, title, 13, col, KR, "middle", 600)

# 3패널 외곽 프레임
for px, pw in ((LX, PW), (MX, MW), (RX, PW)):
    d.box(px, BODY_Y, pw, BODY_H, "#ffffff04", RULE, 1.0, 8)

# 화살표 (nodes 보다 먼저 그림, 직교)
bx_mid = LX + PW // 2   # 168
ax_mid = RX + PW // 2   # 792
d.arrow([(bx_mid, Y1 + H1), (bx_mid, Y2 - 2)], BAD, "bad", 1.5, "5 4")
d.arrow([(bx_mid, Y2 + H2), (bx_mid, Y3 - 2)], BAD, "bad", 1.5, "5 4")
d.t(bx_mid + 10, Y1 + H1 + 24, "전역 권한", 13, BAD, KR, "start")
d.t(bx_mid + 10, Y2 + H2 + 24, "설치 반영", 13, BAD, KR, "start")

d.arrow([(ax_mid, Y1 + H1), (ax_mid, Y2 - 2)], ACC, "acc", 1.6)
d.arrow([(ax_mid, Y2 + H2), (ax_mid, Y3 - 2)], OK, "ok", 1.6)
d.t(ax_mid + 10, Y1 + H1 + 24, "YAML 적용", 13, ACC, KR, "start")
d.t(ax_mid + 10, Y2 + H2 + 24, "webhook 주입", 13, OK, KR, "start")

FULL_W = PW - 24  # 280

# BEFORE 패널 노드
d.box(LX + 12, Y1, FULL_W, H1, PAPER2)
d.t(bx_mid, Y1 + 24, "운영자 · 개별 팀", 14, INK, KR, "middle", 600)
d.t(bx_mid, Y1 + 46, "istio-system 권한 요구", 13, MUTED, KR, "middle")

d.o.append(
    f'<rect x="{LX + 12}" y="{Y2}" width="{FULL_W}" height="{H2}" rx="6" '
    f'fill="{BAD}14" stroke="{BAD}" stroke-width="1.3" stroke-dasharray="5 4"/>'
)
d.t(bx_mid, Y2 + 28, "− IstioOperator 편집", 14, BAD, KR, "middle", 600)
d.t(bx_mid, Y2 + 54, "메시 전체 설정 변경", 13, MUTED, KR, "middle")
d.t(bx_mid, Y2 + 78, "profile · components", 12, MUTED, MONO, "middle")
d.t(bx_mid, Y2 + 102, "기존 설치까지 변경 가능", 13, BAD, KR, "middle", 600)

d.box(LX + 12, Y3, FULL_W, H3, PAPER2)
d.t(bx_mid, Y3 + 26, "공용 게이트웨이 Pod", 14, INK, KR, "middle", 600)
d.t(bx_mid, Y3 + 50, "istio-system", 12, MUTED, MONO, "middle")

d.tone(LX + 12, Y4, FULL_W, H4, BAD, 6, "12", 1.0)
d.t(bx_mid, Y4 + 28, "전역 설치 권한 집중", 13, BAD, KR, "middle", 600)

# AFTER 패널 노드
d.box(RX + 12, Y1, FULL_W, H1, PAPER2)
d.t(ax_mid, Y1 + 24, "개별 팀 운영자", 14, INK, KR, "middle", 600)
d.t(ax_mid, Y1 + 46, "팀 네임스페이스 권한", 13, MUTED, KR, "middle")

d.o.append(
    f'<rect x="{RX + 12}" y="{Y2}" width="{FULL_W}" height="{H2}" rx="6" '
    f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>'
)
d.t(ax_mid, Y2 + 28, "+ 뼈대 Deployment", 14, ACC, KR, "middle", 600)
d.t(ax_mid, Y2 + 54, "templates: gateway", 12, INK, MONO, "middle")
d.t(ax_mid, Y2 + 78, "ingress: my-user-gateway-injected", 12, MUTED, MONO, "middle")
d.t(ax_mid, Y2 + 102, "팀 전용 라벨 격리", 13, ACC, KR, "middle", 600)

d.tone(RX + 12, Y3, FULL_W, H3, OK, 6, "12", 1.1)
d.t(ax_mid, Y3 + 26, "팀 전용 게이트웨이 Pod", 14, INK, KR, "middle", 600)
d.t(ax_mid, Y3 + 50, "팀 네임스페이스 · LB", 13, OK, KR, "middle")

d.tone(RX + 12, Y4, FULL_W, H4, INFO, 6, "14", 1.1)
d.t(ax_mid, Y4 + 28, "전용 SA에 SDS Role 연결", 13, INFO, KR, "middle", 600)

# 중앙 패널: 변화 원장
CX = MX + 12
CW = MW - 24   # 264
CM = CX + CW // 2
ENTRIES = [
    ("REMOVED", "전역 설치 위임", "IstioOperator 편집 회수", BAD, 156, 68),
    ("ADDED", "뼈대 Deployment", "gateway 템플릿 · auto", ACC, 236, 68),
    ("ADDED", "팀 라벨·전용 SA", "공용 라벨·default 회피", INFO, 316, 68),
    ("REWIRED", "프로비저닝 경로", "설치 → webhook 주입", OK, 396, 68),
    ("CHANGED", "필요 권한", "설치 전체 → 팀 네임스페이스", OK, 476, 68),
]
for tag, head, sub, col, ey, eh in ENTRIES:
    d.tone(CX, ey, CW, eh, col, 6, "12", 1.1)
    d.t(CM, ey + 26, f"{tag} · {head}", 13, col, KR, "middle", 600)
    d.t(CM, ey + 50, sub, 13, MUTED, KR, "middle")

d.legend(H - 44, [
    ("전역 권한 제거", BAD),
    ("게이트웨이 주입(핵심)", ACC),
    ("전용 SA·라벨 격리", INFO),
    ("전환 후 경계", OK),
])
d.save("04-01.gateway-injection-delta.svg")
print("ok 04-01 gateway-injection-delta")
