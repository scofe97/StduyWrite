#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""동일 불변 이미지(app@sha256:9f8a)에 Staging·Prod 환경별 ConfigMap·Secret 을 런타임 주입하는 경계 분리 구조.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

# ── 좌표 상수 (4의 배수, 수직 대칭) ─────────────────────────────────────────
W, H = 960, 536
LEG_Y = 488
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

# 왼쪽 불변 이미지 (Focal 1곳)
IMG_X, IMG_Y, IMG_W, IMG_H = 24, 224, 216, 140  # cy = 294

# 오른쪽 두 환경 Zone (대칭, flat zone 2개 <= 3)
Z_X, Z_W, Z_H = 316, 620, 172
Z1_Y = 100  # 100..272
Z2_Y = 296  # 296..468

# Zone 내부 노드
POD_X, POD_W, POD_H = 336, 216, 116
CFG_X, CFG_W, CFG_H = 644, 272, 52
CFG_GAP = 12  # 52 + 12 + 52 = 116 == POD_H

Z1_TOP = Z1_Y + 40  # 140 (zone header 24px + 16px margin)
Z2_TOP = Z2_Y + 40  # 336
Z1_POD_CY = Z1_TOP + POD_H // 2  # 198
Z2_POD_CY = Z2_TOP + POD_H // 2  # 394

# 화살표 X 기준선
ELBOW_X = 280
INJ_MID_X = (POD_X + POD_W + CFG_X) // 2  # 598

d = D(
    W,
    H,
    "ARCHITECTURE · 12-FACTOR CONFIG SEPARATION · RUNTIME INJECTION",
    "동일 불변 이미지와 환경별 설정·시크릿의 런타임 분리",
    "코드와 런타임만 담은 불변 이미지 app@sha256:9f8a 하나가 Staging Pod 와 Prod Pod 에 그대로 배포되고, "
    "각 환경의 ConfigMap(API_URL, config.js)과 Secret(ESO 동기화 DB_PASS)이 런타임 환경변수와 볼륨 마운트로 주입되는 경계 분리 구조.",
    lead="이미지는 코드·런타임 1벌(app@sha256:9f8a)로 고정하고, 환경별 설정과 시크릿은 배포 시점에 Pod 경계 밖에서 주입합니다",
)


def env_zone(x, y, w, h, label, stroke_col):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{stroke_col}" stroke-width="1.0" stroke-dasharray="5 4"/>'
    )
    tw = len(label) * 7.6 + 16
    d.o.append(f'<rect x="{x + 12}" y="{y + 8}" width="{tw:.0f}" height="20" rx="3" fill="{PAPER}"/>')
    d.t(x + 20, y + 22, label, 12, MUTED, MONO, "start", 600)


# 1. Zone 배경 (z-order 1: zones)
env_zone(Z_X, Z1_Y, Z_W, Z_H, "STAGING NAMESPACE", INFO)
env_zone(Z_X, Z2_Y, Z_W, Z_H, "PROD NAMESPACE", OK)

# 2. 화살표 (z-order 2: arrows — 모든 연결선은 직각 + r=8 모서리, 대각선 금지)
# 2-1. 불변 이미지 -> Staging Pod (오른쪽 위 포트 -> 2-bend elbow)
img_r = IMG_X + IMG_W  # 240
p_top_y = IMG_Y + 48   # 272
p_bot_y = IMG_Y + 92   # 316

d.path(
    f"M {img_r},{p_top_y} H {ELBOW_X - 8} Q {ELBOW_X},{p_top_y} {ELBOW_X},{p_top_y - 8} "
    f"V {Z1_POD_CY + 8} Q {ELBOW_X},{Z1_POD_CY} {ELBOW_X + 8},{Z1_POD_CY} H {POD_X}",
    ACC,
    1.6,
    m="acc",
)
d.path(
    f"M {img_r},{p_bot_y} H {ELBOW_X - 8} Q {ELBOW_X},{p_bot_y} {ELBOW_X},{p_bot_y + 8} "
    f"V {Z2_POD_CY - 8} Q {ELBOW_X},{Z2_POD_CY} {ELBOW_X + 8},{Z2_POD_CY} H {POD_X}",
    ACC,
    1.6,
    m="acc",
)
# 두 분기 사이 중앙 여유 공간에 pull 라벨
d.o.append(f'<rect x="{ELBOW_X - 24}" y="{IMG_Y + 60}" width="48" height="20" rx="3" fill="{PAPER}"/>')
d.t(ELBOW_X, IMG_Y + 74, "pull", 11, ACC, MONO, "middle", 600)

