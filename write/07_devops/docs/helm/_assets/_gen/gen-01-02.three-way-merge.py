# 타입 스펙: type-data-flow
# 7절 직접 고친 값과 upgrade 충돌 — Helm 3 3-way 전략적 병합 패치 입력과 적용 흐름
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, PAPER, PAPER2, KR, MONO

W, H = 920, 428

d = D(W, H, "HELM 3 · 3-WAY STRATEGIC MERGE PATCH",
      "Helm 3 3-way 전략적 병합 패치 흐름",
      "이전 릴리스 매니페스트(Old), 클러스터 실제 상태(Live), 새 차트 렌더링 결과(New) 세 입력을 비교해 변경된 필드만 PATCH 로 Kubernetes API Server 에 보내는 Helm 3 CSA 흐름",
      lead="Old · Live · New 세 상태를 클라이언트가 비교해 변경된 필드만 Kubernetes API Server 에 PATCH")

# ── 단계 열 좌표 (4의 배수) ─────────────────────────────────────────
S1_X, S1_W = 24, 228     # 01 3개 입력 (Old / Live / New)
S2_X, S2_W = 300, 200    # 02 3-way 병합 (focal)
S3_X, S3_W = 536, 164    # 03 변경 PATCH
S4_X, S4_W = 736, 160    # 04 API Server

# ── 단계 헤더 스트립 (y=92..120) ────────────────────────────────────
HEAD_Y = 92
STEPS = [
    (S1_X, S1_W, "01", "3개 입력", INFO, False),
    (S2_X, S2_W, "02", "3-way 병합", ACC, True),
    (S3_X, S3_W, "03", "변경 PATCH", OK, False),
    (S4_X, S4_W, "04", "API Server", INK, False),
]
for sx, sw, num, label, col, focal in STEPS:
    cx = sx + sw // 2
    pill_fill = f"{ACC}28" if focal else PAPER2
    pill_stroke = ACC if focal else RULE
    d.o.append(f'<rect x="{sx}" y="{HEAD_Y}" width="{sw}" height="28" rx="6" fill="{pill_fill}" stroke="{pill_stroke}" stroke-width="1.0"/>')
    d.t(sx + 12, HEAD_Y + 18, num, 11, col, MONO, "start", 600)
    is_ascii = all(ord(ch) < 128 for ch in label)
    d.t(cx + 12, HEAD_Y + 18, label, 13, col, MONO if is_ascii else KR, "middle", 600)

# ── 01 입력 3종 (y stride = 80, 높이 64) ───────────────────────────
IN_H = 64
IN_STRIDE = 80
IN_Y0 = 136
INPUTS = [
    ("Old · 이전 릴리스", "helm get manifest", INFO),
    ("Live · 클러스터 상태", "kubectl get -o yaml", WARN),
    ("New · 새 차트 렌더", "helm template", INFO),
]

# 화살표를 노드보다 먼저 그림 (type-data-flow §3 z-order)
BUS_X = 276
CY_MID = IN_Y0 + IN_STRIDE + IN_H // 2  # 248

d.arrow([(S1_X + S1_W, IN_Y0 + IN_H // 2), (BUS_X, IN_Y0 + IN_H // 2),
         (BUS_X, CY_MID - 28), (S2_X - 2, CY_MID - 28)], INFO, "info", 1.4)
d.arrow([(S1_X + S1_W, CY_MID), (S2_X - 2, CY_MID)], WARN, "warn", 1.4)
d.arrow([(S1_X + S1_W, IN_Y0 + 2 * IN_STRIDE + IN_H // 2),
         (BUS_X, IN_Y0 + 2 * IN_STRIDE + IN_H // 2),
         (BUS_X, CY_MID + 28), (S2_X - 2, CY_MID + 28)], INFO, "info", 1.4)

d.arrow([(S2_X + S2_W, CY_MID), (S3_X - 2, CY_MID)], ACC, "acc", 1.5)
d.arrow([(S3_X + S3_W, CY_MID), (S4_X - 2, CY_MID)], OK, "ok", 1.4)

for idx, (title, cmd, col) in enumerate(INPUTS):
    by = IN_Y0 + idx * IN_STRIDE
    d.box(S1_X, by, S1_W, IN_H, PAPER2, col, 1.0, 6)
    d.t(S1_X + 16, by + 26, title, 13, col, KR, "start", 600)
    d.t(S1_X + 16, by + 48, cmd, 12, MUTED, MONO, "start")

# ── 02 3-way 전략적 병합 (focal) ───────────────────────────────────
M_H = 104
M_Y = CY_MID - M_H // 2  # 196
d.tone(S2_X, M_Y, S2_W, M_H, ACC, 6, "14", 1.4)
d.t(S2_X + S2_W // 2, M_Y + 32, "3-way 전략적 병합", 14, ACC, KR, "middle", 600)
d.t(S2_X + S2_W // 2, M_Y + 58, "Old · Live · New 비교", 12, INK, KR, "middle")
d.t(S2_X + S2_W // 2, M_Y + 82, "Helm 3 클라이언트 (CSA)", 12, MUTED, KR, "middle")

# ── 03 변경된 필드만 PATCH ─────────────────────────────────────────
P_H = 80
P_Y = CY_MID - P_H // 2  # 208
d.tone(S3_X, P_Y, S3_W, P_H, OK, 6, "14", 1.2)
d.t(S3_X + S3_W // 2, P_Y + 32, "변경된 필드만", 13, OK, KR, "middle", 600)
d.t(S3_X + S3_W // 2, P_Y + 58, "PATCH", 13, INK, MONO, "middle", 600)

# ── 04 Kubernetes API Server ───────────────────────────────────────
d.box(S4_X, P_Y, S4_W, P_H, PAPER2, RULE, 1.0, 6)
d.t(S4_X + S4_W // 2, P_Y + 32, "Kubernetes", 13, INK, MONO, "middle", 600)
d.t(S4_X + S4_W // 2, P_Y + 58, "API Server", 13, INK, MONO, "middle", 600)

# ── 범례 ────────────────────────────────────────────────────────────
LEG_Y = 380
d.legend(LEG_Y, [
    ("매니페스트 입력", INFO),
    ("클러스터 상태", WARN),
    ("3-way 병합 (CSA)", ACC),
    ("변경 필드 PATCH", OK),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "01-02.three-way-merge.svg")
d.save(out_path)
print("ok gen-01-02.three-way-merge")
