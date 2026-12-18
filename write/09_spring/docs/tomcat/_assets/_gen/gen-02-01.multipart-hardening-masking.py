# 02-01 §4 — 멀티파트 3가지 실제 입력값별 Tomcat 10.1.63 파서 분기와 전역 예외 처리기의 HTTP 200 마스킹 흐름.
# 타입 스펙: type-flowchart — 실제 값 갈림길(50파트 / 51파트 / 601B 한글 헤더 → 검사 → 통과 vs 마스킹).
import sys
sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W = 920
H = 696

d = D(
    W, H,
    "TOMCAT COMPAT · 02-01 §4",
    "멀티파트 제한 분기와 HTTP 200 마스킹",
    "50파트, 51파트, 601B 한글 헤더 세 입력이 Tomcat 10.1.63 파서에서 갈린 뒤 전역 예외 처리기에서 HTTP 200 APP500 JSON으로 마스킹되는 흐름",
    "도형 구분: 둥근 타원 시작·종료 · 마름모 분기 검사 · 사각형 처리 단계"
)


def oval(x, y, w, h, line1, line2, stroke, tone=False, l1_fam=KR, l2_fam=KR, l1_c=None):
    if tone:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" '
            f'fill="{stroke}14" stroke="{stroke}" stroke-width="1.2"/>'
        )
    else:
        d.box(x, y, w, h, PAPER2, stroke, 1.1, 20)
    cx = x + w / 2
    if line2:
        d.t(cx, y + 21, line1, 13, l1_c or INK, l1_fam, "middle", 600)
        d.t(cx, y + 40, line2, 12.5, MUTED, l2_fam, "middle")
    else:
        d.t(cx, y + h / 2 + 5, line1, 13, l1_c or INK, l1_fam, "middle", 600)


def diamond(cx, cy, dw, dh, label, stroke=WARN):
    pts = f"{cx},{cy - dh} {cx + dw},{cy} {cx},{cy + dh} {cx - dw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{stroke}" stroke-width="1.3"/>')
    d.t(cx, cy + 5, label, 13, INK, KR, "middle", 600)


# ── Row 0 (y = 96, h = 48): 실제 입력 3종 (Start Oval) ──
IN_Y, IN_H = 96, 48
oval(28, IN_Y, 256, IN_H, "50파트 · 정상 헤더", "1+49", INFO, l2_fam=MONO)
oval(332, IN_Y, 256, IN_H, "51파트", "1+50", INFO, l2_fam=MONO)
oval(636, IN_Y, 256, IN_H, "601B 한글 헤더", "한×180", INFO)

# 입력 3종 합류 레일 (y = 168) → 좌측 스파인 X = 204
SX = 204
MERGE_Y = 168
d.path(f"M 156 {IN_Y + IN_H} L 156 {MERGE_Y} L {SX} {MERGE_Y}", INFO, 1.3)
d.path(f"M 460 {IN_Y + IN_H} L 460 {MERGE_Y} L {SX} {MERGE_Y}", INFO, 1.3)
d.path(f"M 764 {IN_Y + IN_H} L 764 {MERGE_Y} L {SX} {MERGE_Y}", INFO, 1.3)
d.o.append(f'<circle cx="{SX}" cy="{MERGE_Y}" r="4" fill="{INFO}"/>')
d.arrow([(SX, MERGE_Y + 4), (SX, 222)], INFO, "info", 1.3)

# ── Tomcat 10.1.63 파서 검사 영역 ──
d.zone(24, 200, 360, 232, "TOMCAT 10.1.63", size=12, c=MUTED)

DW, DH = 120, 32
D1_Y = 256
D2_Y = 380

# Decision 1: maxPartCount <= 50?
diamond(SX, D1_Y, DW, DH, "파트 ≤ 50?", WARN)

# Decision 1 → 실패 (51파트)
FX, FW, FH = 496, 368, 56
d.arrow([(SX + DW, D1_Y), (FX - 2, D1_Y)], BAD, "bad", 1.4)
d.t(440, D1_Y - 10, "51파트", 12.5, BAD, KR, "middle")

