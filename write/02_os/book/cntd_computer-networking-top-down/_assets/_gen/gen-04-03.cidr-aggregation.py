# 타입 스펙: type-sankey — 리본 두께 = 주소 개수. 3열 고정.
# 출처: 《Computer Networking A Top-Down Approach》 9판 §4.3.2 Figure 4.21/4.22 + 주소 블록 표
# 2026-12-25 수정: 조직 0/1 한영 통일, K=0.0625 제작 수식 제거, 한글 13px↑ 통일.
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, KR, MONO

W, H = 1000, 580
d = D(W, H, "ADDRESS AGGREGATION · 200.23.16.0/20",
      "여덟 줄이 한 줄로, 예외 하나만 따로",
      "ISP 가 받은 /20 블록이 여덟 조직의 /23 으로 갈라졌다가 바깥 세상에는 두 개의 접두어로만 광고되는 흐름. 리본 두께는 주소 개수에 비례한다.",
      "리본 두께 = 주소 개수 · 4,096개 주소가 8개 조직으로 나뉘고 2줄로 광고됩니다")

K = 0.0625        # px per address
BW = 12           # 노드 막대 두께
C1, C2, C3 = 196, 512, 768

d.t(C1 - 18, 96, "ISP 가 받은 블록", 13, MUTED, KR, "end", 600)
d.t(C2, 96, "여덟 조직에 나눈 /23", 13, MUTED, KR, "middle", 600)
d.t(C3 + 18, 96, "바깥에 광고되는 접두어", 13, MUTED, KR, "start", 600)

src_top = 188                                   # 4096 → 256px, 188..444
c2 = [("조직 0", "200.23.16.0/23 · 512", 512, 152),
      ("조직 2~7 여섯 곳", "6 × /23 · 3,072", 3072, 224),
      ("조직 1 (예외)", "200.23.18.0/23 · 512", 512, 460)]
c3 = [("Fly-By-Night 광고", "200.23.16.0/20 · 실효 3,584", 3584, 176),
      ("ISPs-R-Us 광고", "200.23.18.0/23 · 512", 512, 432)]


def bar(x, y, n, focal=False):
    h = n * K
    d.o.append(f'<rect x="{x - BW / 2}" y="{y}" width="{BW}" height="{h}" rx="1" '
               f'fill="{ACC if focal else INK}" opacity="{0.95 if focal else 0.8}"/>')
    return h


def ribbon(y0, y1, h, focal=False):
    mid = (C_FROM + C_TO) / 2
    a, b = C_FROM + BW / 2, C_TO - BW / 2
    dpath = (f"M {a} {y0} C {mid} {y0} {mid} {y1} {b} {y1} "
             f"L {b} {y1 + h} C {mid} {y1 + h} {mid} {y0 + h} {a} {y0 + h} Z")
    c, op = (ACC, "0.30") if focal else (MUTED, "0.18")
    d.o.append(f'<path d="{dpath}" fill="{c}" opacity="{op}"/>')


# --- 1열 → 2열 ---
C_FROM, C_TO = C1, C2
off = src_top
for nm, sub, n, y in c2:
    ribbon(off, y, n * K, focal=("조직 1" in nm))
    off += n * K

# --- 2열 → 3열 ---
C_FROM, C_TO = C2, C3
d3_off = c3[0][3]
for nm, sub, n, y in c2:
    if "조직 1" in nm:
        ribbon(y, c3[1][3], n * K, focal=True)
    else:
        ribbon(y, d3_off, n * K)
        d3_off += n * K

# --- 노드 막대 + 라벨 ---
bar(C1, src_top, 4096)
d.t(C1 - 18, src_top + 120, "Fly-By-Night-ISP", 13, INK, KR, "end", 600)
d.t(C1 - 18, src_top + 140, "200.23.16.0/20 · 4,096", 11, MUTED, MONO, "end")

for nm, sub, n, y in c2:
    focal = "조직 1" in nm
    bar(C2, y, n, focal=focal)
    d.t(C2, y - 28, sub, 11, MUTED, MONO, "middle")
    d.t(C2, y - 10, nm, 13, ACC if focal else INK, KR, "middle", 600)

for i, (nm, sub, n, y) in enumerate(c3):
    focal = i == 1
    bar(C3, y, n, focal=focal)
    d.t(C3 + 18, y + n * K / 2 - 4, nm, 13, ACC if focal else INK, KR, "start", 600)
    d.t(C3 + 18, y + n * K / 2 + 16, sub, 13, MUTED, KR if "실효" in sub else MONO, "start")

d.t(36, 514, "조직 1 예외 광고 (/23) · 최장 접두어 일치로 ISPs-R-Us 채택", 13, MUTED, KR, "start")

d.legend(536, [("조직 1 예외 경로 (/23)", ACC), ("집약되는 흐름 (/20)", MUTED)])

out = pathlib.Path(__file__).resolve().parent.parent / "04-03.cidr-aggregation.svg"
d.save(out)

print("균형 검산")
print("  1열", 4096, "→ 2열", sum(n for _, _, n, _ in c2), "→ 3열", sum(n for _, _, n, _ in c3))
print("→", out)
