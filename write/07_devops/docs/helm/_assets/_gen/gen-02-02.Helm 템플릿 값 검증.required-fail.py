# 타입 스펙: type-flowchart
# 1절 required·fail 값 검증 — 실측 입력값이 validate.yaml 을 거쳐 template·lint 에서 갈리는 경로
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 424

d = D(W, H, "HELM · RENDER VALIDATION PIPELINE",
      "required·fail 검증과 lint·template 검출 분기",
      "database.host 누락과 mode=weird 입력이 validate.yaml 을 거쳐 helm template 은 종료 1, helm lint 는 종료 0 으로 갈리는 흐름",
      lead="validate.yaml 의 required·fail 은 helm template·install·upgrade 에서만 종료 1 로 중단 · helm lint 는 종료 0 통과")


def col_header(x, y, w, label):
    d.box(x, y, w, 28, PAPER2, RULE, 0.9, 4)
    d.t(x + w // 2, y + 19, label, 13, MUTED, KR, "middle", 600)


# ── 열 헤더 ─────────────────────────────────────────────────────────
C1_X, C1_W = 24, 224
C2_X, C2_W = 296, 236
C3_X, C3_W = 584, 352
HY = 96

col_header(C1_X, HY, C1_W, "입력 values")
col_header(C2_X, HY, C2_W, "templates/validate.yaml")
col_header(C3_X, HY, C3_W, "명령별 실행 결과 (v4.1.4)")


# ── 열 1: 입력 values ───────────────────────────────────────────────
I1_Y, I1_H = 144, 84
d.tone(C1_X, I1_Y, C1_W, I1_H, INFO, 6, "14", 1.2)
d.t(C1_X + 14, I1_Y + 24, "database.enabled=true", 11, INK, MONO, "start", 600)
d.t(C1_X + 14, I1_Y + 46, 'database.host=""', 11, WARN, MONO, "start", 600)
d.t(C1_X + 14, I1_Y + 68, "필수 값 누락", 13, MUTED, KR, "start")

I2_Y, I2_H = 260, 84
d.tone(C2_X - 272, I2_Y, C1_W, I2_H, INFO, 6, "14", 1.2)
d.t(C1_X + 14, I2_Y + 24, "mode=weird", 11, WARN, MONO, "start", 600)
d.t(C1_X + 14, I2_Y + 46, 'list "standard" "ha"', 11, INK, MONO, "start")
d.t(C1_X + 14, I2_Y + 68, "허용 목록 불일치", 13, MUTED, KR, "start")


# ── 열 2: templates/validate.yaml ───────────────────────────────────
V1_Y, V1_H = 144, 84
d.tone(C2_X, V1_Y, C2_W, V1_H, ACC, 6, "14", 1.4)
d.t(C2_X + 14, V1_Y + 24, "required", 13, ACC, MONO, "start", 600)
d.t(C2_X + 14, V1_Y + 46, "validate.yaml:2:10", 11, INK, MONO, "start")
d.t(C2_X + 14, V1_Y + 68, 'nil·"" 차단 (0·false 통과)', 13, MUTED, KR, "start")

V2_Y, V2_H = 260, 84
d.box(C2_X, V2_Y, C2_W, V2_H, PAPER2, RULE, 1.0, 6)
d.t(C2_X + 14, V2_Y + 24, "if not (has ...) + fail", 11, INK, MONO, "start", 600)
d.t(C2_X + 14, V2_Y + 46, "validate.yaml:5:4", 11, INK, MONO, "start")
d.t(C2_X + 14, V2_Y + 68, "조건 불일치 시 에러", 13, MUTED, KR, "start")


# ── 열 3: 실행 결과 (template·install·upgrade vs lint) ──────────────
R1_Y, R1_H = 140, 108
d.tone(C3_X, R1_Y, C3_W, R1_H, BAD, 6, "14", 1.2)
d.t(C3_X + 14, R1_Y + 24, "helm template · install · upgrade", 11, BAD, MONO, "start", 600)
d.t(C3_X + 14, R1_Y + 48, "렌더 중단 · 종료 코드 1", 13, INK, KR, "start", 600)
d.t(C3_X + 14, R1_Y + 72, "database.host is required ...", 10, BAD, MONO, "start")
d.t(C3_X + 14, R1_Y + 92, 'mode must be standard or ha, got "weird"', 10, BAD, MONO, "start")

R2_Y, R2_H = 264, 84
d.tone(C3_X, R2_Y, C3_W, R2_H, WARN, 6, "14", 1.2)
d.t(C3_X + 14, R2_Y + 24, "helm lint (--strict)", 11, WARN, MONO, "start", 600)
d.t(C3_X + 14, R2_Y + 48, "통과 · 종료 코드 0 (0 chart(s) failed)", 13, INK, KR, "start", 600)
d.t(C3_X + 14, R2_Y + 70, 'INFO funcMap fail · WARN missing required values', 10, WARN, MONO, "start")


# ── 화살표 (직각 경로) ──────────────────────────────────────────────
# Col1 -> Col2
d.arrow([(C1_X + C1_W + 2, I1_Y + I1_H // 2), (C2_X - 2, V1_Y + V1_H // 2)], INFO, "info", 1.2)
d.arrow([(C1_X + C1_W + 2, I2_Y + I2_H // 2), (C2_X - 2, V2_Y + V2_H // 2)], INFO, "info", 1.2)

# V1 -> R1 (horizontal)
d.arrow([(C2_X + C2_W + 2, V1_Y + V1_H // 2), (C3_X - 2, V1_Y + V1_H // 2)], BAD, "bad", 1.4)

# V2 -> R1 (orthogonal step-up into lower left of R1)
MID_X = C2_X + C2_W + 24
d.arrow([(C2_X + C2_W + 2, V2_Y + 24), (MID_X, V2_Y + 24), (MID_X, R1_Y + R1_H - 20), (C3_X - 2, R1_Y + R1_H - 20)], BAD, "bad", 1.4)

# V2 -> R2 (horizontal dashed: lint bypass)
d.arrow([(C2_X + C2_W + 2, V2_Y + 56), (C3_X - 2, V2_Y + 56)], WARN, "warn", 1.2, dash="5 4")


# ── 범례 ────────────────────────────────────────────────────────────
d.legend(372, [
    ("입력 values", INFO),
    ("required 검증", ACC),
    ("렌더 중단 (종료 1)", BAD),
    ("lint 우회 (종료 0)", WARN),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "02-02.Helm 템플릿 값 검증.required-fail.svg")
d.save(out_path)
print("ok gen-02-02.Helm 템플릿 값 검증.required-fail")
