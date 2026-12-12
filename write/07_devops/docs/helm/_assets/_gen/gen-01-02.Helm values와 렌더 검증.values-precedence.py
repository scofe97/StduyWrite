# 타입 스펙: type-layers
# 2절 Values 우선순위와 덮어쓰기 규칙 — 계층 쌓기 (아래 기본값 → 위 덮어쓰기)
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, PAPER, PAPER2, KR, MONO

W, H = 900, 460

d = D(W, H, "HELM · VALUES PRECEDENCE",
      "Values 우선순위와 병합 규칙",
      "차트 기본값부터 CLI 플래그까지 아래에서 위로 쌓이는 값 덮어쓰기와 맵·리스트 병합 차이",
      lead="아래 기본값 위에 상위 층이 덮어씀 · 맵은 키 단위 병합, 리스트는 배열 통째 교체")

# 좌측 우선순위 방향 축 (L1 기본값 → L4 CLI 플래그)
AXIS_X = 48
STACK_X, STACK_W = 92, 784
COL_DIV1 = STACK_X + 276  # 368: 계층·입력 | settings 맵
COL_DIV2 = STACK_X + 588  # 680: settings 맵 | settings.tags 리스트

# 열 머리 라벨
HEAD_Y = 104
d.t(STACK_X + 12, HEAD_Y, "계층 · 입력", 13, SOFT, KR, "start", 600)
d.t(COL_DIV1 + 12, HEAD_Y, "settings 맵 (키 병합)", 13, SOFT, KR, "start", 600)
d.t(COL_DIV2 + 12, HEAD_Y, "settings.tags (배열 교체)", 13, SOFT, KR, "start", 600)

# 위에서 아래로 L4(최상위·focal) → L1(최하위·기본값) 배치
LAYERS = [
    {
        "tag": "L4",
        "name": "CLI 플래그",
        "src": "--set settings.logLevel=ERROR",
        "map_l1": ("logLevel: ERROR", ACC, 600),
        "map_l2": ("tracing: true  ·  metrics: true", INFO, 400),
        "list_val": ("[dev-only]", INFO, 400),
        "list_st": ("배열 유지", INFO),
        "focal": True,
        "bg": PAPER,
    },
    {
        "tag": "L3",
        "name": "환경 파일",
        "src": "-f values-dev.yaml",
        "map_l1": ("logLevel: DEBUG", OK, 600),
        "map_l2": ("tracing: true  ·  metrics: true", INFO, 400),
        "list_val": ("[dev-only]", WARN, 600),
        "list_st": ("통째 교체", WARN),
        "focal": False,
        "bg": PAPER2,
    },
    {
        "tag": "L2",
        "name": "공통 파일",
        "src": "-f values-base.yaml",
        "map_l1": ("logLevel: WARN  ·  tracing: true", OK, 600),
        "map_l2": ("metrics: true", INFO, 400),
        "list_val": ("[base]", WARN, 600),
        "list_st": ("통째 교체", WARN),
        "focal": False,
        "bg": PAPER,
    },
    {
        "tag": "L1",
        "name": "차트 기본값",
        "src": "values.yaml",
        "map_l1": ("logLevel: INFO  ·  tracing: false", INFO, 400),
        "map_l2": ("metrics: true", INFO, 400),
        "list_val": ("[web, frontend]", INFO, 400),
        "list_st": ("기본 배열", MUTED),
        "focal": False,
        "bg": PAPER2,
    },
]

Y0 = 120
LAYER_H = 56
STRIDE = 64

# 좌측 방향 화살표 (아래 기본 → 위 우선 덮어쓰기)
TOP_Y = Y0 + 4
BOT_Y = Y0 + 3 * STRIDE + LAYER_H - 8
d.t(AXIS_X, HEAD_Y, "높음", 13, ACC, KR, "middle", 600)
d.arrow([(AXIS_X, BOT_Y), (AXIS_X, TOP_Y)], ACC, "acc", 1.4)
d.t(AXIS_X, BOT_Y + 20, "기본", 13, MUTED, KR, "middle")

for i, ly in enumerate(LAYERS):
    y = Y0 + i * STRIDE
    if ly["focal"]:
        d.tone(STACK_X, y, STACK_W, LAYER_H, ACC, 6, "14", 1.4)
    else:
        d.box(STACK_X, y, STACK_W, LAYER_H, ly["bg"], RULE, 0.9, 6)

    # 내부 열 구분선
    d.line(COL_DIV1, y + 8, COL_DIV1, y + LAYER_H - 8, RULE, 0.8)
    d.line(COL_DIV2, y + 8, COL_DIV2, y + LAYER_H - 8, RULE, 0.8)

    # 1열: 계층 태그 + 이름 + 입력 소스
    tag_c = ACC if ly["focal"] else INFO
    name_c = ACC if ly["focal"] else INK
    d.t(STACK_X + 12, y + 24, ly["tag"], 12, tag_c, MONO, "start", 600)
    d.t(STACK_X + 38, y + 24, ly["name"], 13, name_c, KR, "start", 600)
    d.t(STACK_X + 12, y + 44, ly["src"], 11, MUTED, MONO, "start")

    # 2열: settings 맵 값
    d.t(COL_DIV1 + 12, y + 24, ly["map_l1"][0], 12, ly["map_l1"][1], MONO, "start", ly["map_l1"][2])
    d.t(COL_DIV1 + 12, y + 44, ly["map_l2"][0], 12, ly["map_l2"][1], MONO, "start", ly["map_l2"][2])

    # 3열: settings.tags 리스트 값 + 상태
    d.t(COL_DIV2 + 12, y + 24, ly["list_val"][0], 12, ly["list_val"][1], MONO, "start", ly["list_val"][2])
    d.t(COL_DIV2 + 12, y + 44, ly["list_st"][0], 13, ly["list_st"][1], KR, "start")

# 범례
LEG_Y = 412
d.legend(LEG_Y, [
    ("기본값·유지", INFO),
    ("맵 키 덮어쓰기", OK),
    ("리스트 통째 교체", WARN),
    ("최종 적용 층", ACC),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "01-02.Helm values와 렌더 검증.values-precedence.svg")
d.save(out_path)
print("ok gen-01-02.values-precedence")
