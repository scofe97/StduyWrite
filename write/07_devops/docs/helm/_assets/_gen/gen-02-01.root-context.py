# 타입 스펙: type-tree
# 2절 템플릿 내장 객체와 값 주입 — 루트 컨텍스트(.) 아래 6개 내장 객체와 핵심 속성 트리
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, INFO, PAPER, PAPER2, KR, MONO

W, H = 920, 552

d = D(W, H, "HELM · TEMPLATE ROOT CONTEXT",
      "템플릿 루트 컨텍스트와 6개 내장 객체",
      "템플릿 최상위 루트 컨텍스트(.) 아래에 나뉘는 6개 내장 객체(.Values, .Release, .Chart, .Files, .Capabilities, .Template)와 각각의 핵심 속성·메서드 계층",
      lead="최상위 점(.) 아래 값의 출처별로 6개 내장 객체가 분기")

# ── 좌표 계산 (4의 배수, 수평 3단 트리: Root -> 내장 객체 -> 핵심 속성) ────
X0, W0, H0 = 24, 164, 80
BUS_X = 224
X1, W1 = 256, 168
X2, W2 = 460, 436
ROW_H = 48
STRIDE = 64
Y0 = 108

ITEMS = [
    (".Values", "설정값 병합", "values.yaml · -f · --set", "service.type 등 사용자 설정값"),
    (".Release", "릴리스 정보", "Name · Namespace · Revision", "IsInstall · IsUpgrade 구분"),
    (".Chart", "차트 메타", "Name · Version · AppVersion", "Chart.yaml 메타데이터"),
    (".Files", "일반 파일", "Get · GetBytes · Glob · AsConfig", "AsSecrets · templates/ 밖 파일"),
    (".Capabilities", "클러스터 기능", "KubeVersion · APIVersions", "HelmVersion · APIVersions.Has"),
    (".Template", "현재 템플릿", "Name · BasePath", "렌더 중인 템플릿 경로 · 디렉터리"),
]

MYS = [Y0 + i * STRIDE + ROW_H // 2 for i in range(len(ITEMS))]
ROOT_MY = (MYS[0] + MYS[-1]) // 2  # 292
RY = ROOT_MY - H0 // 2  # 252

# ── 직각 연결선 먼저 그리기 (z-order 규칙) ─────────────────────────────────
# Root -> 수직 버스
d.line(X0 + W0, ROOT_MY, BUS_X, ROOT_MY, ACC, 1.4)
# 수직 버스
d.line(BUS_X, MYS[0], BUS_X, MYS[-1], MUTED, 1.1)
# 버스 -> 6개 내장 객체 -> 핵심 속성
for my in MYS:
    d.arrow([(BUS_X, my), (X1 - 2, my)], MUTED, "ar", 1.1)
    d.arrow([(X1 + W1, my), (X2 - 2, my)], INFO, "info", 1.0)

# ── Tier 0: 루트 컨텍스트 (focal 1곳) ──────────────────────────────────────
d.tone(X0, RY, W0, H0, ACC, 6, "14", 1.4)
d.t(X0 + W0 // 2, RY + 28, ".", 20, ACC, MONO, "middle", 600)
d.t(X0 + W0 // 2, RY + 52, "루트 컨텍스트", 13, INK, KR, "middle", 600)
d.t(X0 + W0 // 2, RY + 70, "최상위 전달 객체", 12, MUTED, KR, "middle")

# ── Tier 1 & Tier 2: 내장 객체 6종 + 핵심 속성 ─────────────────────────────
for i, (obj, role, props, desc) in enumerate(ITEMS):
    y = Y0 + i * STRIDE
    # Tier 1: 내장 객체
    d.tone(X1, y, W1, ROW_H, INFO, 6, "14", 1.1)
    d.t(X1 + 14, y + 20, obj, 13, INFO, MONO, "start", 600)
    d.t(X1 + 14, y + 38, role, 12, MUTED, KR, "start")

    # Tier 2: 핵심 속성·메서드 (리프 노드: 얇은 테두리 0.8)
    d.box(X2, y, W2, ROW_H, PAPER2, RULE, 0.8, 6)
    d.t(X2 + 16, y + 20, props, 12, INK, MONO, "start", 600)
    d.t(X2 + 16, y + 38, desc, 12, MUTED, KR, "start")

# ── 범례 ───────────────────────────────────────────────────────────────────
LEG_Y = 504
d.legend(LEG_Y, [
    ("루트 컨텍스트 (.)", ACC),
    ("내장 객체 (6종)", INFO),
    ("핵심 속성 · 메서드", MUTED),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "02-01.root-context.svg")
d.save(out_path)
print("ok gen-02-01.root-context")
