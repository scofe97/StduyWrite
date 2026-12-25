# 02-03.ebpf-verifier-gate — eBPF 프로그램이 verifier 를 통과해 커널에 붙는 경로와 양방향 맵
# 본문 요구: 유저스페이스는 제어(bpf() 적재 · 맵 갱신/읽기), 커널은 정적 검사(verifier)·JIT·훅 실행을 맡는다.
#           어태치 지점에 XDP·TC·cgroup 소켓 훅과 추적 훅(kprobe·uprobe·tracepoint·perf)을 모두 포함한다.
# 타입 스펙: type-swimlane — 위 유저스페이스 레인, 아래 커널 레인, verifier 관문 focal 1곳.
import sys; sys.path.insert(0, ".")
import ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, PAPER, PAPER2, INFO, BAD, KR, MONO

W, H = 920, 788
BW, BH = 144, 68
CX = [264, 448, 632, 816]                           # stride 184, 모두 4의 배수
LANE_X, LANE_W, LANE_H = 20, 880, 116
U_Y, K_Y = 140, 320                                 # 경계 간격 64px (256..320)

d = D(W, H, "EBPF · THE VERIFIER IS THE GATE",
      "eBPF 가 커널 안으로 들어가는 길 — verifier 를 통과해야 붙는다",
      "위 유저스페이스에서 바이트코드를 bpf() 로 적재하면 커널 verifier 정적 검사와 JIT 를 거쳐 훅에 붙는다. "
      "유저스페이스와 커널은 BPF 맵을 양방향(갱신·읽기)으로 공유한다.",
      lead="유저스페이스는 제어(적재·맵 갱신/읽기) · 데이터 처리는 커널 안 — iptables 도 같은 구분")


def lane(y, name, sub):
    d.box(LANE_X, y, LANE_W, LANE_H, PAPER2, RULE, 1.0, 8)
    d.t(36, y + 36, name, 13, INK, KR, "start", 600)
    d.t(36, y + 58, ddx.fit(sub, 12, 140, sub), 12, MUTED, KR, "start")


