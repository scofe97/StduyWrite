# 05-01 전체 요약 — 파드 보안 3층(securityContext → PSA → OPA Gatekeeper)과 별도 경계인 CI Conftest 사전 검사 지도.
# 본문 근거: 이 노트의 「파드 권한이 정해지고 검사받는 길」 표와 §1~§3(Conftest 포함).
# 타입 스펙: type-layers — 파드 보안 3층이 앞 층의 구멍을 순서대로 메우고, CI 파일 사전 검사는 별도 경계에 분리한 구조.
import sys; sys.path.insert(0, ".")
from dd import D, esc, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO


class D12(D):
    """공용 dd.py 수정 없이 lead·legend 한글을 12px(폭 920 기준 1.30%)으로 유지한다."""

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


W, H = 920, 564
assert W % 4 == 0 and H % 4 == 0

d = D12(
    W, H,
    "CKS STUDY GUIDE · 05-01",
    "파드 보안 3층 방어와 CI 사전 검사 지도",
    "클러스터 안의 파드 보안은 매니페스트 securityContext 선언, 내장 Pod Security Admission, "
    "OPA Gatekeeper 조직 정책 세 층이 앞 층의 구멍을 차례로 메우고, "
    "클러스터 밖의 CI 워크플로우 파일은 별도 경계에서 Conftest 로 PR 병합 전에 검사한다.",
    "파드 보안은 선언(§1) · 내장 PSA(§2) · Gatekeeper(§3) 3층이 메우고, CI 파일은 별도 경계에서 검사합니다",
)

# 구획 1: 클러스터 파드 보안 3층
ZX, ZW = 24, 872
d.o.append(
    f'<rect x="{ZX}" y="92" width="{ZW}" height="296" rx="8" '
    f'fill="{SOFT}08" stroke="{SOFT}" stroke-width="0.9"/>'
)
d.t(ZX + 16, 114, "클러스터 파드 보안 3층 (앞 층의 구멍 보완)", 12, MUTED, KR, "start", 600)

LX, LW, LH = 40, 840, 60
Y0, STRIDE = 128, 88

pod_layers = [
    ("1층 · §1", "securityContext 선언", "runAsNonRoot: true · drop: [ALL]", "구멍: 개발자 누락", INFO, False, "설정 누락 · 위험값 잔존"),
    ("2층 · §2", "PSA 네임스페이스 기준", "enforce: restricted · warn · audit", "구멍: 3수준 고정", ACC, True, "조직 규칙 · 비-Pod 미지원"),
    ("3층 · §3", "OPA Gatekeeper 조직 정책", "ConstraintTemplate · Rego · ReplicaLimits", "잔여: 일반 Ignore · 네임스페이스 Fail", OK, False, None),
]

# 층간 잔여 위험 화살표 (길이 24px, 동일 길이 2개)
CX = LX + LW // 2  # 460
for i in range(len(pod_layers) - 1):
    y1 = Y0 + i * STRIDE + LH
    y2 = Y0 + (i + 1) * STRIDE
    d.arrow([(CX, y1 + 2), (CX, y2 - 2)], WARN, "warn", 1.4)
    gap_note = pod_layers[i][6]
    if gap_note:
        d.t(CX + 12, (y1 + y2) // 2 + 4, gap_note, 12, WARN, KR, "start")

for i, (tag, name, vals, gap, col, focal, _) in enumerate(pod_layers):
    y = Y0 + i * STRIDE
    if focal:
        d.tone(LX, y, LW, LH, ACC, r=6, op="14", sw=1.4)
    else:
        d.box(LX, y, LW, LH, PAPER2, col, sw=1.0, r=6)

    d.o.append(
        f'<rect x="{LX + 12}" y="{y + 18}" width="76" height="24" rx="4" '
        f'fill="{col}22" stroke="{col}" stroke-width="0.9"/>'
    )
    d.t(LX + 50, y + 34, tag, 12, col, KR, "middle", 700)

    d.t(LX + 104, y + 25, name, 14, ACC if focal else INK, KR, "start", 600)
    d.t(LX + 104, y + 46, vals, 11, INK if focal else MUTED, MONO, "start")
    d.t(LX + LW - 16, y + 34, gap, 12, WARN, KR, "end", 600)

# 구획 2: 별도 경계 — CI 파이프라인 파일 사전 검사 (점선 구획으로 파드 방어층과 분리)
CI_ZY = 404
d.o.append(
    f'<rect x="{ZX}" y="{CI_ZY}" width="{ZW}" height="96" rx="8" '
    f'fill="{INFO}08" stroke="{INFO}" stroke-width="0.9" stroke-dasharray="5 4"/>'
)
d.t(ZX + 16, CI_ZY + 22, "별도 경계 · CI 파이프라인 파일 사전 검사 (파드 YAML 이 아닌 워크플로우 대상)", 12, MUTED, KR, "start", 600)

CY = CI_ZY + 32
d.box(LX, CY, LW, 52, PAPER2, INFO, sw=1.0, r=6)
d.o.append(
    f'<rect x="{LX + 12}" y="{CY + 14}" width="76" height="24" rx="4" '
    f'fill="{INFO}22" stroke="{INFO}" stroke-width="0.9"/>'
)
d.t(LX + 50, CY + 30, "별도 · §3", 12, INFO, KR, "middle", 700)
d.t(LX + 104, CY + 23, "Conftest 워크플로우 검사 (PR 병합 전)", 14, INK, KR, "start", 600)
d.t(LX + 104, CY + 42, "jobs.*.container: docker.sock · --privileged", 11, MUTED, MONO, "start")
d.t(LX + LW - 16, CY + 30, "한계: 직접 apply 우회", 12, WARN, KR, "end", 600)

LEG_Y = 516
assert LEG_Y + 48 == H
d.legend(LEG_Y, [
    ("내장 핵심 관문(PSA)", ACC),
    ("선언 · CI 별도 검사", INFO),
    ("조직 정책 보완", OK),
    ("구멍 · 잔여 위험", WARN),
])

d.save("05-01.chapter-overview.svg")
