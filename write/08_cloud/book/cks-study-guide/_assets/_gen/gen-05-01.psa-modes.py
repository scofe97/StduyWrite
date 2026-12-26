# 05-01 §2 — 파드 생성 요청이 PSA 에서 enforce 위반 여부로 분기해 거절(+audit, warn 없음) 또는 허용(+audit·warn 동시 가능)으로 처리된다.
# 본문 근거: 이 노트 §2 「2. 네임스페이스 파드 기준과 PSA」.
# 검증 근거: kubernetes v1.35.0 staging/src/k8s.io/pod-security-admission/admission/admission.go L494-L522 원문 대조 —
#            enforce 가 거절해도 audit 주석은 남고, response.Allowed 일 때만 warn 경고를 덧붙인다.
# 공식 근거: kubernetes.io 「Pod Security Admission」 및 Kubernetes v1.35.0 admission.go.
# 타입 스펙: type-flowchart — enforce 위반 분기 뒤 거절(+audit)과 허용(+audit·warn 동시 적용) 경로.
import sys; sys.path.insert(0, ".")
from dd import D, esc, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO


class D12(D):
    """공용 dd.py 수정 없이 폭 920 에서 모든 한글 라벨을 12px(1.30%) 이상으로 유지한다."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.t(12, 74, lead, 12, MUTED, KR, "start")

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            s.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w_est = sum(12.0 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += 44 + round(w_est)


W, H = 920, 452
assert W % 4 == 0 and H % 4 == 0

d = D12(
    W, H,
    "CKS STUDY GUIDE · 05-01 §2",
    "위반 파드가 PSA 모드별로 처리되는 길",
    "파드 생성 요청이 Pod Security Admission 에서 enforce 위반 여부에 따라 분기하는 도식이다. "
    "enforce 위반이면 403 으로 거절되고 audit 주석만 남으며 warn 경고는 붙지 않는다. "
    "enforce 를 통과하면 요청이 허용되며 audit 주석과 warn 경고가 동시에 적용될 수 있다.",
    "모드마다 따로 검사합니다. enforce 가 거절하면 감사 주석은 남고 warn 경고는 붙지 않습니다",
)


def node(x, y, w, h, title, sub, c, sw=1.2, r=6, sub_mono=False):
    d.tone(x, y, w, h, c, r, "14", sw)
    d.t(x + w / 2, y + 32, title, 13, INK, KR, "middle", 600)
    d.t(x + w / 2, y + 56, sub, 12, MUTED, MONO if sub_mono else KR)


# 1 시작 -> 2 PSA 어드미션
MID_Y = 236
node(24, 198, 152, 76, "1 시작: Pod 생성", "kubectl apply", INFO, r=14, sub_mono=True)
node(220, 198, 192, 76, "2 PSA 어드미션", "네임스페이스 · PSS 대조", ACC, sw=1.4, r=6, sub_mono=False)
d.arrow([(178, MID_Y), (218, MID_Y)], MUTED, "ar", 1.5)

# 분기점 x=444: enforce 위반(위) vs enforce 통과(아래)
# 3a enforce 위반 -> 요청 거절 (+audit, warn 없음)
d.tone(484, 96, 412, 88, BAD, 6, "14", 1.2)
d.t(500, 124, "3a enforce 위반 · 요청 거절", 13, INK, KR, "start", 600)
d.t(500, 148, "403 Forbidden 반환 (파드 미생성)", 12, MUTED, KR, "start")
d.t(500, 170, "audit 위반 시 감사 주석 기록 · warn 경고 없음", 12, BAD, KR, "start")

# 3b enforce 통과 -> 요청 허용 -> 4a audit & 4b warn 동시 적용 가능 구획
d.tone(484, 268, 148, 72, OK, 6, "14", 1.2)
d.t(558, 298, "3b enforce 통과", 13, INK, KR, "middle", 600)
d.t(558, 322, "요청 허용 · 저장", 12, MUTED, KR, "middle")

# 동시 적용 구획 (4a audit + 4b warn)
d.o.append(
    f'<rect x="676" y="204" width="220" height="184" rx="8" '
    f'fill="{SOFT}08" stroke="{SOFT}" stroke-width="0.9" stroke-dasharray="5 4"/>'
)
d.t(688, 224, "동시 적용 가능 (허용 시)", 12, MUTED, KR, "start", 600)

d.tone(688, 236, 196, 64, INFO, 6, "14", 1.2)
d.t(702, 262, "4a audit 위반 시", 13, INK, KR, "start", 600)
d.t(702, 286, "감사 로그 주석 기록", 12, MUTED, KR, "start")

d.tone(688, 312, 196, 64, WARN, 6, "14", 1.2)
d.t(702, 338, "4b warn 위반 시", 13, INK, KR, "start", 600)
d.t(702, 362, "사용자 콘솔 경고 표시", 12, MUTED, KR, "start")

# 직각 연결 화살표 (중립 스템 뒤 색 분기)
d.path(f"M 414 {MID_Y} L 444 {MID_Y}", MUTED, 1.5)
d.arrow([(444, MID_Y), (444, 140), (482, 140)], BAD, "bad", 1.5)
d.arrow([(444, MID_Y), (444, 304), (482, 304)], OK, "ok", 1.5)

d.path("M 634 304 L 656 304", MUTED, 1.5)
d.arrow([(656, 304), (656, 268), (686, 268)], INFO, "info", 1.5)
d.arrow([(656, 304), (656, 344), (686, 344)], WARN, "warn", 1.5)

LEG_Y = 404
assert LEG_Y + 48 == H
d.legend(LEG_Y, [
    ("검사 지점", ACC),
    ("거절", BAD),
    ("허용", OK),
    ("감사 기록", INFO),
    ("콘솔 경고", WARN),
])

d.save("05-01.psa-modes.svg")
