# 타입 스펙: type-data-flow
# 3절 Files 로 차트 안 파일 읽기 — 차트 파일이 .Files.Glob·AsConfig 를 거쳐 ConfigMap data 로 흐르는 경로와 접근 제한 방어
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 432

d = D(W, H, "HELM · CHART FILES DATA FLOW",
      "차트 파일이 .Files 를 거쳐 ConfigMap data 로 흐르는 경로",
      "demo/config/ 파일은 .Files.Glob 과 AsConfig 를 거쳐 ConfigMap data 키가 되고, templates/ 와 .helmignore 대상은 빈 문자열을 반환해 required 로 막는 흐름",
      lead="config/ 파일은 Glob·AsConfig 로 data 키가 됨 · templates/ 와 .helmignore 대상은 빈 문자열 반환")


def step_header(x, y, w, num, label):
    d.box(x, y, w, 28, PAPER2, RULE, 0.9, 4)
    d.t(x + w // 2, y + 19, f"{num}  {label}", 13, MUTED, KR, "middle", 600)


# ── 단계 헤더 (4열) ─────────────────────────────────────────────────
X1, W1 = 24, 212
X2, W2 = 272, 180
X3, W3 = 488, 176
X4, W4 = 700, 236
HY = 96

step_header(X1, HY, W1, "01", "차트 파일 (demo/)")
step_header(X2, HY, W2, "02", ".Files 읽기")
step_header(X3, HY, W3, "03", "변환 · 검증")
step_header(X4, HY, W4, "04", "렌더 결과")


# ── 레인 1: 정상 경로 (config/* -> Glob -> AsConfig -> ConfigMap) ───
Y1, H1 = 140, 104

# 01 demo/config/
d.tone(X1, Y1, W1, H1, INFO, 6, "14", 1.2)
d.t(X1 + 12, Y1 + 22, "config/", 12, INFO, MONO, "start", 600)
d.t(X1 + 12, Y1 + 44, "app.properties", 11, INK, MONO, "start")
d.t(X1 + 20, Y1 + 60, "log.level=info", 10, MUTED, MONO, "start")
d.t(X1 + 12, Y1 + 78, "feature.properties", 11, INK, MONO, "start")
d.t(X1 + 20, Y1 + 94, "feature.x=on", 10, MUTED, MONO, "start")

# 02 .Files.Glob (focal)
d.tone(X2, Y1 + 12, W2, 80, ACC, 6, "14", 1.4)
d.t(X2 + 12, Y1 + 36, ".Files.Glob", 12, ACC, MONO, "start", 600)
d.t(X2 + 12, Y1 + 56, '"config/*"', 11, INK, MONO, "start")
d.t(X2 + 12, Y1 + 78, "Files 객체 반환", 13, MUTED, KR, "start")

# 03 .AsConfig
d.box(X3, Y1 + 12, W3, 80, PAPER2, RULE, 1.0, 6)
d.t(X3 + 12, Y1 + 36, ".AsConfig", 12, INK, MONO, "start", 600)
d.t(X3 + 12, Y1 + 56, "| nindent 2", 11, INK, MONO, "start")
d.t(X3 + 12, Y1 + 78, "파일명: 내용 변환", 13, MUTED, KR, "start")

# 04 ConfigMap data
d.tone(X4, Y1, W4, H1, OK, 6, "14", 1.2)
d.t(X4 + 12, Y1 + 22, "ConfigMap demo-config", 11, OK, MONO, "start", 600)
d.t(X4 + 12, Y1 + 42, "data:", 11, INK, MONO, "start")
d.t(X4 + 20, Y1 + 60, "app.properties: |", 10, INK, MONO, "start")
d.t(X4 + 20, Y1 + 76, "feature.properties: |", 10, INK, MONO, "start")
d.t(X4 + 12, Y1 + 94, "파일 이름이 data 키", 13, MUTED, KR, "start")

MY1 = Y1 + H1 // 2
d.arrow([(X1 + W1 + 2, MY1), (X2 - 2, MY1)], INFO, "info", 1.2)
d.arrow([(X2 + W2 + 2, MY1), (X3 - 2, MY1)], ACC, "acc", 1.4)
d.arrow([(X3 + W3 + 2, MY1), (X4 - 2, MY1)], OK, "ok", 1.4)


# ── 레인 2: 접근 제한 경로 (templates/ · .helmignore -> "" -> required)
Y2, H2 = 268, 88

# 01 접근 제한 파일
d.tone(X1, Y2, W1, H2, WARN, 6, "14", 1.2)
d.t(X1 + 12, Y2 + 24, "접근 제한 경로", 13, WARN, KR, "start", 600)
d.t(X1 + 12, Y2 + 48, "templates/role.yaml", 10, INK, MONO, "start")
d.t(X1 + 12, Y2 + 68, "files/secret.txt", 10, INK, MONO, "start")
d.t(X1 + 124, Y2 + 68, "(.helmignore)", 9, MUTED, MONO, "start")

# 02 .Files.Get
d.box(X2, Y2 + 4, W2, 80, PAPER2, WARN, 1.0, 6)
d.t(X2 + 12, Y2 + 28, ".Files.Get", 12, WARN, MONO, "start", 600)
d.t(X2 + 12, Y2 + 50, "에러 없이 통과", 13, MUTED, KR, "start")
d.t(X2 + 12, Y2 + 72, '반환값: ""', 13, WARN, KR, "start", 600)

# 03 required 방어
d.box(X3, Y2 + 4, W3, 80, PAPER2, BAD, 1.0, 6)
d.t(X3 + 12, Y2 + 28, "required 감싸기", 13, INK, KR, "start", 600)
d.t(X3 + 12, Y2 + 50, '"" 입력 시 차단', 13, MUTED, KR, "start")
d.t(X3 + 12, Y2 + 72, "필수 파일 누락 방어", 13, MUTED, KR, "start")

# 04 렌더 중단
d.tone(X4, Y2, W4, H2, BAD, 6, "14", 1.2)
d.t(X4 + 12, Y2 + 24, "렌더 중단 (종료 코드 1)", 13, BAD, KR, "start", 600)
d.t(X4 + 12, Y2 + 48, "files/secret.txt must exist", 10, INK, MONO, "start")
d.t(X4 + 12, Y2 + 72, '미적용 시 빈 값("") 주입', 13, MUTED, KR, "start")

MY2 = Y2 + H2 // 2
d.arrow([(X1 + W1 + 2, MY2), (X2 - 2, MY2)], WARN, "warn", 1.2)
d.arrow([(X2 + W2 + 2, MY2), (X3 - 2, MY2)], WARN, "warn", 1.2, dash="5 4")
d.arrow([(X3 + W3 + 2, MY2), (X4 - 2, MY2)], BAD, "bad", 1.4)


# ── 범례 ────────────────────────────────────────────────────────────
d.legend(380, [
    ("차트 파일", INFO),
    ("Glob 선택", ACC),
    ("ConfigMap 주입", OK),
    ("빈 문자열 반환", WARN),
    ("required 차단", BAD),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "02-02.Helm 템플릿 값 검증.files-to-configmap.svg")
d.save(out_path)
print("ok gen-02-02.Helm 템플릿 값 검증.files-to-configmap")
