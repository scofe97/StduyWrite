# 타입 스펙: type-timeline
# 3절 Helm v2에서 v3, v4까지의 아키텍처 진화 타임라인
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W = 960
H = 440

d = D(
    W, H,
    "HELM EVOLUTION · V2 TO V4 TIMELINE",
    "Helm v2에서 v4까지의 아키텍처 변화",
    "2016년 Helm v2의 Tiller 서버 구조에서 2019년 Helm v3의 클라이언트 전용과 3-way CSA, 2025년 Helm v4의 Server-Side Apply 기본화와 플러그인 체계로의 진화 타임라인",
    lead="비선형 연도 축(2016 → 2019 → 2025): 서버 컴포넌트 제거에서 쿠버네티스 표준(SSA·OCI) 통합으로"
)

# ── 비선형 시간 축 (2016 -> 2019: 3년, 2019 -> 2025: 6년) ────────────────
# x_start = 60, x_end = 900 -> span = 840
# 2016 (t=0): x = 148
# 2019 (t=3/9 = 1/3): x = 404  (gap = 256)
# 2025 (t=9/9 = 1): x = 788    (gap = 384 -> ratio 256:384 = 2:3, honest wider gap for 6 yrs vs 3 yrs)
AXIS_Y = 236
X_START = 44
X_END = 916

X_V2 = 160
X_V3 = 416
X_V4 = 776

# Baseline
d.line(X_START, AXIS_Y, X_END, AXIS_Y, MUTED, 1.4)
# Axis arrow tip on right
d.arrow([(X_END - 16, AXIS_Y), (X_END, AXIS_Y)], MUTED, "ar", 1.4)

# Year ticks & labels below baseline
for x, yr, ver, col in [
    (X_V2, "2016", "Helm v2", BAD),
    (X_V3, "2019", "Helm v3", INFO),
    (X_V4, "2025~", "Helm v4", ACC),
]:
    d.line(x, AXIS_Y - 8, x, AXIS_Y + 8, col, 1.6)
    d.t(x, AXIS_Y + 26, yr, 12, MUTED, MONO, "middle", 600)

# Interval labels on axis
d.t((X_V2 + X_V3) // 2, AXIS_Y - 12, "3년 (Tiller 제거)", 12, MUTED, KR, "middle")
d.t((X_V3 + X_V4) // 2, AXIS_Y - 12, "6년 (SSA · 플러그인 v1)", 12, MUTED, KR, "middle")

# ── 상단/하단 카드 교대 배치 (겹침 방지) ─────────────────────────────────
# v2: 위 카드 (x=36..284, y=104..204)
# v3: 아래 카드 (x=284..548, y=276..376)
# v4: 위 카드 (x=624..928, y=104..208) - focal!

# Drops from nodes to cards
d.line(X_V2, AXIS_Y - 6, X_V2, 204, BAD, 1.2)
d.line(X_V3, AXIS_Y + 34, X_V3, 276, INFO, 1.2)
d.line(X_V4, AXIS_Y - 6, X_V4, 208, ACC, 1.4)

# Milestone circles on baseline
d.o.append(f'<circle cx="{X_V2}" cy="{AXIS_Y}" r="5" fill="{BAD}" stroke="{PAPER}" stroke-width="2"/>')
d.o.append(f'<circle cx="{X_V3}" cy="{AXIS_Y}" r="5" fill="{INFO}" stroke="{PAPER}" stroke-width="2"/>')
d.o.append(f'<circle cx="{X_V4}" cy="{AXIS_Y}" r="7" fill="{ACC}" stroke="{PAPER}" stroke-width="2"/>')

# Card 1: Helm v2 (Top-Left)
C1_X, C1_Y, C1_W, C1_H = 36, 100, 248, 104
d.tone(C1_X, C1_Y, C1_W, C1_H, BAD, 6, "12", 1.2)
d.t(C1_X + 16, C1_Y + 26, "Helm v2 (지원 종료)", 14, BAD, KR, "start", 600)
d.t(C1_X + 16, C1_Y + 50, "Tiller 서버 클러스터 상주", 12, INK, KR, "start")
d.t(C1_X + 16, C1_Y + 70, "2-way 패치 · ConfigMap 기본", 12, MUTED, KR, "start")
d.t(C1_X + 16, C1_Y + 90, "RBAC 최소 권한 분리 곤란", 12, MUTED, KR, "start")

# Card 2: Helm v3 (Bottom-Center)
C2_X, C2_Y, C2_W, C2_H = 280, 276, 272, 104
d.tone(C2_X, C2_Y, C2_W, C2_H, INFO, 6, "12", 1.2)
d.t(C2_X + 16, C2_Y + 26, "Helm v3 (클라이언트 전용)", 14, INFO, KR, "start", 600)
d.t(C2_X + 16, C2_Y + 50, "Tiller 제거 · kubeconfig RBAC 직결", 12, INK, KR, "start")
d.t(C2_X + 16, C2_Y + 70, "3-way CSA 패치 · Secret 기본 저장", 12, MUTED, KR, "start")
d.t(C2_X + 16, C2_Y + 90, "네임스페이스별 릴리스 이름 스코프", 12, MUTED, KR, "start")

# Card 3: Helm v4 (Top-Right, FOCAL)
C3_X, C3_Y, C3_W, C3_H = 620, 96, 308, 112
d.tone(C3_X, C3_Y, C3_W, C3_H, ACC, 6, "14", 1.6)
d.t(C3_X + 16, C3_Y + 26, "Helm v4 (v4.1.4 실측 기준)", 14, ACC, KR, "start", 600)
d.t(C3_X + 16, C3_Y + 50, "Server-Side Apply (--server-side) 기본화", 12, INK, KR, "start")
d.t(C3_X + 16, C3_Y + 72, "--force-replace · --rollback-on-failure", 12, MUTED, MONO, "start")
d.t(C3_X + 16, C3_Y + 94, "postrenderer/v1 플러그인 · OCI 다이제스트", 12, MUTED, KR, "start")

# ── 범례 ─────────────────────────────────────────────────────────────────
LEG_Y = 396
d.legend(LEG_Y, [
    ("폐기 구조 (v2)", BAD),
    ("클라이언트 전환 (v3)", INFO),
    ("현행 표준 · SSA 기본 (v4)", ACC),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "01-01.helm-v2-v3-v4.svg")
d.save(out_path)
print("ok gen-01-01.helm-v2-v3-v4")
