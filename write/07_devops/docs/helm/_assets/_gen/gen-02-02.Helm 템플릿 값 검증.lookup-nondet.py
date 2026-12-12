# 타입 스펙: type-flowchart
# 4절 lookup 과 비결정적 함수 — 라이브 upgrade 와 template·Argo CD 의 값 분기 및 매 실행 변경 흐름
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, PAPER, PAPER2, KR, MONO

W, H = 960, 448

d = D(W, H, "HELM · LOOKUP & NON-DETERMINISTIC FUNCTIONS",
      "lookup 조회 분기와 비결정적 함수의 GitOps diff 흐름",
      "helm upgrade 에서는 lookup 이 기존 Secret 의 data.token 을 보존하고, helm template 과 Argo CD 에서는 빈 맵 {} 을 돌려주어 randAlphaNum 이 매 실행 다른 값을 만들어 무한 OutOfSync 를 일으키는 흐름",
      lead="helm upgrade 는 lookup 으로 기존 Secret 유지 · helm template·Argo CD 는 {} 반환 후 randAlphaNum 이 매번 새 값 생성")


def col_header(x, y, w, label):
    d.box(x, y, w, 28, PAPER2, RULE, 0.9, 4)
    d.t(x + w // 2, y + 19, label, 13, MUTED, KR, "middle", 600)


# ── 열 헤더 ─────────────────────────────────────────────────────────
C1_X, C1_W = 24, 232
C2_X, C2_W = 300, 248
C3_X, C3_W = 592, 344
HY = 96

col_header(C1_X, HY, C1_W, "실행 환경")
col_header(C2_X, HY, C2_W, "templates/secret.yaml 분기")
col_header(C3_X, HY, C3_W, "렌더 결과 · 영향")


# ── 행 1: 라이브 helm upgrade (클러스터 조회 가능) ──────────────────
R1_Y, R1_H = 144, 96

d.box(C1_X, R1_Y, C1_W, R1_H, PAPER2, RULE, 1.0, 6)
d.t(C1_X + 16, R1_Y + 28, "helm upgrade", 12, INK, MONO, "start", 600)
d.t(C1_X + 16, R1_Y + 52, "API 서버 조회 가능", 13, MUTED, KR, "start")
d.t(C1_X + 16, R1_Y + 76, "Secret: demo-auth", 11, MUTED, MONO, "start")

d.tone(C2_X, R1_Y, C2_W, R1_H, OK, 6, "14", 1.2)
d.t(C2_X + 16, R1_Y + 28, "lookup -> existing", 12, OK, MONO, "start", 600)
d.t(C2_X + 16, R1_Y + 52, "if and $existing $existing.data", 10, INK, MONO, "start")
d.t(C2_X + 16, R1_Y + 76, "기존 값 유지 분기", 13, MUTED, KR, "start")

d.tone(C3_X, R1_Y, C3_W, R1_H, OK, 6, "14", 1.2)
d.t(C3_X + 16, R1_Y + 28, "token: existing.data.token", 11, OK, MONO, "start", 600)
d.t(C3_X + 16, R1_Y + 52, "재배포 시 기존 비밀값 보존", 13, INK, KR, "start", 600)
d.t(C3_X + 16, R1_Y + 76, "불필요한 Secret 교체 없음", 13, MUTED, KR, "start")


# ── 행 2: helm template · Argo CD (클러스터 미조회) ─────────────────
R2_Y, R2_H = 268, 108

d.tone(C1_X, R2_Y, C1_W, R2_H, WARN, 6, "14", 1.2)
d.t(C1_X + 16, R2_Y + 28, "helm template · Argo CD", 11, WARN, MONO, "start", 600)
d.t(C1_X + 16, R2_Y + 52, "클러스터 조회 안 함", 13, INK, KR, "start")
d.t(C1_X + 16, R2_Y + 76, "lookup -> {} (v4.1.4)", 11, WARN, MONO, "start", 600)
d.t(C1_X + 16, R2_Y + 96, "else 분기 진입", 13, MUTED, KR, "start")

d.tone(C2_X, R2_Y, C2_W, R2_H, ACC, 6, "14", 1.4)
d.t(C2_X + 16, R2_Y + 28, "randAlphaNum 16 · now", 12, ACC, MONO, "start", 600)
d.t(C2_X + 16, R2_Y + 52, "#1: N2VCd2hCSVVESTRvdWpyZQ==", 10, INK, MONO, "start")
d.t(C2_X + 16, R2_Y + 72, "#2: M0VMc2NjVkpaRFJLdldkMg==", 10, INK, MONO, "start")
d.t(C2_X + 16, R2_Y + 96, "매 실행마다 다른 값 생성", 13, MUTED, KR, "start")

d.tone(C3_X, R2_Y, C3_W, R2_H, BAD, 6, "14", 1.2)
d.t(C3_X + 16, R2_Y + 28, "GitOps 무한 OutOfSync", 13, BAD, KR, "start", 600)
d.t(C3_X + 16, R2_Y + 52, "매 sync 마다 Secret diff 발생", 13, INK, KR, "start", 600)
d.t(C3_X + 16, R2_Y + 76, "재배포 시 파드 재기동 유발", 13, MUTED, KR, "start")
d.t(C3_X + 16, R2_Y + 96, "ESO · Sealed Secrets 로 분리", 13, MUTED, KR, "start")


# ── 화살표 (직각 경로) ──────────────────────────────────────────────
d.arrow([(C1_X + C1_W + 4, R1_Y + R1_H // 2), (C2_X - 4, R1_Y + R1_H // 2)], OK, "ok", 1.4)
d.arrow([(C2_X + C2_W + 4, R1_Y + R1_H // 2), (C3_X - 4, R1_Y + R1_H // 2)], OK, "ok", 1.4)

d.arrow([(C1_X + C1_W + 4, R2_Y + R2_H // 2), (C2_X - 4, R2_Y + R2_H // 2)], WARN, "warn", 1.4, dash="5 4")
d.arrow([(C2_X + C2_W + 4, R2_Y + R2_H // 2), (C3_X - 4, R2_Y + R2_H // 2)], BAD, "bad", 1.4)


# ── 범례 ────────────────────────────────────────────────────────────
d.legend(396, [
    ("기존 값 보존", OK),
    ("클러스터 미조회", WARN),
    ("비결정적 생성", ACC),
    ("무한 diff 발생", BAD),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "02-02.Helm 템플릿 값 검증.lookup-nondet.svg")
d.save(out_path)
print("ok gen-02-02.Helm 템플릿 값 검증.lookup-nondet")
