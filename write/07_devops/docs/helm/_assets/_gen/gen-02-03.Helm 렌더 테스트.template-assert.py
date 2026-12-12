# 타입 스펙: type-data-flow
# 1절 helm template 출력 단언 파이프라인 (로컬 렌더 -> yq·grep 셸 단언 -> 종료 코드)
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 920, 424

d = D(W, H, "HELM · TEMPLATE ASSERT PIPELINE",
      "helm template 출력 단언 파이프라인",
      "로컬에서 렌더링한 매니페스트를 yq와 grep 셸 단언으로 검사해 정상 차트는 종료 코드 0, 와일드카드 권한 사본은 1로 차단하는 흐름",
      lead="로컬 렌더 YAML 을 yq·grep 으로 검사 · 정상 사본(./demo)은 종료 코드 0, 권한 위반(./t3/demo)은 1 로 차단")

# 열 좌표 (모두 4의 배수, 화살표 구간 36px)
LANE_X, LANE_W = 24, 84
S1_X, S1_W = 120, 228   # 01 helm template
S2_X, S2_W = 384, 296   # 02 셸 단언 (focal)
S3_X, S3_W = 716, 180   # 03 종료 코드

# 단계 헤더 스트립
HEAD_Y = 96
d.t(LANE_X + LANE_W // 2, HEAD_Y + 18, "입력 사본", 13, SOFT, KR, "middle", 600)

STEPS = [
    (S1_X, S1_W, "01", "helm template", INFO, False),
    (S2_X, S2_W, "02", "셸 단언 (yq·grep)", ACC, True),
    (S3_X, S3_W, "03", "종료 코드", INK, False),
]
for sx, sw, num, label, col, focal in STEPS:
    cx = sx + sw // 2
    pill_fill = f"{ACC}28" if focal else PAPER2
    pill_stroke = ACC if focal else RULE
    d.o.append(f'<rect x="{sx}" y="{HEAD_Y}" width="{sw}" height="28" rx="6" fill="{pill_fill}" stroke="{pill_stroke}" stroke-width="1.0"/>')
    d.t(sx + 12, HEAD_Y + 18, num, 11, col, MONO, "start", 600)
    is_ascii = all(ord(ch) < 128 for ch in label)
    d.t(cx + 10, HEAD_Y + 18, label, 13, col, MONO if is_ascii else KR, "middle", 600)

# 레인 구분선
L1_Y, L1_H = 140, 120
L2_Y, L2_H = 276, 84
d.line(LANE_X, L1_Y - 4, W - 24, L1_Y - 4, RULE, 0.8)
d.line(LANE_X, L2_Y - 6, W - 24, L2_Y - 6, RULE, 0.8)
d.line(LANE_X + LANE_W + 4, L1_Y - 4, LANE_X + LANE_W + 4, L2_Y + L2_H + 4, RULE, 0.8)

# ── 레인 1: 정상 차트 (./demo) ───────────────────────────────────────────
d.t(LANE_X + LANE_W // 2, L1_Y + 48, "정상 차트", 13, OK, KR, "middle", 600)
d.t(LANE_X + LANE_W // 2, L1_Y + 68, "./demo", 12, MUTED, MONO, "middle")

# 01 로컬 매니페스트 출력
d.box(S1_X, L1_Y + 4, S1_W, L1_H - 8, PAPER, INFO, 1.0, 6)
d.t(S1_X + 12, L1_Y + 26, "로컬 매니페스트 출력", 13, INFO, KR, "start", 600)
d.t(S1_X + 12, L1_Y + 50, "Role verbs: get,list", 11, INK, MONO, "start")
d.t(S1_X + 12, L1_Y + 72, "Deployment replicas: 2", 11, INK, MONO, "start")
d.t(S1_X + 12, L1_Y + 94, "--set mode=weird (fail)", 11, MUTED, MONO, "start")

# 화살표 01 -> 02 (focal ACC)
AY1 = L1_Y + L1_H // 2
d.arrow([(S1_X + S1_W + 2, AY1), (S2_X - 2, AY1)], ACC, "acc", 1.4)

# 02 셸 단언 통과 (focal ACC)
d.tone(S2_X, L1_Y + 4, S2_W, L1_H - 8, ACC, 6, "14", 1.4)
d.t(S2_X + 12, L1_Y + 26, "4개 단언 통과", 13, ACC, KR, "start", 600)
d.t(S2_X + 12, L1_Y + 50, '1. verbs == "get,list"', 11, INK, MONO, "start")
d.t(S2_X + 12, L1_Y + 72, "2. grep -qx '\\*' (none)", 11, INK, MONO, "start")
d.t(S2_X + 12, L1_Y + 94, '3. replicas == "2" · 4. mode fail', 11, INK, MONO, "start")

# 화살표 02 -> 03 (OK)
d.arrow([(S2_X + S2_W + 2, AY1), (S3_X - 2, AY1)], OK, "ok", 1.4)

# 03 PASS 결과
d.tone(S3_X, L1_Y + 4, S3_W, L1_H - 8, OK, 6, "14", 1.2)
d.t(S3_X + S3_W // 2, L1_Y + 42, "PASS", 15, OK, MONO, "middle", 700)
d.t(S3_X + S3_W // 2, L1_Y + 68, "종료 코드 0", 13, OK, KR, "middle", 600)
d.t(S3_X + S3_W // 2, L1_Y + 92, "CI 통과", 13, MUTED, KR, "middle")

# ── 레인 2: 권한 위반 사본 (./t3/demo) ───────────────────────────────────
d.t(LANE_X + LANE_W // 2, L2_Y + 34, "권한 위반", 13, BAD, KR, "middle", 600)
d.t(LANE_X + LANE_W // 2, L2_Y + 54, "./t3/demo", 12, MUTED, MONO, "middle")

# 01 와일드카드 포함 출력
d.box(S1_X, L2_Y + 4, S1_W, L2_H - 8, PAPER, BAD, 1.0, 6)
d.t(S1_X + 12, L2_Y + 28, "와일드카드 포함 출력", 13, BAD, KR, "start", 600)
d.t(S1_X + 12, L2_Y + 54, 'Role verbs: *,get,list', 11, INK, MONO, "start")

# 화살표 01 -> 02 (BAD)
AY2 = L2_Y + L2_H // 2
d.arrow([(S1_X + S1_W + 2, AY2), (S2_X - 2, AY2)], BAD, "bad", 1.4)

# 02 단언 1 실패
d.tone(S2_X, L2_Y + 4, S2_W, L2_H - 8, BAD, 6, "14", 1.3)
d.t(S2_X + 12, L2_Y + 28, "단언 1 실패 · 즉시 중단", 13, BAD, KR, "start", 600)
d.t(S2_X + 12, L2_Y + 54, "FAIL: Role verbs: *,get,list", 11, BAD, MONO, "start")

# 화살표 02 -> 03 (BAD)
d.arrow([(S2_X + S2_W + 2, AY2), (S3_X - 2, AY2)], BAD, "bad", 1.4)

# 03 FAIL 결과
d.tone(S3_X, L2_Y + 4, S3_W, L2_H - 8, BAD, 6, "14", 1.2)
d.t(S3_X + S3_W // 2, L2_Y + 34, "FAIL", 15, BAD, MONO, "middle", 700)
d.t(S3_X + S3_W // 2, L2_Y + 58, "종료 코드 1", 13, BAD, KR, "middle", 600)

# 범례
LEG_Y = 376
d.legend(LEG_Y, [
    ("로컬 렌더 출력", INFO),
    ("셸 단언", ACC),
    ("통과 (종료 0)", OK),
    ("차단 (종료 1)", BAD),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "02-03.Helm 렌더 테스트.template-assert.svg")
d.save(out_path)
print("ok gen-02-03.template-assert")
