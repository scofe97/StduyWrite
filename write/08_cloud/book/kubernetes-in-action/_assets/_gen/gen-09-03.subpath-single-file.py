# 09-03 §2 — 디렉터리를 덮지 않고 파일 하나만 얹는다
# subPath 의 쓸모는 "기존 디렉터리를 가리지 않는다"에 있다. 같은 /etc 를 세 상황에서 보고 파일마다 보임·가려짐을 대조한다.
# 타입 스펙: type-dp-security-matrix.md — 행은 /etc 의 파일, 열은 마운트 상황(마운트 없음·디렉터리 마운트·subPath). 셀은 보임·가려짐·볼륨 파일·없음이다. 열 하나(subPath)만 focal 로 감싼다. 스펙의 role 배너는 열 머리 셀로, level 어휘는 상태색(ok·bad·info)으로 바꿨다.
# 실제 값은 본문 YAML(mountPath: /etc/my-app.conf, subPath: my-app.conf)에서 가져왔다.
# 실행: cd _assets && python3 -B _gen/gen-09-03.subpath-single-file.py
import sys; sys.path.insert(0, ".")
from dd import D, ACC, INFO, OK, BAD, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO

# 좌표: 스펙 §2 공식(comp_col_w 176, role_col_w 220, 간격 16, row 36/stride 40). 모두 4의 배수.
LP, CW, GAP, RW, RG = 12, 176, 12, 220, 16
HY, HH = 96, 68
RY0, STR, RH = 180, 40, 36
rx = lambda j: LP + CW + GAP + j * (RW + RG)

COLS = [
    ("마운트 없음", ["이미지 /etc 그대로"]),
    ("디렉터리 마운트", ["mountPath: /etc"]),
    ("subPath 마운트", ["mountPath: /etc/my-app.conf", "subPath: my-app.conf"]),
]
ROWS = [("passwd", "이미지"), ("hosts", "이미지"), ("nginx/", "이미지"), ("my-app.conf", "볼륨")]
# (값, 색) — None 은 없음
CELLS = [
    [("보임", OK), ("가려짐", BAD), ("보임", OK)],
    [("보임", OK), ("가려짐", BAD), ("보임", OK)],
    [("보임", OK), ("가려짐", BAD), ("보임", OK)],
    [("없음", None), ("볼륨 파일", INFO), ("볼륨 파일", INFO)],
]

nrow = len(ROWS)
bottom = RY0 + (nrow - 1) * STR + RH
LEG = bottom + 24
W, H = LP + CW + GAP + 3 * RW + 2 * RG + 48, LEG + 44

d = D(W, H, "KUBERNETES IN ACTION · 09-03",
      "같은 /etc 에 볼륨을 얹는 두 방식 — 가려지는 파일과 남는 파일",
      "행은 /etc 의 파일 네 개, 열은 마운트 없음·디렉터리 마운트·subPath 마운트다. "
      "디렉터리 마운트는 이미지 파일 셋을 가리고, subPath 마운트는 셋을 그대로 둔 채 my-app.conf 만 더한다.",
      "디렉터리 마운트는 기존 파일을 가리고, subPath 는 파일 하나만 얹는다")

# focal: subPath 열 전체
fx = rx(2) - 6
d.o.append(f'<rect x="{fx}" y="{HY - 6}" width="{RW + 12}" height="{bottom - HY + 12}" rx="8" '
           f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')

# 헤더
d.box(LP, HY, CW, HH, PAPER2, RULE, 0.9, 6)
d.t(LP + CW / 2, HY + 28, "/etc 의 파일", 13, INK, KR, "middle", 600)
d.t(LP + CW / 2, HY + 48, "출처", 13, MUTED, KR)
for j, (name, specs) in enumerate(COLS):
    x = rx(j)
    focal = j == 2
    d.box(x, HY, RW, HH, PAPER2, ACC if focal else RULE, 1.0, 6)
    d.t(x + RW / 2, HY + 24, name, 13, ACC if focal else INK, KR, "middle", 600)
    for k, s in enumerate(specs):
        d.t(x + RW / 2, HY + 44 + k * 16, s, 12, MUTED, MONO)

# 행
for k, (nm, hint) in enumerate(ROWS):
    y = RY0 + k * STR
    d.box(LP, y, CW, RH, PAPER2, RULE, 0.9, 4)
    d.t(LP + 12, y + 23, nm, 13, INK, MONO, "start")
    d.t(LP + CW - 12, y + 23, hint, 13, MUTED, KR, "end")
    for j, (val, c) in enumerate(CELLS[k]):
        x = rx(j)
        if c is None:
            d.box(x, y, RW, RH, PAPER, RULE, 0.8, 4)
            d.t(x + RW / 2, y + 23, val, 13, SOFT, KR, "middle")
        else:
            d.tone(x, y, RW, RH, c, 4, "1A", 1.1)
            d.t(x + RW / 2, y + 23, val, 13, c, KR, "middle", 600)

d.legend(LEG, [("보임", OK), ("가려짐", BAD), ("볼륨 파일", INFO), ("subPath 열", ACC)])
d.save("09-03.subpath-single-file.svg")
print("ok")
