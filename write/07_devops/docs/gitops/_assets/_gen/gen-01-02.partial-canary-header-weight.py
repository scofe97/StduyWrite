#!/usr/bin/env python3
# 타입 스펙: type-flowchart
# 01-02 §2 — 부분 카나리(NGINX Ingress 어노테이션 기본 규칙 기준)의 헤더·쿠키·가중치 평가 우선순위와 canary-weight 단계 확대(0%→5%→25%→100%).
# 본문 근거: 01-02 §2 「부분 카나리와 헤더 라우팅」, ingress-nginx controller-v1.15.1 balancer.lua#L232-L276.
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 792

d = D(
    W,
    H,
    "GITOPS · 01-02 · FLOWCHART",
    "부분 카나리 헤더·쿠키·가중치 평가 우선순위",
    "인바운드 HTTP 요청이 canary: true 인 Ingress 에 들어오면 canary-by-header(always 이면 Canary 파드, never 이면 Stable 파드)를 먼저 평가한다. "
    "헤더가 없거나 기타 값이면 canary-by-cookie(always/never)를 검사하고, 미일치 일반 요청만 canary-weight 비율(random 1..100 <= weight)로 분배한다. "
    "아래 점선 구획은 canary-weight 값이 0% 선검증에서 5%, 25%, 100% 로 확대되는 배포 단계를 나타낸다.",
    "NGINX Ingress 기본 규칙 기준, 헤더와 쿠키를 먼저 검사하고 미일치 요청만 가중치로 나눕니다.",
)


def fam(txt):
    return KR if any("가" <= ch <= "힣" for ch in str(txt)) else MONO


