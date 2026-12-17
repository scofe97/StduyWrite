# 12-02 §2 SNI 와이어 포맷 — TLS Record Header · Handshake ClientHello · Extension 0x0000(server_name) 고정 폭 바이트 구조
# 본문: TLS 평문 구간에서 길이 필드가 앞에 붙어 있어 프록시가 암호를 풀지 않고 호스트명(api.example.com)의 시작과 끝을 센다.
# 근거: RFC 9846 §5.1(TLSPlaintext), §4(Handshake), §4.3(Extension), RFC 6066 §3(ServerNameList).
# 타입 스펙: type-packet-structure — 공유 64비트(8바이트) 비트 경계 자와 비례 폭 필드 사각형.
#           가변 길이 ClientHello 본문(random·session_id·cipher_suites 등)은 생략 구간으로 명시했다.
#           focal 은 SNI 확장을 식별하는 ext_type=0x0000 한 칸이다.
import sys; sys.path.insert(0, ".")
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, INFO, KR, MONO

W, H = 960, 624
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 12-02 §2 · RFC 9846 / RFC 6066",
    "ClientHello 안 SNI 확장의 고정 폭 바이트 구조",
    "64비트(8바이트) 눈금 위에 TLS Record Header, Handshake ClientHello 앞부분, Extension 0x0000(server_name)의 "
    "비트 범위와 길이 필드를 실제 폭 비율대로 배치한 패킷 구조도입니다.",
    lead="길이 칸(파랑)이 경계를 알려 주어 프록시가 api.example.com(15B)만 잘라 읽습니다 · legacy_ver 0x0301은 호환 허용값(기본 0x0303)",
)

def pick_font(s):
    return KR if any("가" <= c <= "힣" for c in s) else MONO

# 64비트(8바이트) 행 기준 좌표: 1비트 = 12px, 1바이트 = 96px, 행 전체 폭 = 768px (x=144..912)
X0 = 144
BITS_PER_ROW = 64
S = 12
ROW_W = BITS_PER_ROW * S     # 768
ROW_H = 68
assert X0 + ROW_W <= W - 40

# 1. 공유 비트 경계 자 (0..64, 끝 경계 64는 배타적: 0–63비트)
RULER_Y = 128
d.t(X0, 100, "BIT BOUNDARY · 64b (8B) / ROW", 11, MUTED, MONO, "start")
d.o.append('<g data-packet-axis="64" data-packet-source="RFC 9846 / RFC 6066">')
d.o.append(f'<line data-packet-baseline="true" x1="{X0}" y1="{RULER_Y}" x2="{X0 + ROW_W}" y2="{RULER_Y}" stroke="{MUTED}" stroke-width="1.4"/>')
for b in range(0, BITS_PER_ROW + 1, 8):
    tx = X0 + b * S
    d.o.append(f'<g data-bit-boundary="{b}">')
    d.o.append(f'<line x1="{tx}" y1="{RULER_Y - 6}" x2="{tx}" y2="{RULER_Y + 6}" stroke="{MUTED}" stroke-width="1.2"/>')
    d.t(tx, RULER_Y - 12, str(b), 11, MUTED, MONO, "middle")
    d.o.append('</g>')
d.o.append('</g>')

