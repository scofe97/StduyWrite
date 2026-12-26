#!/usr/bin/env python3
# 타입 스펙: type-dp-security-matrix
"""Pod Security Standards 세 등급(Privileged·Baseline·Restricted)의 차이와 Baseline 상속 행렬."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


class D12(D):
    """공용 dd.py 무수정으로 lead·legend 한글 12px(폭 920 기준 1.30%)을 보장한다."""
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.t(12, 74, lead, 12, MUTED, KR, "start")

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 100
        for lab, c in items:
            s.o.append(
                f'<rect x="{x}" y="{y+12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w_est = sum(12.0 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += 40 + round(w_est)


# 스펙 §2 결정론적 좌표 공식 (W=920, 4의 배수; Restricted 차이 행을 강조하고 동일 항목은 Baseline 상속으로 묶음)
left_pad = 12
right_pad = 36
comp_col_w = 276
comp_role_gap = 12
role_col_w = 184
role_col_gap = 16
header_h = 52
row_h = 44
row_stride = 48

roles = [
    ("Privileged", "제한 없음"),
    ("Baseline",   "알려진 권한 상승 차단"),
    ("Restricted", "하드닝 필수 요구"),
]

components = [
    ("Host 공유·특권·HostPath",  "호스트 침범"),
    ("AppArmor·SELinux·Sysctls", "MAC·커널"),
    ("/proc Mount",             "procMount"),
    ("Volume Types",            "spec.volumes"),
    ("Privilege Escalation",    "권한 상승"),
    ("Non-root · UID",          "runAsNonRoot"),
    ("Seccomp",                 "seccompProfile"),
    ("Capabilities",            "권한 조각"),
]

# cells[row][col] = (value, state, sub_line)
# state: "focal" | "ok" | "warn" | "bad"
grid = [
    [("허용", "bad", None),      ("금지", "ok", None),                     ("Baseline 상속", "ok", None)],
    [("허용", "bad", None),      ("허용 목록·기본만", "warn", None),         ("Baseline 상속", "warn", None)],
    [("허용", "bad", None),      ("Default", "warn", "v1.35+ userns 완화"), ("Default 필수", "ok", None)],
    [("전체 허용", "bad", None), ("hostPath 외 허용", "warn", None),        ("8종만 허용", "ok", None)],
    [("허용", "bad", None),      ("미제한 (기본 true)", "bad", None),       ("false 필수", "ok", None)],
    [("허용", "bad", None),      ("미제한", "bad", None),                   ("true · UID!=0", "ok", "v1.35+ userns 완화")],
    [("허용", "bad", None),      ("Unconfined만 금지", "warn", None),       ("RuntimeDefault·Localhost", "ok", None)],
    [("전체 허용", "bad", None), ("기본 13종만 add", "warn", None),         ("drop: [\"ALL\"]", "focal", "NET_BIND_SERVICE만 add")],
]

n_roles = len(roles)
n_comp = len(components)

W = left_pad + comp_col_w + comp_role_gap + n_roles * role_col_w + (n_roles - 1) * role_col_gap + right_pad
header_y = 92
row_y0 = 156
rows_bottom = row_y0 + (n_comp - 1) * row_stride + row_h
legend_y = rows_bottom + 20
H = legend_y + 44
assert W % 4 == 0 and H % 4 == 0

d = D12(
    W, H,
    "KUBERNETES · POD SECURITY STANDARDS MATRIX",
    "Pod Security Standards 세 등급 통제 격자",
    "Privileged, Baseline, Restricted 세 프로파일의 차이를 비교한다. 동일 통제는 Baseline 상속으로 묶고, procMount·볼륨 8종·권한 상승 차단·비루트·Seccomp·Capabilities 의 추가 요구를 강조한다.",
    lead="Restricted 는 Baseline 금지를 상속하고 아래 6개 행(볼륨·권한 상승·비루트·Seccomp·Capabilities 등)을 더 엄격히 요구합니다",
)

# Header row
d.box(left_pad, header_y, comp_col_w, header_h, PAPER2, RULE, sw=0.9, r=6)
d.t(left_pad + comp_col_w / 2, header_y + 22, "통제 항목", 12, INK, KR, weight=600)
d.t(left_pad + comp_col_w / 2, header_y + 40, "vs. PSS 프로파일", 12, MUTED, KR)


def role_x(j):
    return left_pad + comp_col_w + comp_role_gap + j * (role_col_w + role_col_gap)


for j, (rname, rsub) in enumerate(roles):
    rx = role_x(j)
    d.box(rx, header_y, role_col_w, header_h, PAPER2, RULE, sw=1.0, r=6)
    d.t(rx + role_col_w / 2, header_y + 22, rname, 13, INK, MONO, weight=600)
    d.t(rx + role_col_w / 2, header_y + 40, rsub, 12, MUTED, KR)

# Data rows
for i, (cname, hint) in enumerate(components):
    ry = row_y0 + i * row_stride
    d.box(left_pad, ry, comp_col_w, row_h, PAPER2, RULE, sw=0.9, r=4)
    is_ascii = all(ord(c) < 128 or c == "·" for c in cname)
    d.t(left_pad + 10, ry + 26, cname, 12, INK, MONO if is_ascii else KR, anchor="start", weight=600)
    hint_ascii = all(ord(c) < 128 or c == "·" for c in hint)
    d.t(left_pad + comp_col_w - 10, ry + 26, hint, 11 if hint_ascii else 12, MUTED, MONO if hint_ascii else KR, anchor="end")

    for j, (val, st, sub) in enumerate(grid[i]):
        cx_box = role_x(j)
        cx_mid = cx_box + role_col_w / 2
        val_ascii = all(ord(c) < 128 or c == "·" for c in val)
        fam = MONO if val_ascii else KR
        if st == "focal":
            d.tone(cx_box, ry, role_col_w, row_h, ACC, r=4, op="14", sw=1.4)
            d.t(cx_mid, ry + 18, val, 11, ACC, fam, weight=600)
            d.t(cx_mid, ry + 36, sub, 12, ACC, KR)
        elif st == "ok":
            d.tone(cx_box, ry, role_col_w, row_h, OK, r=4, op="12", sw=0.9)
            if sub:
                d.t(cx_mid, ry + 18, val, 11 if val_ascii else 12, OK, fam, weight=600)
                d.t(cx_mid, ry + 36, sub, 12, MUTED, KR)
            else:
                d.t(cx_mid, ry + 26, val, 12 if not val_ascii else 11, OK, fam, weight=600)
        elif st == "warn":
            d.tone(cx_box, ry, role_col_w, row_h, WARN, r=4, op="12", sw=0.9)
            if sub:
                d.t(cx_mid, ry + 18, val, 11 if val_ascii else 12, WARN, fam, weight=600)
                d.t(cx_mid, ry + 36, sub, 12, MUTED, KR)
            else:
                d.t(cx_mid, ry + 26, val, 12 if not val_ascii else 11, WARN, fam, weight=600)
        else:
            d.tone(cx_box, ry, role_col_w, row_h, BAD, r=4, op="14", sw=1.0)
            d.t(cx_mid, ry + 26, val, 12 if not val_ascii else 11, BAD, fam, weight=600)

d.legend(legend_y, [
    ("Restricted 핵심", ACC),
    ("안전 통제 (차단·필수)", OK),
    ("조건부·일부 허용", WARN),
    ("제한 없음", BAD),
])

out = os.path.join(ASSETS, "02-01.pss-profile-matrix.svg")
d.save(out)
print("wrote", out)