def oval(x, y, w, h, title, sub, c):
    r = h // 2
    d.tone(x, y, w, h, c, r=r, op="14", sw=1.3)
    d.t(x + w // 2, y + 24, title, 14, c, fam(title), "middle", 600)
    d.t(x + w // 2, y + 43, sub, 12, MUTED, fam(sub), "middle")


def step(x, y, w, h, title, sub, c=RULE):
    if c == RULE:
        d.box(x, y, w, h, PAPER2, RULE, 1.1, 6)
        tc = INK
    else:
        d.tone(x, y, w, h, c, r=6, op="14", sw=1.2)
        tc = c
    d.t(x + w // 2, y + 24, title, 14, tc, fam(title), "middle", 600)
    d.t(x + w // 2, y + 43, sub, 12, MUTED, fam(sub), "middle")


def diamond(cx, cy, hw, hh, line1, line2, c=INFO, focal=False):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    if focal:
        d.o.append(f'<polygon points="{pts}" fill="{c}18" stroke="{c}" stroke-width="1.6"/>')
        tc = c
    else:
        d.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{c}" stroke-width="1.3"/>')
        tc = INK
    d.t(cx, cy - 4, line1, 13, tc, fam(line1), "middle", 600)
    d.t(cx, cy + 16, line2, 12, MUTED, fam(line2), "middle")


# 기준 좌표 (전부 4의 배수)
LX, CX, RX = 140, 460, 780

# ── 점선 보조 구획 (weight 단계 확대 — 요청 화살표와 구분) ──────────────────
d.o.append(
    f'<rect x="96" y="612" width="728" height="104" rx="8" fill="{PAPER2}" '
    f'stroke="{RULE}" stroke-width="0.9" stroke-dasharray="5 4"/>'
)
d.t(112, 632, "canary-weight 단계", 12, MUTED, MONO, "start", 600)

# ── 화살표 (노드보다 먼저 그려 z-order 확보, 전부 직각) ──────────────────
# 1. 시작 -> Diamond 1 (헤더)
d.arrow([(CX, 152), (CX, 196)], MUTED, "ar", 1.3)
d.t(CX + 16, 178, "1", 12, MUTED, MONO, "start", 600)

# 2a. Diamond 1 -> Canary 파드 (always)
d.arrow([(CX + 124, 248), (680, 248)], OK, "ok", 1.4)
d.t(632, 236, "2a always", 12, OK, MONO, "middle", 600)

# 2b. Diamond 1 -> Stable 파드 (never)
d.arrow([(CX - 124, 248), (240, 248)], INFO, "info", 1.4)
d.t(288, 236, "2b never", 12, INFO, MONO, "middle", 600)

# 2c. Diamond 1 -> Diamond 2 (없음 · 기타)
d.arrow([(CX, 300), (CX, 356)], MUTED, "ar", 1.3)
d.t(CX + 16, 332, "2c 기타", 12, MUTED, KR, "start", 600)

# 3a. Diamond 2 -> Canary 합류점 (always) -> Canary 파드
d.path(f"M {CX + 124} 408 L {RX} 408", OK, 1.4)
d.arrow([(RX, 408), (RX, 276)], OK, "ok", 1.4)
d.t(632, 396, "3a always", 12, OK, MONO, "middle", 600)

# 3b. Diamond 2 -> Stable 합류점 (never) -> Stable 파드
d.path(f"M {CX - 124} 408 L {LX} 408", INFO, 1.4)
d.arrow([(LX, 408), (LX, 276)], INFO, "info", 1.4)
d.t(288, 396, "3b never", 12, INFO, MONO, "middle", 600)

# 3c. Diamond 2 -> canary-weight (없음 · 기타)
d.arrow([(CX, 460), (CX, 516)], WARN, "warn", 1.4)
d.t(CX + 16, 492, "3c 기타", 12, WARN, KR, "start", 600)

# 4a. canary-weight -> Canary 합류점 (<= weight)
d.path(f"M 624 544 L {RX} 544 L {RX} 408", OK, 1.4)
d.t(702, 532, "4a <= weight", 12, OK, MONO, "middle", 600)

# 4b. canary-weight -> Stable 합류점 (> weight)
d.path(f"M 296 544 L {LX} 544 L {LX} 408", INFO, 1.4)
d.t(218, 532, "4b > weight", 12, INFO, MONO, "middle", 600)

# 합류점 dot (type-flowchart merge point r=4)
d.o.append(f'<circle cx="{LX}" cy="408" r="4" fill="{INFO}"/>')
d.o.append(f'<circle cx="{RX}" cy="408" r="4" fill="{OK}"/>')

# weight 값 참조 점선 (요청 흐름 아님)
d.line(CX, 576, CX, 612, WARN, 1.2, "4 4")
d.t(CX + 12, 598, "weight 참조", 12, WARN, KR, "start")

# 가중치 확대 단계 간 화살표 (0% -> 5% -> 25% -> 100%)
d.arrow([(256, 676), (296, 676)], WARN, "warn", 1.4)
d.arrow([(440, 676), (480, 676)], WARN, "warn", 1.4)
d.arrow([(624, 676), (664, 676)], OK, "ok", 1.4)

# ── 노드 ─────────────────────────────────────────────────────────────────
# 시작
d.box(CX - 124, 100, 248, 52, PAPER2, RULE, 1.2, 26)
d.t(CX, 122, "시작: HTTP 요청", 14, INK, KR, "middle", 600)
d.t(CX, 141, 'Ingress canary: "true"', 12, MUTED, MONO, "middle")

# 좌우 종료 (Oval)
oval(LX - 100, 220, 200, 56, "Stable 파드", "기존 버전 (v1)", INFO)
oval(RX - 100, 220, 200, 56, "Canary 파드", "신규 버전 (v2)", OK)

# Gate 1: canary-by-header [Focal ACC]
diamond(CX, 248, 124, 52, "canary-by-header", "X-Canary", ACC, focal=True)

# Gate 2: canary-by-cookie
diamond(CX, 408, 124, 52, "canary-by-cookie", "canary", INFO)

# Action: canary-weight 분배
step(296, 516, 328, 60, "4. canary-weight 분배", "random(100) <= weight", WARN)

# Bottom Track: 0% -> 5% -> 25% -> 100%
step(112, 648, 144, 56, "0% 선검증", "일반 유입 0%", INFO)
step(296, 648, 144, 56, "5% 노출", "초기 오류 관찰", WARN)
step(480, 648, 144, 56, "25% 확대", "지연·부하 점검", WARN)
oval(664, 648, 144, 56, "100% 승격", "stable 전환", OK)

# ── 범례 ─────────────────────────────────────────────────────────────────
LEG_Y = 740
d.legend(
    LEG_Y,
    [
        ("핵심 분기", ACC),
        ("Stable 유지", INFO),
        ("Canary 직행", OK),
        ("가중치 분배", WARN),
    ],
)

out_path = (
    sys.argv[1]
    if len(sys.argv) > 1
    else str(pathlib.Path(__file__).resolve().parent.parent / "01-02.partial-canary-header-weight.svg")
)
d.save(out_path)
print("ok", pathlib.Path(out_path).name, W, H)
