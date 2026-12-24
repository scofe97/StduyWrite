# 타입 스펙: type-architecture-delta — STP 미적용 스위치 고리(무한 루프)와 STP 적용(중복 링크 차단) 토폴로지 비교.
#   축약: dd-overflow-check의 transform 한계를 피하기 위해 Before·Changes·After 세 패널의 로컬 좌표를
#   동일 피치(4px) 오프셋으로 직접 계산해 배치했다.
# 출처: 《Computer Networking A Top-Down Approach》 9판 §6.4.3 스위치 신장 트리(STP) 제약
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, KR, MONO

W, H = 960, 464
d = D(W, H, "SECTION 6.4.3 · STP LOOP VS SPANNING TREE",
      "고리는 폭풍을 만들고 신장 트리는 고리를 끊습니다",
      "스위치 3대가 고리로 연결되면 TTL이 없는 브로드캐스트가 끝없이 순환한다. STP는 중복 링크 C를 논리 차단해 트리로 만든다.",
      "Before와 After의 스위치 좌표는 동일합니다. 링크 C 하나의 상태 변화가 루프를 끊습니다.")

PY, PH = 104, 296

# Panel 1: BEFORE (x=28..352)
BX, BW = 28, 324
d.box(BX, PY, BW, PH, PAPER2, f"{BAD}66", 1.1, 8)
d.t(BX + 16, PY + 26, "BEFORE · STP 없음 (고리)", 13, BAD, KR, "start", 600)

# Panel 2: CHANGES ledger (x=368..592)
CX, CW = 368, 224
d.box(CX, PY, CW, PH, PAPER, RULE, 1.0, 8)
d.t(CX + 16, PY + 26, "CHANGES · STP 적용", 13, INK, KR, "start", 600)
d.line(CX + 16, PY + 38, CX + CW - 16, PY + 38, RULE, 0.8)

LEDGER = [
    ("CHANGED", "S1", "루트 브리지 선출", ACC),
    ("BLOCKED", "링크 C (S2-S3)", "중복 포트 논리 차단", WARN),
    ("FIXED", "링크 A · B", "고리 제거 · 트리 형성", OK),
]
for i, (tag, obj, desc, c) in enumerate(LEDGER):
    ly = PY + 60 + i * 76
    d.tone(CX + 12, ly, CW - 24, 62, c, 6, "12", 1.1)
    d.t(CX + 24, ly + 24, f"{tag} · {obj}", 12, c, KR, "start", 600)
    d.t(CX + 24, ly + 48, desc, 13, INK, KR, "start")

# Panel 3: AFTER (x=608..932)
AX, AW = 608, 324
d.box(AX, PY, AW, PH, PAPER2, f"{OK}66", 1.1, 8)
d.t(AX + 16, PY + 26, "AFTER · STP 적용 (트리)", 13, OK, KR, "start", 600)

# Identical local node offsets in Before (BX) and After (AX)
# S1: (108, 52, 108, 48), S2: (20, 184, 108, 48), S3: (196, 184, 108, 48)
def draw_panel(px, is_after):
    s1 = (px + 108, PY + 52, 108, 48)
    s2 = (px + 20, PY + 184, 108, 48)
    s3 = (px + 196, PY + 184, 108, 48)

    # Links drawn BEFORE boxes (orthogonal only)
    if not is_after:
        # 링크 A: S1 left -> S2 top (BAD loop)
        d.path(f"M {s1[0]} {s1[1] + 24} L {s2[0] + 54} {s1[1] + 24} L {s2[0] + 54} {s2[1] - 2}", BAD, 1.6, m="bad")
        # 링크 B: S3 top -> S1 right (BAD loop)
        d.path(f"M {s3[0] + 54} {s3[1]} L {s3[0] + 54} {s1[1] + 24} L {s1[0] + s1[2] + 2} {s1[1] + 24}", BAD, 1.6, m="bad")
        # 링크 C: S2 right -> S3 left (BAD loop)
        d.path(f"M {s2[0] + s2[2]} {s2[1] + 24} L {s3[0] - 2} {s3[1] + 24}", BAD, 1.6, m="bad")
        d.t(px + 162, PY + 136, "무한 순환 (TTL 없음)", 13, BAD, KR, "middle", 600)
        d.t(px + 162, PY + 158, "브로드캐스트 폭풍", 13, BAD, KR, "middle")
        d.t(px + 162, PY + 266, "링크 C 활성 (고리 닫힘)", 13, BAD, KR, "middle")
    else:
        # 링크 A: S1 left -> S2 top (OK active tree)
        d.path(f"M {s1[0]} {s1[1] + 24} L {s2[0] + 54} {s1[1] + 24} L {s2[0] + 54} {s2[1] - 2}", OK, 1.6, m="ok")
        # 링크 B: S1 right -> S3 top (OK active tree)
        d.path(f"M {s1[0] + s1[2]} {s1[1] + 24} L {s3[0] + 54} {s1[1] + 24} L {s3[0] + 54} {s3[1] - 2}", OK, 1.6, m="ok")
        # 링크 C: S2 right -- S3 left (WARN blocked dashed)
        d.line(s2[0] + s2[2], s2[1] + 24, s3[0], s3[1] + 24, WARN, 1.6, "5 4")
        # Crisp X marker at center of 링크 C
        mx, my = px + 162, s2[1] + 24
        d.line(mx - 8, my - 8, mx + 8, my + 8, WARN, 2.0)
        d.line(mx - 8, my + 8, mx + 8, my - 8, WARN, 2.0)
        d.t(px + 162, PY + 136, "단일 경로 · 순환 없음", 13, OK, KR, "middle", 600)
        d.t(px + 162, PY + 158, "정상 프레임 전달", 13, OK, KR, "middle")
        d.t(px + 162, PY + 266, "링크 C 차단 (장애 시 예비)", 13, WARN, KR, "middle", 600)

    # Nodes
    c1 = ACC if is_after else BAD
    c23 = OK if is_after else BAD
    d.tone(*s1, c1, 6, "1C" if is_after else "14", 1.5 if is_after else 1.2)
    d.t(s1[0] + 54, s1[1] + 20, "S1", 13, c1, MONO, "middle", 600)
    d.t(s1[0] + 54, s1[1] + 40, "루트 브리지" if is_after else "스위치 1", 13, INK, KR, "middle")

    for box, nm, sub in ((s2, "S2", "스위치 2"), (s3, "S3", "스위치 3")):
        d.tone(*box, c23, 6, "14", 1.2)
        d.t(box[0] + 54, box[1] + 20, nm, 13, c23, MONO, "middle", 600)
        d.t(box[0] + 54, box[1] + 40, sub, 13, INK, KR, "middle")

    # Link labels (clear of vertical lines at px+74 and px+250)
    d.t(px + 64, PY + 124, "링크 A", 12, c23, KR, "end", 600)
    d.t(px + 260, PY + 124, "링크 B", 12, c23, KR, "start", 600)

draw_panel(BX, False)
draw_panel(AX, True)

d.legend(416, [("루트 선출 (초점)", ACC), ("무한 루프 (STP 없음)", BAD), ("차단 링크 (예비)", WARN), ("활성 트리 링크", OK)])

out = pathlib.Path(__file__).resolve().parent.parent / "06-04.stp-loop-vs-tree.svg"
d.save(out)
print("→", out)
