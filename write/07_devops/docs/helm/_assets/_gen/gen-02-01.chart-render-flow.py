# 타입 스펙: type-data-flow
# 1절 차트 디렉터리 구성과 메타데이터 — 차트 입력 파일이 Helm CLI 를 거쳐 매니페스트 렌더·클러스터 배포로 이어지는 흐름
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, PAPER, PAPER2, KR, MONO

W, H = 920, 580

d = D(W, H, "HELM · CHART RENDER DATA FLOW",
      "차트 입력 파일이 매니페스트로 렌더되는 흐름",
      "Chart.yaml, values.yaml, -f/--set 오버라이드, templates/*.yaml(_helpers.tpl 포함), charts/<subchart>가 Helm CLI로 모여 Kubernetes 매니페스트로 렌더되고 클러스터에 배포되는 흐름",
      lead="차트 파일과 오버라이드 값이 Helm CLI 에서 합쳐져 Kubernetes 매니페스트로 렌더된 뒤 클러스터에 배포")


def step_header(x, y, w, num, label, focal=False):
    if focal:
        d.tone(x, y, w, 28, ACC, 4, "18", 1.2)
        d.t(x + w // 2, y + 19, f"{num}  {label}", 13, ACC, KR, "middle", 600)
    else:
        d.box(x, y, w, 28, PAPER2, RULE, 0.9, 4)
        d.t(x + w // 2, y + 19, f"{num}  {label}", 13, MUTED, KR, "middle", 600)


# ── 단계 헤더 (4열) ────────────────────────────────────────────────────────
X1, W1 = 24, 248
X2, W2 = 332, 152
X3, W3 = 524, 184
X4, W4 = 744, 152
HY = 96

step_header(X1, HY, W1, "01", "차트 입력")
step_header(X2, HY, W2, "02", "렌더 엔진", focal=True)
step_header(X3, HY, W3, "03", "렌더 산출물")
step_header(X4, HY, W4, "04", "배포 대상")

# ── 좌표 계산 (4의 배수) ───────────────────────────────────────────────────
BUS_X = 300
IN_ROWS = [
    (140, "Chart.yaml", "차트 메타데이터 · 의존성", INFO),
    (200, "values.yaml", "기본 설정값", INFO),
    (260, "-f / --set", "추가 values 오버라이드", WARN),
    (320, "templates/*.yaml", "Go 템플릿", INFO),
    (460, "charts/<subchart>", "의존성 서브차트", INFO),
]
ROW_H = 48
HELP_Y = 396

CLI_Y, CLI_H = 264, 120
CLI_MY = CLI_Y + CLI_H // 2  # 324
OUT_Y, OUT_H = 276, 96
OUT_MY = OUT_Y + OUT_H // 2  # 324

# ── 연결선 먼저 그리기 (z-order 규칙) ──────────────────────────────────────
# 01 입력 -> 수직 버스 -> 02 Helm CLI
for ry, _, _, col in IN_ROWS:
    my = ry + ROW_H // 2
    d.line(X1 + W1, my, BUS_X, my, col, 1.2)

d.line(BUS_X, IN_ROWS[0][0] + ROW_H // 2, BUS_X, IN_ROWS[-1][0] + ROW_H // 2, MUTED, 1.2)
d.arrow([(BUS_X, CLI_MY), (X2 - 2, CLI_MY)], MUTED, "ar", 1.4)

# _helpers.tpl -> templates/*.yaml (수직 직선)
HX_MID = X1 + W1 // 2
d.arrow([(HX_MID, HELP_Y), (HX_MID, 320 + ROW_H + 2)], INFO, "info", 1.2)

# 02 Helm CLI -> 03 K8s 매니페스트 (focal)
d.arrow([(X2 + W2, CLI_MY), (X3 - 2, OUT_MY)], ACC, "acc", 1.4)

# 03 K8s 매니페스트 -> 04 클러스터 배포
d.arrow([(X3 + W3, OUT_MY), (X4 - 2, OUT_MY)], OK, "ok", 1.4)

# ── 01 차트 입력 노드 ──────────────────────────────────────────────────────
for ry, title, sub, col in IN_ROWS:
    d.tone(X1, ry, W1, ROW_H, col, 6, "14", 1.1)
    d.t(X1 + 14, ry + 20, title, 12, col, MONO, "start", 600)
    d.t(X1 + 14, ry + 38, sub, 12, MUTED, KR, "start")

# _helpers.tpl (재사용 조각 -> templates/*.yaml 입력)
d.box(X1 + 20, HELP_Y, W1 - 40, ROW_H, PAPER2, INFO, 1.0, 6)
d.t(X1 + 34, HELP_Y + 20, "_helpers.tpl", 12, INFO, MONO, "start", 600)
d.t(X1 + 34, HELP_Y + 38, "재사용 템플릿 조각", 12, MUTED, KR, "start")

# ── 02 Helm CLI (focal 1곳) ────────────────────────────────────────────────
d.tone(X2, CLI_Y, W2, CLI_H, ACC, 6, "14", 1.4)
d.t(X2 + W2 // 2, CLI_Y + 38, "Helm CLI", 14, ACC, MONO, "middle", 600)
d.line(X2 + 16, CLI_Y + 52, X2 + W2 - 16, CLI_Y + 52, RULE, 0.8)
d.t(X2 + W2 // 2, CLI_Y + 76, "Go 템플릿 병합", 12, INK, KR, "middle")
d.t(X2 + W2 // 2, CLI_Y + 98, "값 주입 · 렌더", 12, MUTED, KR, "middle")

# ── 03 렌더 산출물 ─────────────────────────────────────────────────────────
d.box(X3, OUT_Y, W3, OUT_H, PAPER2, RULE, 1.0, 6)
d.t(X3 + W3 // 2, OUT_Y + 30, "K8s 매니페스트", 13, INK, KR, "middle", 600)
d.t(X3 + W3 // 2, OUT_Y + 54, "Deployment · Service", 12, MUTED, MONO, "middle")
d.t(X3 + W3 // 2, OUT_Y + 76, "렌더링된 YAML 출력", 12, MUTED, KR, "middle")

# ── 04 배포 대상 ───────────────────────────────────────────────────────────
d.tone(X4, OUT_Y, W4, OUT_H, OK, 6, "14", 1.2)
d.t(X4 + W4 // 2, OUT_Y + 30, "클러스터 배포", 13, OK, KR, "middle", 600)
d.t(X4 + W4 // 2, OUT_Y + 54, "Kubernetes API", 12, INK, MONO, "middle")
d.t(X4 + W4 // 2, OUT_Y + 76, "릴리스 리소스 반영", 12, MUTED, KR, "middle")

# ── 범례 ───────────────────────────────────────────────────────────────────
LEG_Y = 532
d.legend(LEG_Y, [
    ("차트 입력 파일", INFO),
    ("오버라이드 값", WARN),
    ("Helm 렌더 엔진", ACC),
    ("클러스터 배포", OK),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "02-01.chart-render-flow.svg")
d.save(out_path)
print("ok gen-02-01.chart-render-flow")
