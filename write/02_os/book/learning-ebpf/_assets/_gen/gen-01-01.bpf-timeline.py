# 타입 스펙: type-timeline — 1993년 BPF 논문부터 2020년 LSM BPF 도입까지 eBPF 의 진화 연표
# 버전 번호 3.15·3.19·4.1·4.16·4.18·5.7 은 본문 §1(커널 소스 링크) 값이다. 원서 2~3쪽은 2014년 변경을 모두 3.18 로, 2015년 kprobe 를 버전 없이 적는다
# 사실 출처: 《Learning eBPF》 Ch.1 1~4쪽, 본문 §1(1993 BPF 논문·1997 tcpdump·2012 seccomp-bpf 3.5·2014 Linux 3.15/3.18·2015 Linux 3.19/4.1·2016 Cilium 공개(2015-12 첫 커밋)·2017 Katran 실전 도입·2018 BTF/전용 git 트리·2020 Linux 5.7 LSM BPF)
import sys
sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, INFO, SOFT, MUTED, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 920, 424
d = D(W, H, "LEARNING EBPF · 01-01 §1", "패킷 필터에서 범용 커널 플랫폼으로의 진화",
      "네트워크 패킷 거르기에서 시스템 추적·보안 통제 플랫폼으로 확장된 역사",
      "점 간격은 연도 차이가 아니라 사건 순서 · 1997~2012 사이는 15년 생략")

Y_BASE = 224
d.line(40, Y_BASE, 880, Y_BASE, RULE, sw=1.2)

# 1997년(x=168)과 2012년(x=266) 사이 15년 공백 축 생략 표시
d.o.append(f'<rect x="208" y="{Y_BASE - 8}" width="18" height="16" fill="{PAPER}"/>')
d.line(212, Y_BASE + 7, 216, Y_BASE - 7, MUTED, sw=1.2)
d.line(218, Y_BASE + 7, 222, Y_BASE - 7, MUTED, sw=1.2)
d.t(217, Y_BASE + 22, "15년", 12, MUTED, KR, "middle")

events = [
    (70, "1993년", True, "BPF 논문 발표", "BSD 패킷 필터", INFO, False),
    (168, "1997년", False, "Linux 도입", "tcpdump 가속", INFO, False),
    (266, "2012년", True, "seccomp-bpf 3.5", "시스템 콜 차단", WARN, False),
    (364, "2014년", False, "eBPF 3.15·3.18", "64비트·bpf()·맵·verifier", ACC, True),
    (462, "2015년", True, "eBPF 3.19·4.1", "맵·헬퍼·kprobe 부착", OK, False),
    (560, "2016년", False, "Cilium 공개", "eBPF 컨테이너 망", OK, False),
    (658, "2017년", True, "Katran 실전 도입", "Meta L4 로드밸런서", OK, False),
    (756, "2018년", False, "BTF·전용 git 트리", "4.16 트리·4.18 BTF 형식", OK, False),
    (854, "2020년", True, "LSM BPF 도입", "5.7 보안 차단 훅", OK, False),
]

for x, time_str, is_above, title, sub, color, focal in events:
    r = 6 if focal else 4
    fill_col = color if focal else PAPER
    d.o.append(f'<circle cx="{x}" cy="{Y_BASE}" r="{r}" fill="{fill_col}" stroke="{color}" stroke-width="1.4"/>')

    date_y = Y_BASE - 14 if is_above else Y_BASE + 22
    d.t(x, date_y, time_str, 12, color if focal else MUTED, KR, "middle", 600)

    if is_above:
        text_y = Y_BASE - 80
        d.line(x, Y_BASE - 54, x, Y_BASE - 30, RULE, sw=0.8, dash="2 2")
    else:
        text_y = Y_BASE + 60
        d.line(x, Y_BASE + 29, x, text_y - 15, RULE, sw=0.8, dash="2 2")

    if focal:
        bw, bh = 186, 46
        by = text_y - 14
        d.tone(x - bw / 2, by, bw, bh, color, r=4, op="18", sw=1.2)
        d.t(x, by + 18, title, 12, color, KR, "middle", 600)
        d.t(x, by + 36, sub, 12, INK, KR, "middle")
    else:
        d.t(x, text_y, title, 12, color if is_above else INK, KR, "middle", 600)
        d.t(x, text_y + 18, sub, 12, MUTED, KR, "middle")

d.legend(368, [
    ("초기 패킷 필터링", INFO),
    ("시스템 콜 제어", WARN),
    ("eBPF 확장 전환점", ACC),
    ("eBPF 생태계 확장", OK),
])
d.save("01-01.bpf-timeline.svg")
