# 타입 스펙: type-state
# 6절 pending 으로 멈춘 릴리스 — 릴리스 상태 전이와 복구 경로 (Rev 7 롤백 → Rev 8 → Rev 9 재고착 → Secret 삭제)
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 920, 480

d = D(W, H, "HELM · RELEASE RECOVERY",
      "pending-upgrade 고착과 복구 전이",
      "Rev 6 에서 중단된 Rev 7 을 롤백(Rev 8, v7 잔존)으로 풀고, 다시 멈춘 Rev 9 에서 v7·v9 Secret 삭제로 복구하는 전이",
      lead="복구 1: Rev 7 → rollback → Rev 8(v7 잔존) · 복구 2: Rev 8 재중단 → Rev 9 pending → v7·v9 삭제 → Rev 9 재사용")

# ── Row 1 (y=160..248, cy=204): Rev 6 -> Rev 7 pending -> Rev 8 deployed ─
Y1, H1, CY1 = 160, 88, 204

# 시작점
d.o.append(f'<circle cx="20" cy="{CY1}" r="6" fill="{INK}"/>')
d.arrow([(26, CY1), (66, CY1)], MUTED, "ar", 1.2)

# 상태 1: deployed (Rev 6)
N1_X, N1_W = 68, 164
d.tone(N1_X, Y1, N1_W, H1, OK, 8, "14", 1.2)
d.t(N1_X + N1_W // 2, Y1 + 24, "deployed", 15, OK, MONO, "middle", 600)
d.t(N1_X + N1_W // 2, Y1 + 44, "리비전 6 · 정상 운영", 12, INK, KR, "middle")
d.line(N1_X + 16, Y1 + 56, N1_X + N1_W - 16, Y1 + 56, RULE, 0.8)
d.t(N1_X + N1_W // 2, Y1 + 74, "hl-rel-chart (1.25.0)", 11, MUTED, MONO, "middle")

# 전이 1 -> 2: kill -9 중단
d.arrow([(N1_X + N1_W, CY1), (334, CY1)], ACC, "acc", 1.4)
d.t(280, CY1 - 12, "upgrade 중단", 12, ACC, KR, "middle", 600)
d.t(280, CY1 + 20, "kill -9", 12, MUTED, MONO, "middle")

# 상태 2: pending-upgrade (Rev 7) [Focal]
N2_X, N2_W = 336, 196
d.tone(N2_X, Y1, N2_W, H1, ACC, 8, "14", 1.4)
d.t(N2_X + N2_W // 2, Y1 + 24, "pending-upgrade", 15, ACC, MONO, "middle", 600)
d.t(N2_X + N2_W // 2, Y1 + 44, "리비전 7 · 비정상 중단", 12, INK, KR, "middle")
d.line(N2_X + 16, Y1 + 56, N2_X + N2_W - 16, Y1 + 56, RULE, 0.8)
d.t(N2_X + N2_W // 2, Y1 + 74, "Preparing upgrade", 11, MUTED, MONO, "middle")

# 상태 2 자체 루프: upgrade 재시도 거절
d.arrow([(388, Y1), (388, 132), (480, 132), (480, Y1 - 2)], BAD, "bad", 1.3)
d.t(434, 104, "helm upgrade 재시도", 12, MUTED, KR, "middle")
d.t(434, 120, "another operation ... in progress", 11, BAD, MONO, "middle")

# 전이 2 -> 3: 복구 1 (helm rollback)
d.arrow([(N2_X + N2_W, CY1), (646, CY1)], INFO, "info", 1.3)
d.t(588, CY1 - 12, "helm rollback", 11, INFO, MONO, "middle", 600)
d.t(588, CY1 + 20, "직전 6 복구", 12, MUTED, KR, "middle")

# 상태 3: deployed (Rev 8, v7 잔존)
N3_X, N3_W = 648, 196
d.tone(N3_X, Y1, N3_W, H1, OK, 8, "14", 1.2)
d.t(N3_X + N3_W // 2, Y1 + 24, "deployed", 15, OK, MONO, "middle", 600)
d.t(N3_X + N3_W // 2, Y1 + 44, "리비전 8 · 롤백 완료", 12, INK, KR, "middle")
d.line(N3_X + 16, Y1 + 56, N3_X + N3_W - 16, Y1 + 56, RULE, 0.8)
d.t(N3_X + N3_W // 2, Y1 + 74, "Rev 7 pending 잔존", 12, ACC, KR, "middle")

# 복구 1 종료 표지
d.line(N3_X + N3_W, CY1, 880, CY1, MUTED, 1.2)
d.o.append(f'<circle cx="888" cy="{CY1}" r="8" fill="none" stroke="{INK}" stroke-width="1.2"/>')
d.o.append(f'<circle cx="888" cy="{CY1}" r="5" fill="{INK}"/>')

# ── Row 1 -> Row 2 전이: Rev 8 에서 다시 중단 -> Rev 9 pending ─
Y2, H2, CY2 = 312, 88, 356
N4_X, N4_W = 136, 200
N4_CX = N4_X + N4_W // 2  # 236
N3_CX = N3_X + N3_W // 2  # 746 -> 4의 배수 744 사용
d.arrow([(744, Y1 + H1), (744, 280), (N4_CX, 280), (N4_CX, Y2 - 2)], ACC, "acc", 1.4)
d.t(490, 272, "다시 upgrade 중단 (kill -9)", 12, ACC, KR, "middle", 600)

# ── Row 2 (y=312..400, cy=356): Rev 9 pending -> Secret 삭제 -> Rev 9 deployed ─
# 상태 4: pending-upgrade (Rev 9)
d.tone(N4_X, Y2, N4_W, H2, ACC, 8, "14", 1.2)
d.t(N4_CX, Y2 + 24, "pending-upgrade", 15, ACC, MONO, "middle", 600)
d.t(N4_CX, Y2 + 44, "리비전 9 · 재고착", 12, INK, KR, "middle")
d.line(N4_X + 16, Y2 + 56, N4_X + N4_W - 16, Y2 + 56, RULE, 0.8)
d.t(N4_CX, Y2 + 74, "Secret v7·v9 pending", 11, MUTED, MONO, "middle")

# 전이 4 -> 5: 복구 2 (delete secret + upgrade)
N5_X, N5_W = 496, 200
d.arrow([(N4_X + N4_W, CY2), (N5_X - 2, CY2)], INFO, "info", 1.3)
d.t(416, CY2 - 12, "delete secret v7·v9", 11, INFO, MONO, "middle", 600)
d.t(416, CY2 + 20, "+ helm upgrade", 11, INFO, MONO, "middle", 600)

# 상태 5: deployed (Rev 9 재사용)
d.tone(N5_X, Y2, N5_W, H2, OK, 8, "14", 1.2)
d.t(N5_X + N5_W // 2, Y2 + 24, "deployed", 15, OK, MONO, "middle", 600)
d.t(N5_X + N5_W // 2, Y2 + 44, "리비전 9 · 재배포", 12, INK, KR, "middle")
d.line(N5_X + 16, Y2 + 56, N5_X + N5_W - 16, Y2 + 56, RULE, 0.8)
d.t(N5_X + N5_W // 2, Y2 + 74, "v7·v9 삭제 · Rev 9 재사용", 12, INFO, KR, "middle")

# 복구 2 종료 표지
d.line(N5_X + N5_W, CY2, 732, CY2, MUTED, 1.2)
d.o.append(f'<circle cx="740" cy="{CY2}" r="8" fill="none" stroke="{INK}" stroke-width="1.2"/>')
d.o.append(f'<circle cx="740" cy="{CY2}" r="5" fill="{INK}"/>')

# ── 범례 ────────────────────────────────────────────────
LEG_Y = 432
d.legend(LEG_Y, [
    ("정상 배포 (deployed)", OK),
    ("고착 상태 (pending)", ACC),
    ("재시도 거절", BAD),
    ("복구 조치", INFO),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "01-02.Helm 릴리스 운영.pending-recover.svg")
d.save(out_path)
print("ok gen-01-02.Helm 릴리스 운영.pending-recover")