# 2-2. ConfigMap / Secret -> Pod 주입 화살표 (길이 92px 통일)
z1_cfg_cy = Z1_TOP + CFG_H // 2                  # 166
z1_sec_cy = Z1_TOP + CFG_H + CFG_GAP + CFG_H // 2  # 230
z2_cfg_cy = Z2_TOP + CFG_H // 2                  # 362
z2_sec_cy = Z2_TOP + CFG_H + CFG_GAP + CFG_H // 2  # 426

for cy, col, mk, lab in (
    (z1_cfg_cy, INFO, "info", "env · mount"),
    (z1_sec_cy, WARN, "warn", "secretRef"),
    (z2_cfg_cy, OK, "ok", "env · mount"),
    (z2_sec_cy, WARN, "warn", "secretRef"),
):
    d.arrow([(CFG_X, cy), (POD_X + POD_W, cy)], col, mk, 1.4)
    d.t(INJ_MID_X, cy - 10, lab, 11, col, MONO, "middle", 600)

# 3. 노드 상자 (z-order 3: nodes)
# 3-1. 왼쪽 불변 컨테이너 이미지 (Focal)
d.tone(IMG_X, IMG_Y, IMG_W, IMG_H, ACC, r=6, op="18", sw=1.5)
img_cx = IMG_X + IMG_W // 2
d.t(img_cx, IMG_Y + 30, "불변 이미지 (1벌)", 14, ACC, KR, "middle", 600)
d.t(img_cx, IMG_Y + 58, "app@sha256:9f8a", 12, INK, MONO, "middle", 600)
d.t(img_cx, IMG_Y + 88, "코드 · 런타임 · 번들", 13, MUTED, KR, "middle")
d.t(img_cx, IMG_Y + 114, "설정 · 시크릿 미포함", 13, MUTED, KR, "middle")


def draw_env_nodes(y_top, env_name, env_col, api_val, sec_val):
    # Pod
    d.box(POD_X, y_top, POD_W, POD_H, fill=PAPER2, stroke=env_col, sw=1.1, r=6)
    pcx = POD_X + POD_W // 2
    d.t(pcx, y_top + 28, f"{env_name} Pod", 14, env_col, MONO, "middle", 600)
    d.t(pcx, y_top + 54, "app@sha256:9f8a", 11, INK, MONO, "middle", 600)
    d.t(pcx, y_top + 78, "env · 볼륨 마운트", 13, MUTED, KR, "middle")
    d.t(pcx, y_top + 102, "동일 바이너리 실행", 13, MUTED, KR, "middle")

    # ConfigMap
    ccx = CFG_X + CFG_W // 2
    d.box(CFG_X, y_top, CFG_W, CFG_H, fill=PAPER2, stroke=env_col, sw=1.0, r=6)
    d.t(ccx, y_top + 20, f"{env_name} ConfigMap", 12, env_col, MONO, "middle", 600)
    d.t(ccx, y_top + 40, f"API_URL={api_val} · config.js", 11, MUTED, MONO, "middle")

    # Secret
    sy = y_top + CFG_H + CFG_GAP
    d.box(CFG_X, sy, CFG_W, CFG_H, fill=PAPER2, stroke=WARN, sw=1.0, r=6)
    d.t(ccx, sy + 20, f"{env_name} Secret (ESO)", 12, WARN, MONO, "middle", 600)
    d.t(ccx, sy + 40, f"DB_PASS={sec_val}", 11, MUTED, MONO, "middle")


draw_env_nodes(Z1_TOP, "Staging", INFO, "stg.api", "stg-secret")
draw_env_nodes(Z2_TOP, "Prod", OK, "prod.api", "prod-secret")

# 4. 범례
d.legend(
    LEG_Y,
    [
        ("불변 이미지(Focal)", ACC),
        ("Staging 설정·실행", INFO),
        ("Prod 설정·실행", OK),
        ("환경별 시크릿", WARN),
    ],
)

out = ASSETS / "01-02.config-separation.svg"
d.save(str(out))
print(f"wrote {out.name}")
