# 타입 스펙: type-architecture
# 1절 Helm 클라이언트 전용 실행 흐름과 6대 핵심 구성요소
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W = 980
H = 420

d = D(
    W, H,
    "HELM ARCHITECTURE · CLIENT-ONLY FLOW",
    "Helm 실행 흐름과 6대 핵심 구성요소",
    "Repository에서 Chart와 values.yaml을 읽어 Helm Client의 Go Template Engine으로 렌더링한 뒤 K8s API Server를 통해 앱 리소스와 sh.helm.release.v1.* Secret을 저장하는 흐름",
    lead="Chart + values.yaml → Go Template Engine → K8s API Server (클라이언트 전용, Tiller 없음)"
)

# ── 영역 1: 로컬 / 레지스트리 (x=16..464) ────────────────────────────────
# 영역 2: Kubernetes Cluster (x=564..964)
# Zone rects drawn BEFORE arrows and nodes
Z_Y = 92
Z_H = 260

# Zone: Client / Local
d.box(16, Z_Y, 448, Z_H, "#FFFFFF05", RULE, 0.9, 8)
d.t(32, Z_Y + 20, "LOCAL · HELM CLIENT", 12, MUTED, MONO, "start", 600)

# Zone: Kubernetes Cluster
d.box(564, Z_Y, 400, Z_H, "#FFFFFF05", RULE, 0.9, 8)
d.t(580, Z_Y + 20, "KUBERNETES CLUSTER", 12, MUTED, MONO, "start", 600)

# ── 노드 좌표 (모두 4의 배수) ────────────────────────────────────────────
# Col 1 (x=32, w=176): Repository (top), values.yaml (bottom)
# Col 2 (x=252, w=196): Helm Client / Go Template Engine (focal, center)
# Col 3 (x=580, w=144): K8s API Server (center)
# Col 4 (x=772, w=176): App Resources (top), Release Secret (bottom)

RX, RW = 32, 176
REPO_Y, REPO_H = 132, 88
VAL_Y, VAL_H = 244, 84

CX, CW = 252, 196
CLI_Y, CLI_H = 160, 136

AX, AW = 580, 144
API_Y, API_H = 176, 104

TX, TW = 772, 176
APP_Y, APP_H = 132, 84
SEC_Y, SEC_H = 240, 92

# ── 화살표 (노드보다 먼저 그려 z-order 확보) ────────────────────────────
# 1) Repository -> Helm Client (orthogonal right+down)
y_repo_out = REPO_Y + REPO_H // 2       # 176
y_cli_in1 = CLI_Y + 40                  # 200
mid1 = 232
d.path(f"M {RX + RW},{y_repo_out} H {mid1 - 8} Q {mid1},{y_repo_out} {mid1},{y_repo_out + 8} V {y_cli_in1 - 8} Q {mid1},{y_cli_in1} {mid1 + 8},{y_cli_in1} H {CX - 2}", INFO, 1.5, m="info")

# 2) values.yaml -> Helm Client (orthogonal right+up)
y_val_out = 284
y_cli_in2 = CLI_Y + 96                  # 256
d.path(f"M {RX + RW},{y_val_out} H {mid1 - 8} Q {mid1},{y_val_out} {mid1},{y_val_out - 8} V {y_cli_in2 + 8} Q {mid1},{y_cli_in2} {mid1 + 8},{y_cli_in2} H {CX - 2}", INFO, 1.5, m="info")

# 3) Helm Client -> K8s API Server (horizontal, wide gap 448..580 -> center 514)
y_mid = 228
d.arrow([(CX + CW, y_mid), (AX - 2, y_mid)], ACC, "acc", 1.8)
d.t(514, y_mid - 12, "kubeconfig", 12, ACC, MONO, "middle", 600)
d.t(514, y_mid + 20, "SSA · RBAC", 12, MUTED, MONO, "middle")

# 4) K8s API Server -> App Resources (right+up)
y_api_out1 = API_Y + 32                 # 208
y_app_in = 176
mid2 = 748
d.path(f"M {AX + AW},{y_api_out1} H {mid2 - 8} Q {mid2},{y_api_out1} {mid2},{y_api_out1 - 8} V {y_app_in + 8} Q {mid2},{y_app_in} {mid2 + 8},{y_app_in} H {TX - 2}", OK, 1.5, m="ok")

