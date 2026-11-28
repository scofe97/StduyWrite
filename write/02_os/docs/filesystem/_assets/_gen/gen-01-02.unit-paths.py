# 01-02 §1 단위 파일 네 자리와 FHS 짝.
# 타입 스펙: type-layers — 우선순위가 있는 네 경로를 같은 폭의 가로 띠로 쌓고 왼쪽 여백에 방향을 둔다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, INFO, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO

W, H = 880, 544
d = D(W, H, "SYSTEMD · UNIT LOAD PATH",
      "단위 파일 네 자리와 FHS 짝",
      "같은 이름이면 위쪽 경로가 이기며 각 경로는 FHS 에서 파일을 나눈 관리 주체 축과 짝을 이루는 그림.",
      "먼저 찾는 경로가 위에 있고 놓는 주체가 FHS 축과 같습니다")

SX, SW, LH, STRIDE, Y0 = 76, 776, 64, 72, 112
layers = [
    ("/etc/systemd/system", "관리자 작성 · /etc 짝", ACC),
    ("/run/systemd/system", "런타임 생성 · /run 짝", WARN),
    ("/usr/local/lib/systemd/system", "직접 빌드·설치 · /usr/local 짝", OK),
    ("/usr/lib/systemd/system", "배포판 패키지 · /usr 짝", INFO),
]
for i, (path, sub, col) in enumerate(layers):
    y = Y0 + i * STRIDE
    d.tone(SX, y, SW, LH, col, r=6, op="12", sw=1.4 if col == ACC else 1.1)
    d.t(SX + 16, y + 38, str(i + 1), 13, col, MONO, "start", 600)
    d.t(SX + 48, y + 38, path, 15, INK, MONO, "start", 600)
    d.t(SX + SW - 16, y + 38, sub, 13, MUTED, KR, "end")

# 왼쪽 여백: 위로 갈수록 먼저 찾는다
d.t(44, 120, "먼저", 13, MUTED, KR, "middle")
d.t(44, 138, "찾음", 13, MUTED, KR, "middle")
d.arrow([(44, Y0 + 3 * STRIDE + LH), (44, 152)], MUTED, "ar", 1.4)

# /opt 앱: 단위는 /etc, 본체는 /opt
d.t(SX, 418, "예: /opt 앱은 단위와 본체가 다른 트리에 있다", 12, SOFT, KR, "start")
LX, LW, RX, RW, BY, BH = SX, 320, 516, 336, 432, 64
d.box(LX, BY, LW, BH, PAPER2, RULE, 1.0, 6)
d.t(LX + 16, BY + 28, "/etc/systemd/system/myapp.service", 13, INK, MONO, "start", 600)
d.t(LX + 16, BY + 50, "단위 파일 (호스트 설정)", 13, MUTED, KR, "start")
d.box(RX, BY, RW, BH, PAPER2, RULE, 1.0, 6)
d.t(RX + 16, BY + 28, "/opt/myapp/bin/myapp", 13, INK, MONO, "start", 600)
d.t(RX + 16, BY + 50, "제품 본체 (/opt 트리)", 13, MUTED, KR, "start")
d.arrow([(LX + LW + 2, BY + BH // 2), (RX - 2, BY + BH // 2)], MUTED, "ar", 1.4)
d.t((LX + LW + RX) // 2, BY + BH // 2 - 10, "ExecStart=", 12, MUTED, MONO, "middle", 600)

d.legend(504, [("관리자 자리 (focal)", ACC), ("런타임", WARN), ("로컬 빌드", OK), ("배포판 패키지", INFO)])
d.save("01-02.unit-paths.svg")
