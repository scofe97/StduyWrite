# 05-01 §3 — Gatekeeper 는 ConstraintTemplate 과 Constraint 를 먼저 등록해 두고, 생성·수정 요청 중 match 에 걸리는 대상을 웹훅이 판정한다.
# 본문 근거: 이 노트 §3 「3. OPA Gatekeeper 정책」.
# 검증 근거: kind v1.35.0 에 Gatekeeper v3.23.1 을 설치해 K8sRequiredLabels 템플릿과 Constraint 를 적용했고,
#            app 레이블 없는 네임스페이스 생성이 validation.gatekeeper.sh 웹훅에서 Forbidden 으로 거절되는 것을 확인.
# 공식 근거: open-policy-agent.github.io/gatekeeper 「How to use Gatekeeper」 및 v3.23.1 deploy/gatekeeper.yaml.
# 타입 스펙: type-swimlane — 정책 등록 레인과 요청 판정 레인.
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


W, H = 920, 456
assert W % 4 == 0 and H % 4 == 0

d = D12(
    W, H,
    "CKS STUDY GUIDE · 05-01 §3",
    "Gatekeeper 정책이 요청을 막는 길",
    "위 레인은 ConstraintTemplate 에서 CRD 가 만들어지고 Constraint 객체가 등록되는 사전 준비 순서이고, "
    "아래 레인은 app 레이블이 없는 governed-ns 네임스페이스 생성 요청이 인증·인가를 지나 "
    "Gatekeeper 웹훅에서 등록된 Constraint 에 걸려 403 Forbidden 으로 거절되는 판정 순서이다.",
    "먼저 규칙을 등록해 두면, 이후 생성·수정 요청 중 match 에 걸리는 대상이 웹훅에서 판정됩니다",
)

BW, BH, PITCH, X0 = 196, 76, 224, 24
LANE_X, LANE_W, LANE_H = 12, 896, 132
A_Y, S_Y = 96, 252


def lane(y, name):
    d.o.append(
        f'<rect x="{LANE_X}" y="{y}" width="{LANE_W}" height="{LANE_H}" rx="8" '
        f'fill="{SOFT}0A" stroke="{SOFT}" stroke-width="0.9"/>'
    )
    d.t(LANE_X + 14, y + 24, name, 12, MUTED, KR, "start", 600)


def lane_steps(y, items):
    by = y + 40
    for i, (title, sub, c, sub_kr) in enumerate(items):
        x = X0 + i * PITCH
        d.tone(x, by, BW, BH, c, 6, "14", 1.4 if c == ACC else 1.1)
        d.t(x + BW / 2, by + 32, title, 13, INK, KR, "middle", 600)
        sub_sz = 12 if sub_kr else 11
        sub_fam = KR if sub_kr else MONO
        d.t(x + BW / 2, by + 56, sub, sub_sz, MUTED, sub_fam)
        if i < len(items) - 1:
            d.arrow([(x + BW + 2, by + BH // 2), (x + PITCH - 2, by + BH // 2)], MUTED, "ar", 1.4)


lane(A_Y, "A. 정책 등록 (사전 준비)")
lane_steps(A_Y, [
    ("1 ConstraintTemplate", "Rego + 스키마", INFO, True),
    ("2 CRD 생성", "K8sRequiredLabels", INFO, False),
    ("3 Constraint 등록", "labels: [app]", OK, False),
])

lane(S_Y, "B. 요청 판정 (생성·수정 어드미션 평가)")
lane_steps(S_Y, [
    ("4 시작: create ns", "governed-ns (app 없음)", INFO, True),
    ("5 인증 · 인가 통과", "kube-apiserver", INFO, False),
    ("6 어드미션 웹훅", "validation.gatekeeper.sh", ACC, False),
    ("7 이 예는 거절", "403 · 충족 시 저장", BAD, True),
])

# 레인 간 정책 참조 화살표 (3 Constraint 등록 -> 6 어드미션 웹훅, 길이 76px; 가로 화살표 24px >= 1/4)
CX3 = X0 + 2 * PITCH + BW // 2  # 570
d.arrow([(CX3, A_Y + 40 + BH + 2), (CX3, S_Y + 40 - 2)], OK, "ok", 1.5, dash="5 4")
d.t(CX3 + 12, 244, "정책 참조", 12, OK, KR, "start", 600)

LEG_Y = 408
assert LEG_Y + 48 == H
d.legend(LEG_Y, [("요청과 준비", INFO), ("정책 등록", OK), ("웹훅 규칙 평가", ACC), ("위반 거절", BAD)])
d.save("05-01.gatekeeper-admission.svg")
