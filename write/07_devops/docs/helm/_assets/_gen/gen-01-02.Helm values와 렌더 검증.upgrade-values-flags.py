# 타입 스펙: type-flowchart
# 6절 업그레이드 Values 유지와 초기화 — 플래그별 분기 경로
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 920, 488

d = D(W, H, "HELM · UPGRADE VALUES FLOW",
      "업그레이드 플래그별 Values 경로",
      "v2 차트 기본값과 rev 2 사용자 값이 helm upgrade 플래그에 따라 유지·초기화되는 분기 흐름",
      lead="같은 입력이 플래그에 따라 네 경로로 분기 · 새 기본값과 이전 값을 모두 남기는 경로 비교")

# 열 좌표 (모두 4의 배수, 화살표 구간 28px 이상)
C1_X, C1_W = 24, 160    # 공통 입력 (v2 기본값 + rev 2 사용자 값)
BUS_X = 200             # 수직 분기 버스
C2_X, C2_W = 228, 224   # 플래그 분기
C3_X, C3_W = 480, 148   # 유지·폐기 판정
C4_X, C4_W = 656, 240   # 최종 렌더 결과

# 열 머리 라벨
HEAD_Y = 96
d.t(C1_X + C1_W // 2, HEAD_Y, "입력 (v2 · rev 2)", 13, SOFT, KR, "middle", 600)
d.t(C2_X + C2_W // 2, HEAD_Y, "플래그 분기", 13, SOFT, KR, "middle", 600)
d.t(C3_X + C3_W // 2, HEAD_Y, "유지 · 폐기", 13, SOFT, KR, "middle", 600)
d.t(C4_X + C4_W // 2, HEAD_Y, "최종 렌더 결과", 13, SOFT, KR, "middle", 600)

# 1열: 공통 입력 박스 2개
IN1_Y, IN1_H = 148, 88
d.box(C1_X, IN1_Y, C1_W, IN1_H, PAPER2, INFO, 1.0, 6)
d.t(C1_X + 10, IN1_Y + 22, "v2 차트 기본값", 13, INFO, KR, "start", 600)
d.t(C1_X + 10, IN1_Y + 42, "newFeature: true", 11, INK, MONO, "start")
d.t(C1_X + 10, IN1_Y + 60, "timeoutSeconds: 30", 11, INK, MONO, "start")
d.t(C1_X + 10, IN1_Y + 76, "replicas: 1 · INFO", 11, MUTED, MONO, "start")

IN2_Y, IN2_H = 264, 72
d.box(C1_X, IN2_Y, C1_W, IN2_H, PAPER2, INFO, 1.0, 6)
d.t(C1_X + 10, IN2_Y + 22, "rev 2 사용자 값", 13, INFO, KR, "start", 600)
d.t(C1_X + 10, IN2_Y + 42, "replicas: 4", 11, INK, MONO, "start")
d.t(C1_X + 10, IN2_Y + 60, "logLevel: WARN", 11, MUTED, MONO, "start")

# 네 가지 분기 행
ROW_Y0 = 112
ROW_H = 68
ROW_GAP = 12
STRIDE = ROW_H + ROW_GAP  # 80

ROWS = [
    {
        "flag": ("플래그 없음 + --set", KR, 13, WARN),
        "sub": ("timeoutSeconds=60", MONO, 11),
        "keep_v2": ("v2 기본: 적용", INFO, 400),
        "keep_old": ("rev 2: 폐기", BAD, 600),
        "res_head": ("rev 8 · 사용자 값 유실", BAD),
        "res_l1": ("timeoutSeconds: 60", INK),
        "res_l2": ("replicas: 1 · INFO", MUTED),
        "focal": False,
    },
    {
        "flag": ("--reuse-values", MONO, 12, WARN),
        "sub": ("이전 값 강제 재사용", KR, 13),
        "keep_v2": ("v2 기본: 폐기", BAD, 600),
        "keep_old": ("rev 2: 보존", OK, 400),
        "res_head": ("rev 3 · 새 기본값 누락", WARN),
        "res_l1": ("replicas: 4 · WARN", INK),
        "res_l2": ("newFeature: false · timeout: -", WARN),
        "focal": False,
    },
    {
        "flag": ("--reset-values", MONO, 12, WARN),
        "sub": ("새 기본값만 적용", KR, 13),
        "keep_v2": ("v2 기본: 적용", INFO, 400),
        "keep_old": ("rev 2: 폐기", BAD, 600),
        "res_head": ("rev 4 · 사용자 값 초기화", WARN),
        "res_l1": ("newFeature: true · timeout: 30", INK),
        "res_l2": ("replicas: 1 · INFO", WARN),
        "focal": False,
    },
    {
        "flag": ("--reset-then-reuse-values", MONO, 11, ACC),
        "sub": ("새 기본값 + 이전 값 합성", KR, 13),
        "keep_v2": ("v2 기본: 적용", INFO, 600),
        "keep_old": ("rev 2: 보존", OK, 600),
        "res_head": ("rev 6 · 둘 다 안전 보존", OK),
        "res_l1": ("replicas: 4 · WARN", INK),
        "res_l2": ("newFeature: true · timeout: 30", OK),
        "focal": True,
    },
]

# 직각 분기 버스 (입력 → 4개 플래그 분기)
FIRST_MID = ROW_Y0 + ROW_H // 2
LAST_MID = ROW_Y0 + 3 * STRIDE + ROW_H // 2
d.line(C1_X + C1_W, IN1_Y + IN1_H // 2, BUS_X, IN1_Y + IN1_H // 2, INFO, 1.2)
d.line(C1_X + C1_W, IN2_Y + IN2_H // 2, BUS_X, IN2_Y + IN2_H // 2, INFO, 1.2)
d.line(BUS_X, FIRST_MID, BUS_X, LAST_MID, MUTED, 1.2)

for i, r in enumerate(ROWS):
    y = ROW_Y0 + i * STRIDE
    ym = y + ROW_H // 2
    focal = r["focal"]
    arr_c = ACC if focal else MUTED
    arr_m = "acc" if focal else "ar"

    # 버스 → 2열 화살표 (26px)
    d.arrow([(BUS_X, ym), (C2_X - 2, ym)], arr_c, arr_m, 1.2)

    # 2열: 플래그 박스
    if focal:
        d.tone(C2_X, y, C2_W, ROW_H, ACC, 6, "14", 1.4)
    else:
        d.box(C2_X, y, C2_W, ROW_H, PAPER2, RULE, 0.9, 6)
    ftxt, ffam, fsz, fcol = r["flag"]
    stxt, sfam, ssz = r["sub"]
    d.t(C2_X + 12, y + 26, ftxt, fsz, fcol, ffam, "start", 600)
    d.t(C2_X + 12, y + 50, stxt, ssz, INK if focal else MUTED, sfam, "start")

    # 2열 → 3열 화살표 (24px)
    d.arrow([(C2_X + C2_W + 2, ym), (C3_X - 2, ym)], arr_c, arr_m, 1.2)

    # 3열: 유지·폐기 상태 박스
    d.box(C3_X, y, C3_W, ROW_H, PAPER, ACC if focal else RULE, 1.0 if focal else 0.9, 6)
    d.t(C3_X + 12, y + 26, r["keep_v2"][0], 13, r["keep_v2"][1], KR, "start", r["keep_v2"][2])
    d.t(C3_X + 12, y + 50, r["keep_old"][0], 13, r["keep_old"][1], KR, "start", r["keep_old"][2])

    # 3열 → 4열 화살표 (24px)
    d.arrow([(C3_X + C3_W + 2, ym), (C4_X - 2, ym)], arr_c, arr_m, 1.2)

    # 4열: 최종 렌더 결과 박스
    if focal:
        d.tone(C4_X, y, C4_W, ROW_H, ACC, 6, "14", 1.4)
    else:
        d.box(C4_X, y, C4_W, ROW_H, PAPER2, r["res_head"][1], 0.9, 6)
    d.t(C4_X + 12, y + 20, r["res_head"][0], 13, r["res_head"][1], KR, "start", 600)
    d.t(C4_X + 12, y + 40, r["res_l1"][0], 11, r["res_l1"][1], MONO, "start", 600 if focal else 400)
    l2_kr = any("가" <= ch <= "힣" for ch in r["res_l2"][0])
    d.t(C4_X + 12, y + 56, r["res_l2"][0], 13 if l2_kr else 11, r["res_l2"][1], KR if l2_kr else MONO, "start")

# 범례
LEG_Y = 440
d.legend(LEG_Y, [
    ("값 보존", OK),
    ("권장 경로", ACC),
    ("새 기본값 적용", INFO),
    ("누락·초기화 경고", WARN),
    ("값 통째 폐기", BAD),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "01-02.Helm values와 렌더 검증.upgrade-values-flags.svg")
d.save(out_path)
print("ok gen-01-02.upgrade-values-flags")
