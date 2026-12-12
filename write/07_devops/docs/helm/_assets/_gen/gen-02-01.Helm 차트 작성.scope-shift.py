# 타입 스펙: type-nested
# 4절 조건문과 반복문 컨텍스트 — with·range 블록에서 . 이동과 $ 루트 참조
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 900, 464

d = D(W, H, "HELM · TEMPLATE SCOPE",
      "with·range 블록의 컨텍스트 이동과 $ 루트 참조",
      "루트 컨텍스트($) 안에서 with 와 range 가 현재 점(.)을 하위 값으로 좁히고, $ 는 루트 .Release.Name 을 유지하는 중첩 구조",
      lead="if 는 루트(.) 유지 · with 와 range 는 블록 안에서 . 을 좁히므로 루트 값은 $ 로 참조")

# ── Level 1: 최상위 루트 컨텍스트 ($) ────────────────────────────────────
OX, OY, OW, OH = 24, 104, 852, 288
d.o.append(f'<rect x="{OX}" y="{OY}" width="{OW}" height="{OH}" rx="8" fill="{PAPER2}" stroke="rgba(191,192,192,0.38)" stroke-width="1.2"/>')
# 상단 테두리 마스크 + eyebrow 라벨
d.o.append(f'<rect x="{OX + 16}" y="{OY - 8}" width="112" height="16" fill="{PAPER}"/>')
d.t(OX + 22, OY + 4, "ROOT SCOPE ($)", 8, MUTED, MONO, "start", 600)

# 루트 값 영역 (상단 바)
# Focal 1곳: $ 루트 기준점 (.Release.Name)
RX, RY, RW, RH = 48, 128, 300, 56
d.tone(RX, RY, RW, RH, ACC, 6, "14", 1.4)
d.t(RX + 14, RY + 22, "$  루트 기준점", 13, ACC, KR, "start", 600)
d.t(RX + 14, RY + 42, '.Release.Name: "hl-cht-demo"', 12, INK, MONO, "start")

# 루트 하위 값 요약 (Values + if 유지)
VX, VY, VW, VH = 372, 128, 480, 56
d.box(VX, VY, VW, VH, PAPER, RULE, 1.0)
d.t(VX + 14, VY + 22, ".Values.appConfig · .Values.extraEnv", 12, INFO, MONO, "start", 600)
d.t(VX + 14, VY + 42, 'if .Values.appConfig.envName  →  . 유지', 12, MUTED, KR, "start")

# ── Level 2 (좌): with .Values.appConfig ─────────────────────────────────
LX, LY, LW, LH = 48, 224, 388, 148
d.o.append(f'<rect x="{LX}" y="{LY}" width="{LW}" height="{LH}" rx="8" fill="{PAPER}" stroke="{INFO}" stroke-width="1.2"/>')
d.o.append(f'<rect x="{LX + 16}" y="{LY - 8}" width="144" height="16" fill="{PAPER2}"/>')
d.t(LX + 22, LY + 4, "WITH (.Values.appConfig)", 8, INFO, MONO, "start", 600)

d.t(LX + 16, LY + 28, '.  =  appConfig (envName · message)', 12, INFO, MONO, "start", 600)
d.line(LX + 16, LY + 40, LX + LW - 16, LY + 40, RULE, 0.8)

# with 내부 참조 3줄
d.t(LX + 16, LY + 66, ".message", 12, INK, MONO, "start")
d.t(LX + 168, LY + 66, '→  "initial-v1"', 12, OK, MONO, "start", 600)

d.t(LX + 16, LY + 96, ".Release.Name", 12, INK, MONO, "start")
d.t(LX + 168, LY + 96, "→  nil pointer", 12, BAD, MONO, "start", 600)

d.t(LX + 16, LY + 126, "$.Release.Name", 12, ACC, MONO, "start", 600)
d.t(LX + 168, LY + 126, '→  "hl-cht-demo"', 12, ACC, MONO, "start", 600)

# ── Level 2 (우): range .Values.extraEnv ─────────────────────────────────
NX, NY, NW, NH = 464, 224, 388, 148
d.o.append(f'<rect x="{NX}" y="{NY}" width="{NW}" height="{NH}" rx="8" fill="{PAPER}" stroke="{INFO}" stroke-width="1.2"/>')
d.o.append(f'<rect x="{NX + 16}" y="{NY - 8}" width="144" height="16" fill="{PAPER2}"/>')
d.t(NX + 22, NY + 4, "RANGE (.Values.extraEnv)", 8, INFO, MONO, "start", 600)

d.t(NX + 16, NY + 28, ".  =  항목 1개 (APP_MODE / LOG_LEVEL)", 12, INFO, KR, "start", 600)
d.line(NX + 16, NY + 40, NX + NW - 16, NY + 40, RULE, 0.8)

# range 내부 참조 2줄
d.t(NX + 16, NY + 68, ".name / .value", 12, INK, MONO, "start")
d.t(NX + 168, NY + 68, "→  APP_MODE / standalone", 12, OK, MONO, "start", 600)

d.t(NX + 16, NY + 104, "$.Release.Name", 12, ACC, MONO, "start", 600)
d.t(NX + 168, NY + 104, '→  "hl-cht-demo"', 12, ACC, MONO, "start", 600)

# ── $ 루트 참조 화살표 (내부 블록 → $ 루트 기준점) ──────────────────────
# 좌측 with -> 루트 $ (수직 직선, 마스크 오른쪽 파란 변에서 출발)
d.arrow([(240, LY), (240, RY + RH + 2)], ACC, "acc", 1.4)
d.t(252, (LY + RY + RH) // 2 + 4, "$ 루트 참조", 12, ACC, KR, "start", 600)

# 우측 range -> 루트 $ (ㄷ자 직각 경로: 위로 20 -> 왼쪽 -> 루트 $ 하단)
d.arrow([(664, NY), (664, 204), (324, 204), (324, RY + RH + 2)], ACC, "acc", 1.4)
d.t(496, 198, "$ 로 루트 도달", 12, ACC, KR, "middle", 600)

# ── 범례 ────────────────────────────────────────────────────────────────
LEG_Y = 416
d.legend(LEG_Y, [
    ("$ 루트 기준점", ACC),
    ("내부 스코프 (.)", INFO),
    ("정상 참조", OK),
    ("스코프 이탈 오류", BAD),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "02-01.Helm 차트 작성.scope-shift.svg")
d.save(out_path)
print("ok gen-Helm 차트 작성.scope-shift")
