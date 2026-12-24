# 타입 스펙: type-dp-security-matrix — 같은 주소 공간을 /24 와 /23 두 접두어 길이로 갈랐을 때 예약 경계의 이동.
# 출처: RFC 1812 §4.2.2.11 (호스트 자리 전부 0/1 금지) + 오피스 무선망 예시 (RFC 1918 172.16.21.45/23)
# 2026-12-25 수정: 뒤집히는 두 주소 행(172.16.20.255 · 172.16.21.0)에 ACC 표식 통일, 하단 산문·명령 축약해 600자 예산 충족. 공개 저장소 마스킹(RFC 1918 예시 대역).
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, BAD, OK, KR, MONO

W, H = 940, 488
d = D(W, H, "RFC 1812 · PREFIX BOUNDARY · /24 VS /23",
      "접두어 길이가 바뀌면 예약된 두 자리도 옮겨 갑니다",
      "같은 주소 172.16.20.255 와 172.16.21.0 을 /24 와 /23 두 기준으로 나란히 판정한 비교 격자. "
      "예약 여부는 옥텟 숫자가 아니라 호스트 비트가 전부 0 이거나 전부 1 인지로 갈린다.",
      "주황 테두리 두 행(172.16.20.255 · 172.16.21.0)이 /24 와 /23 사이에서 판정이 뒤집힙니다")

PW, PH = 424, 272
PX = [36, 480]
PY = 104


def panel(x, title, mask, hostbits, rows, note):
    d.box(x, PY, PW, PH, PAPER2, RULE, 1.0, 8)
    d.t(x + 18, PY + 28, title, 14, INK, MONO, "start", 600)
    d.t(x + PW - 18, PY + 28, mask, 11, MUTED, MONO, "end")
    d.t(x + 18, PY + 50, hostbits, 13, MUTED, KR, "start")
    d.line(x + 16, PY + 62, x + PW - 16, PY + 62, RULE, 0.8)
    iy = PY + 74
    for addr, bits, label, mark, flipped in rows:
        c = {"bad": BAD, "ok": OK, "": MUTED}[mark]
        stroke = ACC if flipped else f"{c}55"
        sw = 1.6 if flipped else (1.2 if mark else 0.9)
        fill = f"{ACC}0D" if flipped else PAPER
        d.box(x + 16, iy, PW - 32, 38, fill, stroke, sw, 5)
        if flipped:
            d.o.append(f'<rect x="{x + 16}" y="{iy}" width="4" height="38" rx="2" fill="{ACC}"/>')
        d.t(x + 28, iy + 16, addr, 12, ACC if flipped else (c if mark else INK), MONO, "start", 600)
        d.t(x + 28, iy + 32, bits, 11, MUTED, MONO, "start")
        d.t(x + PW - 26, iy + 24, label, 13, c, KR, "end", 600 if mark else 400)
        iy += 44
    d.t(x + 18, PY + PH - 14, note, 13, MUTED, KR, "start")


panel(PX[0], "172.16.20.0/24", "255.255.255.0 (0xffffff00)", "호스트 8비트 · 4옥텟만", [
    ("172.16.20.0",   "host = 00000000",   "네트워크 (금지)",  "bad", False),
    ("172.16.20.1",   "host = 00000001",   "첫 호스트",        "",    False),
    ("172.16.20.255", "host = 11111111",   "브로드캐스트",     "bad", True),
    ("172.16.21.0",   "다른 서브넷",        "경계 밖",          "",    True),
], "가용 254개 (2^8 − 2)")

panel(PX[1], "172.16.20.0/23", "255.255.254.0 (0xfffffe00)", "호스트 9비트 · 3옥텟 1b + 4옥텟", [
    ("172.16.20.0",   "host = 0 00000000", "네트워크 (금지)",  "bad", False),
    ("172.16.20.255", "host = 0 11111111", "호스트 사용 가능", "ok",  True),
    ("172.16.21.0",   "host = 1 00000000", "호스트 사용 가능", "ok",  True),
    ("172.16.21.255", "host = 1 11111111", "브로드캐스트",     "bad", False),
], "가용 510개 (2^9 − 2)")

# 예시 한 줄 요약
d.box(36, 392, 868, 32, PAPER2, RULE, 0.9, 5)
d.t(52, 412, "예시 en0: 172.16.21.45 · mask 0xfffffe00 (fe=11111110) · broadcast 172.16.21.255",
    12, INK, MONO, "start")

d.legend(440, [("RFC 1812 금지 자리", BAD), ("호스트 사용 가능", OK), ("판정이 뒤집히는 두 주소", ACC)])

out = pathlib.Path(__file__).resolve().parent.parent / "04-03.prefix-boundary.svg"
d.save(out)
print("→", out)
