# 04-02 §1 「서버가 자기 인증서에 스스로 서명하면 왜 안 되는가」 — 진짜와 가짜가 같은 인증서를 냈을 때 클라이언트에 보이는 것.
# 본문 요구: "가짜 서버도 키 쌍을 만들고 이름 칸에 a.test 라고 적어 자기 개인키로 서명하면 똑같은 모양의 인증서가
#            나옵니다. 둘을 나란히 놓으면 진짜를 가릴 근거가 없습니다." / "클라이언트가 이미 신뢰하는 제삼자가 서명해
#            두면 가짜 서버는 그 제삼자의 개인키가 없어 같은 서명을 만들지 못합니다."
#            같은 두 서버(진짜·가짜)를 서명 방식 두 가지에 각각 통과시켜 결과가 갈리는 자리를 보인다.
# 타입 스펙: type-flowchart — 규칙 두 갈래(자기서명·CA 서명)가 통과·실패로 갈리고 어디서 갈렸는지가 논지인
#           Paired policy-evaluation traces. 위 레인과 아래 레인이 같은 모양(서명 키 → 인증서 → 클라이언트 → 판정)으로
#           이어지고, 아래 레인에서만 판정이 갈린다. 흐름은 가로, 행 stride 64, 칸 높이 48. focal 은 CA 만 가진 ca.key 한 칸이다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, OK, BAD, WARN, INFO, PAPER, PAPER2, RULE, KR, MONO

def _kr(t): return KR if any("가" <= c <= "힣" for c in str(t)) else MONO

W, H = 960, 480
d = D(W, H, "PACKET ANALYSIS WITH WIRESHARK · 04-02 §1",
      "자기서명과 CA 서명 — 진짜와 가짜가 같은 인증서를 냈을 때",
      "진짜 서버와 가짜 서버가 이름 칸에 똑같이 a.test 를 적은 인증서를 낸다. 자기서명이면 클라이언트는 인증서 속 "
      "공개키로 검증하므로 둘 다 통과한다. CA 서명이면 클라이언트가 미리 가진 ca.crt 의 공개키로 검증하므로 "
      "ca.key 를 가진 진짜만 통과하고 가짜는 실패한다.",
      "서명 · 전송 · 검증 화살표 하나가 값 하나의 이동입니다. 가짜 서버는 ca.key 가 없습니다")

BW, BH = 168, 48
CX = [220, 444, 668]                 # 열 stride 224
RX, RW = 850, 112                    # 판정 칸
ROW0 = (128, 192)                    # 위 레인 행 top, stride 64
ROW1 = (304, 368)                    # 아래 레인 행 top

def cell(cx, top, title, sub, c=None, focal=False, w=BW):
    x = cx - w / 2
    if focal:
        d.o.append(f'<rect x="{x}" y="{top}" width="{w}" height="{BH}" rx="8" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    elif c:
        d.tone(x, top, w, BH, c, 8)
    else:
        d.box(x, top, w, BH, PAPER2, RULE, 1.0, 8)
    d.t(cx, top + 20, title, 13, ACC if focal else (c or INK), _kr(title), "middle", 600)
    d.t(cx, top + 38, sub, 12, MUTED, _kr(sub))

def hop(x1, x2, cy, label, c, m):
    d.arrow([(x1, cy), (x2 - 6, cy)], c, m, 1.5)
    d.t((x1 + x2) / 2, cy - 8, label, 12, c, KR, "middle", 600)

def lane(top_rows, title, tag, rows):
    d.t(24, top_rows[0] - 16, title, 13, SOFT, KR, "start", 600)
    d.t(W - 48, top_rows[0] - 16, tag, 13, INK, KR, "end", 600)
    for top, (who, who_sub, key_t, key_s, key_c, key_focal, sign_by, verify_key, ok) in zip(top_rows, rows):
        cy = top + BH / 2
        d.t(24, top + 20, who, 13, INK, KR, "start", 600)
        d.t(24, top + 38, who_sub, 12, MUTED, MONO, "start")
        cell(CX[0], top, key_t, key_s, key_c, key_focal)
        cell(CX[1], top, "a.test 인증서", "서명: " + sign_by, INFO)
        cell(CX[2], top, "클라이언트", "검증 키: " + verify_key)
        cell(RX, top, "통과" if ok else "실패", "", OK if ok else BAD, w=RW)
        hop(CX[0] + BW / 2, CX[1] - BW / 2, cy, "서명", INFO, "info")
        hop(CX[1] + BW / 2, CX[2] - BW / 2, cy, "전송", MUTED, "ar")
        hop(CX[2] + BW / 2, RX - RW / 2, cy, "검증", OK if ok else BAD, "ok" if ok else "bad")

# ── A · 자기서명 ──────────────────────────────────────────────
lane(ROW0, "A · 자기서명", "두 인증서가 똑같이 통과 — 가를 근거 없음", [
    ("진짜 서버", "a.test 의 주인", "a.test.key", "진짜 서버의 개인키", WARN, False,
     "a.test.key", "인증서 속 공개키", True),
    ("가짜 서버", "이름만 a.test", "가짜 키", "가짜 서버의 개인키", WARN, False,
     "가짜 키", "인증서 속 공개키", True),
])

d.line(24, 264, W - 48, 264, RULE, 0.8, "4 6")

# ── B · CA 서명 ───────────────────────────────────────────────
lane(ROW1, "B · CA 서명", "ca.key 가 없으면 통과 못 함", [
    ("진짜 서버", "a.test 의 주인", "ca.key", "CA 개인키", WARN, True,
     "ca.key", "ca.crt", True),
    ("가짜 서버", "이름만 a.test", "가짜 키", "CA 키 없음", WARN, False,
     "가짜 키", "ca.crt", False),
])

d.legend(H - 40, [("개인키", WARN), ("인증서 · 서명", INFO), ("통과", OK), ("실패", BAD), ("CA 만 가진 키", ACC)])
d.save("04-02.self-signed-vs-ca.svg")
