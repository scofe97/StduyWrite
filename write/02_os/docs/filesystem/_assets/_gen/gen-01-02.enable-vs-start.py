# 01-02 §2 enable 과 start 가 바꾸는 단위 상태 (GCP VM 실측: Ubuntu 24.04, systemd 255).
# 타입 스펙: type-state — 상태 네 개를 가로로 펴고 전이마다 명령 이름을 붙인다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, INFO, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO

W, H = 980, 412
d = D(W, H, "SYSTEMD · ENABLE VS START",
      "enable 과 start 가 바꾸는 단위 상태",
      "greeter.timer 가 static 에서 active 까지 가는 동안 daemon-reload 는 읽기만 하고 enable 은 링크를, start 는 실행을 맡는 상태도.",
      "링크는 enable 이 만들고 켜는 일은 start 가 따로 합니다")

SX, SW, SH, GAP, SY = 26, 136, 84, 128, 132
states = [
    ("static", "저장만 된 파일", INFO),
    ("disabled", "읽힘 · 링크 없음", INFO),
    ("enabled", "링크 있음 · 꺼짐", WARN),
    ("active", "켜져 있음", OK),
]
cmds = ["daemon-reload", "enable", "start"]
mid = SY + SH // 2
for i, (nm, sub, col) in enumerate(states):
    x = SX + i * (SW + GAP)
    d.tone(x, SY, SW, SH, col, r=8, op="12", sw=1.2)
    d.t(x + SW // 2, SY + 38, nm, 15, INK, MONO, "middle", 600)
    d.t(x + SW // 2, SY + 62, sub, 13, MUTED, KR, "middle")
for i, cmd in enumerate(cmds):
    x1 = SX + i * (SW + GAP) + SW
    x2 = x1 + GAP
    d.arrow([(x1 + 2, mid), (x2 - 2, mid)], MUTED, "ar", 1.4)
    d.t((x1 + x2) // 2, mid - 12, cmd, 12, ACC if cmd == "enable" else MUTED, MONO, "middle", 600)

# enable 이 만드는 링크 (focal)
ex = SX + 1 * (SW + GAP) + SW + GAP // 2
d.line(ex, mid + 6, ex, 262, ACC, 1.2, "4 4")
BX, BW, BY, BH = 270, 440, 262, 64
d.o.append(f'<rect x="{BX}" y="{BY}" width="{BW}" height="{BH}" rx="6" fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
d.t(BX + BW // 2, BY + 26, "enable 이 만드는 링크", 13, ACC, KR, "middle", 600)
d.t(BX + BW // 2, BY + 48, "/etc/systemd/system/timers.target.wants/greeter.timer", 12, INK, MONO, "middle", 600)

d.legend(372, [("파일만 있음 · 링크 없음", INFO), ("링크 있음 · 꺼짐", WARN), ("켜져 있음", OK), ("enable 이 만든 링크", ACC)])
d.save("01-02.enable-vs-start.svg")
