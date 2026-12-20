#!/usr/bin/env python3
# 타입 스펙: type-nested
"""03-02 컨테이너 샌드박싱 3단계 격리 경계와 open()·read() 도달 범위."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 540
d = D(
    W,
    H,
    "VIRTUALIZATION · 03-02 · NESTED",
    "컨테이너 샌드박싱 3단계 격리 경계",
    "runc 공유 커널, gVisor 유저공간 커널 Sentry와 별도 프로세스 Gofer, Kata 경량 VM 게스트 커널의 포함 계층과 open()·read() 시스템 콜이 닿는 호스트 커널 경계를 대비한다.",
    "오른쪽으로 갈수록 앱과 호스트 커널 사이의 격리 계층이 두꺼워지고, 직접 노출되는 호스트 syscall 표면이 줄어듭니다.",
)


def ring(x, y, w, h, label, stroke_c, fill_op="08", sw=1.0, label_c=None, dash=None):
    """type-nested 포함 링 + 내부 좌상단 계층 라벨."""
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{stroke_c}{fill_op}" stroke="{stroke_c}" stroke-width="{sw}"{ds}/>'
    )
    kr = any("가" <= ch <= "힣" for ch in label)
    d.t(x + 14, y + 22, label, 13 if kr else 12, label_c or stroke_c, KR if kr else MONO, "start", 600)


# Deterministic 3-column nested layout (all multiples of 4)
COL_W = 296
GAP = 20
X0 = [16, 332, 648]
CX = [x + COL_W // 2 for x in X0]

TOP_Y = 96
OUTER_H = 376
KERN_Y = TOP_Y + 320  # 416
KERN_H = 40

# ── Column 1: runc (공유 커널 + NS/seccomp) ─────────────────────────
x = X0[0]
ring(x, TOP_Y, COL_W, OUTER_H, "runc · 공유 커널", BAD, "0A", 1.1, BAD)
ring(x + 20, TOP_Y + 36, COL_W - 40, 216, "NS, cgroup, seccomp", MUTED, "0C", 1.0, MUTED, "4 3")
ring(x + 40, TOP_Y + 72, COL_W - 80, 76, "컨테이너 앱", INFO, "14", 1.2, INFO)

d.t(CX[0], TOP_Y + 124, "open(), read()", 12, INK, MONO, "middle", 600)
d.arrow([(CX[0], TOP_Y + 148), (CX[0], KERN_Y - 4)], BAD, "bad", 1.6)
d.box(CX[0] - 58, TOP_Y + 208, 116, 26, PAPER, BAD, 0.8, r=4)
d.t(CX[0], TOP_Y + 226, "직접 syscall", 13, BAD, KR, "middle", 600)

d.tone(x + 20, KERN_Y, COL_W - 40, KERN_H, BAD, 6, "18", 1.1)
d.t(CX[0], KERN_Y + 25, "호스트 커널 (359개 API)", 13, INK, KR, "middle", 600)


# ── Column 2: gVisor (유저공간 커널 Sentry focal + 별도 Gofer) ────────
x = X0[1]
ring(x, TOP_Y, COL_W, OUTER_H, "gVisor (runsc) · 제한 API", MUTED, "08", 1.0, MUTED)
# Focal 1곳: Sentry 유저공간 커널 경계 (Gofer는 바깥 별도 프로세스)
ring(x + 20, TOP_Y + 36, COL_W - 40, 168, "Sentry (Go · 유저공간 커널)", ACC, "14", 1.4, ACC)
ring(x + 40, TOP_Y + 64, COL_W - 80, 60, "컨테이너 앱", INFO, "14", 1.2, INFO)

d.t(CX[1], TOP_Y + 108, "open(), read()", 12, INK, MONO, "middle", 600)
d.arrow([(CX[1], TOP_Y + 124), (CX[1], TOP_Y + 156)], ACC, "acc", 1.5)
d.tone(x + 40, TOP_Y + 156, COL_W - 80, 36, ACC, 6, "1A", 1.2)
d.t(CX[1], TOP_Y + 179, "Systrap · 유저 VFS", 13, INK, KR, "middle", 600)

# Left path: Sentry -> Host minimal API (Directfs / minimal syscalls)
LEFT_X = x + 76
d.arrow([(LEFT_X, TOP_Y + 204), (LEFT_X, KERN_Y - 4)], ACC, "acc", 1.4, dash="4 3")
d.box(LEFT_X - 46, TOP_Y + 248, 92, 26, PAPER, ACC, 0.8, r=4)
d.t(LEFT_X, TOP_Y + 266, "최소 API", 13, ACC, KR, "middle", 600)

# Right path: separate Gofer process outside Sentry ring
GOF_X = x + 144
GOF_W = 132
GOF_Y = TOP_Y + 236
GOF_H = 52
GOF_CX = GOF_X + GOF_W // 2
d.arrow([(GOF_CX, TOP_Y + 204), (GOF_CX, GOF_Y - 2)], WARN, "warn", 1.4)
d.o.append(
    f'<rect x="{GOF_X}" y="{GOF_Y}" width="{GOF_W}" height="{GOF_H}" rx="8" '
    f'fill="{WARN}12" stroke="{WARN}" stroke-width="1.1" stroke-dasharray="4 3"/>'
)
d.t(GOF_CX, GOF_Y + 21, "Gofer 프록시", 13, WARN, KR, "middle", 600)
d.t(GOF_CX, GOF_Y + 41, "별도 프로세스", 13, MUTED, KR, "middle")
d.arrow([(GOF_CX, GOF_Y + GOF_H), (GOF_CX, KERN_Y - 4)], WARN, "warn", 1.4, dash="4 3")

d.box(x + 20, KERN_Y, COL_W - 40, KERN_H, PAPER2, ACC, 1.0, 6)
d.t(CX[1], KERN_Y + 25, "호스트 커널 (최소 API)", 13, INK, KR, "middle", 600)


# ── Column 3: Kata Containers (하드웨어 VM + 게스트 커널) ───────────
x = X0[2]
ring(x, TOP_Y, COL_W, OUTER_H, "Kata · KVM 격리", OK, "08", 1.1, OK)
ring(x + 16, TOP_Y + 36, COL_W - 32, 208, "microVM (VMM)", OK, "0E", 1.2, OK)
ring(x + 36, TOP_Y + 68, COL_W - 72, 64, "컨테이너 앱", INFO, "16", 1.2, INFO)

d.t(CX[2], TOP_Y + 114, "open(), read()", 12, INK, MONO, "middle", 600)
d.arrow([(CX[2], TOP_Y + 132), (CX[2], TOP_Y + 172)], INFO, "info", 1.4)

ring(x + 36, TOP_Y + 172, COL_W - 72, 60, "게스트 커널", INFO, "10", 1.1, INFO)
d.t(CX[2], TOP_Y + 218, "게스트 VFS 처리", 13, INK, KR, "middle", 600)

d.arrow([(CX[2], TOP_Y + 244), (CX[2], KERN_Y - 4)], OK, "ok", 1.5, dash="4 3")
d.box(CX[2] - 66, TOP_Y + 268, 132, 24, PAPER, OK, 0.8, r=4)
d.t(CX[2], TOP_Y + 284, "VM Exit, virtio", 11, OK, MONO, "middle", 600)

d.tone(x + 16, KERN_Y, COL_W - 32, KERN_H, OK, 6, "18", 1.1)
d.t(CX[2], KERN_Y + 25, "호스트 커널 (KVM)", 13, INK, KR, "middle", 600)


# Legend (y=492, H=540 -> 48px margin)
d.legend(
    492,
    [
        ("직접 노출", BAD),
        ("Sentry 가로채기", ACC),
        ("Gofer 프록시", WARN),
        ("KVM VM 격리", OK),
        ("앱·게스트", INFO),
    ],
)

out = d.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "03-02.isolation-spectrum-syscall.svg"))
print("wrote:", out)
