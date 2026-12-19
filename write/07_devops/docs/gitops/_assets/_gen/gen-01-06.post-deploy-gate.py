#!/usr/bin/env python3
# 타입 스펙: type-flowchart
# 01-06 §3 — 새 버전 Preview/Canary 기동 → Readiness 통과 → AnalysisRun(Job: smoke/E2E) 실행 → Successful·Failed·Inconclusive 3갈래 상태 전이 흐름도.
# 본문 근거: 01-06 §3, Argo Rollouts v1.10.2 analysis.md & job.go, Kargo v1.12.8 regular_stages.go.
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 780

d = D(
    W,
    H,
    "GITOPS · 01-06 · FLOWCHART",
    "배포 후 검증 게이트와 3갈래 판정 흐름",
    "새 버전 Preview 또는 Canary 가 기동해 readinessProbe 를 통과하면 AnalysisRun Job 으로 smoke·E2E 테스트를 실행한다. 결과는 Successful(트래픽 승격 또는 다음 Stage 열림), Failed(자동 Abort·이전 버전 유지), Inconclusive(진행 일시 정지·수동 판단 대기) 세 갈래로 분기한다.",
    "AnalysisRun 은 성공과 실패뿐 아니라 이미지 풀 오류나 조건 미결을 Inconclusive 로 갈라 불필요한 자동 롤백을 보류합니다.",
)


def fam(txt):
    return KR if any("가" <= ch <= "힣" for ch in str(txt)) else MONO


def oval(x, y, w, h, title, sub, c, focal=False):
    r = h // 2
    if focal:
        d.tone(x, y, w, h, c, r=r, op="18", sw=1.5)
        tc = c
    else:
        d.tone(x, y, w, h, c, r=r, op="12", sw=1.2)
        tc = INK
    d.t(x + w // 2, y + 22, title, 14, tc, fam(title), "middle", 600)
    d.t(x + w // 2, y + 41, sub, 12, MUTED, fam(sub), "middle")


def step(x, y, w, h, title, sub, c=RULE):
    if c == RULE:
        d.box(x, y, w, h, PAPER2, RULE, 1.1, 6)
        tc = INK
    else:
        d.tone(x, y, w, h, c, r=6, op="14", sw=1.2)
        tc = c
    d.t(x + w // 2, y + 22, title, 14, tc, fam(title), "middle", 600)
    d.t(x + w // 2, y + 41, sub, 12, MUTED, fam(sub), "middle")


def diamond(cx, cy, hw, hh, line1, line2, c=INFO, focal=False):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    if focal:
        d.o.append(f'<polygon points="{pts}" fill="{c}18" stroke="{c}" stroke-width="1.6"/>')
        tc = c
    else:
        d.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{c}" stroke-width="1.3"/>')
        tc = INK
    d.t(cx, cy - 4, line1, 14, tc, fam(line1), "middle", 600)
    d.t(cx, cy + 16, line2, 12, MUTED, fam(line2), "middle")


# 기준 좌표 (전부 4의 배수)
LX, CX, RX = 160, 460, 760
BW, BH = 240, 52

# ── 화살표 (노드보다 먼저 그려 z-order 확보, 전부 직각) ──────────────────
# Start -> Readiness Diamond
d.arrow([(CX, 152), (CX, 188)], MUTED, "ar", 1.3)

# Readiness Diamond -> Fail (Right)
d.arrow([(CX + 116, 232), (684, 232)], BAD, "bad", 1.3)
d.t(628, 220, "NotReady", 12, BAD, MONO, "middle", 600)

# Readiness Diamond -> AnalysisRun Step (Down)
d.arrow([(CX, 276), (CX, 320)], INFO, "info", 1.3)
d.t(CX + 16, 304, "Ready 통과", 12, INFO, KR, "start", 600)

# AnalysisRun Step -> Decision Diamond (Down)
d.arrow([(CX, 372), (CX, 408)], MUTED, "ar", 1.3)

# Decision Diamond -> Failed (Left)
d.arrow([(CX - 136, 460), (LX, 460), (LX, 560)], BAD, "bad", 1.4)
d.t(240, 448, "Failed", 13, BAD, MONO, "middle", 600)

# Decision Diamond -> Inconclusive (Down)
d.arrow([(CX, 512), (CX, 560)], WARN, "warn", 1.4)
d.t(CX + 16, 540, "Inconclusive", 12, WARN, MONO, "start", 600)

# Decision Diamond -> Successful (Right)
d.arrow([(CX + 136, 460), (RX, 460), (RX, 560)], OK, "ok", 1.4)
d.t(680, 448, "Successful", 13, OK, MONO, "middle", 600)

# Branch Steps -> End Ovals
d.arrow([(LX, 612), (LX, 652)], BAD, "bad", 1.4)
d.arrow([(CX, 612), (CX, 652)], WARN, "warn", 1.4)
d.arrow([(RX, 612), (RX, 652)], OK, "ok", 1.4)

# ── 노드 ─────────────────────────────────────────────────────────────────
# Start
d.box(CX - 128, 100, 256, BH, PAPER2, RULE, 1.2, 26)
d.t(CX, 122, "Preview · Canary 기동", 14, INK, KR, "middle", 600)
d.t(CX, 141, "새 ReplicaSet 생성", 12, MUTED, KR, "middle")

# Gate 1: Readiness
diamond(CX, 232, 116, 44, "Readiness 통과", "readinessProbe", INFO)
oval(684, 206, 196, BH, "트래픽 미유입", "EndpointSlice 제외", BAD)

# Action: AnalysisRun Job
step(CX - 128, 320, 256, BH, "AnalysisRun 실행", "Job: smoke · E2E", RULE)

# Gate 2: AnalysisRun 판정 [Focal ACC]
diamond(CX, 460, 136, 52, "AnalysisRun 판정", "exit · limit · Pod 상태", ACC, focal=True)

# 3갈래 결과 단계
step(LX - BW // 2, 560, BW, BH, "자동 Abort 실행", "exit != 0 · limit 초과", BAD)
oval(LX - BW // 2, 652, BW, BH, "이전 버전 유지", "트래픽 원복 · 승격 차단", BAD)

step(CX - BW // 2, 560, BW, BH, "진행 정지 · 미결", "Paused · ImagePull 단락", WARN)
oval(CX - BW // 2, 652, BW, BH, "수동 판단 대기", "롤백 보류 · 재검증", WARN)

step(RX - BW // 2, 560, BW, BH, "승격 · 통과 확정", "exit 0 · 검증 통과", OK)
oval(RX - BW // 2, 652, BW, BH, "트래픽 승격·Stage 열림", "active 전환 · verifiedIn", OK)

# ── 범례 ─────────────────────────────────────────────────────────────────
LEG_Y = 736
d.legend(
    LEG_Y,
    [
        ("Readiness", INFO),
        ("핵심 판정", ACC),
        ("승격 통과", OK),
        ("수동 보류", WARN),
        ("중단·차단", BAD),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "01-06.post-deploy-gate.svg"
d.save(str(out_path))
print("ok", out_path.name, W, H)
