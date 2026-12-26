# 05-01 §1 — 파드 수준 securityContext 와 컨테이너 수준 securityContext 가 겹치면 컨테이너 값이 이긴다.
# 본문 근거: 이 노트 §1 「1. securityContext 권한」.
# 검증 근거: kind v1.35.0(kubectl 1.33)에서 파드 runAsUser 1000·runAsGroup 3000·fsGroup 2000, 컨테이너 runAsUser 1500 으로
#            파드를 띄우고 `id` 가 uid=1500 gid=3000 groups=2000,3000 을 내는 것을 확인.
# 공식 근거: kubernetes.io 「Configure a Security Context for a Pod or Container」 — 컨테이너 설정은 겹칠 때 파드 설정을 덮어쓴다.
# 타입 스펙: type-data-flow — 컨테이너 우선값과 파드 기본값이 선 교차 없이 프로세스 실제 값(uid·gid·groups)으로 합쳐진다.
import sys; sys.path.insert(0, ".")
from dd import D, esc, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO


class D12(D):
    """공용 dd.py 수정 없이 폭 880 에서 모든 한글 라벨을 12px(1.36%) 이상으로 유지한다."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.t(12, 74, lead, 12, MUTED, KR, "start")

    def pill(s, cx, cy, txt, c=ACC, size=12, pad=9):
        w = sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt)) + pad * 2
        s.o.append(
            f'<rect x="{cx - w / 2:.1f}" y="{cy - 12}" width="{w:.1f}" height="24" rx="9" '
            f'fill="{PAPER}" stroke="{c}" stroke-width="1.0"/>'
        )
        s.t(cx, cy + 4, txt, size, c, KR, "middle", 600)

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


W, H = 880, 444
assert W % 4 == 0 and H % 4 == 0

d = D12(
    W, H,
    "CKS STUDY GUIDE · 05-01 §1",
    "securityContext 가 합쳐지는 길",
    "user-id 파드 스펙을 제출하면 컨테이너의 runAsUser 1500 이 파드의 runAsUser 1000 을 덮어쓰고, "
    "겹치지 않는 파드의 runAsGroup 3000 은 gid 로, fsGroup 2000 은 groups 보조 그룹으로 적용된다.",
    "같은 필드가 겹치면 컨테이너 값이 이기고, 겹치지 않는 필드는 파드 값이 그대로 남습니다",
)

# 시작 요청 표시
d.t(24, 108, "시작: user-id 파드 스펙 제출", 12, INFO, KR, "start", 600)

PX, PW = 24, 308
RX, RW = 488, 368

# 1 컨테이너 카드 (상단: uid 로 직선 연결해 선 교차 제거)
d.tone(PX, 124, PW, 80, OK, 6, "14", 1.2)
d.t(PX + 14, 150, "1 컨테이너 securityContext", 13, INK, KR, "start", 600)
d.t(PX + 14, 184, "runAsUser", 12, MUTED, MONO, "start")
d.t(PX + PW - 14, 184, "1500", 12, INK, MONO, "end", 600)

# 2 파드 카드 (하단: runAsGroup -> gid, fsGroup -> groups 교차 없이 상승 연결)
d.tone(PX, 224, PW, 144, INFO, 6, "14", 1.2)
d.t(PX + 14, 250, "2 파드 spec.securityContext", 13, INK, KR, "start", 600)

pod_rows = [
    (284, "runAsUser", "1000 (덮어쓰임)", MUTED, True),
    (316, "runAsGroup", "3000", INK, False),
    (348, "fsGroup", "2000", INK, False),
]
for ry, k, v, vc, is_kr in pod_rows:
    d.t(PX + 14, ry, k, 12, MUTED, MONO, "start")
    d.t(PX + PW - 14, ry, v, 12, vc, KR if is_kr else MONO, "end")

# 결과 카드 (focal, 우측)
d.tone(RX, 124, RW, 244, ACC, 6, "14", 1.4)
d.t(RX + 14, 150, "3 컨테이너 실제 값 (id 결과)", 13, INK, KR, "start", 600)

res_rows = [
    (184, "uid=1500", "컨테이너 runAsUser 우선 적용"),
    (248, "gid=3000", "미지정 · 파드 runAsGroup 상속"),
    (312, "groups=2000,3000", "파드 fsGroup + 기본 gid 합류"),
]
for ry, k, v in res_rows:
    d.t(RX + 14, ry, k, 12, INK, MONO, "start", 600)
    d.t(RX + 14, ry + 20, v, 12, MUTED, KR, "start")

# 교차 없는 직각 화살표 3개 (길이: 152, 220, 188 — 비율 0.69 >= 0.25)
# (a) 컨테이너 runAsUser 1500 -> uid=1500 (y=180 직선)
d.arrow([(PX + PW + 2, 180), (RX - 2, 180)], ACC, "acc", 1.6)
d.pill(408, 152, "덮어씀", ACC, 12)

# (b) 파드 runAsGroup 3000 -> gid=3000 (x=388 에서 y=312 -> y=244)
d.arrow([(PX + PW + 2, 312), (388, 312), (388, 244), (RX - 2, 244)], INFO, "info", 1.5)

# (c) 파드 fsGroup 2000 -> groups=2000,3000 (x=428 에서 y=344 -> y=308)
d.arrow([(PX + PW + 2, 344), (428, 344), (428, 308), (RX - 2, 308)], INFO, "info", 1.5)

LEG_Y = 396
assert LEG_Y + 48 == H
d.legend(LEG_Y, [("컨테이너 우선값", OK), ("파드 기본값", INFO), ("덮어쓰기 · 최종 결과", ACC)])
d.save("05-01.security-context-merge.svg")
