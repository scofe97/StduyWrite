# 타입 스펙: type-state
# 4절 CRD 스키마 버전 전환 4단계 상태 전이와 storedVersions 변화
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 920, 440

d = D(W, H, "HELM · CRD STORAGE VERSION TRANSITION",
      "CRD 스키마 버전 전환 4단계 상태 흐름",
      "widgets.demo.example.io 를 v1alpha1 에서 v1 으로 무중단 전환할 때 served, storage, status.storedVersions 값의 단계별 상태 전이",
      lead="v1alpha1 → v1 무중단 전환 · storage 전환 후 기존 CR 재저장과 status.storedVersions 정리가 핵심")

BOX_W = 340
BOX_H = 100
X_LEFT = 56
X_RIGHT = 548
Y_TOP = 104
Y_BOT = 264

# ── 시작 점 → 상태 1 ────────────────────────────────────────────────────
SY = Y_TOP + BOX_H // 2
d.o.append(f'<circle cx="20" cy="{SY}" r="6" fill="{INK}"/>')
d.arrow([(26, SY), (X_LEFT - 4, SY)], MUTED, "ar", 1.3)

# 상태 1: v1alpha1 단독
d.tone(X_LEFT, Y_TOP, BOX_W, BOX_H, INFO, 8, "12", 1.1)
d.t(X_LEFT + 16, Y_TOP + 26, "1. v1alpha1 단독 운영", 14, INFO, KR, "start", 600)
d.t(X_LEFT + 16, Y_TOP + 52, "served: v1alpha1 · storage: v1alpha1", 12, INK, MONO, "start")
d.t(X_LEFT + 16, Y_TOP + 78, 'storedVersions: ["v1alpha1"]', 12, MUTED, MONO, "start")

# 전이 1 → 2
d.arrow([(X_LEFT + BOX_W, SY), (X_RIGHT - 4, SY)], INFO, "info", 1.4)
MX = (X_LEFT + BOX_W + X_RIGHT) // 2
d.t(MX, SY - 12, "v1 스키마 추가", 12, INFO, KR, "middle", 600)
d.t(MX, SY + 20, "apply --server-side", 11, MUTED, MONO, "middle")

# 상태 2: v1 served 병행
d.tone(X_RIGHT, Y_TOP, BOX_W, BOX_H, INFO, 8, "12", 1.1)
d.t(X_RIGHT + 16, Y_TOP + 26, "2. v1 served 병행", 14, INFO, KR, "start", 600)
d.t(X_RIGHT + 16, Y_TOP + 52, "served: v1alpha1, v1 · storage: v1alpha1", 12, INK, MONO, "start")
d.t(X_RIGHT + 16, Y_TOP + 78, 'storedVersions: ["v1alpha1"]', 12, MUTED, MONO, "start")

# 전이 2 → 3 (우측 세로 하강)
RX_MID = X_RIGHT + BOX_W // 2
d.arrow([(RX_MID, Y_TOP + BOX_H), (RX_MID, Y_BOT - 4)], ACC, "acc", 1.5)
d.t(RX_MID + 16, (Y_TOP + BOX_H + Y_BOT) // 2 - 4, "v1 storage: true 전환", 12, ACC, KR, "start", 600)
d.t(RX_MID + 16, (Y_TOP + BOX_H + Y_BOT) // 2 + 14, "v1alpha1 storage: false", 11, MUTED, MONO, "start")

# 상태 3: v1 storage 전환 + CR 재저장 (Focal)
d.tone(X_RIGHT, Y_BOT, BOX_W, BOX_H, ACC, 8, "16", 1.6)
d.t(X_RIGHT + 16, Y_BOT + 26, "3. v1 storage 전환 · CR 재저장", 14, ACC, KR, "start", 600)
d.t(X_RIGHT + 16, Y_BOT + 52, "served: v1alpha1, v1 · storage: v1", 12, INK, MONO, "start")
d.t(X_RIGHT + 16, Y_BOT + 78, 'storedVersions: ["v1alpha1","v1"]', 12, INK, MONO, "start")

# 전이 3 → 4 (하단 좌측 이동)
BY = Y_BOT + BOX_H // 2
d.arrow([(X_RIGHT, BY), (X_LEFT + BOX_W + 4, BY)], OK, "ok", 1.5)
d.t(MX, BY - 12, "CR replace + patch", 11, OK, MONO, "middle", 600)
d.t(MX, BY + 20, "v1alpha1 제거", 12, MUTED, KR, "middle")

# 상태 4: v1 단독 운영 (완료)
d.tone(X_LEFT, Y_BOT, BOX_W, BOX_H, OK, 8, "12", 1.2)
d.t(X_LEFT + 16, Y_BOT + 26, "4. v1 단독 운영 (전환 완료)", 14, OK, KR, "start", 600)
d.t(X_LEFT + 16, Y_BOT + 52, "served: v1 · storage: v1", 12, INK, MONO, "start")
d.t(X_LEFT + 16, Y_BOT + 78, 'storedVersions: ["v1"]', 12, MUTED, MONO, "start")

# 상태 4 → 종료 점
d.arrow([(X_LEFT, BY), (32, BY)], OK, "ok", 1.3)
d.o.append(f'<circle cx="20" cy="{BY}" r="8" fill="none" stroke="{OK}" stroke-width="1.4"/>')
d.o.append(f'<circle cx="20" cy="{BY}" r="4.5" fill="{OK}"/>')

# ── 범례 ────────────────────────────────────────────────────────────────
LEG_Y = 392
d.legend(LEG_Y, [
    ("운영·병행 상태", INFO),
    ("storage 전환·CR 재저장 (핵심)", ACC),
    ("마이그레이션 완료", OK),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "04-01.crd-storage-upgrade.svg")
d.save(out_path)
print("ok gen-04-01.crd-storage-upgrade")
