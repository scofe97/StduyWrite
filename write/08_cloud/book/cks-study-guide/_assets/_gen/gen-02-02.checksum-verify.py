# 02-02 §2 — 바이너리와 .sha256 파일을 받아 해시를 대조하면, 일치할 때만 OK 와 종료 코드 0 이 나온다.
# 근거 문장: "Comparing the binary file with the checksum file results in a failure, as the versions do not match:
#            kube-apiserver: FAILED / shasum: WARNING: 1 computed checksum did NOT match"
#           (kubernetes.io 「Install and Set Up kubectl on Linux」의 echo + sha256sum --check 절차)
# 타입 스펙: type-flowchart — 같은 입력에서 두 갈래로 나뉘는 판정 절차가 논지다.
#           도형이 종류를 나른다(타원=시작·끝, 사각=단계, 마름모=판정). 정상 경로는 OK(초록)로 통일한다.
import sys; sys.path.insert(0, ".")
from dd import D, OK, MUTED, BAD, INK, PAPER2, RULE, KR, MONO


def _kr(txt):
    """한글이 섞인 라벨은 한글 스택으로 — mono 에 넣으면 자간이 벌어진다(스타일 계약 §타이포그래피)."""
    return KR if any("가" <= c <= "힣" for c in str(txt)) else MONO


W, H = 880, 696
d = D(W, H, "CKS STUDY GUIDE · 02-02 §2",
      "해시가 같을 때만 OK 와 종료 코드 0 이 나온다",
      "dl.k8s.io 에서 kube-apiserver 와 kube-apiserver.sha256 을 받아 기대 해시 줄을 만들고 "
      "파이프로 sha256sum --check 에 넘겨 대조한다. 일치하면 OK 와 종료 코드 0, 다르면 FAILED 와 0 이 아닌 종료 코드가 나온다.",
      "바이너리와 같은 버전의 .sha256 파일이어야 일치합니다")

CX = 300


def shape_box(y, h, title, sub, oval=False, tone=None, w=472):
    x = CX - w / 2
    if tone:
        d.tone(x, y, w, h, tone, r=h / 2 if oval else 6)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0, r=h / 2 if oval else 6)
    d.t(CX, y + h / 2 - 4, title, 14, INK, _kr(title), "middle", 600)
    d.t(CX, y + h / 2 + 16, sub, 11, MUTED, _kr(sub))
    if "  " in sub:
        # SVG 는 연속 공백을 한 칸으로 그린다. 체크섬 줄의 공백 두 칸은 값의 일부라 그대로 보존한다.
        d.o[-1] = d.o[-1].replace("<text ", '<text xml:space="preserve" style="white-space:pre" ', 1)


# 1) 연결선 (세로 간격 44~48px 로 균일 확보, 4a 가로 136px 대비 1/4 이상)
d.arrow([(CX, 152), (CX, 194)], MUTED, "ar", 1.5)
d.arrow([(CX, 260), (CX, 306)], MUTED, "ar", 1.5)
d.t(CX + 14, 287, "| (파이프)", 12, MUTED, KR, "start", 600)
d.arrow([(CX, 372), (CX, 412)], MUTED, "ar", 1.5)

# 분기: 4a 일치(초록 OK) / 4b 불일치(빨강 BAD)
d.arrow([(432, 468), (572, 468)], OK, "ok", 1.6)
d.t(502, 456, "4a 일치", 13, OK, KR, "middle", 600)
d.arrow([(CX, 524), (CX, 568)], BAD, "bad", 1.6)
d.t(CX + 14, 550, "4b 불일치", 13, BAD, KR, "start", 600)

# 2) 단계 노드
shape_box(96, 56, "1. dl.k8s.io 내려받기", "kube-apiserver · kube-apiserver.sha256", oval=True)
shape_box(196, 64, "2. 기대 해시 줄 만들기 (공백 2칸)", 'echo "$(cat kube-apiserver.sha256)  kube-apiserver"')
shape_box(308, 64, "3. 파일 해시 계산 · 대조", "sha256sum --check · macOS: shasum -a 256 --check")

# 3) 판정: 마름모
dx, dy, hw, hh = CX, 468, 132, 56
d.o.append(f'<polygon points="{dx},{dy - hh} {dx + hw},{dy} {dx},{dy + hh} {dx - hw},{dy}" '
           f'fill="{PAPER2}" stroke="{RULE}" stroke-width="1.0"/>')
d.t(dx, dy + 5, "두 해시가 같은가?", 14, INK, KR, "middle", 600)

# 4) 끝: 타원 2개
d.tone(576, 440, 264, 56, OK, r=28)
d.t(708, 464, "kube-apiserver: OK", 14, INK, MONO, "middle", 600)
d.t(708, 484, "종료 코드 0 · 실행 가능", 12, OK, KR)

d.tone(CX - 156, 572, 312, 56, BAD, r=28)
d.t(CX, 596, "kube-apiserver: FAILED", 14, INK, MONO, "middle", 600)
d.t(CX, 616, "0 아닌 종료 코드 · 실행 중단", 12, BAD, KR)

d.legend(648, [("정상 경로 (OK)", OK), ("검증 실패 (FAILED)", BAD)])
d.save("02-02.checksum-verify.svg")
