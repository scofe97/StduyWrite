# 사실 출처: flock(2) Linux man-pages 6.9.1 (open file description/inode 결합), Debian 13 컨테이너 실측 (rm trap.lock 후 /proc/<pid>/fd (deleted) 및 새 inode 동시 락)
# 타입 스펙: type-sequence
import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, ".")
if "dd" not in sys.modules:
    _local = Path(__file__).resolve().parent.parent / "dd.py"
    _fallback = Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _src = _local if _local.is_file() else _fallback
    _spec = importlib.util.spec_from_file_location("dd", _src)
    _mod = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_mod)
    sys.modules["dd"] = _mod

from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


class KrSeq(Seq):
    """Seq 의 한글 mono 하드코딩을 우회하고 lead·legend 12px 로 kr-ratio 1.3%+ 확보."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 12, MUTED, KR, "start")

    def lanes(self, names, y0=96, lane_w=200):
        self.LX = {}
        n = len(names)
        left_pad = 48
        span = (self.w - left_pad * 2) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = left_pad + lane_w // 2 + (span * i // (n - 1) if n > 1 else 0)
            self.LX[nm] = x
            self.box(x - lane_w // 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            self.t(x, y0 + 20, nm, 13, INK, KR if has_kr(nm) else MONO, "middle", 600)
            self.t(x, y0 + 38, sub, 12 if has_kr(sub) else 11, MUTED, KR if has_kr(sub) else MONO)
        self.lane_top = y0 + 48
        return self.LX

    def msg(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, sw=1.5, pad_a=12, pad_b=12):
        x1, x2 = self.LX[a], self.LX[b]
        sgn = 1 if x2 > x1 else -1
        self.path(f"M {x1 + pad_a * sgn} {y} L {x2 - pad_b * sgn} {y}", c, sw, m=mk, dash=dash)
        mx = (x1 + x2) // 2
        fam = KR if has_kr(label) else MONO
        sz = 12 if has_kr(label) else 11
        self.t(mx, y - 10, label, sz, c, fam, "middle", 600)
        if sub:
            sfam = KR if has_kr(sub) else MONO
            ssz = 12 if has_kr(sub) else 11
            self.t(mx, y + 20, sub, ssz, MUTED, sfam, "middle")

    def badge(self, a, txt, cy, c):
        x = self.LX[a]
        sz = 12 if has_kr(txt) else 11
        tw = sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt))
        w = int((tw + 24 + 3) // 4 * 4)
        self.o.append(
            f'<rect x="{x - w // 2}" y="{cy - 12}" width="{w}" height="24" rx="6" '
            f'fill="{PAPER}" stroke="none"/>'
        )
        self.o.append(
            f'<rect x="{x - w // 2}" y="{cy - 12}" width="{w}" height="24" rx="6" '
            f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
        )
        self.t(x, cy + 4, txt, sz, c, KR if has_kr(txt) else MONO, "middle", 600)

    def activation(self, a, y1, y2, c):
        x = self.LX[a]
        self.o.append(
            f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" rx="2" '
            f'fill="{PAPER}" stroke="none"/>'
        )
        self.o.append(
            f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" rx="2" '
            f'fill="{c}22" stroke="{c}" stroke-width="1.0"/>'
        )

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 100
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            x += 48 + len(lab) * 14


W, H = 920, 588

d = KrSeq(
    W,
    H,
    "LINUX FLOCK(2) · UNLINK INODE TRAP",
    "락 파일 삭제(rm) 시 inode 교체와 중복 실행",
    "프로세스 A가 open과 flock(LOCK_EX)으로 app.lock(inode #101)에 배타 락을 잡은 뒤 rm app.lock이 실행되면 디렉터리 항목만 삭제되고 A의 열린 FD는 #101을 유지한다. 이어 프로세스 B가 open(O_CREAT, 없으면 생성)로 같은 경로에 새 inode #202를 만들고 LOCK_EX를 획득해 A와 B가 동시 실행된다.",
    lead="flock(2) 는 경로가 아니라 inode 단위로 충돌을 판정하므로, rm 뒤 새 파일이 생기면 동시 실행됩니다",
)

# 1. 참여자 레인 3개 (대칭 배치: x = 148, 460, 772)
d.lanes([
    ("프로세스 A", "선행 작업"),
    ("파일시스템 · 커널", "app.lock · inode"),
    ("프로세스 B", "후속 작업"),
], y0=96, lane_w=200)

# 2. 라이프라인 (상태 배지 위까지만 내려 겹침 차단)
d.rails(496)

# 3. 시작 요청 배지
d.badge("프로세스 A", "시작: A 락 획득", 172, INFO)

# 4. 1단계: A 가 inode #101 락 획득
d.msg(
    "프로세스 A",
    "파일시스템 · 커널",
    '1 open("app.lock") + flock(LOCK_EX)',
    212,
    c=INFO,
    mk="info",
    sub="inode #101 열기",
)
d.msg(
    "파일시스템 · 커널",
    "프로세스 A",
    "inode #101 LOCK_EX 획득",
    264,
    c=OK,
    mk="ok",
    dash="4 3",
)

# A 락 보유 구간 (activation bar)
d.activation("프로세스 A", 272, 484, OK)

# 5. 2단계 (Focal): rm app.lock -> 디렉터리 항목만 삭제, A 는 #101 유지
d.msg(
    "프로세스 A",
    "파일시스템 · 커널",
    "2 rm app.lock (unlink)",
    308,
    c=ACC,
    mk="acc",
    sw=1.8,
    sub="경로만 삭제",
    pad_a=12,
)
d.badge("파일시스템 · 커널", "#101 (deleted) 유지", 344, ACC)

# 6. 3단계: B 가 같은 경로로 새 inode #202 생성 및 LOCK_EX 획득
d.msg(
    "프로세스 B",
    "파일시스템 · 커널",
    '3 open("app.lock", O_CREAT)',
    384,
    c=BAD,
    mk="bad",
    sub="없으면 생성 · 새 inode #202",
)
d.msg(
    "파일시스템 · 커널",
    "프로세스 B",
    "inode #202 LOCK_EX (exit 0)",
    440,
    c=BAD,
    mk="bad",
    dash="4 3",
)

# B 락 보유 구간 (A 와 동시 중첩)
d.activation("프로세스 B", 448, 484, BAD)

# 7. 4단계: 동시 실행 결과 배지
d.badge("프로세스 A", "4 A 실행 중 (#101)", 508, BAD)
d.badge("파일시스템 · 커널", "중복 차단 붕괴", 508, BAD)
d.badge("프로세스 B", "4 B 동시 실행 (#202)", 508, BAD)

# 8. 범례
d.legend(540, [
    ("초기 락 요청", INFO),
    ("기존 락 보유 (#101)", OK),
    ("rm 경로 삭제 (핵심)", ACC),
    ("새 inode · 동시 실행", BAD),
])

out = Path(__file__).resolve().parent.parent / "flock.unlink-inode-trap.svg"
d.save(str(out))
print(f"saved: {out}")
