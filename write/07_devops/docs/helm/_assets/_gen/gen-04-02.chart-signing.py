# 타입 스펙: type-flowchart
# 3절 차트 서명(GPG Provenance · OCI Cosign)과 배포 전 무결성 검증 분기
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 444

d = D(W, H, "HELM · CHART PROVENANCE & OCI SIGNING FLOW",
      "차트 서명과 배포 전 무결성 검증 분기",
      "GPG helm package --sign(.tgz + .tgz.prov) 또는 OCI Cosign 서명으로 차트를 저장소에 올리고, 배포 전 helm verify 와 cosign verify 가 서명과 SHA256 다이제스트를 대조해 일치하면 배포 허용, 1바이트라도 변조되면 차단하는 흐름",
      lead="GPG Provenance(.tgz.prov) 와 OCI Cosign 서명 → 저장소 → 배포 전 검증에서 서명·SHA256 일치 시 허용, 변조 시 차단")

# ── 열 1: 서명 경로 2종 (좌측 상·하) ────────────────────────────────
C1_X, C1_W = 24, 212
B1_Y, B1_H = 104, 112
B2_Y, B2_H = 244, 112

d.tone(C1_X, B1_Y, C1_W, B1_H, INFO, 6, "14", 1.2)
d.t(C1_X + 16, B1_Y + 30, "GPG Provenance", 13, INFO, MONO, "start", 600)
d.t(C1_X + 16, B1_Y + 58, "helm package --sign", 11, INK, MONO, "start")
d.t(C1_X + 16, B1_Y + 86, ".tgz + .tgz.prov", 12, MUTED, MONO, "start")

d.tone(C1_X, B2_Y, C1_W, B2_H, INFO, 6, "14", 1.2)
d.t(C1_X + 16, B2_Y + 30, "OCI · Cosign", 13, INFO, MONO, "start", 600)
d.t(C1_X + 16, B2_Y + 58, "cosign sign @sha256", 11, INK, MONO, "start")
d.t(C1_X + 16, B2_Y + 86, "다이제스트 고정", 13, MUTED, KR, "start")

# ── 열 2: 저장소 · 레지스트리 ───────────────────────────────────────
C2_X, C2_W = 276, 172
M_Y, M_H = 168, 124

d.box(C2_X, M_Y, C2_W, M_H, PAPER2, RULE, 1.0, 6)
d.t(C2_X + C2_W // 2, M_Y + 36, "차트 저장소", 14, INK, KR, "middle", 600)
d.t(C2_X + C2_W // 2, M_Y + 64, "HTTP · OCI", 12, MUTED, MONO, "middle")
d.t(C2_X + C2_W // 2, M_Y + 96, "아카이브 + 서명 보관", 13, MUTED, KR, "middle")

# ── 열 3: 검증 관문 (focal ACC) ─────────────────────────────────────
C3_X, C3_W = 488, 200
d.tone(C3_X, M_Y, C3_W, M_H, ACC, 6, "14", 1.4)
d.t(C3_X + C3_W // 2, M_Y + 34, "배포 전 검증 관문", 14, ACC, KR, "middle", 600)
d.t(C3_X + C3_W // 2, M_Y + 62, "helm verify · cosign", 11, INK, MONO, "middle")
d.t(C3_X + C3_W // 2, M_Y + 92, "공개키 + SHA256 대조", 13, INK, KR, "middle")

# ── 열 4: 분기 결과 (상단 허용 OK / 하단 차단 BAD) ──────────────────
C4_X, C4_W = 736, 200

d.tone(C4_X, B1_Y, C4_W, B1_H, OK, 6, "14", 1.2)
d.t(C4_X + 16, B1_Y + 30, "배포 허용", 14, OK, KR, "start", 600)
d.t(C4_X + 16, B1_Y + 58, "sha256:a2c1... 일치", 11, INK, MONO, "start")
d.t(C4_X + 16, B1_Y + 86, "helm install 진행", 13, MUTED, KR, "start")

d.tone(C4_X, B2_Y, C4_W, B2_H, BAD, 6, "14", 1.2)
d.t(C4_X + 16, B2_Y + 30, "배포 차단 (exit 1)", 14, BAD, KR, "start", 600)
d.t(C4_X + 16, B2_Y + 58, "+1B 변조 · 불일치", 13, INK, KR, "start")
d.t(C4_X + 16, B2_Y + 86, "클러스터 반입 거부", 13, MUTED, KR, "start")

# ── 직각 화살표 ─────────────────────────────────────────────────────
# 열1 → 열2 (꺾임선)
d.arrow([(C1_X + C1_W + 4, B1_Y + B1_H // 2), (256, B1_Y + B1_H // 2), (256, M_Y + 40), (C2_X - 4, M_Y + 40)], INFO, "info", 1.4)
d.arrow([(C1_X + C1_W + 4, B2_Y + B2_H // 2), (256, B2_Y + B2_H // 2), (256, M_Y + 84), (C2_X - 4, M_Y + 84)], INFO, "info", 1.4)

# 열2 → 열3
d.arrow([(C2_X + C2_W + 4, M_Y + M_H // 2), (C3_X - 4, M_Y + M_H // 2)], ACC, "acc", 1.4)

# 열3 → 열4 분기
d.arrow([(C3_X + C3_W + 4, M_Y + 40), (712, M_Y + 40), (712, B1_Y + B1_H // 2), (C4_X - 4, B1_Y + B1_H // 2)], OK, "ok", 1.4)
d.arrow([(C3_X + C3_W + 4, M_Y + 84), (712, M_Y + 84), (712, B2_Y + B2_H // 2), (C4_X - 4, B2_Y + B2_H // 2)], BAD, "bad", 1.4)

# ── 범례 ────────────────────────────────────────────────────────────
d.legend(396, [
    ("서명 경로", INFO),
    ("검증 관문", ACC),
    ("무결성 통과", OK),
    ("변조 차단", BAD),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "04-02.chart-signing.svg")
d.save(out_path)
print("ok gen-04-02.chart-signing")
