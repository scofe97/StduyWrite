# 타입 스펙: type-sequence
# 07-04 §4 연결 직후 Controller 가 보내는 첫 호출을 Java 21 Agent 와 Java 17 Agent 가 각각 받는 순서
"""07-04 연결 직후의 첫 호출 — 도식 생성기.

실행: cd ~/runners-high/write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-04.agent-first-call.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import (Seq, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK,  # noqa: E402
                INFO, KR, MONO)


def _kr(txt):
    return KR if any("가" <= c <= "힣" for c in str(txt)) else MONO


def _text_w(txt, size):
    return sum(size * (1.0 if "가" <= c <= "힣" else 0.62) for c in str(txt)) + 16


class SeqKR(Seq):
    def lanes_grid(s, names, y0=104, lane_w=212, x0=48, stride=336):
        s.LX = {}
        for i, (nm, sub) in enumerate(names):
            cx = x0 + lane_w // 2 + i * stride
            s.LX[nm] = cx
            s.box(cx - lane_w // 2, y0, lane_w, 44, PAPER2, RULE, 1.0, 6)
            s.t(cx, y0 + 20, nm, 13, INK, _kr(nm), "middle", 600)
            s.t(cx, y0 + 36, sub, 12, MUTED, _kr(sub))
        s.lane_top = y0 + 44
        return s.LX

    def msg(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
        x1, x2 = s.LX[a], s.LX[b]
        d = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 8 * d} {y} L {x2 - 12 * d} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) // 2
        lw = int(_text_w(label, 13))
        s.o.append(f'<rect x="{mx - lw // 2}" y="{y - 24}" width="{lw}" height="18" rx="3" fill="{PAPER}"/>')
        s.t(mx, y - 10, label, 13, c, _kr(label), "middle", 600)
        if sub:
            sw = int(_text_w(sub, 12))
            s.o.append(f'<rect x="{mx - sw // 2}" y="{y + 6}" width="{sw}" height="16" rx="3" fill="{PAPER}"/>')
            s.t(mx, y + 19, sub, 12, MUTED, _kr(sub))

    def state(s, a, txt, y, c):
        x = s.LX[a]
        w = int(_text_w(txt, 12)) + 8
        s.o.append(f'<rect x="{x - w // 2}" y="{y - 12}" width="{w}" height="24" rx="4" '
                   f'fill="{PAPER}" stroke="{c}" stroke-width="1.1"/>')
        s.o.append(f'<rect x="{x - w // 2}" y="{y - 12}" width="{w}" height="24" rx="4" '
                   f'fill="{c}22"/>')
        s.t(x, y + 4, txt, 12, c, _kr(txt))


W = 960
S = 72
Y_START = 196
Y_STATE = Y_START + S * 3 - 8
RAIL_BOT = Y_STATE + 28
LEG_Y = RAIL_BOT + 20
H = LEG_Y + 48

d = SeqKR(
    W,
    H,
    "JENKINS · FIRST CALL AFTER CONNECT",
    "연결 직후의 첫 호출",
    "채널이 열리면 Controller 가 SlaveVersion 호출을 보내고, 이 클래스는 Java 21 용이라 Java 21 Agent 는 버전을 답하지만 Java 17 Agent 는 UnsupportedClassVersionError 로 멈춘다",
    "2.580.3 의 SlaveComputer 가 채널을 연 뒤 가장 먼저 보내는 호출입니다",
)

C, A21, A17 = "Controller", "Agent · Java 21", "Agent · Java 17"
d.lanes_grid([
    (C, "jenkins-core 2.580.3"),
    (A21, "remoting.jar"),
    (A17, "remoting.jar"),
])
d.rails(RAIL_BOT)

y = Y_START
d.msg(C, A21, "channel.call(SlaveVersion)", y, INFO, "info", sub="클래스 파일 Java 21")
y += S
d.msg(A21, C, "Remoting 버전 응답", y, OK, "ok", dash="5 4", sub="3386.v353e57a_1b_ea_0")
y += S
d.msg(C, A17, "channel.call(SlaveVersion)", y, INFO, "info", sub="같은 클래스 파일")
d.state(A17, "UnsupportedClassVersionError", y + 44, ACC)

d.legend(LEG_Y, [
    ("Controller 의 호출", INFO),
    ("정상 응답", OK),
    ("Java 17 Agent 의 실패", ACC),
])

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-04.agent-first-call.svg"
d.save(str(out_path))
print("saved", out_path)