# 5) K8s API Server -> Release Secret (right+down)
y_api_out2 = API_Y + 72                 # 248
y_sec_in = 284
d.path(f"M {AX + AW},{y_api_out2} H {mid2 - 8} Q {mid2},{y_api_out2} {mid2},{y_api_out2 + 8} V {y_sec_in - 8} Q {mid2},{y_sec_in} {mid2 + 8},{y_sec_in} H {TX - 2}", WARN, 1.5, m="warn")

# ── 노드 ─────────────────────────────────────────────────────────────────
# 1) Repository + Chart
d.tone(RX, REPO_Y, RW, REPO_H, INFO, 6, "12", 1.2)
d.t(RX + RW // 2, REPO_Y + 26, "Repository · Chart", 14, INK, MONO, "middle", 600)
d.t(RX + RW // 2, REPO_Y + 48, "OCI · HTTP 저장소", 12, MUTED, KR, "middle")
d.t(RX + RW // 2, REPO_Y + 68, "Chart.yaml · templates/", 12, INFO, MONO, "middle")

# 2) values.yaml
d.tone(RX, VAL_Y, RW, VAL_H, INFO, 6, "12", 1.2)
d.t(RX + RW // 2, VAL_Y + 26, "Values 입력", 14, INK, KR, "middle", 600)
d.t(RX + RW // 2, VAL_Y + 48, "values.yaml · --set", 12, INFO, MONO, "middle")
d.t(RX + RW // 2, VAL_Y + 68, "환경별 설정 주입", 12, MUTED, KR, "middle")

# 3) Helm Client (FOCAL)
d.tone(CX, CLI_Y, CW, CLI_H, ACC, 6, "14", 1.6)
d.t(CX + CW // 2, CLI_Y + 28, "Helm Client (CLI)", 15, ACC, MONO, "middle", 600)
d.t(CX + CW // 2, CLI_Y + 52, "Go Template Engine", 13, INK, MONO, "middle", 600)
d.t(CX + CW // 2, CLI_Y + 76, "Chart + Values 렌더링", 12, MUTED, KR, "middle")
d.t(CX + CW // 2, CLI_Y + 98, "최종 K8s YAML 생성", 12, MUTED, KR, "middle")
d.t(CX + CW // 2, CLI_Y + 120, "클러스터 서버(Tiller) 없음", 12, INK, KR, "middle")

# 4) K8s API Server
d.box(AX, API_Y, AW, API_H, PAPER2, RULE, 1.2, 6)
d.t(AX + AW // 2, API_Y + 32, "K8s API Server", 14, INK, MONO, "middle", 600)
d.t(AX + AW // 2, API_Y + 56, "인증 · RBAC 검증", 12, MUTED, KR, "middle")
d.t(AX + AW // 2, API_Y + 78, "SSA 필드 병합", 12, MUTED, KR, "middle")

# 5) App Resources
d.tone(TX, APP_Y, TW, APP_H, OK, 6, "12", 1.2)
d.t(TX + TW // 2, APP_Y + 26, "앱 리소스 반영", 14, OK, KR, "middle", 600)
d.t(TX + TW // 2, APP_Y + 48, "Deployment · Service", 12, INK, MONO, "middle")
d.t(TX + TW // 2, APP_Y + 68, "ConfigMap · Ingress", 12, MUTED, MONO, "middle")

# 6) Release Secret
d.tone(TX, SEC_Y, TW, SEC_H, WARN, 6, "12", 1.2)
d.t(TX + TW // 2, SEC_Y + 26, "Release · Revision", 14, WARN, MONO, "middle", 600)
d.t(TX + TW // 2, SEC_Y + 48, "sh.helm.release.v1.*", 12, INK, MONO, "middle")
d.t(TX + TW // 2, SEC_Y + 68, "Secret 이력 저장 (v1, v2)", 12, MUTED, KR, "middle")

# ── 범례 ─────────────────────────────────────────────────────────────────
LEG_Y = 368
d.legend(LEG_Y, [
    ("입력·차트", INFO),
    ("클라이언트 렌더 (핵심)", ACC),
    ("앱 리소스", OK),
    ("릴리스 이력", WARN),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "01-01.helm-mental-model.svg")
d.save(out_path)
print("ok gen-01-01.helm-mental-model")
