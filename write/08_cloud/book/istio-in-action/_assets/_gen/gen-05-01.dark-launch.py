# 05-01 §2 헤더 하나로 갈리는 경로 — VirtualService 의 판단 순서와 두 적용 지점.
# 본문: "첫 규칙의 매칭이 되면 v2, 안 되면 두 번째 규칙인 v1. 색이 붙은 가지가 새 버전으로 가는 유일한 길."
# 타입 스펙: type-flowchart — 조건에 따라 갈라지는 판단 논리. 타원(시작) · 마름모(판단) · 사각형(행동). 예=오른쪽, 아니오=아래.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, ACC, INFO, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO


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


W, H = 920, 504
d = D13(
    W, H, "ISTIO IN ACTION · 05-01 §2",
    "헤더 하나로 갈리는 경로",
    "catalog 로 가는 요청을 VirtualService 가 순서대로 판단한다. x-istio-cohort 헤더가 정확히 internal 이면 subset version-v2 로, 아니면 두 번째 규칙인 version-v1 로 간다. 같은 규칙은 외부 직접 진입(catalog-gateway)과 내부 호출(mesh, 헤더 복사 필수) 중 해당 자리에 따로 적용한다.",
    "게이트웨이 직접 호출과 메시 내부 호출에 같은 규칙을 각기 적용한다",
)

CX = 212
# 시작 타원
d.o.append(f'<rect x="{CX - 108}" y="108" width="216" height="44" rx="22" fill="{PAPER2}" stroke="{RULE}" stroke-width="1"/>')
d.t(CX, 135, "catalog 로 가는 요청", 13, INK, KR, "middle", 600)
d.path(f"M {CX} 152 V 188", MUTED, 1.4, m="ar")

# 판단 마름모
dy, hw, hh = 252, 152, 60
d.o.append(f'<polygon points="{CX},{dy - hh} {CX + hw},{dy} {CX},{dy + hh} {CX - hw},{dy}" fill="{PAPER2}" stroke="{RULE}" stroke-width="1"/>')
d.t(CX, dy - 6, "x-istio-cohort", 13, INK, MONO, "middle", 600)
d.t(CX, dy + 16, "exact: internal ?", 12, INK, MONO)

# 예 → 오른쪽 (초점 가지)
d.path(f"M {CX + hw} {dy} H 544", ACC, 1.6, m="acc")
d.t((CX + hw + 544) / 2, dy - 12, "예 · 첫 규칙 매칭", 13, ACC, KR)
d.o.append(f'<rect x="548" y="{dy - 32}" width="328" height="64" rx="8" fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
d.t(712, dy - 6, "subset: version-v2", 13, ACC, MONO, "middle", 600)
d.t(712, dy + 18, "새 버전 · 헤더 보유 요청만", 13, ACC, KR)

# 아니오 → 아래
d.path(f"M {CX} {dy + hh} V 356", MUTED, 1.4, m="ar")
d.t(CX + 12, 338, "아니오 · 두 번째 규칙", 13, MUTED, KR, "start")
d.box(CX - 132, 360, 264, 64, PAPER2, RULE, 1.0, 8)
d.t(CX, 386, "subset: version-v1", 13, INK, MONO, "middle", 600)
d.t(CX, 410, "검증된 버전 · 나머지 전부", 13, MUTED, KR)

# 우측 상단 점선 구획 — 두 적용 지점 명확 구분
BX, BY, BW, BH = 404, 96, 488, 108
d.o.append(f'<rect x="{BX}" y="{BY}" width="{BW}" height="{BH}" rx="8" fill="{INFO}0C" stroke="{INFO}" stroke-width="1.0" stroke-dasharray="4 3"/>')
d.t(BX + 16, BY + 24, "적용 지점 두 가지 (호출 경로에 따라 선택)", 13, INFO, KR, "start", 600)
d.t(BX + 16, BY + 48, "1. 외부→catalog 직접 · gateways: catalog-gateway", 13, INK, KR, "start")
d.t(BX + 16, BY + 72, "2. webapp→catalog 내부 · gateways: mesh", 13, INK, KR, "start")
d.t(BX + 32, BY + 94, "(내부 경로는 webapp 헤더 복사 필수)", 13, MUTED, KR, "start")

# 우측 하단 보조 상자 — DestinationRule 역할
d.o.append(f'<rect x="548" y="360" width="328" height="64" rx="8" fill="{PAPER2}" stroke="{RULE}" stroke-width="1.0" stroke-dasharray="4 3"/>')
d.t(712, 386, "subset 정의: DestinationRule", 13, MUTED, KR, "middle", 600)
d.t(712, 410, "version: v1 / v2 라벨에 이름 부여", 13, MUTED, KR)

LGY = 448
d.legend(LGY, [("새 버전으로 가는 유일한 길", ACC), ("적용 지점 구분 메모", INFO)])
assert LGY + 24 + 16 <= H, (LGY, H)
d.save(os.path.join(ASSETS, "05-01.dark-launch.svg"))