def draw_row(y, row_id, base_bit, row_tag, row_sub, fields):
    """base_bit: 행의 절대 시작 비트 오프셋, fields: (id, name, val, rel_off, width_bit, color, focal)"""
    d.o.append(f'<g data-packet-row="{row_id}">')
    d.t(X0 - 16, y + 28, row_tag, 12, INK, MONO, "end", 600)
    d.t(X0 - 16, y + 48, row_sub, 13, MUTED, KR, "end")
    acc_bits = 0
    for fid, name, val, rel_off, wid, col, focal in fields:
        assert rel_off == acc_bits, (row_id, fid, rel_off, acc_bits)
        acc_bits += wid
        abs_off = base_bit + rel_off
        fx = X0 + rel_off * S
        fw = wid * S
        fill = f"{ACC}14" if focal else (f"{col}10" if col in (INFO, OK) else PAPER2)
        stroke = ACC if focal else (col or RULE)
        sw = 1.6 if focal else (1.2 if col else 1.0)
        nc = ACC if focal else (col or INK)
        d.o.append(
            f'<g data-packet-field="{fid}" data-field-name="{name}" '
            f'data-bit-offset="{abs_off}" data-bit-width="{wid}">'
        )
        d.o.append(f'<rect x="{fx}" y="{y}" width="{fw}" height="{ROW_H}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
        cx = fx + fw / 2
        d.t(cx, y + 23, name, 12, nc, pick_font(name), "middle", 600)
        vfam = pick_font(val)
        vsz = 13 if vfam == KR else 11
        d.t(cx, y + 42, val, vsz, INK if focal or col else MUTED, vfam, "middle")
        rng = f"{abs_off}–{abs_off + wid - 1} ({wid}b)"
        d.t(cx, y + 58, rng, 11, MUTED, MONO, "middle")
        d.o.append('</g>')
    assert acc_bits == BITS_PER_ROW, (row_id, acc_bits)
    d.o.append('</g>')

# Row 0: TLS Record Header(5B=40b) + Handshake ClientHello 앞 3B(24b)
Y0 = 152
draw_row(Y0, "0", 0, "pkt +0b", "Record·HS", [
    ("rec_type", "type", "0x16", 0, 8, None, False),
    ("rec_ver", "legacy_ver", "0x0301/0x0303", 8, 16, None, False),
    ("rec_len", "record_len", "uint16", 24, 16, INFO, False),
    ("hs_type", "msg_type", "0x01", 40, 8, None, False),
    ("hs_len_hi", "hs_len[23:8]", "uint24 hi", 48, 16, INFO, False),
])

# 생략 구간 명시 (좌우 점선만 긋고 가운데 빈 공간에 라벨 배치해 겹침 방지)
GAP_Y = Y0 + ROW_H + 24   # 244
d.line(X0, GAP_Y, X0 + 96, GAP_Y, RULE, 1.0, "6 4")
d.line(X0 + ROW_W - 96, GAP_Y, X0 + ROW_W, GAP_Y, RULE, 1.0, "6 4")
d.t(X0 + ROW_W // 2, GAP_Y + 4, "ClientHello 앞부분 생략 (hs_len[7:0] · random 32B · cipher_suites)", 13, MUTED, KR, "middle")

# Row 1: Extension 0x0000 (server_name) 고정 헤더 앞 8B (ext +0..63)
Y1 = GAP_Y + 28           # 272
draw_row(Y1, "ext+0", 0, "ext +0b", "SNI 헤더", [
    ("ext_type", "ext_type", "0x0000", 0, 16, ACC, True),
    ("ext_len", "ext_len", "0x0014 (20B)", 16, 16, INFO, False),
    ("list_len", "list_len", "0x0012 (18B)", 32, 16, INFO, False),
    ("name_type", "name_type", "0x00", 48, 8, None, False),
    ("name_len_hi", "len[hi]", "0x00", 56, 8, INFO, False),
])

# Row 2: name_len 하위 1B + HostName 앞 7B ("api.exa") (ext +64..127)
Y2 = Y1 + ROW_H + 16      # 356
draw_row(Y2, "ext+64", 64, "ext +64b", "길이·앞7B", [
    ("name_len_lo", "len[lo]", "0x0F", 0, 8, INFO, False),
    ("host_part1", 'HostName[0..6]', '"api.exa" (7B)', 8, 56, OK, False),
])

# Row 3: HostName 뒤 8B ("mple.com") (ext +128..191)
Y3 = Y2 + ROW_H + 16      # 440
draw_row(Y3, "ext+128", 128, "ext +128b", "뒤8B(끝)", [
    ("host_part2", 'HostName[7..14]', '"mple.com" (8B)', 0, 64, OK, False),
])

# 출처·총 비트 수 표기
SRC_Y = Y3 + ROW_H + 28   # 536
d.o.append(
    f'<text data-packet-source-label="true" x="{X0}" y="{SRC_Y}" font-family="{MONO}" '
    f'font-size="11" fill="{MUTED}">RFC 9846 §4·§4.3·§5.1 · RFC 6066 §3 · SNI 24B (192b)</text>'
)

d.legend(H - 52, [
    ("SNI 식별자 (focal)", ACC),
    ("길이 필드", INFO),
    ("HostName 값 (15B)", OK),
])

d.save("12-02.sni-wire-format.svg")
print("ok")
