# 타입 스펙: type-flowchart
# 3·4절 릴리스 Secret 장애 2갈래 (폐기 API 복구 vs 1MiB 초과 대응)
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 920, 556

d = D(W, H, "HELM · RELEASE SECRET RECOVERY",
      "릴리스 Secret 장애 2갈래 진단·복구 흐름",
      "sh.helm.release.v1.* Secret 장애를 폐기 API 오류(helm-mapkubeapis 치환 복구)와 1MiB 크기 초과(차트 분할·이력 축소·HELM_DRIVER=sql) 두 갈래로 분기해 대응하는 흐름",
      lead="sh.helm.release.v1.<release>.v<rev> 장애 분기 (공식 문서·저장소 근거)")

# ── 시작: 릴리스 Secret 장애 ─────────────────────────────────────────────
Y0 = 104
d.tone(252, Y0, 416, 52, BAD, 6, "14", 1.3)
d.t(460, Y0 + 22, "helm upgrade 실패 · 릴리스 Secret 장애", 13, BAD, KR, "middle", 600)
d.t(460, Y0 + 41, "sh.helm.release.v1.<release>.v<rev>", 12, INK, MONO, "middle")

# 좌우 2갈래 분기선
Y_SPLIT = 180
L_X = 224
R_X = 684

d.line(460, Y0 + 52, 460, Y_SPLIT, MUTED, 1.3)
d.line(L_X, Y_SPLIT, R_X, Y_SPLIT, MUTED, 1.3)
d.arrow([(L_X, Y_SPLIT), (L_X, 212)], WARN, "warn", 1.3)
d.arrow([(R_X, Y_SPLIT), (R_X, 212)], INFO, "info", 1.3)

# ── 좌측 갈래: 폐기 API 잔존 ─────────────────────────────────────────────
# Step L1: 오류 원인
d.tone(20, 216, 408, 56, WARN, 6, "12", 1.2)
d.t(224, 239, "갈래 1 · 폐기 K8s API 잔존", 13, WARN, KR, "middle", 600)
d.t(224, 259, "no matches for kind (Ingress v1beta1 등)", 12, MUTED, MONO, "middle")

# Arrow L1 -> L2
d.arrow([(L_X, 272), (L_X, 304)], ACC, "acc", 1.3)
d.t(L_X + 12, 292, "Secret 백업 + --dry-run", 12, ACC, MONO, "start")

# Step L2: helm-mapkubeapis (Focal)
d.tone(20, 308, 408, 68, ACC, 6, "16", 1.5)
d.t(224, 332, "helm mapkubeapis 실행", 13, ACC, MONO, "middle", 600)
d.t(224, 352, "릴리스 메타의 폐기 API → 현행 API 치환", 12, INK, KR, "middle")
d.t(224, 368, "새 리비전 기록 (워크로드 무중단)", 12, MUTED, KR, "middle")

# Arrow L2 -> L3
d.arrow([(L_X, 376), (L_X, 412)], OK, "ok", 1.3)

# Step L3: 복구 완료
d.tone(20, 416, 408, 52, OK, 6, "12", 1.2)
d.t(224, 439, "차트 API 갱신 후 helm upgrade 재개", 13, OK, KR, "middle", 600)
d.t(224, 457, "기존 릴리스 이력 유지", 12, MUTED, KR, "middle")

# ── 우측 갈래: 1MiB 초과 ─────────────────────────────────────────────────
# Step R1: 오류 원인
d.tone(480, 216, 408, 56, INFO, 6, "12", 1.2)
d.t(684, 239, "갈래 2 · Secret 1MiB 한계 초과", 13, INFO, KR, "middle", 600)
d.t(684, 259, "Request entity too large (> 1MiB)", 12, MUTED, MONO, "middle")

# Arrow R1 -> R2
d.arrow([(R_X, 272), (R_X, 304)], INFO, "info", 1.3)
d.t(R_X + 12, 292, "구조 축소 우선", 12, INFO, KR, "start")

# Step R2: 1차 구조 대응
d.tone(480, 308, 408, 68, OK, 6, "12", 1.2)
d.t(684, 332, "차트 분할 · 외부 Config 분리", 13, OK, KR, "middle", 600)
d.t(684, 352, "대형 ConfigMap·CRD·불필요 파일 제거", 12, INK, KR, "middle")
d.t(684, 368, "etcd 압박 시 --history-max 축소 병행", 12, MUTED, MONO, "middle")

# Arrow R2 -> R3
d.arrow([(R_X, 376), (R_X, 412)], WARN, "warn", 1.3)
d.t(R_X + 12, 398, "분할 불가 시", 12, WARN, KR, "start")

# Step R3: SQL 드라이버 전환
d.tone(480, 416, 408, 52, WARN, 6, "12", 1.2)
d.t(684, 439, "HELM_DRIVER=sql 전환 (PostgreSQL)", 13, WARN, MONO, "middle", 600)
d.t(684, 457, "1MiB 해소 · 외부 DB 운영 부담 트레이드오프", 12, MUTED, KR, "middle")

# ── 범례 ────────────────────────────────────────────────────────────────
LEG_Y = 500
d.legend(LEG_Y, [
    ("Secret 장애", BAD),
    ("API 치환 (핵심)", ACC),
    ("정상 복구·구조 축소", OK),
    ("주의·트레이드오프", WARN),
    ("용량 한계", INFO),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "04-03.release-recovery.svg")
d.save(out_path)
print("ok gen-04-03.release-recovery")
