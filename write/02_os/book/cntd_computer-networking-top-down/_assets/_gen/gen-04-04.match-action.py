# 타입 스펙: type-layers — 일치 대상이 어느 계층에 걸쳐 있는지를 층으로 쌓는다.
# 출처: 《Computer Networking A Top-Down Approach》 9판 §4.4.1 Figure 4.29 (OpenFlow 1.0) + OpenFlow 1.0.0 §5.2.4
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, BAD, KR, MONO

W, H = 960, 648
d = D(W, H, "OPENFLOW 1.0 · MATCH + ACTION",
      "일치는 헤더 3계층과 진입 포트에 걸칩니다",
      "OpenFlow 1.0 이 일치에 쓸 수 있는 12개 값(진입 포트 1 + L2·L3·L4 헤더 11)을 계층별로 쌓고, 일치할 수 없는 필드의 예를 빨간 상자로 분리한 뒤 아래에 동작 3종을 둔 층 그림.",
      "3개 계층 헤더 필드 11개 + 스위치 진입 포트 1개 = 일치 12개")

BX, BW, BH, GAP = 160, 764, 62, 10
LAYERS = [
    ("스위치 진입 포트", "INGRESS", ["진입 포트 (Ingress Port)"]),
    ("링크 계층 L2", "L2", ["출발지 MAC", "목적지 MAC", "이더넷 타입", "VLAN ID", "VLAN 우선순위"]),
    ("네트워크 계층 L3", "L3", ["출발지 IP", "목적지 IP", "IP 프로토콜", "서비스 유형(ToS)"]),
    ("트랜스포트 계층 L4", "L4", ["출발지 포트", "목적지 포트"]),
]

y = 112
for name, tag, fields in LAYERS:
    d.box(BX, y, BW, BH, PAPER2, RULE, 1.0, 7)
    d.t(BX - 14, y + 26, name, 13, INK, KR, "end", 600)
    d.t(BX - 14, y + 46, f"{len(fields)}개", 12, MUTED, KR, "end")
    n = len(fields)
    cw = (BW - 24 - (n - 1) * 10) / n
    for i, f in enumerate(fields):
        cx = BX + 12 + i * (cw + 10)
        d.box(cx, y + 14, cw, 34, PAPER, f"{MUTED}66", 0.9, 5)
        d.t(cx + cw / 2, y + 36, f, 13, INK, KR)
    y += BH + GAP

# 화살표는 왼쪽 열(BX + 140) 아래로 빼고, 오른쪽에 빨간 테두리 상자로 일치 불가 필드 분리 (범례 일치 + 겹침 해소)
ARROW_X = BX + 116
AY = y + 48
d.path(f"M {ARROW_X} {y + 2} L {ARROW_X} {AY - 6}", ACC, 1.8, m="acc")
d.t(ARROW_X + 14, y + 26, "합 12개 일치 →", 13, ACC, KR, "start", 600)

# 일치 불가 필드 빨간 상자 (범례의 빨간 테두리 상자와 시각 일치)
EX_X, EX_W = BX + 292, BW - 292
d.tone(EX_X, y + 4, EX_W, 34, BAD, 5, "18", 1.3)
d.t(EX_X + EX_W / 2, y + 26, "일치할 수 없는 필드의 예: TTL · 데이터그램 길이", 13, BAD, KR, "middle", 600)

# 동작 층 (focal 1곳)
d.box(BX, AY, BW, 68, f"{ACC}12", ACC, 1.4, 7)
d.t(BX - 14, AY + 28, "동작", 13, ACC, KR, "end", 600)
d.t(BX - 14, AY + 48, "3종", 12, MUTED, KR, "end")
acts = [
    ("전달 (Forward)", "단일·다중 포트 · 컨트롤러"),
    ("폐기 (Drop)", "빈 동작 목록이 곧 폐기"),
    ("필드 재작성 (L2~L4)", "9개 (이더넷 타입·IP 프로토콜 제외)"),
]
cw = (BW - 24 - 2 * 10) / 3
for i, (a, sub) in enumerate(acts):
    cx = BX + 12 + i * (cw + 10)
    d.box(cx, AY + 12, cw, 44, PAPER, f"{ACC}66", 1.1, 5)
    d.t(cx + cw / 2, AY + 30, a, 13, ACC, KR, "middle", 600)
    d.t(cx + cw / 2, AY + 48, sub, 12, MUTED, KR)

d.t(BX, AY + 96, "MAC 일치 → 2계층 스위치 · IP 일치 → 3계층 라우터 · 바뀌는 것은 흐름 표뿐", 13, MUTED, KR, "start")

d.legend(AY + 118, [("동작 · 핵심", ACC), ("일치 대상 12개", MUTED), ("일치 불가 필드의 예", BAD)])
d.t(924, H - 8, "KUROSE-ROSS 9E FIG 4.29 · OPENFLOW 1.0.0", 8, SOFT, MONO, "end")

out = pathlib.Path(__file__).resolve().parent.parent / "04-04.match-action.svg"
d.save(out)
print("일치 대상 합계", sum(len(f) for _, _, f in LAYERS), "→", out)
