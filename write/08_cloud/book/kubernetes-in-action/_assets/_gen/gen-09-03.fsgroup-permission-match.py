# 09-03 §4 — 두 곳을 동시에 손대야 칸이 맞는다
# fsGroup 유무에 따른 파일 그룹 소유권과 프로세스 보충 그룹의 맞물림을 대조한다.
# 타입 스펙: type-dp-security-matrix.md — 행은 fsGroup 유무 두 경우, 열은 볼륨 파일 · 프로세스 · 판정이다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, BAD, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO
import ddx

W, H = 960, 568
d = D(W, H, "KUBERNETES IN ACTION · 09-03",
      "파일 쪽과 프로세스 쪽을 동시에 손댄다",
      "fsGroup 은 볼륨 파일의 그룹 소유권을 지정 gid 로 바꾸고, 동시에 프로세스를 그 gid 의 보충 그룹 "
      "멤버로 넣는다. 두 쪽이 같이 움직여야 그룹 칸 매칭이 성립한다.",
      "kind 실측 — groups 1000 → 1000,2000 · 파일 그룹 root → 2000")

def scene(y0, label, fgroup, pgroups, fsub, psub, verdict, c, focal=False):
    ddx.band(d, y0, y0 + 188, label, x=24, w=912, focal=focal)
    d.box(48, y0 + 52, 320, 112, PAPER, RULE, 0.9, 8)
    d.t(208, y0 + 80, "볼륨 파일", 13, SOFT, KR, "middle", 600)
    d.t(72, y0 + 112, "-rw-r-----", 13, MUTED, MONO, "start")
    d.t(196, y0 + 112, f"root : {fgroup}", 13, c, MONO, "start", 600)
    d.t(72, y0 + 144, fsub, 12, MUTED, KR, "start")

    d.box(428, y0 + 52, 320, 112, PAPER, RULE, 0.9, 8)
    d.t(588, y0 + 80, "컨테이너 프로세스", 13, SOFT, KR, "middle", 600)
    d.t(452, y0 + 112, "uid 1000", 13, MUTED, MONO, "start")
    d.t(548, y0 + 112, f"groups {pgroups}", 13, c, MONO, "start", 600)
    d.t(452, y0 + 144, psub, 12, MUTED, KR, "start")

    d.path(f"M 372 {y0+108} L 420 {y0+108}", c, 1.5,
           m="bad" if c is BAD else "acc", dash="5 5" if c is BAD else None)
    ddx.tag(d, 844, y0 + 108, verdict, c, 132)

scene(112, "fsGroup 미지정", "root", "1000",
      "소유자·그룹만 읽기", "그룹 불일치 → 기타(---)", "접근 불가", BAD, False)
scene(320, "fsGroup: 2000 지정", "2000", "1000,2000",
      "파일 그룹 2000 전환", "보충 그룹 2000 추가", "읽기 허용", ACC, True)

d.legend(528, [("그룹 불일치", BAD), ("fsGroup 일치", ACC)])
d.save("09-03-fsgroup-permission-match.svg")
print("ok")
