# 09-03 §2 — 디렉터리를 덮지 않고 파일 하나만 얹는다
# subPath 의 쓸모는 "기존 디렉터리를 가리지 않는다"에 있다. 마운트 전후 디렉터리 내용을 나란히 대조한다.
# 타입 스펙: type-dp-security-matrix.md — 세 디렉터리 뷰를 같은 슬롯으로 늘어놓고 남는 파일과 가려지는 파일을 대조한다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, INFO, OK, BAD, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 960, 488
d = D(W, H, "KUBERNETES IN ACTION · 09-03",
      "디렉터리째 덮을 것인가, 파일 하나만 얹을 것인가",
      "볼륨을 디렉터리에 통째로 마운트하면 그 아래 원래 있던 파일이 전부 가려진다. "
      "subPath 는 볼륨 안의 한 항목만 지정한 파일 경로에 얹는다.",
      "/etc 에는 이미지가 담아 둔 기존 파일이 있다")

def dir_view(x0, label, files, note, note_c, focal=False):
    if focal:
        d.o.append(f'<rect x="{x0}" y="156" width="272" height="252" rx="8" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    else:
        d.box(x0, 156, 272, 252, PAPER, RULE, 0.9, 8)
    d.t(x0 + 136, 188, label, 13, ACC if focal else SOFT, KR, "middle", 600)
    for i, (nm, c) in enumerate(files):
        y = 232 + i * 36
        d.t(x0 + 28, y, nm, 13, c, MONO, "start")
    d.t(x0 + 136, 384, note, 13, note_c, KR, "middle", 600)

dir_view(32, "마운트 전 · 이미지 /etc", [
    ("passwd", MUTED), ("hosts", MUTED), ("app.conf", MUTED), ("nginx/", MUTED)],
    "이미지 원본 파일", SOFT)

dir_view(344, "디렉터리 마운트", [
    ("app.conf", ACC), ("db.conf", ACC), ("passwd (가려짐)", BAD), ("hosts (가려짐)", BAD)],
    "볼륨 파일만 노출", BAD)

dir_view(656, "subPath 단일 파일", [
    ("passwd", MUTED), ("hosts", MUTED), ("app.conf", ACC), ("nginx/", MUTED)],
    "기존 파일 유지", OK, focal=True)

d.path("M 308 282 L 336 282", MUTED, 1.5, m="ar")
d.path("M 620 282 L 648 282", MUTED, 1.5, m="ar")

d.legend(444, [("볼륨 파일", ACC), ("가려진 파일", BAD), ("기존 파일 유지", OK)])
d.save("09-03-subpath-single-file.svg")
print("ok")
