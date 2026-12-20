#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-nested
# 사실 출처: Linux v6.12 kernel/pid_namespace.c, kernel/exit.c, kernel/pid.c, OrbStack VM 실측(PID 9131·9132)
"""호스트 Root PID NS(level 0) 안에 중첩된 자식 PID NS(level 1)의 NSpid 계층과 PID 1 종료 시 결과 대조."""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 476
LEG_Y = 432
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def ring(d_obj, x, y, w, h, label, stroke, fill_op, sw=1.1, lab_c=MUTED):
    d_obj.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{fill_op}" stroke="{stroke}" stroke-width="{sw}"/>'
    )
    kr = any("가" <= ch <= "힣" for ch in str(label))
    sz = 12
    tw = len(str(label)) * (sz * 1.0 if kr else sz * 0.62) + 16
    d_obj.o.append(f'<rect x="{x + 12}" y="{y - 9}" width="{tw:.1f}" height="18" fill="{PAPER}"/>')
    d_obj.t(x + 20, y + 4, label, sz, lab_c, KR if kr else MONO, "start", 600)


d = D(
    W,
    H,
    "PID NAMESPACE · NESTING & PID 1 LIFECYCLE",
    "PID 네임스페이스 중첩 계층과 PID 1 사망 대조",
    "호스트 Root PID NS(level 0, pid:[4026532291])가 자식 PID NS(level 1)를 감싸는 중첩 구조. "
    "실측 프로세스 bash(NSpid 9131 1)와 sleep(NSpid 9132 2)은 호스트와 자식 양쪽 번호를 동시에 가진다. "
    "호스트 PID 1 사망은 커널 패닉을, 자식 PID 1 사망은 zap_pid_ns_processes()로 NS 전체 SIGKILL을 부른다.",
    lead="OrbStack 실측(NSpid 9131 1 · 9132 2): 호스트 PID 1 사망은 커널 패닉, 자식 PID 1 사망은 NS 전체 SIGKILL",
)

# 1. Outer Ring: Root PID NS (level 0)
RX, RY, RW, RH = 24, 108, 872, 304
ring(d, RX, RY, RW, RH, "LEVEL 0 · ROOT PID NS · [4026532291]", INFO, f"{INK}04", 1.2, INFO)

# Host PID 1 & death boxes
H1X, H1Y, H1W, H1H = 48, 144, 212, 88
HDX, HDY, HDW, HDH = 48, 284, 212, 88

# 2. Inner Ring: Child PID NS (level 1, Focal ACC)
CX, CY, CW, CH = 296, 144, 576, 240
ring(d, CX, CY, CW, CH, "LEVEL 1 · CHILD PID NS", ACC, f"{ACC}0D", 1.6, ACC)

P1X, P1Y, P1W, P1H = 324, 180, 224, 84
P2X, P2Y, P2W, P2H = 620, 180, 224, 84
ZPX, ZPY, ZPW, ZPH = 324, 296, 520, 64

# 3. Arrows BEFORE boxes
d.arrow([(H1X + H1W // 2, H1Y + H1H), (H1X + H1W // 2, HDY)], BAD, "bad", 1.5)
d.t(H1X + H1W // 2 + 12, H1Y + H1H + 30, "종료 시", 12, BAD, KR, "start", 600)

d.arrow([(P1X + P1W, P1Y + P1H // 2), (P2X, P2Y + P2H // 2)], OK, "ok", 1.5)
d.t((P1X + P1W + P2X) // 2, P1Y + P1H // 2 - 12, "fork", 11, OK, MONO, "middle", 600)

d.arrow([(P1X + P1W // 2, P1Y + P1H), (P1X + P1W // 2, ZPY)], WARN, "warn", 1.5)
d.t(P1X + P1W // 2 + 12, P1Y + P1H + 20, "PID 1 종료", 12, WARN, KR, "start", 600)

d.arrow([(P2X + P2W // 2, ZPY), (P2X + P2W // 2, P2Y + P2H)], BAD, "bad", 1.5, "4 3")
d.t(P2X + P2W // 2 + 12, P2Y + P2H + 20, "SIGKILL", 11, BAD, MONO, "start", 700)

# 4. Boxes
d.box(H1X, H1Y, H1W, H1H, PAPER2, INFO, 1.1, 6)
d.t(H1X + H1W // 2, H1Y + 26, "호스트 PID 1", 13, INK, KR, "middle", 600)
d.t(H1X + H1W // 2, H1Y + 50, "systemd", 11, INFO, MONO, "middle")
d.t(H1X + H1W // 2, H1Y + 72, "하위 NS 관측", 12, MUTED, KR, "middle")

d.tone(HDX, HDY, HDW, HDH, BAD, 6, "14", 1.2)
d.t(HDX + HDW // 2, HDY + 30, "커널 패닉", 13, BAD, KR, "middle", 700)
d.t(HDX + HDW // 2, HDY + 56, "exit.c panic()", 11, INK, MONO, "middle")

d.tone(P1X, P1Y, P1W, P1H, ACC, 6, "14", 1.4)
d.t(P1X + P1W // 2, P1Y + 26, "자식 NS PID 1", 13, ACC, KR, "middle", 700)
d.t(P1X + P1W // 2, P1Y + 48, "bash · 9131→1", 11, INK, MONO, "middle", 600)
d.t(P1X + P1W // 2, P1Y + 70, "고아 회수", 12, MUTED, KR, "middle")

d.box(P2X, P2Y, P2W, P2H, PAPER2, OK, 1.1, 6)
d.t(P2X + P2W // 2, P2Y + 26, "자식 PID 2", 13, OK, KR, "middle", 600)
d.t(P2X + P2W // 2, P2Y + 48, "sleep · 9132→2", 11, INK, MONO, "middle", 600)
d.t(P2X + P2W // 2, P2Y + 70, "상위 PID 미노출", 12, MUTED, KR, "middle")

d.tone(ZPX, ZPY, ZPW, ZPH, WARN, 6, "14", 1.2)
d.t(ZPX + ZPW // 2, ZPY + 26, "zap_pid_ns_processes()", 12, WARN, MONO, "middle", 700)
d.t(ZPX + ZPW // 2, ZPY + 48, "NS 전원 SIGKILL · fork ENOMEM", 12, INK, KR, "middle")

# 5. Legend
d.legend(
    LEG_Y,
    [
        ("Root PID NS", INFO),
        ("자식 PID NS (Focal)", ACC),
        ("정상 실행·상속", OK),
        ("NS 정리", WARN),
        ("패닉·SIGKILL", BAD),
    ],
)

out = ASSETS / "04-01.pid-ns-nesting-lifecycle.svg"
d.save(str(out))
print(f"wrote {out.name}")
