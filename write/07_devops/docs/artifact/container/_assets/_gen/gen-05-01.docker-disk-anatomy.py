#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
# 사실 출처: Docker Docs (engine/storage/volumes, reference/cli/docker/container/rm, engine/logging/drivers/json-file) · Moby daemon/delete.go · daemon/disk_usage.go · docker-library/postgres Dockerfile
"""컨테이너 실행 중 vs docker rm 직후 /var/lib/docker 5대 경로의 소멸·잔존 경계."""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 572
LEG_Y = 524
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def draw_zone(d_obj, x, y, w, h, label, size=12, c=MUTED, label_dx=12):
    d_obj.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    kr = any("가" <= ch <= "힣" for ch in str(label))
    tw = sum(size * 1.0 if "가" <= ch <= "힣" else size * 0.62 for ch in str(label)) + 16
    d_obj.o.append(
        f'<rect x="{x + label_dx}" y="{y - size * 0.75:.1f}" width="{tw:.1f}" height="{size * 1.5:.1f}" fill="{PAPER}"/>'
    )
    d_obj.t(x + label_dx + 8, y + size * 0.35, label, size, c, KR if kr else MONO, "start", 600)


def badge(d_obj, cx, cy, num, c):
    d_obj.o.append(f'<circle cx="{cx}" cy="{cy}" r="10" fill="{PAPER}" stroke="{c}" stroke-width="1.2"/>')
    d_obj.t(cx, cy + 4, str(num), 11, c, MONO, "middle", 700)


d = D(
    W,
    H,
    "DEVOPS · CONTAINER · 05-01 ARCHITECTURE",
    "docker rm 직후 /var/lib/docker 5대 경로 (overlay2 기준)",
    "overlay2 기준 CI 테스트 컨테이너 pg-test를 docker rm으로 삭제할 때 쓰기 계층은 회수되지만 "
    "VOLUME 익명 볼륨, 이미지 레이어, BuildKit 빌드 캐시, 실행 중 컨테이너의 json-file 로그가 호스트에 남는 구조",
    lead="200회 × 500 MB · Docker 29+ 신규 설치의 이미지·스냅샷은 /var/lib/containerd에 따로 저장됩니다",
)

# 1. Execution-layer zones (multiples of 4)
LX, LY, LW, LH = 16, 124, 408, 380
RX, RY, RW, RH = 536, 124, 408, 380
draw_zone(d, LX, LY, LW, LH, "실행 중 · /var/lib/docker (overlay2)", 12.5, MUTED)
draw_zone(d, RX, RY, RW, RH, "docker rm pg-test 직후", 12.5, MUTED)

# Trigger label centered in middle transition lane (x=480)
d.t(480, 108, "시작: docker rm pg-test", 12.5, ACC, KR, "middle", 600)

# 5 rows (y=148, stride=72, h=52 -> bottom=488, zone bottom=504)
ROW_Y0 = 148
ROW_H = 52
STRIDE = 72

LEFT_ITEMS = [
    ("overlay2/<pg-test>/diff", "쓰기 계층 · 12 MB", INFO),
    ("volumes/<64-hex>/_data", "VOLUME 익명 볼륨 · 500 MB/회", INFO),
    ("overlay2/<img-layers>", "이미지 레이어 · 420 MB", INFO),
    ("buildkit/", "BuildKit 캐시 · 3.2 GB", INFO),
    ("containers/<live>/*-json.log", "실행 컨테이너 로그 · 18 GB", INFO),
]

# (title, sub, color, is_focal)
RIGHT_ITEMS = [
    ("쓰기 계층 삭제 · 0 B", "12 MB 즉시 회수", OK, False),
    ("익명 볼륨 잔존 · 100 GB", "500 MB × 200회 · rm 미삭제", ACC, True),
    ("이미지 레이어 잔존 · 420 MB", "공유·재사용 대기", WARN, False),
    ("빌드 캐시 잔존 · 3.2 GB", "builder prune 전 유지", WARN, False),
    ("실행 로그 잔존 · 18 GB", "system df 미집계 · 무제한", BAD, False),
]

ARROW_META = [
    (1, OK, "ok", None),
    (2, ACC, "acc", None),
    (3, WARN, "warn", "4 3"),
    (4, WARN, "warn", "4 3"),
    (5, BAD, "bad", "4 3"),
]

# 2. Orthogonal horizontal arrows BEFORE boxes (z-order)
BX_L = LX + 16   # 32
BW = LW - 32     # 376 (ends at 408)
BX_R = RX + 16   # 552 (starts at 552)

for i, (num, col, mk, dash) in enumerate(ARROW_META):
    cy = ROW_Y0 + i * STRIDE + ROW_H // 2  # 174, 246, 318, 390, 462
    d.arrow([(BX_L + BW, cy), (BX_R, cy)], col, mk, 1.6 if col == ACC else 1.4, dash)

# 3. Left & Right cards
for i, (path_txt, sub_txt, col) in enumerate(LEFT_ITEMS):
    y = ROW_Y0 + i * STRIDE
    d.box(BX_L, y, BW, ROW_H, PAPER2, col, 1.1, 6)
    d.t(BX_L + 16, y + 22, path_txt, 12.5, INK, MONO, "start", 600)
    d.t(BX_L + 16, y + 41, sub_txt, 12.5, MUTED, KR, "start")

for i, (title_txt, sub_txt, col, focal) in enumerate(RIGHT_ITEMS):
    y = ROW_Y0 + i * STRIDE
    d.tone(BX_R, y, BW, ROW_H, col, 6, "18" if focal else "12", 1.6 if focal else 1.1)
    d.t(BX_R + 16, y + 22, title_txt, 13.5, col, KR, "start", 700 if focal else 600)
    d.t(BX_R + 16, y + 41, sub_txt, 12.5, INK if focal else MUTED, KR, "start")

# 4. Step badges (centered at x=480, 18px above arrow line -> 8px clear of circle edge to arrow)
for i, (num, col, _, _) in enumerate(ARROW_META):
    cy = ROW_Y0 + i * STRIDE + ROW_H // 2
    badge(d, 480, cy - 20, num, col)

# 5. Legend (all 5 roles used in diagram)
d.legend(
    LEG_Y,
    [
        ("회수 완료", OK),
        ("핵심 누수", ACC),
        ("잔존 대기", WARN),
        ("df 사각지대", BAD),
        ("원본 경로", INFO),
    ],
)

out_path = sys.argv[1] if len(sys.argv) > 1 else str(ASSETS / "05-01.docker-disk-anatomy.svg")
d.save(out_path)
print(f"ok {pathlib.Path(out_path).name}")
