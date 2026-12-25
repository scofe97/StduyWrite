#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-state
"""이미지 메타데이터 상태 전이(INITIATED~PUBLISHED)와 만료·거부·DLQ 분기 및 재시도 가드.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _home = pathlib.Path(str(pathlib.Path.home()).split("/.agy-homes/")[0])
    _prim = _home / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 980, 500
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "STATE MACHINE · IMAGE ASSET LIFECYCLE",
    "이미지 메타데이터 상태 전이와 실패·재시도 분기",
    "POST /images/presign 호출로 INITIATED 상태가 열리고 업로드 완료 이벤트로 UPLOADED, 격리 검증 SCANNING, "
    "비동기 변환 PROCESSING 을 거쳐 PUBLISHED 로 끝난다. 미완료 만료는 EXPIRED, 위변조·유해 차단은 REJECTED, "
    "SCANNING·PROCESSING 재시도 3회 소진은 FAILED_DLQ 로 분기하며 SCANNING·PROCESSING 은 retry<3 조건에서만 재시도한다.",
    lead="업로드부터 공개까지 5개 주 상태를 멱등하게 전이하고, 만료·보안 거부·DLQ 실패를 별도 종료 상태로 격리합니다",
)

# 시작 요청 트리거
d.t(16, 108, "시작: POST /images/presign", 13, INFO, KR, "start", 600)

Y = 148
NH = 76
CY = Y + NH // 2  # 186

# 시작 점 (State Machine Start dot)
d.o.append(f'<circle cx="20" cy="{CY}" r="6" fill="{INK}"/>')

# 주 상태 좌표 (x stride = 176, 폭 124, 사이 간격 52)
states = [
    ("INITIATED", 76, 124, "URL 발급", "TTL 5분", INFO, False),
    ("UPLOADED", 252, 124, "Quarantine 저장", "S3 Event 수신", INFO, False),
    ("SCANNING", 428, 124, "매직·EXIF 제거", "AV · 모더레이션", ACC, True),
    ("PROCESSING", 604, 124, "WebP·3종 변환", "Public 승격", INFO, False),
    ("PUBLISHED", 780, 124, "CDN 서빙 가능", "공개 URL 확정", OK, False),
]

# 종료 점 (State Machine End ringed dot)
END_CX = 956

# 1. 화살표 먼저 그림 (z-order: 직각 경로만)
# 1 발급: Start -> INITIATED
d.arrow([(26, CY), (76, CY)], INFO, "info", 1.5)
d.t(51, CY - 14, "1 발급", 13, INFO, KR, "middle", 600)

# 2 POST: INITIATED -> UPLOADED
d.arrow([(200, CY), (252, CY)], INFO, "info", 1.5)
d.t(226, CY - 14, "2 POST", 11, INFO, MONO, "middle", 600)

# 3 수신: UPLOADED -> SCANNING (Focal 진입)
d.arrow([(376, CY), (428, CY)], ACC, "acc", 1.6)
d.t(402, CY - 14, "3 수신", 13, ACC, KR, "middle", 600)

# 4 통과: SCANNING -> PROCESSING
d.arrow([(552, CY), (604, CY)], INFO, "info", 1.5)
d.t(578, CY - 14, "4 통과", 13, INFO, KR, "middle", 600)

# 5 승격: PROCESSING -> PUBLISHED
d.arrow([(728, CY), (780, CY)], OK, "ok", 1.5)
d.t(754, CY - 14, "5 승격", 13, OK, KR, "middle", 600)

# PUBLISHED -> End dot
d.arrow([(904, CY), (END_CX - 12, CY)], OK, "ok", 1.5)

# 7a / 7b 재시도 루프 (SCANNING·PROCESSING 위, WARN dashed)
d.arrow([(462, Y), (462, 116), (518, 116), (518, Y)], WARN, "warn", 1.4, "4 3")
d.t(490, 104, "7a [retry<3]", 11, WARN, MONO, "middle", 600)

d.arrow([(638, Y), (638, 116), (694, 116), (694, Y)], WARN, "warn", 1.4, "4 3")
d.t(666, 104, "7b [retry<3]", 11, WARN, MONO, "middle", 600)

# 하단 실패·종료 분기
FY = 332
# 6a: INITIATED -> EXPIRED
d.arrow([(138, Y + NH), (138, FY)], WARN, "warn", 1.5)
d.t(150, 282, "6a TTL 초과", 13, WARN, KR, "start", 600)

# 6b: SCANNING -> REJECTED
d.arrow([(474, Y + NH), (474, FY)], BAD, "bad", 1.5)
d.t(462, 282, "6b 스캔·매직 실패", 13, BAD, KR, "end", 600)

# 6c: SCANNING / PROCESSING -> FAILED_DLQ (retry>=3 공통 버스 합류)
BUS_Y = 272
d.arrow([(532, Y + NH), (532, BUS_Y), (666, BUS_Y)], BAD, None, 1.5)
d.o.append(f'<circle cx="666" cy="{BUS_Y}" r="3" fill="{BAD}"/>')
d.arrow([(666, Y + NH), (666, FY)], BAD, "bad", 1.5)
d.t(599, BUS_Y - 10, "6c", 11, BAD, MONO, "middle", 600)
d.t(678, 304, "6c [retry>=3]", 11, BAD, MONO, "start", 600)

# 2. 주 상태 상자
for name, x, w, l1, l2, col, focal in states:
    cx = x + w // 2
    if focal:
        d.tone(x, Y, w, NH, ACC, r=8, op="18", sw=1.5)
        t_col = ACC
    elif col == OK:
        d.tone(x, Y, w, NH, OK, r=8, op="12", sw=1.2)
        t_col = OK
    else:
        d.tone(x, Y, w, NH, INFO, r=8, op="10", sw=1.1)
        t_col = INK
    d.t(cx, Y + 24, name, 12, t_col, MONO, "middle", 600)
    d.t(cx, Y + 46, l1, 13, INK if focal else MUTED, KR, "middle")
    d.t(cx, Y + 66, l2, 13, MUTED, KR, "middle")

# 종료 링 도트
d.o.append(f'<circle cx="{END_CX}" cy="{CY}" r="8" fill="none" stroke="{OK}" stroke-width="1.6"/>')
d.o.append(f'<circle cx="{END_CX}" cy="{CY}" r="4.5" fill="{OK}"/>')

# 3. 하단 실패·만료 상자
fails = [
    ("EXPIRED", 36, 204, "업로드 미완료·세션 만료", "(삭제 대상 없음)", WARN),
    ("REJECTED", 416, 148, "위변조·유해 차단", "격리 원본 삭제", BAD),
    ("FAILED_DLQ", 592, 148, "재시도 3회 소진", "DLQ · 수동 복구", BAD),
]
for name, x, w, l1, l2, col in fails:
    cx = x + w // 2
    d.tone(x, FY, w, NH, col, r=8, op="14", sw=1.2)
    d.t(cx, FY + 24, name, 12, col, MONO, "middle", 600)
    d.t(cx, FY + 46, l1, 13, INK, KR, "middle")
    d.t(cx, FY + 66, l2, 13, MUTED, KR, "middle")

LEG_Y = 452
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("진행 상태", INFO),
        ("검증 관문", ACC),
        ("공개 완료", OK),
        ("만료·재시도", WARN),
        ("거부·DLQ", BAD),
    ],
)

out = ASSETS / "01-01.image-asset-state.svg"
d.save(str(out))
print("wrote", out.name)
