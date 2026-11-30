# 타입 스펙: type-nested
# 04-01.escape-paths — chroot 에서는 .. 가 원래 루트까지 올라가고, pivot_root 뒤에는 새 루트에서 멈춘다. 열린 fd 는 따로 남는다
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, BAD, PAPER, PAPER2, KR, MONO

W, H = 960, 496

d = D(
    W,
    H,
    "DEVOPS · CONTAINER · 04-01",
    "chroot 와 pivot_root 의 탈출 경로",
    "chroot 한 프로세스는 상위 이동으로 원래 루트의 파일을 읽고, pivot_root 와 umount 뒤에는 새 루트에서 멈추며 미리 연 fd 로만 분리된 파일이 읽힌다",
    lead="같은 escape 바이너리 · chroot(.esc) → chdir(..) ×32 → chroot(.)",
)


def ring(x, y, w, h, color, label, sw=1.2, dash=None):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="none" stroke="{color}" stroke-width="{sw}"{ds}/>')
    d.t(x + 16, y + 24, label, 13, color if color != RULE else INK, KR, "start", 600)


def file_card(x, y, w, color, name, result):
    d.tone(x, y, w, 52, color, 6, "14", 1.2)
    d.t(x + w // 2, y + 22, name, 13, INK, MONO, "middle", 600)
    d.t(x + w // 2, y + 42, result, 13, color, KR, "middle", 600)


# 패널 머리
d.t(24, 108, "chroot", 16, INK, MONO, "start", 600)
d.t(496, 108, "pivot_root + umount -l", 16, INK, MONO, "start", 600)

# ── 왼쪽: 원래 루트 ⊃ merged ⊃ .esc ──
ring(24, 120, 440, 296, MUTED, "mount namespace 의 원래 /")
file_card(200, 156, 240, BAD, "host-secret.txt", "읽힘: HOST-ONLY")
ring(56, 244, 376, 148, MUTED, "merged · 프로세스 /")
ring(80, 296, 152, 72, RULE, ".esc · 새 /")
d.arrow([(320, 332), (320, 210)], BAD, "bad", 1.8)
d.o.append(f'<circle cx="320" cy="336" r="5" fill="{BAD}"/>')
d.t(320, 364, "cwd", 13, BAD, MONO, "middle", 600)
d.t(332, 232, "cd .. ×32", 13, BAD, MONO, "start", 600)

# ── 오른쪽: merged 가 마운트 루트 ──
ring(496, 120, 440, 180, OK, "merged · mount namespace 의 /")
ring(520, 200, 152, 72, RULE, ".esc · 새 /")
d.arrow([(736, 240), (736, 174)], OK, "ok", 1.8)
d.o.append(f'<circle cx="736" cy="244" r="5" fill="{OK}"/>')
d.t(736, 272, "cwd", 13, OK, MONO, "middle", 600)
d.line(708, 168, 764, 168, OK, 3)
d.t(776, 172, "여기서 멈춤", 13, OK, KR, "start", 600)
d.t(748, 212, "cd .. ×32", 13, OK, MONO, "start", 600)

# 분리된 옛 루트
ring(496, 332, 440, 84, SOFT, "분리된 옛 마운트", 1.2, "6 4")
d.t(512, 392, "경로로는 없음", 13, MUTED, KR, "start")
file_card(680, 350, 240, ACC, "host-secret.txt", "fd 3 으로 읽힘")
d.arrow([(892, 276), (892, 348)], ACC, "acc", 1.8, "6 4")
d.chip(880, 264, "셸 fd 3", ACC, 13)

d.legend(448, [("원래 루트까지 탈출", BAD), ("새 루트에서 멈춤", OK), ("미리 연 fd", ACC)])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "04-01.escape-paths.svg")
d.save(out_path)
print("ok gen-04-01.escape-paths")
