# 16-03 §2 — 경계선 하나가 세 가지 쓰임을 만든다
# partition 을 "일부만 업데이트"로만 그리면 staging 과 canary 가 왜 같은 필드인지 안 보인다.
# 값을 옮겨 가며 세 상태를 나란히 놓아야 한 축의 눈금이라는 게 읽힌다.
# 타입 스펙: type-dp-security-matrix.md — 행은 partition 값 셋, 열은 번호별 파드. 경계선이 어디에 서느냐에 따라 같은 열의 값이
#           달라지는 것이 논지다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO
import ddx

d = D(960, 712, "KUBERNETES IN ACTION · 16-03",
      "경계선을 어디에 긋느냐가 전부다",
      "partition 값보다 ordinal 이 낮은 파드는 업데이트되지 않는다. 값을 replica 수 이상에 두면 대기하고, 하나만 넘겨 두면 canary 가 된다.",
      "replicas 5 · quiz-0 ~ quiz-4 · 업데이트는 높은 번호부터")

ORD = range(5)

def pod_box(cx, cy, title, sub, c, focal, dim):
    w, h = 144, 60
    x, y = cx - w // 2, cy - h // 2
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
        tc, sc = ACC, ACC
    elif dim:
        d.box(x, y, w, h, PAPER, RULE, 0.8, 6)
        tc, sc = SOFT, SOFT
    else:
        d.box(x, y, w, h, PAPER2, c or RULE, 1.1, 6)
        tc, sc = (c or INK), MUTED
    d.t(cx, cy - 4, title, 13, tc, MONO, "middle", 600)
    d.t(cx, cy + 16, sub, 12, sc, KR)

def row(y0, label, part, note, note_c, focal):
    ddx.band(d, y0, y0 + 168, "", x=24, w=912)
    d.t(40, y0 + 24, label, 13, ACC if focal else SOFT, KR, "start", 600)
    for o in ORD:
        cx = 136 + o * 172
        new = o >= part
        c = ACC if (new and focal) else (OK if new else SOFT)
        pod_box(cx, y0 + 96, f"quiz-{o}", "새 버전" if new else "옛 버전",
                c, focal and new, not new)
    if 0 < part < 5:
        lx = 136 + part * 172 - 86
        d.line(lx, y0 + 44, lx, y0 + 144, ACC, 1.6, "6 4")
        d.t(lx + 8, y0 + 48, f"partition {part}", 11, ACC, MONO, "start")
    elif part >= 5:
        lx = 912
        d.line(lx, y0 + 44, lx, y0 + 144, ACC, 1.6, "6 4")
        d.t(lx - 10, y0 + 48, f"partition {part}", 11, ACC, MONO, "end")
    else:
        d.t(64, y0 + 48, "partition 0", 11, OK, MONO, "start")
    d.t(480, y0 + 154, note, 13, note_c, KR)

row(100, "partition 5 — staging · 롤아웃 미발동", 5, "준비만 유지 · 파드 교체 없음", SOFT, False)
row(288, "partition 4 — canary 1대만 교체", 4, "최고 ordinal 1대만 새 버전 시험", ACC, True)
row(476, "partition 0 — 전체 교체", 0, "기본 RollingUpdate와 동일", OK, False)

d.legend(660, [("옛 버전 유지", SOFT), ("새 버전", OK), ("경계선 · canary", ACC)])
d.save("16-03-rollingupdate-partition.svg")
print("ok")
