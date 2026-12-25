# 02-04.ss-vs-nmap-boundary — ss 내부 관측과 nmap 외부 스캔의 경계 차이
# 본문 요구: "4. 포트와 소켓 — ss와 nmap" 절. ss -ltnp 는 서버 내부 커널 소켓 테이블을
#           Netfilter 없이 직접 조회하고, nmap 은 외부에서 SYN 을 보내 방화벽과 바인딩 경계를
#           거쳐 open(SYN-ACK) / filtered(무응답) / closed(RST) 를 판정한다.
# 타입 스펙: type-architecture — 3개 평면 신뢰·실행 존(외부 호스트 / Netfilter 방화벽 경계 /
#           대상 서버 내부 커널)과 번호 직각 화살표, 단일 focal(Netfilter DROP 차단 경계).
import sys
sys.path.insert(0, ".")
from dd import D, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, PAPER2, KR, MONO

W, H = 960, 560
d = D(W, H, "OBSERVATION BOUNDARY · 02-04 §4",
      "ss와 nmap의 관측 경계 — 안에서는 열렸는데 밖에서는 막힌 이유",
      "외부 클라이언트 nmap의 TCP SYN 프로브는 방화벽(Netfilter)과 바인딩 주소 경계를 거쳐 "
      "open·filtered·closed로 갈린다. 서버 내부 ss -ltnp는 방화벽을 거치지 않고 커널 소켓 테이블을 직접 읽는다.",
      lead="실제 포트(:8080·:5432) 기준으로 외부 nmap 판정과 내부 ss 출력이 어긋나는 경계를 대조합니다.")

def draw_zone(x, y, w, h, label, c=MUTED):
    """dd.py 를 고치지 않고 존 구획을 그린다 (라벨은 안쪽 상단 13px 배치, text-box 0건)."""
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
               f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="5 4"/>')
    d.t(x + 14, y + 22, label, 13, c, KR, "start", 600)

# 존 좌표 (3개 평면 존, y=96..480)
Z1_X, Z1_W = 20, 228    # x=20..248
Z2_X, Z2_W = 296, 240   # x=296..536
Z3_X, Z3_W = 584, 356   # x=584..940
ZY, ZH = 96, 384

# 1) 존 먼저 그리기 (z-order: zones -> arrows -> nodes)
draw_zone(Z1_X, ZY, Z1_W, ZH, "외부 호스트 (원격 클라이언트)", MUTED)
draw_zone(Z2_X, ZY, Z2_W, ZH, "방화벽 · Netfilter 경계", ACC)
draw_zone(Z3_X, ZY, Z3_W, ZH, "대상 서버 내부 (커널 소켓 테이블)", INFO)

# 행 중심 좌표 (상단 관측 주체 y=132..184, 3개 포트 트랙 cy=248, 336, 424)
N1_X, N1_W = 36, 196
N2_X, N2_W = 312, 208
N3_X, N3_W = 604, 316
NH = 58
CY1, CY2, CY3 = 252, 344, 436

