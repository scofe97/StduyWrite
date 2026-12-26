# 04-01 §4 — AppArmor 와 seccomp 는 프로파일을 노드에 먼저 두고, 파드가 이름이나 상대 경로로 가리킨다.
# 본문 근거: 이 노트 §4 「커널 하드닝 도구」.
# 검증 근거: kind v1.35.0 워커 노드(arm64)에서 seccompProfile Localhost(profiles/mkdir-violation.json)가 mkdir 을
#            Operation not permitted 로 막는 것을 확인. AppArmor 는 apparmor_parser -Q -T 파싱과 appArmorProfile 필드의
#            서버 dry-run 수용을 확인했고, 이 커널에서는 AppArmor 가 꺼져 있어 강제 적용은 돌리지 않았다.
# 공식 근거: kubernetes.io 「Restrict a Container's Access to Resources with AppArmor」·「Restrict a Container's Syscalls with seccomp」.
# 타입 스펙: type-swimlane — 시작 트리거에서 AppArmor(A1~A4)와 seccomp(B1~B4) 두 레인이 같은 네 단계를 밟는다.
import sys; sys.path.insert(0, ".")
from dd import D, esc, ACC, MUTED, SOFT, INK, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO


class D12(D):
    """공용 dd.py 수정 없이 폭 920 이하에서 lead·legend 한글을 12px 이상으로 유지한다."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w = sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += int(w) + 52


W, H = 920, 504
d = D12(W, H, "CKS STUDY GUIDE · 04-01 §4",
        "프로파일이 파드에 닿는 길",
        "커널 하드닝 프로파일 적용 요청에서 시작해 AppArmor(A1~A4)와 seccomp(B1~B4) 두 레인이 "
        "파일 작성, 모든 대상 노드 적재·배치, 파드 참조, 커널 강제 차단의 네 단계를 거치는 경로를 나란히 보인 도식이다.",
        "시작: 커널 하드닝 프로파일 적용 · 두 도구 모두 모든 대상 노드에 먼저 두고 파드가 이름이나 경로로 가리킵니다")

# 시작 요청(트리거) 배지
d.tone(12, 92, 224, 28, INFO, 14, "14", 1.1)
d.t(124, 110, "시작: 커널 하드닝 프로파일 적용", 12, INFO, KR, "middle", 600)

BW, BH, PITCH, X0 = 184, 86, 216, 64
LANE_X, LANE_W, LANE_H = 52, 856, 144
A_Y, S_Y = 136, 296


def lane(y, name):
    d.o.append(f'<rect x="{LANE_X}" y="{y}" width="{LANE_W}" height="{LANE_H}" rx="8" fill="{SOFT}0A" stroke="{SOFT}" stroke-width="0.9"/>')
    d.t(LANE_X + 12, y + 22, name, 12, MUTED, KR, "start", 600)


def lane_steps(y, items, nums):
    by = y + 42
    for i, (title, subs, c) in enumerate(items):
        x = X0 + i * PITCH
        d.tone(x, by, BW, BH, c, 6, "14", 1.2)
        if len(subs) == 1:
            d.t(x + BW / 2, by + 34, title, 13, INK, KR, "middle", 600)
            d.t(x + BW / 2, by + 60, subs[0], 11, MUTED, MONO)
        else:
            d.t(x + BW / 2, by + 28, title, 13, INK, KR, "middle", 600)
            d.t(x + BW / 2, by + 52, subs[0], 11, MUTED, MONO)
            d.t(x + BW / 2, by + 70, subs[1], 11, MUTED, MONO)
        if i < 3:
            ay = by + BH // 2
            d.path(f"M {x + BW + 2} {ay} L {x + PITCH - 2} {ay}", MUTED, 1.4, m="ar")
            d.t(x + BW + (PITCH - BW) / 2, ay - 10, nums[i], 11, MUTED, MONO, "middle", 600)


lane(A_Y, "AppArmor · A1~A4")
lane_steps(A_Y, [
    ("A1 프로파일 파일 작성", ["/etc/apparmor.d/"], INFO),
    ("A2 모든 대상 노드 적재", ["apparmor_parser"], INFO),
    ("A3 이름으로 참조", ["appArmorProfile"], WARN),
    ("A4 금지 접근 차단", ["deny network,"], BAD),
], ["2", "3", "4"])

lane(S_Y, "seccomp · B1~B4")
lane_steps(S_Y, [
    ("B1 프로파일 JSON 작성", ["mkdir-violation.json"], INFO),
    ("B2 모든 대상 노드 배치", ["/var/lib/kubelet/seccomp/", "profiles/"], INFO),
    ("B3 상대 경로 참조", ["seccompProfile"], WARN),
    ("B4 시스템 콜 차단", ["SCMP_ACT_ERRNO"], BAD),
], ["2", "3", "4"])

# 시작 알약 → A1·B1 연결(화살표 1)
ay_a = A_Y + 42 + BH // 2
ay_b = S_Y + 42 + BH // 2
d.path(f"M 28 120 L 28 {ay_a} L {X0 - 2} {ay_a}", INFO, 1.4, m="info")
d.path(f"M 28 {ay_a} L 28 {ay_b} L {X0 - 2} {ay_b}", INFO, 1.4, m="info")
d.t(40, ay_a - 10, "1", 11, INFO, MONO, "middle", 600)
d.t(40, ay_b - 10, "1", 11, INFO, MONO, "middle", 600)

d.legend(456, [("노드에서 준비", INFO), ("파드 매니페스트 참조", WARN), ("커널 강제 차단", BAD)])
d.save("04-01.lsm-profile-path.svg")
