# 타입 스펙: type-data-flow — 데이터그램이 NAT 를 지나며 출발지·목적지 주소와 포트가 다시 쓰이는 왕복.
# 출처: 《Computer Networking A Top-Down Approach》 9판 §4.3.3 Figure 4.25 의 값 그대로
# 2026-12-25 수정: 1~4 번호 배지, 표 기록/조회 라벨, 바뀐 조각만 주황 강조, 하단 캡션 축약, 한글 13px↑.
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, KR, MONO

W, H = 940, 516
d = D(W, H, "NAT · REWRITE AND RESTORE · FIGURE 4.25",
      "나갈 때 출발지를, 들어올 때 목적지를",
      "NAT 라우터가 나가는 데이터그램의 출발지를 변환해 표에 기록하고, 들어오는 데이터그램의 목적지를 표에서 조회해 복원하는 왕복.",
      "1~2 나가는 길(기록) → 3~4 들어오는 길(조회) · 값은 Figure 4.25 그대로입니다")

PW, PH = 312, 60
LX, RX = 24, 604

d.t(LX + PW / 2, 106, "집 안 (LAN)", 13, MUTED, KR, "middle", 600)
d.t(470, 106, "NAT 라우터 · 138.76.29.7", 13, MUTED, KR, "middle", 600)
d.t(RX + PW / 2, 106, "인터넷 · 128.119.40.186", 13, MUTED, KR, "middle", 600)


def badge(cx, cy, n, c):
    d.box(cx - 10, cy - 10, 20, 20, PAPER, c, 1.2, 4)
    d.t(cx, cy + 5, str(n), 12, c, MONO, "middle", 600)


def packet(x, y, num, title, src_txt, dst_txt, hot_part=None):
    c = ACC if hot_part else MUTED
    d.box(x, y, PW, PH, PAPER2, f"{c}88" if hot_part else RULE, 1.4 if hot_part else 0.9, 6)
    badge(x + 20, y + 18, num, c)
    d.t(x + 36, y + 23, title, 13, ACC if hot_part else INK, KR, "start", 600)
    d.t(x + 14, y + 46, src_txt, 11, ACC if hot_part == "src" else MUTED, MONO, "start", 600 if hot_part == "src" else 400)
    d.t(x + PW - 12, y + 46, dst_txt, 11, ACC if hot_part == "dst" else MUTED, MONO, "end", 600 if hot_part == "dst" else 400)


# 나가는 길 (1 → NAT → 2)
packet(LX, 124, 1, "호스트 출발", "src 10.0.0.1:3345", "dst 128.119.40.186:80")
packet(RX, 124, 2, "NAT 출발지 변환", "src 138.76.29.7:5001", "dst 128.119.40.186:80", hot_part="src")
d.line(LX + PW + 2, 154, 434, 154, MUTED, 1.5)
d.arrow([(506, 154), (RX - 4, 154)], ACC, "acc", 1.5)
d.box(436, 140, 68, 28, PAPER, ACC, 1.2, 5)
d.t(470, 159, "NAT", 12, ACC, MONO, "middle", 600)
d.t(384, 144, "나가는 길", 13, MUTED, KR, "middle")

# NAT 변환 표 (중앙)
d.box(316, 212, 308, 112, PAPER2, f"{ACC}88", 1.4, 7)
d.t(470, 236, "NAT 변환 표", 13, ACC, KR, "middle", 600)
d.line(470, 248, 470, 296, RULE, 0.8)
d.t(394, 266, "LAN 쪽", 13, MUTED, KR, "middle")
d.t(546, 266, "WAN 쪽", 13, MUTED, KR, "middle")
d.t(394, 290, "10.0.0.1 : 3345", 12, INK, MONO, "middle", 600)
d.t(546, 290, "138.76.29.7 : 5001", 12, ACC, MONO, "middle", 600)
d.t(470, 314, "한 줄 매핑", 13, MUTED, KR, "middle")

# 표 기록(위→표) · 조회(표→아래)
d.arrow([(470, 170), (470, 208)], ACC, "acc", 1.3, dash="4 3")
d.t(482, 194, "기록", 13, ACC, KR, "start", 600)

d.arrow([(470, 326), (470, 368)], ACC, "acc", 1.3, dash="4 3")
d.t(482, 352, "조회", 13, ACC, KR, "start", 600)

# 들어오는 길 (3 → NAT → 4)
packet(RX, 356, 3, "웹 서버 응답", "src 128.119.40.186:80", "dst 138.76.29.7:5001")
packet(LX, 356, 4, "NAT 목적지 복원", "src 128.119.40.186:80", "dst 10.0.0.1:3345", hot_part="dst")
d.line(RX - 2, 386, 506, 386, MUTED, 1.5)
d.arrow([(434, 386), (LX + PW + 4, 386)], ACC, "acc", 1.5)
d.box(436, 372, 68, 28, PAPER, ACC, 1.2, 5)
d.t(470, 391, "NAT", 12, ACC, MONO, "middle", 600)
d.t(556, 376, "들어오는 길", 13, MUTED, KR, "middle")

d.t(24, 442, "(WAN IP, 포트 5001) 매핑이 내부 호스트를 감춤", 13, MUTED, KR, "start")

d.legend(464, [("NAT 변환 필드 · 표 기록/조회", ACC), ("그대로 지나는 필드", MUTED)])

out = pathlib.Path(__file__).resolve().parent.parent / "04-03.nat-translation.svg"
d.save(out)
print("→", out)
