# 타입 스펙: type-gantt — 왼쪽 라벨 열 + 경로 축(링크 1~6) + 행마다 복구 거리 막대와 반환 방향 화살표.
#   축약: 가로축이 시간이 아니라 경로 위치(링크 1~6)다. 막대 길이가 곧 되돌아가는 구간이다.
# 출처: 《Computer Networking A Top-Down Approach》 9판 §6.1.1 Reliable delivery
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, INFO, BAD, KR

W, H = 920, 444
d = D(W, H, "SECTION 6.1.1 · WHERE THE RECOVERY REACHES",
      "고치는 자리가 재전송 거리를 정합니다",
      "무선 링크에서 비트가 뒤집혔을 때 링크 계층이 그 자리에서 고치면 한 링크만 다시 보내고, 트랜스포트(TCP)가 고치면 송신 종단이 여섯 링크를 처음부터 다시 보낸다.",
      lead="막대 길이와 화살표가 다시 보내는 구간 · 많은 저오류 유선 링크는 ARQ 생략")

LX, TX, SLOT = 20, 244, 108
NAMES = ["WiFi", "이더넷", "미지정", "미지정", "이더넷", "이더넷"]

def slot_x(i):
    return TX + i * SLOT

# 링크 성격 구간 분리 — 링크 3·4 미지정 구간을 저오류 유선에 합치지 않는다
ZONES = [
    (0, 1, "오류율 높음", BAD),
    (1, 2, "저오류 유선", INFO),
    (2, 4, "미지정 구간", MUTED),
    (4, 6, "저오류 유선", INFO),
]
for s, e, label, c in ZONES:
    x1 = slot_x(s)
    x2 = slot_x(e) - 4
    d.line(x1, 110, x2, 110, c, 1.1)
    d.t((x1 + x2) / 2, 102, label, 12, c, KR, "middle", 600)

# 축 — 링크 여섯 칸
for i in range(6):
    x = slot_x(i)
    d.box(x, 118, SLOT - 4, 44, PAPER2, RULE, 0.9)
    d.t(x + (SLOT - 4) / 2, 136, f"링크 {i + 1}", 12, INK, KR, "middle", 600)
    d.t(x + (SLOT - 4) / 2, 154, NAMES[i], 12, MUTED, KR)

# 오류 발생 지점
d.t(LX, 192, "오류 발생 위치", 12, MUTED, KR, "start", 600)
d.chip(slot_x(0) + (SLOT - 4) / 2, 188, "비트 뒤집힘", BAD, 12)

ROWS = [
    ("링크 계층 복구", "확인 응답·재전송(ARQ)", 1, ACC, "acc", True, "1링크 재전송"),
    ("트랜스포트 복구", "TCP 종단 간 재전송", 6, INFO, "info", False, "6링크 처음부터 재전송 (종단 간)"),
]
y = 216
for label, sub, span, color, mk, hot, span_txt in ROWS:
    d.t(LX, y + 18, label, 13, color if hot else INK, KR, "start", 600)
    d.t(LX, y + 38, sub, 12, MUTED, KR, "start")
    bw = span * SLOT - 4
    d.tone(slot_x(0), y, bw, 52, color, 6, "1C" if hot else "14", 1.6 if hot else 1.2)
    d.t(slot_x(0) + bw / 2, y + 22, span_txt, 13, color, KR, "middle", 600)
    # 송신 측에서 앞으로 다시 보내는 방향 화살표 (왼쪽 → 오른쪽)
    ax1 = slot_x(0) + 12
    ax2 = slot_x(0) + bw - 12
    d.arrow([(ax1, y + 38), (ax2, y + 38)], color, mk, 1.4)
    y += 72

d.line(20, 356, W - 20, 356, RULE, 0.8)
d.t(20, 380, "무선 링크는 ARQ 유지 · 많은 저오류 유선 링크는 재전송 생략", 13, MUTED, KR, "start")

d.legend(396, [("링크 국소 복구 (1링크)", ACC), ("종단 간 복구 (6링크)", INFO), ("오류 발생", BAD)])

out = pathlib.Path(__file__).resolve().parent.parent / "06-01.recovery-span.svg"
d.save(out)
print("→", out)
