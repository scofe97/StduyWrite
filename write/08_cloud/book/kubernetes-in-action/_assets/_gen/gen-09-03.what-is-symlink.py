# 09-03 §3 — 심링크는 경로를 담은 파일이다
# 뒤 도식 둘(원자적 갱신·subPath)이 심링크 체인 위에 서므로, 일반 파일과 나란히 놓아 "이름이 데이터를 바로 가리키는가 / 경로를 거치는가"를 가른다.
# 타입 스펙: type-architecture.md — 같은 모양 두 줄(일반 파일 · 심링크)을 띠로 묶어 이름에서 대상까지의 구성을 대조한다.
# 값 근거: 본문 `ls -l` 실측 줄 — lrwxrwxrwx app.conf -> ..data/app.conf
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO
import ddx

W, H = 960, 420
d = D(W, H, "KUBERNETES IN ACTION · 09-03",
      "내용이 아니라 경로를 담는다",
      "일반 파일은 이름이 디스크 데이터를 바로 가리킨다. 심볼릭 링크는 다른 경로를 적어 둔 포인터 파일이라 "
      "열면 커널이 그 경로를 따라가 대상을 연다.",
      "ls -l 의 맨 앞 l 과 -> 가 심링크 표시")

AX, BX, BW = 44, 596, 300          # 이름 상자 x · 대상 상자 x · 폭 (A 폭은 BW 와 같다)

# 위 띠: 일반 파일
ddx.band(d, 96, 216, "일반 파일 — 이름 → 데이터", x=24, w=912)
d.box(AX, 136, BW, 64, PAPER2, RULE, 1.0, 6)
d.t(AX + BW // 2, 162, "app.conf", 14, INK, MONO, "middle", 600)
d.t(AX + BW // 2, 186, "-rw-r--r--", 13, MUTED, MONO)
d.path("M 352 168 L 588 168", MUTED, 1.5, m="ar")
d.t(470, 152, "직접", 13, MUTED, KR, "middle", 600)
d.box(BX, 136, BW, 64, PAPER2, RULE, 1.0, 6)
d.t(BX + BW // 2, 162, "디스크 데이터", 14, INK, KR, "middle", 600)
d.t(BX + BW // 2, 186, "파일 내용", 13, MUTED, KR)

# 아래 띠: 심링크 (focal)
ddx.band(d, 232, 352, "심볼릭 링크 — 이름 → 경로 → 대상", x=24, w=912)
d.o.append(f'<rect x="{AX}" y="272" width="{BW}" height="64" rx="6" '
           f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
d.t(AX + BW // 2, 298, "app.conf", 14, ACC, MONO, "middle", 600)
d.t(AX + BW // 2, 322, ddx.fit("lrwxrwxrwx -> ..data/app.conf", 13, BW - 24, "심링크 줄"), 13, ACC, MONO)
d.path("M 352 304 L 588 304", ACC, 1.6, m="acc")
d.t(470, 288, "경로 추적", 13, ACC, KR, "middle", 600)
d.box(BX, 272, BW, 64, PAPER2, OK, 1.2, 6)
d.t(BX + BW // 2, 298, "..data/app.conf", 14, OK, MONO, "middle", 600)
d.t(BX + BW // 2, 322, "대상 파일 · 내용 보유", 13, MUTED, KR)

d.legend(376, [("심링크", ACC), ("대상", OK)])
d.save("09-03.what-is-symlink.svg")
print("ok")
