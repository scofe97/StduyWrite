# 타입 스펙: type-swimlane
# 7절 직접 고친 값과 upgrade 충돌 — 도구 조합별 병렬 레인 비교 흐름
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, BAD, WARN, PAPER, PAPER2, KR, MONO

W, H = 920, 500

d = D(W, H, "HELM · SSA CONFLICT COMPARISON",
      "Helm 3·4 도구 조합별 replicas 충돌 비교",
      "kubectl scale --replicas=3 뒤 Helm 3 CSA 와 Helm 4 SSA 조합별 적용 방식과 replicas 변화",
      lead="수동 scale(replicas=3) 뒤 설치·upgrade 도구 조합별 처리 방식과 최종 replicas 값 변화")

# ── 열 머리글 (4의 배수 좌표) ───────────────────────────
C0_X, C0_W = 16, 168     # 레인 라벨
C1_X, C1_W = 200, 164    # 수동 변경
C2_X, C2_W = 408, 204    # upgrade 적용 방식
C3_X, C3_W = 656, 244    # 최종 결과

d.t(C0_X + 8, 108, "설치 → upgrade 도구", 12, MUTED, KR, "start", 600)
d.t(C1_X + C1_W // 2, 108, "수동 변경 (라이브)", 12, MUTED, KR, "middle", 600)
d.t(C2_X + C2_W // 2, 108, "upgrade 적용 방식", 12, MUTED, KR, "middle", 600)
d.t(C3_X + C3_W // 2, 108, "최종 replicas · 결과", 12, MUTED, KR, "middle", 600)
d.line(16, 116, 900, 116, RULE, 1.0)

# ── 4개 수평 병렬 레인 ──────────────────────────────────
LANES = [
    {
        "lane_title": "Helm 3 → Helm 3",
        "lane_sub": "hl-rel-h3 · CSA",
        "scale_sub": "replicas: 2 → 3",
        "mech_title": "CSA 3-way 병합",
        "mech_sub": "이전·라이브·새 비교",
        "mech_sub_fam": KR,
        "res_title": "차트 값 덮어씀",
        "res_title_fam": KR,
        "res_sub": "replicas: 3 → 2",
        "a1_col": OK, "a1_mk": "ok",
        "a2_col": OK, "a2_mk": "ok",
        "focal": False,
        "res_col": OK,
    },
    {
        "lane_title": "Helm 3 → Helm 4",
        "lane_sub": "auto · hl-rel-h3",
        "scale_sub": "replicas: 2 → 3",
        "mech_title": "직전 CSA 계승",
        "mech_sub": "--server-side=auto",
        "mech_sub_fam": MONO,
        "res_title": "차트 값 덮어씀",
        "res_title_fam": KR,
        "res_sub": "replicas: 3 → 2",
        "a1_col": OK, "a1_mk": "ok",
        "a2_col": OK, "a2_mk": "ok",
        "focal": False,
        "res_col": OK,
    },
    {
        "lane_title": "Helm 4 → Helm 4",
        "lane_sub": "기본값 · hl-rel-app",
        "scale_sub": "replicas: 1 → 3",
        "mech_title": "SSA 소유권 검사",
        "mech_sub": "manager: kubectl",
        "mech_sub_fam": MONO,
        "res_title": "UPGRADE FAILED",
        "res_title_fam": MONO,
        "res_sub": "conflict: .spec.replicas",
        "a1_col": ACC, "a1_mk": "acc",
        "a2_col": BAD, "a2_mk": "bad",
        "focal": True,
        "res_col": BAD,
    },
    {
        "lane_title": "Helm 4 → Helm 4",
        "lane_sub": "--force-conflicts",
        "scale_sub": "replicas: 1 → 3",
        "mech_title": "SSA 강제 탈환",
        "mech_sub": "--force-conflicts",
        "mech_sub_fam": MONO,
        "res_title": "차트 값 덮어씀",
        "res_title_fam": KR,
        "res_sub": "replicas: 3 → 1",
        "a1_col": WARN, "a1_mk": "warn",
        "a2_col": WARN, "a2_mk": "warn",
        "focal": False,
        "res_col": WARN,
    },
]

Y0 = 124
STRIDE = 80
BOX_H = 56

for idx, lane in enumerate(LANES):
    ly = Y0 + idx * STRIDE
    by = ly + 8
    cy = by + BOX_H // 2

    if idx > 0:
        d.line(16, ly - 4, 900, ly - 4, RULE, 0.8)

    # 레인 헤더
    d.t(C0_X + 8, cy - 4, lane["lane_title"], 12, ACC if lane["focal"] else INK, MONO, "start", 600)
    d.t(C0_X + 8, cy + 16, lane["lane_sub"], 12, MUTED, KR if any('가' <= ch <= '힣' for ch in lane["lane_sub"]) else MONO, "start")

    # 단계 1: kubectl scale
    d.box(C1_X, by, C1_W, BOX_H, PAPER2, RULE, 1.0, 6)
    d.t(C1_X + C1_W // 2, by + 22, "kubectl scale", 12, INK, MONO, "middle", 600)
    d.t(C1_X + C1_W // 2, by + 42, lane["scale_sub"], 11, MUTED, MONO, "middle")

    # 화살표 1 -> 2
    d.arrow([(C1_X + C1_W, cy), (C2_X - 2, cy)], lane["a1_col"], lane["a1_mk"], 1.4)

    # 단계 2: 적용 방식
    if lane["focal"]:
        d.tone(C2_X, by, C2_W, BOX_H, ACC, 6, "14", 1.4)
        d.t(C2_X + C2_W // 2, by + 22, lane["mech_title"], 13, ACC, KR, "middle", 600)
        d.t(C2_X + C2_W // 2, by + 42, lane["mech_sub"], 11, INK, lane["mech_sub_fam"], "middle")
    else:
        d.box(C2_X, by, C2_W, BOX_H, PAPER2, RULE, 1.0, 6)
        d.t(C2_X + C2_W // 2, by + 22, lane["mech_title"], 13, INK, KR, "middle", 600)
        d.t(C2_X + C2_W // 2, by + 42, lane["mech_sub"], 12 if lane["mech_sub_fam"] == KR else 11, MUTED, lane["mech_sub_fam"], "middle")

    # 화살표 2 -> 3
    d.arrow([(C2_X + C2_W, cy), (C3_X - 2, cy)], lane["a2_col"], lane["a2_mk"], 1.4)

    # 단계 3: 결과
    rc = lane["res_col"]
    d.tone(C3_X, by, C3_W, BOX_H, rc, 6, "14", 1.2)
    d.t(C3_X + C3_W // 2, by + 22, lane["res_title"], 13 if lane["res_title_fam"] == KR else 12, rc, lane["res_title_fam"], "middle", 600)
    d.t(C3_X + C3_W // 2, by + 42, lane["res_sub"], 11, rc if rc == BAD else INK, MONO, "middle", 600)

# ── 범례 ────────────────────────────────────────────────
LEG_Y = 452
d.legend(LEG_Y, [
    ("덮어씀 (CSA)", OK),
    ("SSA 소유권 검사", ACC),
    ("충돌 오류", BAD),
    ("강제 덮어쓰기", WARN),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "01-01.Helm 릴리스 운영.ssa-conflict.svg")
d.save(out_path)
print("ok gen-01-01.Helm 릴리스 운영.ssa-conflict")