d.box(FX, D1_Y - FH / 2, FW, FH, PAPER2, BAD, 1.1, 6)
d.t(FX + 14, D1_Y - 4, "FileCountLimitExceededException", 12, BAD, MONO, "start", 600)
d.t(FX + 14, D1_Y + 16, "→ MultipartException", 12, MUTED, MONO, "start")

# Decision 1 → 통과 → Decision 2
d.arrow([(SX, D1_Y + DH), (SX, D2_Y - DH - 2)], OK, "ok", 1.4)
d.t(SX + 16, 322, "50 · 601B", 12.5, OK, MONO, "start")

# Decision 2: maxPartHeaderSize <= 512B?
diamond(SX, D2_Y, DW, DH, "헤더 ≤ 512B?", WARN)

# Decision 2 → 실패 (601B)
d.arrow([(SX + DW, D2_Y), (FX - 2, D2_Y)], BAD, "bad", 1.4)
d.t(440, D2_Y - 10, "601B", 12.5, BAD, MONO, "middle")

d.box(FX, D2_Y - FH / 2, FW, FH, PAPER2, BAD, 1.1, 6)
d.t(FX + 14, D2_Y - 4, "SizeLimitExceededException", 12, BAD, MONO, "start", 600)
d.t(FX + 14, D2_Y + 16, "→ MaxUploadSizeExceededException", 12, MUTED, MONO, "start")

# Decision 2 → 통과 → 컨트롤러 도달 (End Oval)
PASS_Y = 464
d.arrow([(SX, D2_Y + DH), (SX, PASS_Y - 2)], OK, "ok", 1.4)
d.t(SX + 16, 444, "50파트", 12.5, OK, KR, "start")
oval(56, PASS_Y, 296, 56, "컨트롤러 도달", "50파트 처리", OK, tone=True, l1_c=OK)

# ── 실패 2갈래 → 전역 @ControllerAdvice (FOCAL ACC) ──
ADV_Y = 464
# F1 우측 외곽 우회 → ADV 상단 우측 (x=740)
d.arrow([(FX + FW, D1_Y), (892, D1_Y), (892, 436), (740, 436), (740, ADV_Y - 2)], BAD, "bad", 1.4)
# F2 하단 → ADV 상단 좌측 (x=624)
d.arrow([(624, D2_Y + FH / 2), (624, ADV_Y - 2)], BAD, "bad", 1.4)

# Focal Box: GlobalExceptionHandler (@ControllerAdvice)
d.o.append(
    f'<rect x="{FX}" y="{ADV_Y}" width="{FW}" height="{FH}" rx="6" '
    f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>'
)
d.t(FX + FW / 2, ADV_Y + 24, "@ControllerAdvice", 13, ACC, MONO, "middle", 600)
d.t(FX + FW / 2, ADV_Y + 44, "공통 예외 포착", 12.5, MUTED, KR, "middle")

# Focal Arrow → 최종 HTTP 200 마스킹 응답 (End Oval)
OUT_Y = 568
d.arrow([(FX + FW / 2, ADV_Y + FH), (FX + FW / 2, OUT_Y - 2)], ACC, "acc", 1.5)
d.t(FX + FW / 2 + 16, 548, "400·413 마스킹", 12.5, ACC, KR, "start")

oval(FX, OUT_Y, FW, 56, "HTTP 200 · APP500", "로그 확인 필수", BAD, tone=True, l1_fam=MONO, l1_c=BAD)

# ── 범례 ──
LEGEND_Y = 648
d.legend(LEGEND_Y, [
    ("요청 입력", INFO),
    ("파서 검사", WARN),
    ("통과", OK),
    ("제한 초과", BAD),
    ("200 마스킹", ACC),
])

d.save("02-01.multipart-hardening-masking.svg")
print("saved 02-01.multipart-hardening-masking.svg")
