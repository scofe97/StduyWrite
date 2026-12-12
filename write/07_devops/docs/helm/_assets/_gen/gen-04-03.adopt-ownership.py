# 타입 스펙: type-flowchart
# 1절 기존 kubectl 리소스 무중단 Helm 편입 흐름 (수동 3개 메타데이터 vs --take-ownership)
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 920, 540

d = D(W, H, "HELM · RESOURCE ADOPTION FLOW",
      "기존 kubectl 리소스 무중단 Helm 편입 흐름",
      "kubectl 로 생성된 리소스에 helm install 실행 시 소유권 충돌이 발생하고, 수동 메타데이터 3개 부여 또는 --take-ownership 으로 Pod 재기동 없이 릴리스에 편입되는 흐름",
      lead="demo-cfg · demo-app 실측 기준 (Helm v4.1.4 + K8s v1.36.5)")

# ── 상단: 기존 리소스 -> helm install -> 소유권 충돌 ─────────────────────
Y_TOP = 104
B_H = 60

# Box 1: kubectl 리소스
d.tone(16, Y_TOP, 240, B_H, INFO, 6, "12", 1.1)
d.t(136, Y_TOP + 24, "kubectl apply 기존 리소스", 13, INFO, KR, "middle", 600)
d.t(136, Y_TOP + 44, "demo-cfg · demo-app (Running)", 12, MUTED, MONO, "middle")

# Arrow 1 -> 2
d.arrow([(256, Y_TOP + 30), (324, Y_TOP + 30)], MUTED, "ar", 1.4)
d.t(290, Y_TOP + 20, "install", 11, MUTED, MONO, "middle")

# Box 2: 소유권 충돌
d.tone(328, Y_TOP, 264, B_H, BAD, 6, "14", 1.3)
d.t(460, Y_TOP + 24, "소유권 메타데이터 충돌", 13, BAD, KR, "middle", 600)
d.t(460, Y_TOP + 44, "invalid ownership metadata", 12, INK, MONO, "middle")

# Arrow 2 -> 분기선
d.arrow([(592, Y_TOP + 30), (656, Y_TOP + 30)], MUTED, "ar", 1.4)

# Box 3: Helm 버전 확인 (분기점)
d.box(660, Y_TOP, 212, B_H, PAPER2, RULE, 1.1, 6)
d.t(766, Y_TOP + 24, "편입 방식 선택", 13, INK, KR, "middle", 600)
d.t(766, Y_TOP + 44, "수동 메타 vs 3.17+/4 플래그", 12, MUTED, KR, "middle")

# ── 중단: 두 갈래 편입 경로 ──────────────────────────────────────────────
Y_MID = 232
M_H = 104

# 수직 분기 화살표 (좌: 수동, 우: --take-ownership — 각 박스 중앙으로 직각 진입)
Y_ELBOW = Y_TOP + B_H + 28
d.arrow([(460, Y_TOP + B_H), (460, Y_ELBOW), (238, Y_ELBOW), (238, Y_MID - 4)], WARN, "warn", 1.3)
d.t(348, Y_ELBOW - 8, "전 버전 호환", 12, WARN, KR, "middle")

d.arrow([(766, Y_TOP + B_H), (766, Y_ELBOW), (680, Y_ELBOW), (680, Y_MID - 4)], ACC, "acc", 1.4)
d.t(752, Y_ELBOW - 8, "Helm 3.17+ / 4", 12, ACC, MONO, "end", 600)

# 경로 A: 수동 3개 메타데이터 부여
d.tone(16, Y_MID, 444, M_H, WARN, 6, "12", 1.2)
d.t(32, Y_MID + 26, "경로 A · 수동 메타데이터 3개 부여", 13, WARN, KR, "start", 600)
d.t(32, Y_MID + 50, "label: app.kubernetes.io/managed-by=Helm", 12, INK, MONO, "start")
d.t(32, Y_MID + 70, "annot: meta.helm.sh/release-name=demo-rel", 12, MUTED, MONO, "start")
d.t(32, Y_MID + 90, "annot: meta.helm.sh/release-namespace=hl-adopt-lab", 12, MUTED, MONO, "start")

# 경로 B: --take-ownership (Focal)
d.tone(488, Y_MID, 384, M_H, ACC, 6, "16", 1.5)
d.t(504, Y_MID + 26, "경로 B · --take-ownership 자동 편입", 13, ACC, KR, "start", 600)
d.t(504, Y_MID + 50, "helm upgrade --install --take-ownership", 12, INK, MONO, "start")
d.t(504, Y_MID + 70, "값 불일치(Helm 4 SSA) → --force-conflicts 병행", 12, INK, KR, "start")
d.t(504, Y_MID + 90, "3개 라벨·주석 자동 기록", 12, MUTED, KR, "start")

# ── 하단: 합류 -> 무중단 편입 완료 ───────────────────────────────────────
Y_BOT = 396
BOT_H = 64

# 합류 화살표 (직각 경로)
d.arrow([(238, Y_MID + M_H), (238, Y_BOT - 4)], OK, "ok", 1.3)
d.t(252, Y_MID + M_H + 32, "helm install", 12, OK, MONO, "start")

d.arrow([(680, Y_MID + M_H), (680, Y_BOT - 4)], OK, "ok", 1.3)
d.t(694, Y_MID + M_H + 32, "릴리스 등록", 12, OK, KR, "start")

# 완료 박스
d.tone(16, Y_BOT, 856, BOT_H, OK, 6, "14", 1.3)
d.t(444, Y_BOT + 26, "무중단 편입 완료 · sh.helm.release.v1.<release>.v1 생성", 13, OK, KR, "middle", 600)
d.t(444, Y_BOT + 48, "Pod UID 유지 (재기동 없음) · STATUS: deployed · REVISION: 1", 12, INK, MONO, "middle")

# ── 범례 ────────────────────────────────────────────────────────────────
LEG_Y = 488
d.legend(LEG_Y, [
    ("기존 리소스", INFO),
    ("소유권 충돌", BAD),
    ("수동 부여", WARN),
    ("자동 편입 (1회성)", ACC),
    ("무중단 완료", OK),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "04-03.adopt-ownership.svg")
d.save(out_path)
print("ok gen-04-03.adopt-ownership")