def cell(cx, cy, title, sub, kind="has"):
    x, y = cx - BW // 2, cy - BH // 2
    if kind == "focal":
        d.o.append(f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="6" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
        tc = sc = ACC
    else:
        d.box(x, y, BW, BH, PAPER2, INFO, 1.1, 6)
        tc, sc = INFO, MUTED
    d.t(cx, cy - 6, ddx.fit(title, 12, BW - 12, title), 12, tc, KR, "middle", 600)
    d.t(cx, cy + 16, ddx.fit(sub, 12, BW - 10, sub), 12, sc, KR)


lane(U_Y, "유저스페이스", "적재 · 맵 갱신/읽기")
lane(K_Y, "커널", "검증 · 번역 · 실행")

# 1~4 단계 셀
cell(CX[0], U_Y + 58, "1 작성·컴파일", "C → eBPF 바이트코드")
cell(CX[3], U_Y + 58, "BPF 맵 인터페이스", "규칙 갱신 · 결과 읽기")

cell(CX[1], K_Y + 58, "2 verifier", "적재 시점 정적 검사", "focal")
cell(CX[2], K_Y + 58, "3 JIT 컴파일", "CPU 기계어 번역")
cell(CX[3], K_Y + 58, "4 훅 부착·실행", "이벤트마다 커널 실행")

# 1 → 2 경계 화살표 (깔끔한 직각 경로 — 끊김·선 겹침 0)
# 1 하단(264, 232) → y=288 → x=448 → 2 상단(448, 340)
d.path(f"M {CX[0]} {U_Y + 92} L {CX[0]} 288 L {CX[1]} 288 L {CX[1]} {K_Y + 20}", ACC, 1.6, m="acc")
d.t((CX[0] + CX[1]) // 2, 276, "bpf() 시스템콜", 12, ACC, KR, "middle", 600)

# 4 ↔ BPF 맵 양방향 화살표 (좌: 제어/갱신 내려감, 우: 관측/읽기 올라옴)
d.path(f"M {CX[3] - 24} {U_Y + 92} L {CX[3] - 24} {K_Y + 20}", INFO, 1.4, m="info", dash="5 4")
d.t(CX[3] - 34, 292, "맵 갱신", 12, INFO, KR, "end")
d.path(f"M {CX[3] + 24} {K_Y + 24} L {CX[3] + 24} {U_Y + 96}", INFO, 1.4, m="info", dash="5 4")
d.t(CX[3] + 34, 292, "맵 읽기", 12, INFO, KR, "start")

# 커널 내부 진행 (2 → 3 → 4)
for a, b in ((CX[1], CX[2]), (CX[2], CX[3])):
    d.path(f"M {a + BW // 2 + 4} {K_Y + 58} L {b - BW // 2 - 6} {K_Y + 58}", MUTED, 1.4, m="ar")

# verifier 거부 분기 (길이 32px 확보)
d.path(f"M {CX[1]} {K_Y + 92} L {CX[1]} {K_Y + 124}", BAD, 1.4, m="bad")
d.chip(CX[1], K_Y + 140, "검사 실패 → 적재 거부", BAD, 12)

# 하단 박스 1: verifier 검사 4항목 (짧은 제목으로 longlabel 해소)
d.box(LANE_X, 492, LANE_W, 80, PAPER, RULE, 1.0, 8)
d.t(36, 516, "verifier 정적 검사 4항목 (안전성 검사 · 행위 감사 아님)", 12, SOFT, KR, "start", 600)
for cx, txt in zip([136 + i * 216 for i in range(4)], [
    "종료 보장 (유계 루프)",
    "메모리 경계·정렬 준수",
    "초기화 전 읽기 금지",
    "허용된 helper 만 호출",
]):
    d.t(cx, 552, ddx.fit(txt, 12, 204, txt), 12, MUTED, KR)

# 하단 박스 2: 4단계 어태치 지점 (네트워크 XDP·TC·cgroup + 추적 3종 모두 포함)
d.box(LANE_X, 588, LANE_W, 124, PAPER, RULE, 1.0, 8)
d.t(36, 612, "4단계 어태치 지점 — 네트워크 훅(상단) · 추적 훅(하단)", 12, SOFT, KR, "start", 600)
HOOKS_TOP = [
    ("XDP", "NIC 드라이버 직후 (skb 전)"),
    ("TC ingress·egress", "veth·NIC (ingress 는 PREROUTING 앞)"),
    ("cgroup 소켓 훅", "connect·sendmsg 시점 변환"),
]
HOOKS_BOT = [
    ("kprobe", "커널 함수 동적 추적"),
    ("uprobe", "유저 공간 함수 추적"),
    ("tracepoint · perf", "정적 추적점 · 시간 샘플링"),
]
HCX = [176, 460, 744]
for cx, (nm, sub) in zip(HCX, HOOKS_TOP):
    d.t(cx, 640, nm, 12, ACC, MONO if all(ord(ch) < 128 or ch in '·' for ch in nm) else KR, "middle", 600)
    d.t(cx, 658, ddx.fit(sub, 12, 260, sub), 12, MUTED, KR)
for cx, (nm, sub) in zip(HCX, HOOKS_BOT):
    d.t(cx, 684, nm, 12, INFO, MONO if all(ord(ch) < 128 or ch in '·' for ch in nm) else KR, "middle", 600)
    d.t(cx, 702, ddx.fit(sub, 12, 260, sub), 12, MUTED, KR)

d.legend(732, [("관문 · 네트워크 훅", ACC), ("실행 · 양방향 맵 · 추적 훅", INFO), ("검사 실패 시 적재 거부", BAD)])
d.save("02-03.ebpf-verifier-gate.svg")
print("ok ebpf-verifier-gate")
