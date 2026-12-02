# 09-03 §2 — ..data 하나만 튼다
# 갱신 전후를 나란히 놓고 개별 심링크 mtime 유지와 ..data 대상 전환을 대조한다.
# 타입 스펙: type-dp-security-matrix.md — 갱신 전과 후를 같은 슬롯(개별 심링크 · ..data · 실파일 디렉터리)으로 나란히 대조한다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 960, 520
d = D(W, H, "KUBERNETES IN ACTION · 09-03",
      "링크 하나만 틀어 전부를 동시에 바꾼다",
      "개별 파일 심링크는 손대지 않고 ..data 만 새 디렉터리로 튼다. "
      "그래서 여러 파일이 반쯤 갱신된 상태 없이 한 번에 바뀐다.",
      "kind 실측 — 수정 뒤 반영까지 약 62초")

def stage(x0, label, tsdir, content, focal):
    d.box(x0, 152, 416, 296, PAPER, RULE, 0.9, 8)
    d.t(x0 + 208, 184, label, 13, ACC if focal else SOFT, KR, "middle", 600)

    d.t(x0 + 24, 224, "app.conf  ->  ..data/app.conf", 12, MUTED, MONO, "start")
    d.t(x0 + 24, 252, "db.conf   ->  ..data/db.conf", 12, MUTED, MONO, "start")
    d.t(x0 + 24, 280, "mtime 17:06 그대로 (미변경)" if focal else "mtime 17:06 (생성 시각)", 12, SOFT, KR, "start")

    if focal:
        d.o.append(f'<rect x="{x0+20}" y="304" width="376" height="48" rx="6" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
        d.t(x0 + 36, 333, f"..data -> {tsdir}", 12, ACC, MONO, "start", 600)
    else:
        d.box(x0 + 20, 304, 376, 48, PAPER2, RULE, 1.0, 6)
        d.t(x0 + 36, 333, f"..data -> {tsdir}", 12, MUTED, MONO, "start")

    d.box(x0 + 20, 368, 376, 64, PAPER2, OK if focal else RULE, 1.1, 6)
    d.t(x0 + 36, 394, tsdir, 12, OK if focal else SOFT, MONO, "start", 600)
    d.t(x0 + 36, 418, f"app.conf · db.conf : {content}", 12, INK if focal else MUTED, MONO, "start")

stage(32, "갱신 전", "..2026_08_14_17_06_20.300…", "before", False)
stage(512, "갱신 후 · ..data 대상 전환", "..2026_08_14_17_07_32.211…", "after", True)
d.path("M 452 300 L 504 300", MUTED, 1.6, m="ar")

d.legend(476, [("대상 전환 (..data)", ACC), ("새 실파일 디렉터리", OK)])
d.save("09-03-symlink-atomic-update.svg")
print("ok")
