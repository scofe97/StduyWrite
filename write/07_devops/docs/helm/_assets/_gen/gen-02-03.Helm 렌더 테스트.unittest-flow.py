# 타입 스펙: type-process
# 3절 helm-unittest 선언적 YAML 테스트 실행 흐름 (tests/*_test.yaml -> 렌더 -> 단언 -> CI 결과)
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 920, 384

d = D(W, H, "HELM · UNITTEST PIPELINE",
      "helm-unittest 선언적 테스트 실행 흐름",
      "tests 디렉터리의 YAML 테스트 정의를 helm unittest 가 로컬 렌더링하고 선언적 단언으로 검증해 CI JUnit XML 로 출력하는 흐름",
      lead="tests/*_test.yaml 정의를 로컬 렌더 뒤 단언 검증 · CI 용 JUnit XML 출력 (v1.0.3 README 기준)")

# 열 좌표 (모두 4의 배수, 화살표 구간 28px)
S1_X, S1_W = 24, 212    # 01 tests/*_test.yaml
S2_X, S2_W = 264, 156   # 02 로컬 렌더
S3_X, S3_W = 448, 248   # 03 YAML 단언 (focal)
S4_X, S4_W = 724, 172   # 04 CI 결과

# 단계 헤더 스트립
HEAD_Y = 96
STEPS = [
    (S1_X, S1_W, "01", "tests/*_test.yaml", INFO, False),
    (S2_X, S2_W, "02", "로컬 렌더", INK, False),
    (S3_X, S3_W, "03", "YAML 단언", ACC, True),
    (S4_X, S4_W, "04", "CI 결과", INK, False),
]
for sx, sw, num, label, col, focal in STEPS:
    cx = sx + sw // 2
    pill_fill = f"{ACC}28" if focal else PAPER2
    pill_stroke = ACC if focal else RULE
    d.o.append(f'<rect x="{sx}" y="{HEAD_Y}" width="{sw}" height="28" rx="6" fill="{pill_fill}" stroke="{pill_stroke}" stroke-width="1.0"/>')
    d.t(sx + 10, HEAD_Y + 18, num, 11, col, MONO, "start", 600)
    is_ascii = all(ord(ch) < 128 for ch in label)
    d.t(cx + 10, HEAD_Y + 18, label, 13, col, MONO if is_ascii else KR, "middle", 600)

# 행 좌표
Y1, H1 = 140, 100
Y2, H2 = 252, 72
d.line(24, Y1 - 4, W - 24, Y1 - 4, RULE, 0.8)
d.line(24, Y2 - 6, W - 24, Y2 - 6, RULE, 0.8)

# ── 행 1: README 시작 예제 (test deployment) ─────────────────────────────
AY1 = Y1 + H1 // 2

# 01 입력 정의
d.box(S1_X, Y1 + 4, S1_W, H1 - 8, PAPER, INFO, 1.0, 6)
d.t(S1_X + 12, Y1 + 26, "suite: test deployment", 11, INFO, MONO, "start", 600)
d.t(S1_X + 12, Y1 + 50, "templates: deployment.yaml", 11, MUTED, MONO, "start")
d.t(S1_X + 12, Y1 + 74, "set: image.tag: latest", 11, INK, MONO, "start")

d.arrow([(S1_X + S1_W + 2, AY1), (S2_X - 2, AY1)], INFO, "info", 1.3)

# 02 로컬 렌더
d.box(S2_X, Y1 + 4, S2_W, H1 - 8, PAPER2, RULE, 1.0, 6)
d.t(S2_X + S2_W // 2, Y1 + 36, "helm unittest", 12, INK, MONO, "middle", 600)
d.t(S2_X + S2_W // 2, Y1 + 60, "Deployment YAML", 11, MUTED, MONO, "middle")
d.t(S2_X + S2_W // 2, Y1 + 80, "로컬 렌더", 13, MUTED, KR, "middle")

d.arrow([(S2_X + S2_W + 2, AY1), (S3_X - 2, AY1)], ACC, "acc", 1.4)

# 03 YAML 단언 (focal ACC)
d.tone(S3_X, Y1 + 4, S3_W, H1 - 8, ACC, 6, "14", 1.4)
d.t(S3_X + 12, Y1 + 26, "isKind: Deployment", 11, INK, MONO, "start")
d.t(S3_X + 12, Y1 + 50, "matchRegex: -my-chart$", 11, INK, MONO, "start")
d.t(S3_X + 12, Y1 + 74, "equal: nginx:latest", 11, ACC, MONO, "start", 600)

d.arrow([(S3_X + S3_W + 2, AY1), (S4_X - 2, AY1)], OK, "ok", 1.3)

# 04 CI 출력 (JUnit)
d.tone(S4_X, Y1 + 4, S4_W, H1 - 8, OK, 6, "14", 1.2)
d.t(S4_X + S4_W // 2, Y1 + 32, "PASS · JUnit", 13, OK, MONO, "middle", 700)
d.t(S4_X + S4_W // 2, Y1 + 56, "-o test-output.xml", 11, INK, MONO, "middle")
d.t(S4_X + S4_W // 2, Y1 + 78, "-t junit", 11, MUTED, MONO, "middle")

# ── 행 2: 보안 매니페스트 고정 (test role) ───────────────────────────────
AY2 = Y2 + H2 // 2

# 01 입력 정의
d.box(S1_X, Y2 + 4, S1_W, H2 - 8, PAPER, INFO, 1.0, 6)
d.t(S1_X + 12, Y2 + 28, "suite: test role", 11, INFO, MONO, "start", 600)
d.t(S1_X + 12, Y2 + 52, "templates: role.yaml", 11, MUTED, MONO, "start")

d.arrow([(S1_X + S1_W + 2, AY2), (S2_X - 2, AY2)], INFO, "info", 1.3)

# 02 로컬 렌더
d.box(S2_X, Y2 + 4, S2_W, H2 - 8, PAPER2, RULE, 1.0, 6)
d.t(S2_X + S2_W // 2, Y2 + 28, "Role YAML", 12, INK, MONO, "middle", 600)
d.t(S2_X + S2_W // 2, Y2 + 52, "보안 매니페스트", 13, MUTED, KR, "middle")

d.arrow([(S2_X + S2_W + 2, AY2), (S3_X - 2, AY2)], INFO, "info", 1.3)

# 03 YAML 단언 (비 focal)
d.box(S3_X, Y2 + 4, S3_W, H2 - 8, PAPER, INFO, 1.0, 6)
d.t(S3_X + 12, Y2 + 28, "isKind: Role", 11, INK, MONO, "start")
d.t(S3_X + 12, Y2 + 52, 'rules[0].verbs: ["get", "list"]', 11, INK, MONO, "start")

d.arrow([(S3_X + S3_W + 2, AY2), (S4_X - 2, AY2)], BAD, "bad", 1.3)

# 04 보안 위반 차단
d.tone(S4_X, Y2 + 4, S4_W, H2 - 8, BAD, 6, "14", 1.2)
d.t(S4_X + S4_W // 2, Y2 + 28, "권한 확대 시 FAIL", 13, BAD, KR, "middle", 600)
d.t(S4_X + S4_W // 2, Y2 + 52, "CI 배포 차단", 13, MUTED, KR, "middle")

# 범례
LEG_Y = 336
d.legend(LEG_Y, [
    ("테스트 정의", INFO),
    ("YAML 단언", ACC),
    ("통과 · JUnit", OK),
    ("권한 위반 차단", BAD),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "02-03.Helm 렌더 테스트.unittest-flow.svg")
d.save(out_path)
print("ok gen-02-03.unittest-flow")