# 2) 화살표 그리기 (전부 직각 수평/수직)
# 상단 nmap 시작 -> 트랙 영역 안내
d.path(f"M {N1_X + N1_W // 2} 186 L {N1_X + N1_W // 2} {CY1 - NH // 2 - 4}", INFO, 1.4, m="info")
d.t(N1_X + N1_W // 2 + 10, 208, "SYN 전송", 13, INFO, KR, "start")

# 상단 ss 내부 직접 조회 -> 커널 소켓 테이블 (방화벽 우회!)
d.path(f"M {N3_X + N3_W // 2} 186 L {N3_X + N3_W // 2} {CY1 - NH // 2 - 4}", INFO, 1.5, m="info")
d.t(N3_X + N3_W // 2 + 10, 208, "4 커널 직접 조회", 13, INFO, KR, "start", 600)

# 트랙 1 (cy=252): 1 SYN :8080 -> ALLOW -> 0.0.0.0:8080 LISTEN -> SYN-ACK -> open
d.path(f"M {N1_X + N1_W + 2} {CY1 - 10} L {N2_X - 4} {CY1 - 10}", OK, 1.5, m="ok")
d.t((N1_X + N1_W + N2_X) // 2, CY1 - 18, "1 SYN", 11, OK, MONO, "middle", 600)
d.path(f"M {N2_X + N2_W + 2} {CY1 - 10} L {N3_X - 4} {CY1 - 10}", OK, 1.5, m="ok")
d.t((N2_X + N2_W + N3_X) // 2, CY1 - 18, "SYN", 11, OK, MONO, "middle", 600)

d.path(f"M {N3_X - 2} {CY1 + 12} L {N2_X + N2_W + 4} {CY1 + 12}", OK, 1.2, m="ok", dash="4 3")
d.t((N2_X + N2_W + N3_X) // 2, CY1 + 26, "SYN-ACK", 10.5, OK, MONO)
d.path(f"M {N2_X - 2} {CY1 + 12} L {N1_X + N1_W + 4} {CY1 + 12}", OK, 1.2, m="ok", dash="4 3")
d.t((N1_X + N1_W + N2_X) // 2, CY1 + 26, "SYN-ACK", 10.5, OK, MONO)

# 트랙 2 (cy=344): 2 SYN :8080 -> Netfilter DROP (FOCAL ACC) -> 무응답(반환 패킷 없음) -> filtered
d.path(f"M {N1_X + N1_W + 2} {CY2 - 8} L {N2_X - 4} {CY2 - 8}", WARN, 1.5, m="warn")
d.t((N1_X + N1_W + N2_X) // 2, CY2 - 16, "2 SYN", 11, WARN, MONO, "middle", 600)
d.t((N1_X + N1_W + N2_X) // 2, CY2 + 18, "무응답", 13, WARN, KR)
# DROP 되어 서버 소켓에 닿지 않음을 빈 구간 라벨로 표시
d.t((N2_X + N2_W + N3_X) // 2, CY2 + 4, "미도달", 13, ACC, KR, "middle", 600)

# 트랙 3 (cy=436): 3 SYN :5432 -> ALLOW -> 127.0.0.1:5432(루프백 전용) -> RST -> closed
d.path(f"M {N1_X + N1_W + 2} {CY3 - 10} L {N2_X - 4} {CY3 - 10}", BAD, 1.5, m="bad")
d.t((N1_X + N1_W + N2_X) // 2, CY3 - 18, "3 SYN", 11, BAD, MONO, "middle", 600)
d.path(f"M {N2_X + N2_W + 2} {CY3 - 10} L {N3_X - 4} {CY3 - 10}", BAD, 1.5, m="bad")
d.t((N2_X + N2_W + N3_X) // 2, CY3 - 18, "SYN", 11, BAD, MONO, "middle", 600)

d.path(f"M {N3_X - 2} {CY3 + 12} L {N2_X + N2_W + 4} {CY3 + 12}", BAD, 1.2, m="bad", dash="4 3")
d.t((N2_X + N2_W + N3_X) // 2, CY3 + 26, "RST", 11, BAD, MONO)
d.path(f"M {N2_X - 2} {CY3 + 12} L {N1_X + N1_W + 4} {CY3 + 12}", BAD, 1.2, m="bad", dash="4 3")
d.t((N1_X + N1_W + N2_X) // 2, CY3 + 26, "RST", 11, BAD, MONO)

# 3) 노드 그리기
# 상단 관측 도구 카드 (Zone 1: nmap / Zone 3: ss)
d.box(N1_X, 132, N1_W, 54, f"{INFO}14", INFO, 1.2, 6)
d.t(N1_X + N1_W // 2, 154, "시작: nmap 스캔", 13, INFO, KR, "middle", 600)
d.t(N1_X + N1_W // 2, 174, "nmap -p 8080,5432", 11, MUTED, MONO)

d.box(N3_X, 132, N3_W, 54, f"{INFO}14", INFO, 1.2, 6)
d.t(N3_X + N3_W // 2, 154, "sudo ss -ltnp (서버 내부)", 13, INFO, KR, "middle", 600)
d.t(N3_X + N3_W // 2, 174, "커널 sock_diag netlink 직접 조회", 13, MUTED, KR)

# 트랙 1 노드
d.box(N1_X, CY1 - NH // 2, N1_W, NH, PAPER2, OK, 1.1, 6)
d.t(N1_X + N1_W // 2, CY1 - 5, ":8080 → open", 12, OK, MONO, "middle", 600)
d.t(N1_X + N1_W // 2, CY1 + 17, "외부 연결 가능", 13, MUTED, KR)

d.box(N2_X, CY1 - NH // 2, N2_W, NH, PAPER2, OK, 1.1, 6)
d.t(N2_X + N2_W // 2, CY1 - 5, "ALLOW :8080", 12, OK, MONO, "middle", 600)
d.t(N2_X + N2_W // 2, CY1 + 17, "방화벽 허용 통과", 13, MUTED, KR)

d.box(N3_X, CY1 - NH // 2, N3_W, NH, PAPER2, OK, 1.1, 6)
d.t(N3_X + N3_W // 2, CY1 - 5, "0.0.0.0:8080  LISTEN", 12, INK, MONO, "middle", 600)
d.t(N3_X + N3_W // 2, CY1 + 17, "와일드카드 · 외부 NIC 수신", 13, MUTED, KR)

# 트랙 2 노드 (단일 FOCAL ACC: Netfilter DROP 경계)
d.box(N1_X, CY2 - NH // 2, N1_W, NH, PAPER2, WARN, 1.1, 6)
d.t(N1_X + N1_W // 2, CY2 - 5, ":8080 → filtered", 12, WARN, MONO, "middle", 600)
d.t(N1_X + N1_W // 2, CY2 + 17, "타임아웃 (차단 의심)", 13, MUTED, KR)

d.box(N2_X, CY2 - NH // 2, N2_W, NH, f"{ACC}18", ACC, 1.5, 6)
d.t(N2_X + N2_W // 2, CY2 - 5, "Netfilter DROP :8080", 12, ACC, MONO, "middle", 600)
d.t(N2_X + N2_W // 2, CY2 + 17, "방화벽 폐기 (소켓 미도달)", 13, INK, KR)

d.box(N3_X, CY2 - NH // 2, N3_W, NH, PAPER2, WARN, 1.1, 6)
d.t(N3_X + N3_W // 2, CY2 - 5, "0.0.0.0:8080  LISTEN", 12, INK, MONO, "middle", 600)
d.t(N3_X + N3_W // 2, CY2 + 17, "ss는 열림 표시 (방화벽 사각)", 13, WARN, KR)

# 트랙 3 노드
d.box(N1_X, CY3 - NH // 2, N1_W, NH, PAPER2, BAD, 1.1, 6)
d.t(N1_X + N1_W // 2, CY3 - 5, ":5432 → closed", 12, BAD, MONO, "middle", 600)
d.t(N1_X + N1_W // 2, CY3 + 17, "즉시 거절 (RST)", 13, MUTED, KR)

d.box(N2_X, CY3 - NH // 2, N2_W, NH, PAPER2, RULE, 1.0, 6)
d.t(N2_X + N2_W // 2, CY3 - 5, "ALLOW :5432", 12, INK, MONO, "middle", 600)
d.t(N2_X + N2_W // 2, CY3 + 17, "방화벽 경계 통과", 13, MUTED, KR)

d.box(N3_X, CY3 - NH // 2, N3_W, NH, PAPER2, BAD, 1.1, 6)
d.t(N3_X + N3_W // 2, CY3 - 5, "127.0.0.1:5432  LISTEN", 12, INK, MONO, "middle", 600)
d.t(N3_X + N3_W // 2, CY3 + 17, "루프백 전용 · 외부 접근 불가", 13, BAD, KR)

d.legend(500, [
    ("관측 도구", INFO),
    ("open (허용)", OK),
    ("filtered (사각)", WARN),
    ("DROP 경계", ACC),
    ("closed (RST)", BAD),
])
d.save("02-04.ss-vs-nmap-boundary.svg")
print("ok ss-vs-nmap-boundary")
