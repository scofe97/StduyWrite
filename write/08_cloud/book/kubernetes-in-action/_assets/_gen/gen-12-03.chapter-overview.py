# 12-03 개요 도식 — 프록시 세부 설정 3층에서 다중 IngressClass·커스텀 백엔드·12장 전체 여정까지.
# 타입 스펙: type-steps — 4단계 순차 레일·메달리온 문법. 분기·시간 눈금·행위자 레인이 없고 순서가 논지다.
#           focal 은 02(다중 IngressClass) 한 곳이며, 모든 한글 라벨은 13px 이상(960 폭 기준 1.35%↑)이다.
# 값 근거: 12-03 본문 §1~§3·12장 전체(nginx.ingress.kubernetes.io, BackendConfig, ingressClassName, IngressClassParams, backend.resource).
import sys
sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, PAPER, KR, MONO

W, H = 960, 404
assert W % 4 == 0 and H % 4 == 0

STAGE_W, N = 224, 4
START_X = (W - STAGE_W * N) // 2   # 32
RAIL_Y, RAIL_H = 112, 48
R = 18

STEPS = [
    ("세부 설정 3층", ["annotation · ConfigMap", "GKE BackendConfig", "쿠키 어피니티 · SNAT"], False),
    ("다중 IngressClass", ["ingressClassName", "controller · parameters", "IngressClassParams"], True),
    ("커스텀 백엔드", ["backend.resource", "citrix.com HTTPRoute", "service 와 상호 배타"], False),
    ("12장 전체 여정", ["요청 경로 · 제어 경로", "L7 프록시 집중 구간", "ClusterIP 우회 전달"], False),
]

d = D(W, H, "KUBERNETES IN ACTION · 12-03",
      "프록시 설정에서 다중 클래스·전체 여정까지",
      "세부 설정 3층, 다중 IngressClass 분담, 커스텀 리소스 백엔드, 12장 전체 요청·제어 경로의 4단계 개요.",
      "세부 설정 3층 → 다중 IngressClass → 커스텀 리소스 백엔드 → 12장 전체 여정")


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in txt)


for i, (title, lines, focal) in enumerate(STEPS):
    x = START_X + i * STAGE_W
    cx = x + STAGE_W // 2
    cy = RAIL_Y + RAIL_H // 2
    c = ACC if focal else INK
    if focal:
        d.o.append(f'<rect x="{x}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" fill="{ACC}" fill-opacity="0.12"/>')
        d.line(x, RAIL_Y, x + STAGE_W, RAIL_Y, ACC, 1.2)
        d.line(x, RAIL_Y + RAIL_H, x + STAGE_W, RAIL_Y + RAIL_H, ACC, 1.2)
    else:
        op = "0.05" if i % 2 == 0 else "0.09"
        d.o.append(f'<rect x="{x}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" fill="{INK}" fill-opacity="{op}"/>')
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="{PAPER}" stroke="{c}" stroke-width="1.4"/>')
    d.t(cx, cy + 5, f"{i + 1:02d}", 14, c, MONO, "middle", 600)
    d.t(cx, 208, title, 14, c, KR, "middle", 600)
    d.line(cx - 44, 220, cx + 44, 220, ACC if focal else RULE, 0.9)
    for j, ln in enumerate(lines):
        kr = is_kr(ln)
        d.t(cx, 252 + j * 28, ln, 13 if kr else 12, MUTED if kr else INK, KR if kr else MONO, "middle")

d.legend(348, [("핵심 간접층 (2절)", ACC), ("단계 순서", MUTED)])
d.save("12-03.chapter-overview.svg")
print("ok 12-03.chapter-overview")
