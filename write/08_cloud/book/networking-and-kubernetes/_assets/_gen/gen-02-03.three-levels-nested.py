# 02-03.three-levels-nested — 한 훅을 실행 축으로 열어 테이블과 규칙까지 세 겹으로 보인다
# 본문 요구: 실행 축은 바깥이 훅(INPUT), 가운데가 등록된 테이블(Mangle→Filter→Security→NAT, 커널 우선순위 순),
#           안쪽이 filter 의 규칙 목록이다. 첫 규칙은 -m conntrack --ctstate ESTABLISHED,RELATED 로 본문과 통일한다.
# 타입 스펙: type-nested — 포함 관계 3겹. 링 라벨은 테두리 안쪽에 넣어 text-box 겹침을 없앤다.
import sys; sys.path.insert(0, ".")
import ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, PAPER, PAPER2, OK, BAD, INFO, KR, MONO

W, H = 960, 740
R1 = (24, 112, 912, 520)                           # 1 훅
R2 = (48, 168, 864, 444)                           # 2 테이블
R3 = (72, 224, 816, 368)                           # 3 규칙 (focal)

CX = [284, 428, 572, 716, 860]                     # stride 144, 모두 4의 배수
ROW_X, ROW_W, ROW_H, ROW_STRIDE, ROW_Y0 = 104, 760, 46, 54, 288
COL = [(104, 384), (504, 164), (684, 180)]         # 매치 · 타깃 · 결과

d = D(W, H, "IPTABLES · OPENING ONE HOOK",
      "훅을 열면 테이블이, 테이블을 열면 규칙이 나온다",
      "실행 축으로 INPUT 훅을 한 겹씩 연 그림이다. 바깥 링이 훅, 가운데 링이 INPUT 훅에 우선순위 순으로 "
      "등록된 테이블(Mangle→Filter→Security→NAT), 안쪽 링이 filter 테이블의 규칙 목록이다.",
      lead="구성은 테이블이 체인을 담지만, 실행은 훅이 바깥이다 — INPUT 훅의 실제 실행 순서")

# ── 링 셋 (라벨은 테두리 안쪽 좌상단에 배치해 선 겹침 없음) ──
d.box(*R1, "none", RULE, 1.0, 8)
d.box(*R2, PAPER2, MUTED, 1.1, 8)
d.o.append(f'<rect x="{R3[0]}" y="{R3[1]}" width="{R3[2]}" height="{R3[3]}" rx="8" '
           f'fill="{ACC}08" stroke="{ACC}" stroke-width="1.4"/>')
d.t(R1[0] + 16, R1[1] + 32, "1 훅 · 언제", 13, MUTED, KR, "start", 600)
d.t(R2[0] + 16, R2[1] + 32, "2 테이블 · 순서", 13, MUTED, KR, "start", 600)
d.t(R3[0] + 16, R3[1] + 28, "3 규칙 · filter INPUT 목록", 13, ACC, KR, "start", 600)

# ── 띠 1: 훅 5개 ──
for cx, (nm, open_) in zip(CX, [("PREROUTING", 0), ("INPUT", 1), ("FORWARD", 0),
                                ("OUTPUT", 0), ("POSTROUTING", 0)]):
    d.t(cx, R1[1] + 32, ddx.fit(nm, 13, 132, nm), 13,
        INK if open_ else SOFT, MONO, "middle", 600 if open_ else 400)

# ── 띠 2: INPUT 훅의 실제 커널 우선순위 순 테이블 (Mangle -150 → Filter 0 → Security 50 → NAT +100) ──
tables = [
    ("Mangle (-150)", "has"),
    ("Filter (0)", "open"),
    ("Security (50)", "empty"),
    ("NAT (+100)", "has"),
    ("Raw 없음", "none"),
]
for cx, (nm, st) in zip(CX, tables):
    col = INK if st == "open" else (MUTED if st == "has" else SOFT)
    d.t(cx, R2[1] + 32, ddx.fit(nm, 12, 128, nm), 12, col,
        KR if st == "none" else MONO, "middle", 600 if st == "open" else 400)
for i in range(3):
    x1 = CX[i] + 54
    x2 = CX[i + 1] - 58
    d.path(f"M {x1} {R2[1] + 28} L {x2} {R2[1] + 28}", SOFT, 1.2, m="soft")

# ── 링 3 안: filter INPUT 규칙 목록 ──
for (cx0, cw), lab in zip(COL, ["매치 — 조건 확인", "타깃 — 실행 동작", "평가 결과"]):
    d.t(cx0 + 12, ROW_Y0 - 14, ddx.fit(lab, 13, cw - 16, lab), 13, SOFT, KR, "start", 600)

rules = [
    ("-m conntrack --ctstate ESTABLISHED,RELATED", "-j ACCEPT",       "이 테이블 순회 끝",  OK),
    ("-p tcp --dport 22",                          "-j incoming-ssh", "판정 없으면 복귀",   INFO),
    ("-s 10.0.0.0/8",                              "-j LOG",          "기록만 · 계속 평가", INFO),
    ("-p tcp --dport 80",                          "-j REJECT",       "차단 · 사유 회신",   BAD),
    ("(아무 규칙에도 안 걸림)",                     "policy DROP",     "기본 정책으로 차단", BAD),
]
for i, (match, target, effect, c) in enumerate(rules):
    y = ROW_Y0 + i * ROW_STRIDE
    d.box(ROW_X, y, ROW_W, ROW_H, PAPER2, c, 1.1, 6)
    base = y + ROW_H // 2 + 5
    kr = any("가" <= ch <= "힣" for ch in match)
    d.t(COL[0][0] + 12, base, ddx.fit(match, 12, COL[0][1] - 18, match), 12,
        INK, KR if kr else MONO, "start")
    d.t(COL[1][0] + 12, base, ddx.fit(target, 12, COL[1][1] - 18, target), 12,
        c, MONO, "start", 600)
    d.t(COL[2][0] + 12, base, ddx.fit(effect, 13, COL[2][1] - 18, effect), 13,
        MUTED, KR, "start")

# 위→아래 평가 순서 표시 (긴 화살표 대신 방향 칩+선으로 short 비율 완화)
d.path(f"M 88 {ROW_Y0} L 88 {ROW_Y0 + 4 * ROW_STRIDE + ROW_H}", MUTED, 1.4, m="ar")

# 하단 핵심 1줄 요약
d.t(R3[0] + 16, 578, "Security 는 SELinux 미사용 시 빈 체인 · Raw 는 PREROUTING·OUTPUT 전용",
    13, MUTED, KR, "start")
d.t(R1[0] + 16, 656, "위에서 아래로 평가 · 멈추는 범위는 타깃이 결정 · 안 걸리면 기본 정책",
    13, MUTED, KR, "start")
d.legend(684, [("이 테이블 순회 끝", OK), ("계속 · 점프", INFO), ("차단", BAD), ("지금 연 겹", ACC)])
d.save("02-03.three-levels-nested.svg")
print("ok three-levels-nested")
