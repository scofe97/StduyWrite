# 04-02 §4 — 포화 시 폐기 정책과 AQM. 세 정책이 큐 점유 축의 어느 시점에 개입하는지 나란히 비교한다.
# 정책명을 본문·표와 동일하게 "기존 대기 패킷 버리기" 로 통일하고, 가득 찬 경계선(x=AX1)에 막대 끝을 정렬했다.
# 타입 스펙: type-gantt — 점유 축 위의 국면과 개입 구간. 막대의 시작 위치가 곧 개입 시점이다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, BAD, WARN, INFO, PAPER2, RULE, KR

W, H = 1000, 480
AX0, AX1 = 236, 948          # 큐 점유 축 (712px)
AY = 152                     # 큐 막대
ABH = 44
ROW_Y0, ROW_H, BAR_H = 248, 60, 36
THRESH = 0.58                # AQM 개입 문턱 (장면용 값)

d = D(W, H, "COMPUTER NETWORKING TOP-DOWN · 04-02 §4",
      "개입 시점이 세 폐기 정책을 가릅니다",
      "출력 버퍼가 차오르는 축 위에 세 정책의 개입 시점을 놓았다. AQM은 가득 차기 전에 표시하거나 미리 버리고, "
      "꼬리 버리기와 기존 대기 패킷 버리기는 가득 찬 뒤에만 반응한다.",
      "AQM은 문턱에서 선제 개입하고, 나머지 둘은 가득 찬 뒤에만 반응합니다")


def px(v):
    return AX0 + (AX1 - AX0) * v


# 큐 점유 막대 (상자 겹침 방지를 위해 두 구간을 정확히 맞대어 배치)
TX = px(THRESH)
d.t(AX0 - 14, AY + 27, "출력 버퍼", 13, INK, KR, "end", 600)
d.tone(AX0, AY, TX - AX0, ABH, INFO, 6, "14", 1.0)
d.tone(TX, AY, AX1 - TX, ABH, WARN, 6, "14", 1.0)
d.t((AX0 + TX) / 2, AY + 27, "여유 구간", 13, INFO, KR, "middle", 600)
d.t((TX + AX1) / 2, AY + 27, "혼잡 상승 구간", 13, WARN, KR, "middle", 600)

# 눈금 — 빔 · 문턱 · 가득 참
d.t(AX0, AY - 20, "버퍼 빔", 13, SOFT, KR, "middle")
d.line(TX, AY - 12, TX, AY + ABH + 10, RULE, 0.9, "3 4")
d.t(TX, AY - 20, "AQM 문턱", 13, ACC, KR, "middle", 600)
d.line(AX1, AY - 12, AX1, AY + ABH + 10, RULE, 0.9, "3 4")
d.t(AX1, AY - 20, "가득 참", 13, BAD, KR, "middle", 600)

# 세 정책 — 개입 시점에서 시작/정렬되는 막대
POL = [
    ("AQM", "가득 차기 전", THRESH, 1.0, ACC, "ECN 표시 · 조기 폐기", True),
    ("꼬리 버리기", "가득 찬 뒤", 1.0, 1.0, BAD, "새 도착 패킷 폐기", False),
    ("기존 대기 패킷 버리기", "가득 찬 뒤", 1.0, 1.0, BAD, "대기 중인 패킷 빼냄", False),
]

for i, (name, when, s, e, c, what, focal) in enumerate(POL):
    y = ROW_Y0 + ROW_H * i
    d.t(AX0 - 14, y + 18, name, 13, INK, KR, "end", 600)
    d.t(AX0 - 14, y + 38, when, 13, SOFT, KR, "end")
    x0 = px(s)
    if s < e:
        d.tone(x0, y, px(e) - x0, BAR_H, c, 5, "14", 1.5 if focal else 1.1)
        d.t(x0 + 14, y + 23, what, 13, c, KR, "start", 600)
    else:
        # 오른쪽 끝을 가득 참 경계선(x=AX1)에 정확히 정렬
        d.tone(x0 - 16, y, 16, BAR_H, c, 3, "22", 1.2)
        d.t(x0 - 26, y + 23, what, 13, c, KR, "end", 600)
    d.line(x0, AY + ABH + 10, x0, y - 6, c, 0.9, "3 4")

d.legend(H - 44, [("차기 전 선제 개입 (AQM)", ACC), ("가득 찬 뒤 개입", BAD), ("여유", INFO), ("혼잡 상승", WARN)])
d.save("04-02.drop-policies.svg")
