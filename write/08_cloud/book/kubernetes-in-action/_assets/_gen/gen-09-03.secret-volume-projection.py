# 09-03 §3 — 키가 파일 이름이 된다
# configMap 볼륨과 다른 점(타입 secret, 참조 secretName, tmpfs 저장)을 도드라지게 보인다.
# 타입 스펙: type-architecture.md — Secret 경계 상자에서 secret 볼륨을 거쳐 컨테이너 디렉터리로 투영되는 구성도.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, INFO, OK, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO
import ddx

W, H = 960, 496
d = D(W, H, "KUBERNETES IN ACTION · 09-03",
      "키가 파일 이름이 되고, 값이 내용이 된다",
      "secret 볼륨은 configMap 볼륨과 붙이는 방법이 거의 같다. "
      "볼륨 타입이 secret, 참조 필드가 secretName, 저장 위치가 tmpfs 라는 점이 다르다.",
      "kiada-tls Secret 의 인증서·개인 키를 envoy 에 파일로 투영")

# 왼쪽: Secret 오브젝트
d.box(32, 152, 288, 212, PAPER, RULE, 0.9, 8)
d.t(176, 184, "Secret  kiada-tls", 13, SOFT, KR, "middle", 600)
for i, (k, v) in enumerate((("tls.crt", "인증서 (Base64)"), ("tls.key", "개인 키 (Base64)"))):
    y = 212 + i * 72
    d.box(52, y, 248, 56, PAPER2, INFO, 1.0, 6)
    d.t(72, y + 24, k, 13, INFO, MONO, "start", 600)
    d.t(72, y + 46, v, 12, MUTED, KR, "start")

d.path("M 324 258 L 368 258", MUTED, 1.5, m="ar")

# 중앙: secret 볼륨 (focal)
d.o.append(f'<rect x="376" y="214" width="208" height="88" rx="8" '
           f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
d.t(480, 248, "secret 볼륨", 14, ACC, KR, "middle", 600)
d.t(480, 276, "secretName: kiada-tls", 12, INK, MONO)

d.path("M 588 258 L 632 258", ACC, 1.5, m="acc")

# 오른쪽: envoy 컨테이너
d.box(640, 152, 288, 212, PAPER, RULE, 0.9, 8)
d.t(784, 184, "envoy 컨테이너  /etc/certs", 13, SOFT, KR, "middle", 600)
for i, (nm, mode) in enumerate((("example-com.crt", "디코딩 · 기본 0644"), ("example-com.key", "디코딩 · 기본 0644"))):
    y = 212 + i * 72
    d.box(660, y, 248, 56, PAPER2, OK, 1.0, 6)
    d.t(680, y + 24, nm, 13, OK, MONO, "start", 600)
    d.t(680, y + 46, mode, 12, MUTED, KR, "start")

d.box(356, 390, 248, 30, PAPER2, RULE, 1.0, 6)
d.t(480, 410, "저장 위치: tmpfs (메모리)", 13, INK, KR)

d.legend(452, [("Secret 엔트리", INFO), ("secret 볼륨", ACC), ("컨테이너 투영 파일", OK)])
d.save("09-03-secret-volume-projection.svg")
print("ok")
