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

# 위 밴드: 일반 마운트 2단 체인
ddx.band(d, 112, 304, "일반 마운트 — 2단 심링크 체인", x=24, w=912)
d.box(44, 168, 204, 76, PAPER2, INFO, 1.1, 6)
d.t(146, 198, "/etc/live/app.conf", 12, INFO, MONO, "middle", 600)
d.t(146, 224, "심링크", 12, MUTED, KR)

d.path("M 252 206 L 320 206", ACC, 1.5, m="acc")

d.o.append(f'<rect x="328" y="168" width="188" height="76" rx="6" '
           f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
d.t(422, 198, "..data", 13, ACC, MONO, "middle", 600)
d.t(422, 224, "심링크 · 전환점", 12, ACC, KR)
d.t(422, 272, "..data 대상 전환 지점", 12, ACC, KR)

d.path("M 520 206 L 588 206", ACC, 1.5, m="acc")

d.box(596, 168, 208, 76, PAPER2, INFO, 1.1, 6)
d.t(700, 198, "..17_07_32.211…/app.conf", 11, INFO, MONO, "middle", 600)
d.t(700, 224, "실파일 · after", 12, MUTED, KR)

ddx.tag(d, 872, 206, "자동 갱신", OK, 100)

# 아래 밴드: subPath 0단 직접 연결
ddx.band(d, 324, 496, "subPath 마운트 — 0단 직접 연결", x=24, w=912)
d.box(44, 384, 248, 76, PAPER2, BAD, 1.1, 6)
d.t(168, 414, "/etc/frozen/app.conf", 12, BAD, MONO, "middle", 600)
d.t(168, 440, "실파일 · -rw-r--r--", 12, MUTED, MONO)

d.path("M 296 422 L 548 422", BAD, 1.5, m="bad")
d.t(422, 404, "마운트 시점 직접 연결", 12, BAD, KR, "middle", 600)
d.t(422, 446, "..data 미경유", 12, BAD, KR)

d.box(556, 384, 248, 76, PAPER2, INFO, 1.1, 6)
d.t(680, 414, "..17_06_20.300…/app.conf", 11, INFO, MONO, "middle", 600)
d.t(680, 440, "초기 실파일 · before", 12, MUTED, KR)

ddx.tag(d, 872, 422, "갱신 불가", BAD, 100)

d.legend(520, [("체인 심링크", ACC), ("체인 밖 실파일", BAD), ("실파일 원본", INFO), ("자동 갱신", OK)])
d.save("09-03-subpath-no-update.svg")
print("ok")
