#!/usr/bin/env python3
# 타입 스펙: type-layers
# RFC 8446 §4.4.2 Certificate 메시지의 certificate_list 전송 순서와 규격 강도(MUST/SHOULD/MAY)
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, WARN, INFO, MONO, KR

W, H = 920, 508
d = D(
    W, H,
    "02_OS / REVERSE-PROXY · 01-04 · RFC 8446",
    "certificate_list 전송 순서와 규격 강도",
    "RFC 8446 제4.4.2절 Certificate 메시지의 certificate_list 배열 구조. [0] 서버 인증서는 MUST, [1] 중간 CA 인증서는 SHOULD, 루트 CA 는 MAY 생략이며 아래 층이 위 층을 서명한다.",
    lead="RFC 8446 §4.4.2 · MUST · SHOULD · MAY",
)

# 레이어 공통 치수 (4의 배수)
LX = 124          # 레이어 시작 x
LW = 760          # 레이어 폭 (124..884)
LH = 68           # 레이어 높이
GAP1 = 44         # [0]-[1] 사이 간격 (서명함 화살표 통로)
Y0 = 132          # [0] 서버 인증서 y
Y1 = Y0 + LH + GAP1  # 244  [1] 중간 CA 인증서 y
FRAME_BOT = Y1 + LH + 12  # 324  전송 목록 프레임 하단
Y2 = 368          # 루트 CA (목록 밖) y — 프레임 하단과 44px 여유

# 1. 전송 목록 외곽 프레임 ([0] + [1] 포함)
FX, FY, FW, FH = LX - 16, Y0 - 32, LW + 32, FRAME_BOT - (Y0 - 32)
d.box(FX, FY, FW, FH, PAPER, INFO, 1.0, 8)
d.t(FX + 16, FY + 20, "Certificate.certificate_list", 12, INFO, MONO, "start", 600)
d.t(FX + 232, FY + 20, "· 서버 전송 목록", 12, MUTED, KR, "start", 600)

# 2. 좌측 여백: 전송 순서 ↓ 방향 지시자 ([0] -> [1])
AX = 56
d.t(AX, Y0 + 4, "전송 순서", 12, MUTED, KR, "middle", 600)
d.arrow([(AX, Y0 + 16), (AX, Y1 + LH - 8)], MUTED, "ar", 1.5)

# 3. 레이어 사이 「서명함」 화살표 (아래 발급자가 위 인증서를 서명 — 박스보다 먼저 그림)
SIGN_X = LX + 220
# [1] 중간 CA -> [0] 서버 인증서 (길이 42px)
d.arrow([(SIGN_X, Y1), (SIGN_X, Y0 + LH + 2)], INFO, "info", 1.5)
d.t(SIGN_X + 16, Y0 + LH + GAP1 / 2 + 4, "서명함", 12, INFO, KR, "start", 600)

# 루트 CA -> [1] 중간 CA (길이 54px, 라벨은 프레임 하단 아래 여유 공간에 배치)
d.arrow([(SIGN_X, Y2), (SIGN_X, Y1 + LH + 2)], WARN, "warn", 1.5, dash="4 3")
d.t(SIGN_X + 16, FRAME_BOT + (Y2 - FRAME_BOT) / 2 + 4, "서명함", 12, WARN, KR, "start", 600)


def badge(x, y, w, txt, c):
    fam = KR if any('가' <= ch <= '힣' for ch in txt) else MONO
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="4" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
    d.t(x + w / 2, y + 16, txt, 12, c, fam, "middle", 600)


# 4. 레이어 [0] — focal (ACC): 서버(leaf) 인증서 MUST
d.tone(LX, Y0, LW, LH, ACC, r=6, op="14", sw=1.4)
d.t(LX + 36, Y0 + 40, "[0]", 14, ACC, MONO, "middle", 600)
d.line(LX + 72, Y0 + 12, LX + 72, Y0 + LH - 12, RULE, 0.9)
d.t(LX + 92, Y0 + 30, "서버 인증서 (Leaf)", 15, INK, KR, "start", 600)
d.t(LX + 92, Y0 + 52, "최종 엔티티 · 맨 앞 (TLS 버전 무관)", 12, MUTED, KR, "start")
badge(LX + LW - 116, Y0 + 22, 100, "MUST", ACC)

# 5. 레이어 [1] — INFO: 중간 CA 인증서 SHOULD
d.box(LX, Y1, LW, LH, PAPER2, INFO, 1.1, 6)
d.t(LX + 36, Y1 + 40, "[1]", 14, INFO, MONO, "middle", 600)
d.line(LX + 72, Y1 + 12, LX + 72, Y1 + LH - 12, RULE, 0.9)
d.t(LX + 92, Y1 + 30, "중간 CA 인증서", 15, INK, KR, "start", 600)
d.t(LX + 92, Y1 + 52, "바로 앞 인증서의 발급자 · TLS 1.3 에서 SHOULD 로 완화", 12, MUTED, KR, "start")
badge(LX + LW - 116, Y1 + 22, 100, "SHOULD", INFO)

# 6. 레이어 (목록 밖) — WARN 점선: 루트 CA (신뢰 앵커) MAY 생략
d.o.append(
    f'<rect x="{LX}" y="{Y2}" width="{LW}" height="{LH}" rx="6" '
    f'fill="{PAPER2}" stroke="{WARN}" stroke-width="1.1" stroke-dasharray="6 4"/>'
)
d.t(LX + 36, Y2 + 40, "목록 밖", 12, WARN, KR, "middle", 600)
d.line(LX + 72, Y2 + 12, LX + 72, Y2 + LH - 12, RULE, 0.9)
d.t(LX + 92, Y2 + 30, "루트 CA 인증서 (신뢰 앵커)", 15, INK, KR, "start", 600)
d.t(LX + 92, Y2 + 52, "TLS 와 별도 배포 · 상대 보유가 알려진 경우", 12, MUTED, KR, "start")
badge(LX + LW - 116, Y2 + 22, 100, "MAY 생략", WARN)

# 7. 범례 (아래 여유 >= 16px 확보: y=460 -> y+24=484, 508-484=24px)
d.legend(460, [
    ("MUST", ACC),
    ("SHOULD", INFO),
    ("MAY", WARN),
])

out_path = Path(__file__).resolve().parent.parent / "01-04.certificate-list.svg"
d.save(str(out_path))
print(f"ok generated {out_path.name}")
