# 09-03 §2 — 체인 밖에 있어 교체가 닿지 않는다
# 일반 마운트(2단 체인)와 subPath 마운트(0단 직접 연결)의 갱신 전파 차이를 보인다.
# 타입 스펙: type-architecture.md — 위 밴드는 2단 심링크 체인, 아래 밴드는 실파일 직접 연결 0단 구조도.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, INFO, OK, BAD, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO
import ddx

W, H = 960, 560
d = D(W, H, "KUBERNETES IN ACTION · 09-03",
      "체인 밖이라 교체가 닿지 않는다",
      "subPath 는 마운트 시점에 ..data 가 가리키던 실파일 하나를 대상 경로에 직접 연결한다. "
      "..data 를 새 디렉터리로 틀어도 교체는 ..data 경유 파일에만 전파된다.",
      "같은 볼륨을 /etc/live 와 /etc/frozen/app.conf 에 함께 마운트")

# 열 좌표: 마운트 경로 · 중간 링크 · 실파일 디렉터리 · 판정 태그. 두 밴드가 같은 열을 쓴다.
AX, AW = 44, 204
BX, BW = 320, 172
CX, CW = 564, 232
TX = 872

def dir_box(y, name, val, c):
    d.box(CX, y, CW, 76, PAPER2, INFO, 1.1, 6)
    d.t(CX + CW // 2, y + 30, name, 12, INFO, MONO, "middle", 600)
    d.t(CX + CW // 2, y + 56, f"app.conf = {val}", 12, c, MONO)

# 위 밴드: 일반 마운트 2단 체인
ddx.band(d, 112, 304, "일반 마운트 — 2단 심링크 체인", x=24, w=912)
d.box(AX, 168, AW, 76, PAPER2, INFO, 1.1, 6)
d.t(AX + AW // 2, 198, "/etc/live/app.conf", 12, INFO, MONO, "middle", 600)
d.t(AX + AW // 2, 224, "심링크", 12, MUTED, KR)

d.path(f"M {AX+AW+4} 206 L {BX-8} 206", ACC, 1.5, m="acc")

d.o.append(f'<rect x="{BX}" y="168" width="{BW}" height="76" rx="6" '
           f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
d.t(BX + BW // 2, 198, "..data", 13, ACC, MONO, "middle", 600)
d.t(BX + BW // 2, 224, "심링크 · 전환점", 12, ACC, KR)
d.t(BX + BW // 2, 272, "17_06_20 → 17_07_32", 12, ACC, MONO)

d.path(f"M {BX+BW+4} 206 L {CX-8} 206", ACC, 1.5, m="acc")
dir_box(168, "..17_07_32.211…", "after", OK)
ddx.tag(d, TX, 206, "자동 갱신", OK, 100)

# 아래 밴드: subPath 0단 직접 연결
ddx.band(d, 324, 496, "subPath 마운트 — 0단 직접 연결", x=24, w=912)
d.box(AX, 384, AW, 76, PAPER2, BAD, 1.1, 6)
d.t(AX + AW // 2, 414, "/etc/frozen/app.conf", 12, BAD, MONO, "middle", 600)
d.t(AX + AW // 2, 440, "실파일 · -rw-r--r--", 12, MUTED, MONO)

d.path(f"M {AX+AW+4} 422 L {CX-8} 422", BAD, 1.5, m="bad")
mid = (AX + AW + CX) // 2
d.t(mid, 404, "마운트 시점 직접 연결", 12, BAD, KR, "middle", 600)
d.t(mid, 446, "..data 미경유", 12, BAD, KR)

dir_box(384, "..17_06_20.300…", "before", BAD)
ddx.tag(d, TX, 422, "갱신 불가", BAD, 100)

d.legend(520, [("체인 심링크", ACC), ("체인 밖 실파일", BAD), ("실파일 원본", INFO), ("자동 갱신", OK)])
d.save("09-03.subpath-no-update.svg")
print("ok")
