# 타입 스펙: type-data-flow
# 1~2절 비밀값 평문 이중 노출 경로와 existingSecret 참조 분리 경로 대조
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 452

d = D(W, H, "HELM · SECRET EXPOSURE VS EXTERNAL REFERENCE",
      "Helm 비밀값 이중 노출 경로와 참조 분리 구조",
      "상단은 values.yaml 에 평문 dbPass 를 넣어 Git 저장소와 etcd 의 sh.helm.release.v1.* Secret 두 곳에 노출되는 경로, 하단은 existingSecret 이름만 차트에 두고 ESO·Vault 가 클러스터 Secret 을 직접 동기화하는 분리 경로",
      lead="상단 평문 경로는 Git 과 etcd 릴리스 Secret 두 곳에 노출 · 하단 분리 경로는 차트에 이름만 두고 외부에서 Secret 주입")

# ── 상단 레인: 평문 전달 경로 (이중 노출) ───────────────────────────
Y1, BH = 112, 108
d.t(24, Y1 - 10, "평문 경로 (이중 노출)", 13, BAD, KR, "start", 600)

# 상자 4개 (x stride: 24, 256, 488, 720, 폭 200, 간격 32)
X = [24, 256, 488, 720]
BW = 200

d.tone(X[0], Y1, BW, BH, WARN, 6, "14", 1.2)
d.t(X[0] + 16, Y1 + 28, "values.yaml", 13, WARN, MONO, "start", 600)
d.t(X[0] + 16, Y1 + 56, "dbPass: dummy-demo-val", 11, INK, MONO, "start")
d.t(X[0] + 16, Y1 + 86, "평문 입력", 13, MUTED, KR, "start")

d.tone(X[1], Y1, BW, BH, BAD, 6, "14", 1.2)
d.t(X[1] + 16, Y1 + 28, "Git 저장소", 14, BAD, KR, "start", 600)
d.t(X[1] + 16, Y1 + 56, "커밋 잔존", 13, INK, KR, "start")
d.t(X[1] + 16, Y1 + 86, "노출 1", 13, BAD, KR, "start")

d.box(X[2], Y1, BW, BH, PAPER2, RULE, 1.0, 6)
d.t(X[2] + 16, Y1 + 28, "helm install", 13, INK, MONO, "start", 600)
d.t(X[2] + 16, Y1 + 56, "values + manifest", 12, MUTED, MONO, "start")
d.t(X[2] + 16, Y1 + 86, "gzip + 2x base64", 12, MUTED, MONO, "start")

d.tone(X[3], Y1, BW + 16, BH, ACC, 6, "14", 1.4)
d.t(X[3] + 16, Y1 + 28, "sh.helm.release.v1.*", 12, ACC, MONO, "start", 600)
d.t(X[3] + 16, Y1 + 56, "config · DB_PASS 평문", 13, INK, KR, "start", 600)
d.t(X[3] + 16, Y1 + 86, "etcd 노출 2", 13, ACC, KR, "start")

CY1 = Y1 + BH // 2
d.arrow([(X[0] + BW + 4, CY1), (X[1] - 4, CY1)], BAD, "bad", 1.4)
d.arrow([(X[1] + BW + 4, CY1), (X[2] - 4, CY1)], WARN, "warn", 1.4)
d.arrow([(X[2] + BW + 4, CY1), (X[3] - 4, CY1)], ACC, "acc", 1.4)

# ── 하단 레인: 참조 분리 경로 (existingSecret + ESO/Vault) ──────────
Y2 = 272
d.t(24, Y2 - 10, "참조 분리 (권장)", 13, OK, KR, "start", 600)

d.tone(X[0], Y2, BW, BH, OK, 6, "14", 1.2)
d.t(X[0] + 16, Y2 + 28, "values.yaml", 13, OK, MONO, "start", 600)
d.t(X[0] + 16, Y2 + 56, "existingSecret: demo-db", 11, INK, MONO, "start")
d.t(X[0] + 16, Y2 + 86, "이름만 커밋", 13, MUTED, KR, "start")

d.box(X[1], Y2, BW, BH, PAPER2, RULE, 1.0, 6)
d.t(X[1] + 16, Y2 + 28, "Helm 릴리스", 14, INK, KR, "start", 600)
d.t(X[1] + 16, Y2 + 56, "envFrom.secretRef", 12, INFO, MONO, "start")
d.t(X[1] + 16, Y2 + 86, "값 미포함", 13, MUTED, KR, "start")

d.tone(X[2], Y2, BW, BH, OK, 6, "14", 1.2)
d.t(X[2] + 16, Y2 + 28, "K8s Secret · Pod", 13, OK, KR, "start", 600)
d.t(X[2] + 16, Y2 + 56, "demo-db 마운트", 13, INK, KR, "start")
d.t(X[2] + 16, Y2 + 86, "런타임 마운트", 13, MUTED, KR, "start")

d.tone(X[3], Y2, BW + 16, BH, INFO, 6, "14", 1.2)
d.t(X[3] + 16, Y2 + 28, "ESO · Vault", 13, INFO, MONO, "start", 600)
d.t(X[3] + 16, Y2 + 56, "외부 동기화", 13, INK, KR, "start")
d.t(X[3] + 16, Y2 + 86, "Secret 생성", 13, MUTED, KR, "start")

CY2 = Y2 + BH // 2
d.arrow([(X[0] + BW + 4, CY2), (X[1] - 4, CY2)], OK, "ok", 1.4)
d.arrow([(X[1] + BW + 4, CY2), (X[2] - 4, CY2)], OK, "ok", 1.4)
d.arrow([(X[3] - 4, CY2), (X[2] + BW + 4, CY2)], INFO, "info", 1.4)

# ── 범례 ────────────────────────────────────────────────────────────
d.legend(404, [
    ("평문 입력", WARN),
    ("Git 노출", BAD),
    ("etcd 릴리스 노출", ACC),
    ("참조 분리", OK),
    ("외부 동기화", INFO),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "04-02.secret-exposure.svg")
d.save(out_path)
print("ok gen-04-02.secret-exposure")
