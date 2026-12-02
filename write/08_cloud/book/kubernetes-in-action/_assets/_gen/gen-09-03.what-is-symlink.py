# 09-03 §2 — 심링크는 경로를 담은 파일이다
# 뒤 도식 둘(원자적 갱신·subPath)이 심링크 체인 위에 서므로, 경로 포인터 관계를 먼저 세운다.
# 타입 스펙: type-architecture.md — 심링크 상자와 실파일 노드 둘, 그리고 커널 경로 추적 화살표로 이뤄진 구성도.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 960, 464
d = D(W, H, "KUBERNETES IN ACTION · 09-03",
      "내용이 아니라 경로를 담는다",
      "심볼릭 링크는 다른 경로를 적어 둔 포인터 파일이다. 열면 커널이 그 경로를 따라가 "
      "실제 파일을 열어 주므로, 읽는 쪽은 링크 여부를 알 필요가 없다.",
      "ls -l 의 맨 앞 l 과 -> 가 심링크 표시다")

# 왼쪽: 심링크 (focal)
d.t(208, 152, "심링크", 13, SOFT, KR, "middle", 600)
d.o.append(f'<rect x="48" y="168" width="320" height="116" rx="8" '
           f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
d.t(208, 204, "app.conf", 15, ACC, MONO, "middle", 600)
d.t(208, 236, '대상: "..data/app.conf"', 13, INK, MONO)
d.t(208, 264, "경로 문자열 포인터", 13, SOFT, KR)

# 화살표
d.path("M 372 226 L 584 226", ACC, 1.6, m="acc")
d.t(478, 208, "커널 경로 추적", 13, ACC, KR, "middle", 600)

# 오른쪽: 가리키는 대상
d.t(752, 152, "가리키는 대상", 13, SOFT, KR, "middle", 600)
d.box(592, 168, 320, 116, PAPER2, OK, 1.2, 8)
d.t(752, 204, "..data/app.conf", 15, OK, MONO, "middle", 600)
d.t(752, 236, "경로 따라 실파일 도달", 13, INK, KR)
d.t(752, 264, "권한 · 내용은 실파일 보관", 13, MUTED, KR)

# 명령 출력 예시 박스
d.box(48, 316, 864, 76, PAPER, RULE, 0.9, 8)
d.t(72, 344, "ls -l", 13, SOFT, MONO, "start")
d.t(152, 344, "lrwxrwxrwx  app.conf -> ..data/app.conf", 13, ACC, MONO, "start")
d.t(72, 374, "cat", 13, SOFT, MONO, "start")
d.t(152, 374, "대상 파일 내용 출력 · 링크 여부 투명", 13, MUTED, KR, "start")

d.legend(420, [("심링크 (경로 포인터)", ACC), ("대상 경로 (실파일 도달)", OK)])
d.save("09-03-what-is-symlink.svg")
print("ok")
