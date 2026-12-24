#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart — 백업 시간대 CPU wait 알람 발생 시 시각·이력 대조 → 디스크·프로세스 측정 → velero cmdline 하위 명령 분기(focal: 백업/유지보수/복원·기타) → 백업 방식 확인 → FSB/CSI/유지보수 분기 조치까지 실제 명령과 판단 값을 따라가는 진단 흐름.
"""백업 시간대 CPU wait 알람 진단 플로우차트.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W = 920
MX = 248          # 메인 수직 기둥 중심 (x=64..432, 폭 368)
RX = 736          # 오른쪽 분기 열 중심 (x=588..884, 폭 296)
MW = 368
RW = 296
DM_RX = 148       # 다이아몬드 반폭 (x=100..396)
DM_RY = 36        # 다이아몬드 반높이
DM2_RY = 40       # focal 다이아몬드 반높이

# 세로 좌표 (모두 4의 배수)
Y_START = 100     # Oval h=40 -> 100..140
Y_S1 = 168        # Rect h=64 -> 168..232
CY_D1 = 296       # Diamond -> 260..332
Y_S2 = 368        # Rect h=64 -> 368..432
CY_D2 = 516       # Diamond (focal) -> 476..556
Y_R2A = 436       # Right-upper Oval h=56 -> 436..492 (mid=464)
Y_R2B = 540       # Right-lower Rect h=56 -> 540..596 (mid=568)
Y_S3 = 616        # Rect h=52 -> 616..668
CY_D3 = 732       # Diamond -> 696..768
Y_4B = 804        # Rect h=68 -> 804..872
LEGEND_Y = 896
H = LEGEND_Y + 44  # 940
assert W % 4 == 0 and H % 4 == 0


def is_ascii(text):
    return all(ord(ch) < 128 or ch in "·=()-/," for ch in text)


def fit(txt, size, limit):
    w = sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in txt)
    assert w <= limit, (txt, round(w, 1), limit)


def draw_oval(cx, y, w, h, title, sub, col):
    x = cx - w // 2
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="{PAPER}"/>')
    d.tone(x, y, w, h, col, r=20, op="14", sw=1.2)
    ft = MONO if is_ascii(title) else KR
    ts = 12 if ft == KR else 11
    fit(title, ts, w - 24)
    if sub:
        fs = MONO if is_ascii(sub) else KR
        ss = 12 if fs == KR else 11
        fit(sub, ss, w - 24)
        d.t(cx, y + 23, title, ts, INK, ft, weight=600)
        d.t(cx, y + 43, sub, ss, MUTED, fs)
    else:
        d.t(cx, y + h // 2 + 4, title, ts, INK, ft, weight=600)


def draw_rect(cx, y, w, h, title, lines, col):
    x = cx - w // 2
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
    d.tone(x, y, w, h, col, r=6, op="14", sw=1.2)
    ft = MONO if is_ascii(title) else KR
    ts = 13 if ft == KR else 12
    fit(title, ts, w - 16)
    if len(lines) == 1:
        ys = [y + 22, y + 42]
    else:
        ys = [y + 21, y + 40, y + 57]
    d.t(cx, ys[0], title, ts, col if col == BAD else INK, ft, weight=600)
    for idx, sub in enumerate(lines):
        fs = MONO if is_ascii(sub) else KR
        ss = 12 if fs == KR else 11
        fit(sub, ss, w - 16)
        d.t(cx, ys[idx + 1], sub, ss, MUTED, fs)


def draw_diamond(cx, cy, rx, ry, line1, line2, col, focal=False):
    pts = f"{cx},{cy - ry} {cx + rx},{cy} {cx},{cy + ry} {cx - rx},{cy}"
    op = "22" if focal else "14"
    sw = 1.6 if focal else 1.2
    d.o.append(f'<polygon points="{pts}" fill="{PAPER}"/>')
    d.o.append(f'<polygon points="{pts}" fill="{col}{op}" stroke="{col}" stroke-width="{sw}"/>')
    f1 = MONO if is_ascii(line1) else KR
    f2 = MONO if is_ascii(line2) else KR
    s1 = 12 if f1 == KR else 11
    s2 = 12 if f2 == KR else 11
    fit(line1, s1, rx * 1.48)
    fit(line2, s2, rx * 1.48)
    d.t(cx, cy - 4, line1, s1, col if focal else INK, f1, weight=600)
    d.t(cx, cy + 14, line2, s2, col if focal else MUTED, f2, weight=600 if focal else 400)


d = D(
    W,
    H,
    "FLOWCHART · 02-03 §4",
    "백업 시간대 CPU wait 알람 진단 흐름",
    "백업 시간대에 CPU wait 알람이 울리면 backup describe, 백업·복원 CR, 유지보수 Job과 recentMaintenance 이력을 대조하고, 알람 노드에서 iostat·pidstat·cmdline으로 velero 하위 명령을 백업·유지보수·복원 및 타 프로세스로 갈라 방식별 조치를 선택한다.",
    lead="알람 시각만 보고 단정하지 않고 작업 이력과 velero 하위 명령 실측으로 원인을 가릅니다",
)

# ── 화살표 (노드보다 먼저 그림, 직각 수직·수평만 사용) ───────────────────
# Start -> S1
d.arrow([(MX, Y_START + 40), (MX, Y_S1 - 2)], INFO, m="info", sw=1.4)

# S1 -> D1
d.arrow([(MX, Y_S1 + 64), (MX, CY_D1 - DM_RY - 2)], INFO, m="info", sw=1.4)

# D1 -> Exit A (아니오, 오른쪽)
d.arrow([(MX + DM_RX, CY_D1), (RX - RW // 2 - 2, CY_D1)], INFO, m="info", sw=1.4)
d.t((MX + DM_RX + RX - RW // 2) // 2, CY_D1 - 10, "아니오", 12, INFO, KR, "middle", 600)

# D1 -> S2 (예, 아래)
d.arrow([(MX, CY_D1 + DM_RY), (MX, Y_S2 - 2)], WARN, m="warn", sw=1.4)
d.t(MX + 12, (CY_D1 + DM_RY + Y_S2) // 2 + 4, "예", 12, WARN, KR, "start", 600)

# S2 -> D2
d.arrow([(MX, Y_S2 + 64), (MX, CY_D2 - DM2_RY - 2)], WARN, m="warn", sw=1.4)

# D2 (focal) -> 2갈래 오른쪽 분기 (x=448 에서 상·하로 직각 분기)
SPLIT_X = 448
R2A_MY = Y_R2A + 28  # 464
R2B_MY = Y_R2B + 28  # 568

# D2 -> Exit B (restore · 그 밖, 오른쪽 위)
d.arrow([(MX + DM_RX, CY_D2), (SPLIT_X, CY_D2), (SPLIT_X, R2A_MY), (RX - RW // 2 - 2, R2A_MY)], INFO, m="info", sw=1.4)
d.t((SPLIT_X + RX - RW // 2) // 2, R2A_MY - 10, "restore · 그 밖", 12, INFO, KR, "middle", 600)

# D2 -> Action 4c (repo-maintenance, 오른쪽 아래)
d.arrow([(MX + DM_RX, CY_D2), (SPLIT_X, CY_D2), (SPLIT_X, R2B_MY), (RX - RW // 2 - 2, R2B_MY)], WARN, m="warn", sw=1.4)
d.t((SPLIT_X + RX - RW // 2) // 2, R2B_MY - 10, "repo-maintenance", 11, WARN, MONO, "middle", 600)

# D2 (focal) -> S3 (data-mover / pod-volume backup, 아래)
d.arrow([(MX, CY_D2 + DM2_RY), (MX, Y_S3 - 2)], ACC, m="acc", sw=1.6)
d.t(MX + 12, CY_D2 + DM2_RY + 22, "data-mover·pod-volume", 11, ACC, MONO, "start", 600)
d.t(MX + 12, CY_D2 + DM2_RY + 38, "backup", 11, ACC, MONO, "start", 600)

# S3 -> D3
d.arrow([(MX, Y_S3 + 52), (MX, CY_D3 - DM_RY - 2)], WARN, m="warn", sw=1.4)

# D3 -> Action 4a (예: FSB, 오른쪽)
d.arrow([(MX + DM_RX, CY_D3), (RX - RW // 2 - 2, CY_D3)], BAD, m="bad", sw=1.4)
d.t((MX + DM_RX + RX - RW // 2) // 2, CY_D3 - 10, "예 · FSB", 12, BAD, KR, "middle", 600)

# D3 -> Action 4b (아니오: DataUpload, 아래)
d.arrow([(MX, CY_D3 + DM_RY), (MX, Y_4B - 2)], OK, m="ok", sw=1.4)
d.t(MX + 12, (CY_D3 + DM_RY + Y_4B) // 2 + 4, "아니오 · DataUpload", 12, OK, KR, "start", 600)

# ── 노드 배치 ──────────────────────────────────────────────────────────────
draw_oval(MX, Y_START, 312, 40, "시작: 백업 시간 CPU wait 알람", "", INFO)
draw_rect(
    MX,
    Y_S1,
    MW,
    64,
    "1. 시각 · 작업 이력 대조",
    ["backup describe · get du,pvb,dd,pvr", "get jobs · recentMaintenance"],
    INFO,
)
draw_diamond(MX, CY_D1, DM_RX, DM_RY, "알람 시각 백업·복원·", "유지보수 일치 여부", WARN)
draw_oval(RX, CY_D1 - 28, RW, 56, "Velero 외 원인 조사", "타 배치·로그·GC·이웃", INFO)

draw_rect(
    MX,
    Y_S2,
    MW,
    64,
    "2. 디스크 · 프로세스 측정",
    ["iostat -x 1 (r_await·w_await)", "pidstat -d -l 1 · biotop · cmdline"],
    WARN,
)
draw_diamond(MX, CY_D2, DM_RX, DM2_RY, "velero 프로그램 cmdline", "하위 명령 분기", ACC, focal=True)
draw_oval(RX, Y_R2A, RW, 56, "복원 · 타 프로세스 점검", "restore 쓰기·DB 덤프·kworker", INFO)
draw_rect(RX, Y_R2B, RW, 56, "4c. 유지보수 Job 제한", ["--repo-maintenance-job-configmap"], WARN)

draw_rect(MX, Y_S3, MW, 52, "3. 백업 방식 확인", ["velero backup describe --details"], WARN)
draw_diamond(MX, CY_D3, DM_RX, DM_RY, "Pod Volume Backups", "(FSB) 방식 여부", WARN)
draw_rect(RX, CY_D3 - 28, RW, 56, "4a. CSI 이동 전환", ["불가 시 병렬도 하향·시각 분산"], BAD)
draw_rect(
    MX,
    Y_4B,
    MW,
    68,
    "4b. CSI 이동 부하 분리",
    ["loadAffinity · podResources", "velero-block(블록 스토리지)"],
    OK,
)

# ── 범례 ───────────────────────────────────────────────────────────────────
d.legend(
    LEGEND_Y,
    [
        ("하위 명령 분기", ACC),
        ("조회·외부·복원", INFO),
        ("측정·유지보수", WARN),
        ("FSB 전환·제한", BAD),
        ("CSI 부하 분리", OK),
    ],
)

out = ASSETS / "02-03.backup-iowait-diagnosis.svg"
d.save(str(out))
print(f"wrote {out.name} viewBox={W}x{H}")
