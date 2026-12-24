# 타입 스펙: type-state — DHCP 클라이언트의 임대 상태 전이.
# 출처: RFC 2131 §4.4 상태 기계 + 이 기계의 실측 임대값 (lease 3,599 / T1 1,799 / T2 3,149)
# 2026-12-25 수정: 상태명 우리말 병기(INIT~REBINDING), OFFER(yiaddr·mask·lease)와 REQUEST(req-IP·server-id) 분리·통일, 한글 13px↑.
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, KR, MONO

W, H = 1000, 588
d = D(W, H, "DHCP LEASE STATE · RFC 2131 §4.4",
      "빌린 주소에는 기한이 있습니다",
      "DHCP 클라이언트가 주소를 처음 얻는 네 단계와 임대를 이어 가는 T1·T2 갱신 상태 전이. "
      "상태명(INIT·SELECTING·REQUESTING·BOUND·RENEWING·REBINDING)을 우리말과 병기하고 "
      "OFFER(yiaddr·mask·lease)와 REQUEST(req-IP·server-id) 필드를 분리하며 갱신 시 유니캐스트·브로드캐스트를 구분한다.",
      "초 단위 값은 임대 3,599초짜리 실측 응답에서 계산한 것입니다")

BW, BH = 188, 68
XS = [24, 278, 532, 786]
GAPS = [245, 499, 753]


def row(y, header, states, trans, hot=()):
    d.t(24, y - 54, header, 13, MUTED, KR, "start", 600)
    for x, (nm, sub) in zip(XS, states):
        d.box(x, y, BW, BH, PAPER2, RULE, 1.0, 7)
        d.t(x + BW / 2, y + 26, nm, 13, INK, KR, "middle", 600)
        d.t(x + BW / 2, y + 48, sub, 13, MUTED, KR, "middle")
    for i, (top, mid, bot) in enumerate(trans):
        c = ACC if i in hot else MUTED
        d.arrow([(XS[i] + BW + 4, y + BH / 2), (XS[i + 1] - 6, y + BH / 2)],
                c, "acc" if i in hot else "ar", 1.5)
        d.t(GAPS[i], y - 40, top, 13, c, KR if any("가" <= ch <= "힣" for ch in top) else MONO, "middle", 600)
        if mid:
            has_kr = any("가" <= ch <= "힣" for ch in mid)
            d.t(GAPS[i], y - 22, mid, 12 if has_kr else 11, MUTED, KR if has_kr else MONO, "middle")
        if bot:
            has_kr = any("가" <= ch <= "힣" for ch in bot)
            d.t(GAPS[i], y - 6, bot, 12 if has_kr else 11, MUTED, KR if has_kr else MONO, "middle")


row(172, "처음 붙을 때 — 네 단계",
    [("초기 (INIT)", "주소 없음"), ("선택 (SELECTING)", "제안 대기"),
     ("요청 (REQUESTING)", "확정 대기"), ("확정 (BOUND)", "임대 사용")],
    [("DISCOVER", "0.0.0.0:68 → 255..:67", "브로드캐스트"),
     ("OFFER → REQUEST", "OFFER: yiaddr·mask·lease", "REQ: req-IP·server-id"),
     ("ACK", "xid 0x82035391", "lease 3,599s")])

row(368, "임대를 이어 갈 때 — 타이머 둘",
    [("확정 (BOUND)", "임대 사용"), ("갱신 (RENEWING)", "임대 서버 · 유니캐스트"),
     ("재요청 (REBINDING)", "전체 서버 · 브로드캐스트"), ("초기 (INIT)", "만료 · 주소 해제")],
    [("T1 도달", "0.5 × lease", "1,799s (유니캐스트)"),
     ("T2 도달", "0.875 × lease", "3,149s (브로드캐스트)"),
     ("임대 만료", "lease 종료", "3,599s")],
    hot=(0, 1))

# 갱신에 성공하면 BOUND 로 복귀 (선을 칩 양쪽에서 끊어 text-line 방지)
d.path("M 626 436 L 626 476 L 372 476", OK, 1.4, dash="6 5")
d.path("M 432 436 L 432 476", OK, 1.4, dash="6 5")
d.path("M 192 476 L 118 476 L 118 442", OK, 1.4, m="ok", dash="6 5")
d.box(196, 464, 172, 24, PAPER, OK, 1.1, 4)
d.t(282, 480, "ACK 수신 → BOUND", 13, OK, KR, "middle", 600)

d.t(24, 514, "위아래 두 줄의 BOUND 는 같은 상태 · 처음 얻는 길과 갱신 길이 여기서 만남", 13, MUTED, KR, "start")

d.legend(536, [("타이머가 미는 전이", ACC), ("갱신 성공", OK), ("그 밖의 전이", MUTED)])

out = pathlib.Path(__file__).resolve().parent.parent / "04-03.dhcp-lease.svg"
d.save(out)
print("T1", 3599 * 0.5, "T2", 3599 * 0.875, "→", out)
