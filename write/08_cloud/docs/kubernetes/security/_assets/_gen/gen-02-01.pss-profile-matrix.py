#!/usr/bin/env python3
# 타입 스펙: type-dp-security-matrix
"""Pod Security Standards 세 등급(Privileged·Baseline·Restricted)과 주요 통제 항목 비교 행렬."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# 스펙 §2 결정론적 좌표 공식 (3열 확장 폭 188, 한글 12px 수용 row_h=44, stride=48)
left_pad = 12
right_pad = 36
comp_col_w = 264
comp_role_gap = 12
role_col_w = 188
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
    ("Host Namespaces",      "호스트 공유"),
    ("Privileged 컨테이너",   "특권 실행"),
    ("HostPath · HostPort",  "볼륨·포트"),
    ("AppArmor · SELinux",   "MAC 정책"),
    ("Sysctls · procMount",  "커널 설정"),
    ("Volume Types",         "spec.volumes"),
    ("Privilege Escalation", "권한 상승"),
    ("Non-root · UID",       "runAsNonRoot"),
    ("Seccomp",              "seccompProfile"),
    ("Capabilities",         "권한 조각"),
]

# cells[row][col] = (value, state, focal_sub)
# state: "focal" | "ok" | "warn" | "bad"
grid = [
    [("허용", "bad", None),      ("금지", "ok", None),                  ("금지", "ok", None)],
    [("허용", "bad", None),      ("금지", "ok", None),                  ("금지", "ok", None)],
    [("허용", "bad", None),      ("금지", "ok", None),                  ("금지", "ok", None)],
    [("허용", "bad", None),      ("허용 프로파일·타입만", "warn", None), ("허용 프로파일·타입만", "warn", None)],
    [("허용", "bad", None),      ("안전 목록·Default", "warn", None),   ("안전 목록·Default", "warn", None)],
    [("전체 허용", "bad", None), ("hostPath 외 허용", "warn", None),    ("8종만 허용", "ok", None)],
    [("허용", "bad", None),      ("미제한 (기본 true)", "warn", None),  ("false 필수", "ok", None)],
    [("허용", "bad", None),      ("미제한", "warn", None),              ("true · UID!=0", "ok", None)],
    [("허용", "bad", None),      ("Unconfined만 금지", "warn", None),   ("RuntimeDefault·Localhost", "ok", None)],
    [("전체 허용", "bad", None), ("기본 13종만 add", "warn", None),     ("drop: [\"ALL\"]", "focal", "NET_BIND_SERVICE만 add")],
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

d = D(
    W, H,
    "KUBERNETES · POD SECURITY STANDARDS MATRIX",
    "Pod Security Standards 세 등급 통제 격자",
    "Privileged, Baseline, Restricted 세 프로파일이 호스트 네임스페이스, 특권 컨테이너, 볼륨, 권한 상승, 비루트 실행, Seccomp, Capabilities 를 어떻게 허용·금지·필수화하는지 비교한다.",
    lead="Restricted 는 Baseline 의 모든 금지를 상속하고 8종 볼륨·비루트·권한 상승 차단·drop ALL·Seccomp 을 필수로 요구합니다",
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
            d.t(cx_mid, ry + 26, val, 12 if not val_ascii else 11, OK, fam, weight=600)
        elif st == "warn":
            d.tone(cx_box, ry, role_col_w, row_h, WARN, r=4, op="12", sw=0.9)
            d.t(cx_mid, ry + 26, val, 12 if not val_ascii else 11, WARN, fam, weight=600)
        else:
            d.tone(cx_box, ry, role_col_w, row_h, BAD, r=4, op="14", sw=1.0)
            d.t(cx_mid, ry + 26, val, 12 if not val_ascii else 11, BAD, fam, weight=600)

d.legend(legend_y, [
    ("Restricted 핵심", ACC),
    ("금지·필수 강제", OK),
    ("조건부·일부 허용", WARN),
    ("제한 없음", BAD),
])

out = os.path.join(ASSETS, "02-01.pss-profile-matrix.svg")
d.save(out)
print("wrote", out)
