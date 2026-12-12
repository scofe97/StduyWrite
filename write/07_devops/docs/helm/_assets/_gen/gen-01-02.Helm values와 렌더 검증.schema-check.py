# 타입 스펙: type-data-flow
# 7절 스키마 기반 입력값 유효성 검증 — 병합 → values.schema.json 검사 → 렌더 파이프라인
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 920, 444

d = D(W, H, "HELM · VALUES SCHEMA PIPELINE",
      "values.schema.json 검증 파이프라인과 누락 경로",
      "values 병합 뒤 values.schema.json 이 규칙 위반 4종을 렌더 전에 차단하고 미선언 키 오타는 통과시키는 흐름",
      lead="규칙 위반 4종은 스키마 단계에서 중단 · 스키마에 없는 키 오타는 통과해 기본값으로 렌더")

# 열 좌표 (모두 4의 배수, 화살표 구간 32px)
LANE_X, LANE_W = 24, 108
S1_X, S1_W = 144, 220   # 01 Values 병합
S2_X, S2_W = 400, 248   # 02 values.schema.json (focal)
S3_X, S3_W = 684, 212   # 03 템플릿 렌더

# 단계 헤더 스트립 (y=92..124)
HEAD_Y = 96
d.t(LANE_X + LANE_W // 2, HEAD_Y + 18, "입력 유형", 13, SOFT, KR, "middle", 600)

STEPS = [
    (S1_X, S1_W, "01", "Values 병합", INFO, False),
    (S2_X, S2_W, "02", "values.schema.json", ACC, True),
    (S3_X, S3_W, "03", "템플릿 렌더", INK, False),
]
for sx, sw, num, label, col, focal in STEPS:
    cx = sx + sw // 2
    pill_fill = f"{ACC}28" if focal else PAPER2
    pill_stroke = ACC if focal else RULE
    d.o.append(f'<rect x="{sx}" y="{HEAD_Y}" width="{sw}" height="28" rx="6" fill="{pill_fill}" stroke="{pill_stroke}" stroke-width="1.0"/>')
    d.t(sx + 16, HEAD_Y + 18, num, 11, col, MONO, "start", 600)
    is_ascii = all(ord(ch) < 128 for ch in label)
    d.t(cx + 10, HEAD_Y + 18, label, 13, col, MONO if is_ascii else KR, "middle", 600)

# 레인 구분선
L1_Y, L1_H = 140, 128
L2_Y, L2_H = 280, 96
d.line(LANE_X, L1_Y - 4, W - 24, L1_Y - 4, RULE, 0.8)
d.line(LANE_X, L2_Y - 6, W - 24, L2_Y - 6, RULE, 0.8)
d.line(LANE_X + LANE_W + 4, L1_Y - 4, LANE_X + LANE_W + 4, L2_Y + L2_H + 4, RULE, 0.8)

# ── 레인 1: 규칙 위반 4종 (02 스키마 단계에서 중단, 03 빈 셀) ───────
d.t(LANE_X + LANE_W // 2, L1_Y + 54, "규칙 위반", 13, BAD, KR, "middle", 600)
d.t(LANE_X + LANE_W // 2, L1_Y + 74, "4종 차단", 13, MUTED, KR, "middle")

# 01 병합 입력
d.box(S1_X, L1_Y + 4, S1_W, L1_H - 8, PAPER, INFO, 0.9, 6)
d.t(S1_X + 12, L1_Y + 24, "최종 .Values 입력", 13, INFO, KR, "start", 600)
d.t(S1_X + 12, L1_Y + 46, "replicaCount=0", 11, INK, MONO, "start")
d.t(S1_X + 12, L1_Y + 66, "settings.logLevel=TRACE", 11, INK, MONO, "start")
d.t(S1_X + 12, L1_Y + 86, "replicaCount=abc", 11, INK, MONO, "start")
d.t(S1_X + 12, L1_Y + 106, "replicaCount=null", 11, INK, MONO, "start")

# 화살표 01 → 02 (focal ACC)
AY1 = L1_Y + L1_H // 2
d.arrow([(S1_X + S1_W + 2, AY1), (S2_X - 2, AY1)], ACC, "acc", 1.4)

# 02 스키마 검사 실패 (focal ACC)
d.tone(S2_X, L1_Y + 4, S2_W, L1_H - 8, ACC, 6, "14", 1.4)
d.t(S2_X + 12, L1_Y + 24, "스키마 위반 · 렌더 중단", 13, BAD, KR, "start", 600)
d.t(S2_X + 12, L1_Y + 46, "minimum: got 0, want 1", 11, BAD, MONO, "start")
d.t(S2_X + 12, L1_Y + 66, "enum: DEBUG|INFO|WARN|ERROR", 11, BAD, MONO, "start")
d.t(S2_X + 12, L1_Y + 86, "got string, want integer", 11, BAD, MONO, "start")
d.t(S2_X + 12, L1_Y + 106, "missing property 'replicaCount'", 11, BAD, MONO, "start")

# (03 템플릿 렌더 칸은 빈 셀 유지 — 실행 미도달, type-data-flow §11 준수)

# ── 레인 2: 미선언 키 오타 (02 통과 → 03 기본값 렌더) ──────────────
d.t(LANE_X + LANE_W // 2, L2_Y + 40, "미선언 오타", 13, WARN, KR, "middle", 600)
d.t(LANE_X + LANE_W // 2, L2_Y + 60, "검증 통과", 13, MUTED, KR, "middle")

# 01 오타 입력
d.box(S1_X, L2_Y + 4, S1_W, L2_H - 8, PAPER, WARN, 0.9, 6)
d.t(S1_X + 12, L2_Y + 26, "오타 키 입력", 13, WARN, KR, "start", 600)
d.t(S1_X + 12, L2_Y + 48, "settings.logLevle=DEBUG", 11, WARN, MONO, "start")
d.t(S1_X + 12, L2_Y + 72, "logLevel 철자 오류", 13, MUTED, KR, "start")

# 화살표 01 → 02 (WARN)
AY2 = L2_Y + L2_H // 2
d.arrow([(S1_X + S1_W + 2, AY2), (S2_X - 2, AY2)], WARN, "warn", 1.4)

# 02 스키마 통과
d.box(S2_X, L2_Y + 4, S2_W, L2_H - 8, PAPER, WARN, 0.9, 6)
d.t(S2_X + 12, L2_Y + 26, "스키마 검사 통과", 13, WARN, KR, "start", 600)
d.t(S2_X + 12, L2_Y + 48, "미선언 키 검사 생략", 13, INK, KR, "start")
d.t(S2_X + 12, L2_Y + 72, "additionalProperties 미지정", 13, MUTED, KR, "start")

# 화살표 02 → 03 (WARN)
d.arrow([(S2_X + S2_W + 2, AY2), (S3_X - 2, AY2)], WARN, "warn", 1.4)

# 03 템플릿 렌더 결과
d.tone(S3_X, L2_Y + 4, S3_W, L2_H - 8, WARN, 6, "10", 1.2)
d.t(S3_X + 12, L2_Y + 26, "configmap.yaml 렌더", 13, WARN, KR, "start", 600)
d.t(S3_X + 12, L2_Y + 48, 'LOG_LEVEL: "INFO"', 12, INK, MONO, "start", 600)
d.t(S3_X + 12, L2_Y + 72, "오타 무시 · 기본값 유지", 13, MUTED, KR, "start")

# 범례
LEG_Y = 396
d.legend(LEG_Y, [
    ("병합 입력", INFO),
    ("스키마 검사 단계", ACC),
    ("규칙 위반 중단", BAD),
    ("미선언 오타 통과", WARN),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "01-02.Helm values와 렌더 검증.schema-check.svg")
d.save(out_path)
print("ok gen-01-02.schema-check")
