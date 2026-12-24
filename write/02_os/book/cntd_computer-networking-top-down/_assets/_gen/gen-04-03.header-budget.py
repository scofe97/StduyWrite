# 타입 스펙: type-treemap — 면적 = 헤더 바이트 수. 20바이트를 필드 묶음으로 분해한다.
# 출처: 《Computer Networking A Top-Down Approach》 9판 §4.3.1 Figure 4.17 + 이 기계의 실측 헤더
# 2026-12-25 수정: TTL(1B, 노랑)과 프로토콜(1B, 고정) 분리, IPv6 확장 헤더·포워딩 조회 키 사실 정정, 크기순 묶음 명시.
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, WARN, KR, MONO

W, H = 940, 540
d = D(W, H, "IPV4 HEADER · 20 BYTES · NO OPTIONS",
      "헤더 20바이트를 무엇이 차지하나",
      "IPv4 헤더 20바이트를 필드별 면적으로 나눈 트리맵(크기순 묶음). 주소 두 개가 8바이트(40%)이고, "
      "목적지 4바이트는 목적지 기반 포워딩 조회 키, TTL 1바이트와 헤더 체크섬 2바이트만 홉마다 바뀐다.",
      "크기순 묶음(실제 순서와 다름) · 면적 = 바이트 수 · 주소 두 개가 8B(40%)")

# 플롯: x 40→900 (860), y 100→444 (344). 두 행, 4px 거터.
X0, Y0 = 40, 100
R1_H, R2_H, G = 204, 136, 4
R2_Y = Y0 + R1_H + G                       # 308
W1 = (860 - 2 * G) / 3                     # 284
W2 = (860 - 3 * G) / 4                     # 212
SUB_H = (R2_H - G) / 2                     # 66 (1B 반 칸)

row1 = [
    ("목적지 주소", 4, 20.0, "16-19", "목적지 기반 포워딩 조회 키", "fwd"),
    ("출발지 주소", 4, 20.0, "12-15", "출발지 기록 · NAT 에서 변경", "fix"),
    ("식별자·플래그·오프셋", 4, 20.0, "4-7", "단편화용 · IPv6 확장 헤더로 이동", "fix"),
]

drawn = []
TINT = {"fwd": (ACC, "1E", 1.5), "hop": (WARN, "16", 1.3), "fix": (INK, "0E", 1.0)}


def cell(x, y, w, h, name, nbytes, share, off, note, kind, compact=False):
    col, op, sw = TINT[kind]
    fill = f"{col}{op}"
    stroke = col if kind != "fix" else f"{INK}4D"
    d.o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2" '
               f'data-share="{share:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    if compact:
        d.t(x + 12, y + 24, name, 13, col if kind != "fix" else INK, KR, "start", 600)
        d.t(x + w - 12, y + 24, f"{nbytes}B · byte {off}", 10, MUTED, MONO, "end")
        d.t(x + 12, y + 48, note, 13, MUTED, KR, "start")
    else:
        d.t(x + 16, y + 32, name, 14, col if kind != "fix" else INK, KR, "start", 600)
        d.t(x + 16, y + 54, f"{nbytes} B · {share:.0f}% · byte {off}", 11, MUTED, MONO, "start")
        d.t(x + 16, y + 80, note, 13, MUTED, KR, "start")
    drawn.append((name, share, w * h))


for i, (nm, nb, sh, off, note, kind) in enumerate(row1):
    cell(X0 + i * (W1 + G), Y0, W1, R1_H, nm, nb, sh, off, note, kind)

# 2행: 체크섬(2B, hop) | [TTL(1B, hop) / 프로토콜(1B, fix)] | 전체 길이(2B, fix) | 버전·길이·서비스유형(2B, fix)
cell(X0 + 0 * (W2 + G), R2_Y, W2, R2_H, "헤더 체크섬", 2, 10.0, "10-11", "TTL 변경 시 증분 갱신", "hop")
cell(X0 + 1 * (W2 + G), R2_Y, W2, SUB_H, "TTL", 1, 5.0, "8", "홉마다 1 감소", "hop", compact=True)
cell(X0 + 1 * (W2 + G), R2_Y + SUB_H + G, W2, SUB_H, "프로토콜", 1, 5.0, "9", "상위 층 번호 (1=ICMP)", "fix", compact=True)
cell(X0 + 2 * (W2 + G), R2_Y, W2, R2_H, "전체 길이", 2, 10.0, "2-3", "최대 65,535바이트", "fix")
cell(X0 + 3 * (W2 + G), R2_Y, W2, R2_H, "버전·길이·서비스", 2, 10.0, "0-1", "실측 덤프 45 00 자리", "fix")

d.legend(476, [("목적지 기반 포워딩 조회 키", ACC), ("홉마다 바뀌는 3B (TTL · 체크섬)", WARN), ("출발지 기록 · 고정", INK)])

out = pathlib.Path(__file__).resolve().parent.parent / "04-03.header-budget.svg"
d.save(out)

total = sum(a for _, _, a in drawn)
print("면적 검산 (참 share 대비 상대 오차)")
for nm, sh, a in drawn:
    got = a / total * 100
    print(f"  {nm:<22}참 {sh:5.2f}%  그린 {got:5.2f}%  상대오차 {(got - sh) / sh * 100:+.2f}%")
print("합계", f"{sum(sh for _, sh, _ in drawn):.1f}%", "→", out)
