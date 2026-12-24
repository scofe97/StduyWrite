---
title: Packet Analysis with Wireshark — 정독 인덱스
tags: [moc, study-index, book, wireshark, packet-analysis, tcpdump, networking, os]
status: draft
source:
  - 《Packet Analysis with Wireshark》(Anish Nath, Packt Publishing, 2015) ISBN 978-1-78588-781-9 — 절 단위 PDF 45편 (161쪽 · 23,372단어)
  - 챕터 PDF 폴더 — GoogleDrive/내 드라이브/book/Packet Analysis with Wireshark/
  - https://www.wireshark.org/docs/wsug_html_chunked/  # Wireshark User's Guide (2026-09-05 조회, 4.6 대조 기준; 무버전 URL, 2026-12-25 확인 시 개발판 5.1.0 표시)
  - https://www.wireshark.org/docs/dfref/  # Display Filter Reference (2026-09-05 조회; 무버전 URL, 2026-12-25 확인 시 안정판 5.0.1 기준)
  - https://www.wireshark.org/download.html  # Wireshark 릴리스 현황 (2026-12-25 확인 — Stable 5.0.1 · Old Stable 4.6.11)
related:
  - ./01-01.%ED%8C%A8%ED%82%B7%20%EB%B6%84%EC%84%9D%EA%B8%B0%EC%99%80%20Wireshark.md
  - ./01-02.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20%EC%BA%A1%EC%B2%98%20%ED%99%98%EA%B2%BD%EA%B3%BC%20%EC%B2%AB%20%ED%94%84%EB%A0%88%EC%9E%84.md
  - ./02-01.%ED%8C%A8%ED%82%B7%EC%9D%84%20%EC%9E%A1%EB%8A%94%20%EB%B2%95.md
  - ./02-02.%EC%9E%A1%EC%9D%80%20%ED%8C%A8%ED%82%B7%EC%9D%84%20%EC%9D%BD%EB%8A%94%20%EB%B2%95.md
  - ./02-03.%EB%B6%84%EC%84%9D%EC%9D%84%20%EB%8F%95%EB%8A%94%20%EA%B8%B0%EB%8A%A5%EB%93%A4.md
  - ./02-04.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20%ED%95%84%ED%84%B0%EC%99%80%20%ED%95%B4%EC%84%9D.md
  - ./02-05.%ED%84%B0%EB%AF%B8%EB%84%90%EC%97%90%EC%84%9C%20%EA%B0%99%EC%9D%80%20%ED%99%94%EB%A9%B4%EC%9D%84%20%EC%9D%BD%EB%8A%94%20%EB%B2%95.md
  - ./03-01.TCP%20%EC%97%B0%EA%B2%B0%EC%9D%98%20%EC%83%9D%EC%95%A0.md
  - ./03-02.TCP%EA%B0%80%20%EC%96%B4%EA%B8%8B%EB%82%A0%20%EB%95%8C.md
  - ./03-03.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20%EC%97%B0%EA%B2%B0%EC%9D%98%20%EC%83%9D%EC%95%A0%EB%A5%BC%20%EC%A7%81%EC%A0%91%20%EC%9E%A1%EA%B8%B0.md
  - ./04-01.TLS%20%ED%95%B8%EB%93%9C%EC%85%B0%EC%9D%B4%ED%81%AC%20%EC%9D%BD%EA%B8%B0.md
  - ./04-02.%EC%9D%B8%EC%A6%9D%EC%84%9C%EC%99%80%20%EB%91%90%20%EC%84%9C%EB%AA%85.md
  - ./04-03.%EC%97%B4%EC%87%A0%EC%99%80%20%EC%8B%A4%ED%8C%A8.md
  - ./04-04.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20TLS%20%ED%95%B8%EB%93%9C%EC%85%B0%EC%9D%B4%ED%81%AC%EB%A5%BC%20%EC%A7%81%EC%A0%91%20%EC%9E%A1%EA%B8%B0.md
  - ./04-05.%EC%95%94%ED%98%B8%ED%99%94%20%EC%8B%9C%EC%9E%91%EA%B3%BC%20Alert.md
  - ./04-06.TLS%201.3%20%EC%97%90%EC%84%9C%20%EB%8B%AC%EB%9D%BC%EC%A7%80%EB%8A%94%20%EA%B2%83.md
  - ./05-01.%EC%A3%BC%EC%86%8C%EB%A5%BC%20%EB%B0%9B%EC%95%84%20%EC%98%A4%EB%8A%94%20%ED%94%84%EB%A1%9C%ED%86%A0%EC%BD%9C.md
  - ./05-02.%EC%9D%B4%EB%A6%84%EA%B3%BC%20%EC%9A%94%EC%B2%AD.md
  - ./05-03.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20%EC%A3%BC%EC%86%8C%EB%A5%BC%20%EC%A7%81%EC%A0%91%20%EC%9E%A1%EA%B8%B0.md
  - ./05-04.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20%EC%9D%B4%EB%A6%84%EA%B3%BC%20%EC%9A%94%EC%B2%AD%EC%9D%84%20%EC%A7%81%EC%A0%91%20%EC%9E%A1%EA%B8%B0.md
  - ./06-01.%EB%AC%B4%EC%84%A0%EC%97%90%EC%84%9C%20%EC%9E%A1%EA%B8%B0.md
  - ./07-01.%EC%84%9C%EB%B9%84%EC%8A%A4%EB%A5%BC%20%EB%AC%B4%EB%84%88%EB%9C%A8%EB%A6%AC%EB%8A%94%20%EA%B3%B5%EA%B2%A9.md
  - ./07-02.%ED%9B%94%EC%B3%90%EB%B3%B4%EA%B3%A0%20%EB%81%BC%EC%96%B4%EB%93%9C%EB%8A%94%20%EA%B3%B5%EA%B2%A9.md
  - ./_mistakes.md
  - ./_history.md
  - ../../README.md
  - ../../docs/network/README.md
  - ../systems-performance/README.md
  - ../../../08_cloud/book/networking-and-kubernetes/README.md
  - ../../../06_observability/README.md
learning:
  topic: packet-analysis-with-wireshark
  scope: durable
  level: 입문            # 5장 Phase 4(2026-09-26) 6문항 중 막힘 3·부분 통과 3·통과 0 — 러너 규칙(3문항 이상 막힘)으로 한 단계 내려 선행 개념부터 표적 보완합니다. 4장 Phase 4(2026-09-21)는 막힘 1·부분 통과 2로 기본 유지였습니다
  last_verified: 2026-09-26  # 5장 Phase 4 자답 — 6문항 중 통과 0·부분 통과 3(대안·함정·실습 연결)·막힘 3(왜·원리·트레이드오프). 이하 4장 기록 — 2026-09-21 4장 Phase 4 자답 — 6문항 중 통과 3(원리·대안·트레이드오프)·부분 통과 2(왜·실습 연결, 힌트 한 단계씩)·막힘 1(함정). 3장은 2026-09-18 통과. 1·2장 자답은 아직입니다
  blocked_count: 6          # 5장 Phase 4 기준, 6문항 중 막힘 3 + 부분 통과 3(4장과 같은 셈법). 막힘 — 문항1 왜: ACK 가 확정하는 것(장부 기록)을 "수동 할당 확인"으로 답함, 힌트 뒤 서버가 ACK 전에 브로드캐스트로 확인한다고 답함, 공개 뒤 재진술 대체로 일치 / 문항2 원리: giaddr 를 "응답에 적힌 값"으로 기억, 힌트 뒤 모름, 공개 뒤 giaddr 흐름·/24 안밖은 일치했으나 게이트웨이가 서브넷 밖이면 첫 홉부터 막힌다는 인과는 ARP 전제를 설명한 뒤에야 재진술 / 문항5 트레이드오프: http.time 차이를 서버 시각·클라이언트 시각으로 봄, 힌트 뒤 첫·마지막 조각을 반대로 답함, 공개 뒤 재진술 부분 일치(끔을 조각마다 재는 것으로 봄). 부분 통과 — 문항3 대안: TCP 재질의·EDNS 둘은 도움 없이, TC 비트·OPT 레코드·캡처 흔적은 힌트 뒤에도 모름(공개) / 문항4 함정: 3-way 는 서버 처리를 안 잰다는 것은 도움 없이, http.time 이름과 두 번째 요청 앞 SYN 부재는 힌트 뒤 / 문항6 실습 연결: DoT 질의 이름이 Hello 에 보인다·SNI 가 평문이었다고 답함, 힌트 뒤 핸드셰이크 뒤 암호화·IP 로 붙으면 SNI 가 빈다에 도달. 이하 4장 기록 — 4장 Phase 4 기준, 6문항 중 — 막힘 1(문항4 함정: 비대칭 키의 방향. 방향별로 개인키로 잠근다고 답함, 정답 공개 뒤 재진술) + 부분 통과 2(문항1 왜: 평문 구간 항목을 둘만 꼽고 서버 인증서를 'CA 인증서'라 부름 / 문항6 실습 연결: Alert 를 '플래그'라 부르고 보낸 쪽·직전 메시지를 왜 보는지 모름). 3장 기준은 1 이었습니다
  next_lesson: "2026-09-26 5장 Phase 4 자답 미통과(통과 0·부분 통과 3·막힘 3, 큐 상태 게이트)로 다음 레슨은 선행 개념 표적 보완(ARP 전제·giaddr 인과·DHCP 확인 주체·http.time 끝점)과 5장 게이트 재확인입니다. 과거 회차 학습·검증 이력 전문은 ./_history.md 를, 문항별 오답과 재확인 문항 초안은 ./_mistakes.md 를 참고합니다."
updated: 2026-12-25
---

# Wireshark 정독 인덱스

---

> 『Packet Analysis with Wireshark』(Anish Nath, Packt, 2015)를 7개 장으로 정리한 **책-종속 학습노트**입니다. 네트워크 선을 지나는 프레임을 Wireshark 와 터미널 도구 `tshark` 로 잡아 해독하는 과정을 23편으로 안내합니다.

이 저장소에는 원서 PDF 와 원문 예제 `.pcap` 파일이 들어 있지 않습니다. 책과 예제 파일 없이도 각 편을 읽을 수 있습니다. 다만 실습편 [05-04](./05-04.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20%EC%9D%B4%EB%A6%84%EA%B3%BC%20%EC%9A%94%EC%B2%AD%EC%9D%84%20%EC%A7%81%EC%A0%91%20%EC%9E%A1%EA%B8%B0.md) 의 실험실 구성은 [05-03](./05-03.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20%EC%A3%BC%EC%86%8C%EB%A5%BC%20%EC%A7%81%EC%A0%91%20%EC%9E%A1%EA%B8%B0.md) 에 있으므로 두 편을 함께 봅니다.

실습편 여섯 편은 직접 패킷을 잡아 원서 예제를 대체합니다. [01-02](./01-02.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20%EC%BA%A1%EC%B2%98%20%ED%99%98%EA%B2%BD%EA%B3%BC%20%EC%B2%AB%20%ED%94%84%EB%A0%88%EC%9E%84.md) 는 macOS Wi-Fi(`en0`), [02-04](./02-04.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20%ED%95%84%ED%84%B0%EC%99%80%20%ED%95%B4%EC%84%9D.md) 는 로컬 루프백(`lo0`)에서 잡습니다. 나머지 네 편인 [03-03](./03-03.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20%EC%97%B0%EA%B2%B0%EC%9D%98%20%EC%83%9D%EC%95%A0%EB%A5%BC%20%EC%A7%81%EC%A0%91%20%EC%9E%A1%EA%B8%B0.md)·[04-04](./04-04.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20TLS%20%ED%95%B8%EB%93%9C%EC%85%B0%EC%9D%B4%ED%81%AC%EB%A5%BC%20%EC%A7%81%EC%A0%91%20%EC%9E%A1%EA%B8%B0.md)·[05-03](./05-03.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20%EC%A3%BC%EC%86%8C%EB%A5%BC%20%EC%A7%81%EC%A0%91%20%EC%9E%A1%EA%B8%B0.md)·[05-04](./05-04.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20%EC%9D%B4%EB%A6%84%EA%B3%BC%20%EC%9A%94%EC%B2%AD%EC%9D%84%20%EC%A7%81%EC%A0%91%20%EC%9E%A1%EA%B8%B0.md) 는 리눅스 컨테이너에서 잡습니다.

## 작성된 정독 노트

> 7개 장을 23편(본편 15편·심화 1편·터미널 1편·실습 6편)으로 나눴습니다. 편의 경계는 장 번호보다 다루는 주제 축을 따릅니다.

읽기 순서는 파일 번호를 따르되 4장은 `04-01 → 04-05 → 04-02 → 04-03 → 04-06 → 04-04` 순으로 읽습니다. 2장의 [02-05](./02-05.%ED%84%B0%EB%AF%B8%EB%84%90%EC%97%90%EC%84%9C%20%EA%B0%99%EC%9D%80%20%ED%99%94%EB%A9%B4%EC%9D%84%20%EC%9D%BD%EB%8A%94%20%EB%B2%95.md) 는 [02-02](./02-02.%EC%9E%A1%EC%9D%80%20%ED%8C%A8%ED%82%B7%EC%9D%84%20%EC%9D%BD%EB%8A%94%20%EB%B2%95.md) GUI 화면을 `tshark` 명령에 1:1 대응시킨 짝 편입니다.

| 노트 | 구분 | 범위 |
|------|:----:|------|
| [01-01 패킷 분석기와 Wireshark](./01-01.%ED%8C%A8%ED%82%B7%20%EB%B6%84%EC%84%9D%EA%B8%B0%EC%99%80%20Wireshark.md) | 본편 | 1장 전체 — 분석기 용도 넷, `libpcap` 위의 Wireshark, `dumpcap`·`tshark` 분업, 캡처 절차 다섯 단계, 타 도구 비교표, 모바일 캡처 |
| [01-02 실습 — 캡처 환경과 첫 프레임](./01-02.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20%EC%BA%A1%EC%B2%98%20%ED%99%98%EA%B2%BD%EA%B3%BC%20%EC%B2%AB%20%ED%94%84%EB%A0%88%EC%9E%84.md) | 실습 | 1장 실습 — macOS 캡처 권한(`access_bpf`) 확인, `dumpcap -D` 와 `ifconfig` 비교, 이더넷 프레임 한 장 해석, 오프라인 분업(`dumpcap` → `tshark`), Wi-Fi mDNS 노출 관찰 |
| [02-01 패킷을 잡는 법](./02-01.%ED%8C%A8%ED%82%B7%EC%9D%84%20%EC%9E%A1%EB%8A%94%20%EB%B2%95.md) | 본편 | 2장 캡처 축 — 시작 화면 네 경로, 인터페이스 이름 읽기, promiscuous·snaplen·이름 해석, 캡처 필터(BPF), 파일 자동 분할, `tcpdump`·`snoop`, 패킷이 안 잡힐 때 |
| [02-02 잡은 패킷을 읽는 법](./02-02.%EC%9E%A1%EC%9D%80%20%ED%8C%A8%ED%82%B7%EC%9D%84%20%EC%9D%BD%EB%8A%94%20%EB%B2%95.md) | 본편 | 2장 분석 축 — 네 개 창과 컬러링 규칙, 디스플레이 필터와 예제 13개, Packet List 일곱 열, Details 계층별 필드, 이더넷 프레임 구조 |
| [02-03 분석을 돕는 기능들](./02-03.%EB%B6%84%EC%84%9D%EC%9D%84%20%EB%8F%95%EB%8A%94%20%EA%B8%B0%EB%8A%A5%EB%93%A4.md) | 본편 | 2장 기능 축 — Decode-As, 프로토콜 설정, I/O Graphs, Follow TCP Stream, Export Specified Packets, 방화벽 ACL 규칙 생성 |
| [02-04 실습 — 필터와 해석](./02-04.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20%ED%95%84%ED%84%B0%EC%99%80%20%ED%95%B4%EC%84%9D.md) | 실습 | 2장 실습 — 루프백(`lo0`) 링크 계층(`Null/Loopback`), 캡처·디스플레이 필터 문법과 비가역성, BPF 바이트 오프셋, 휴리스틱 해석기, 재조립 필드, Follow Stream, I/O Graphs·Conversations 수치 읽기 |
| [02-05 터미널에서 같은 화면을 읽는 법](./02-05.%ED%84%B0%EB%AF%B8%EB%84%90%EC%97%90%EC%84%9C%20%EA%B0%99%EC%9D%80%20%ED%99%94%EB%A9%B4%EC%9D%84%20%EC%9D%BD%EB%8A%94%20%EB%B2%95.md) | 터미널 | 2장 터미널 축 (`02-02` 의 짝) — `tshark` 로 예제 캡처 뜨기, `--color`·`-Y`·`-t` 로 색·필터·시간 형식, `-V`·`-O`·`-x` 로 Details 와 Bytes 출력, 이더넷과 루프백 출력 차이 |
| [03-01 TCP 연결의 생애](./03-01.TCP%20%EC%97%B0%EA%B2%B0%EC%9D%98%20%EC%83%9D%EC%95%A0.md) | 본편 | 3장 전반 — TCP 여섯 약속, 헤더 20바이트와 필터 이름, SYN·FIN 이 번호 하나를 차지하는 식, 상태 목록과 서버 경로, 3-way handshake 시퀀스 검산, 3·4세그먼트 종료와 `CLOSE_WAIT` 시간 구간, Java 소켓 실습 |
| [03-02 TCP가 어긋날 때](./03-02.TCP%EA%B0%80%20%EC%96%B4%EA%B8%8B%EB%82%A0%20%EB%95%8C.md) | 본편 | 3장 후반 — RST 두 자리(거부·차단 구분)와 SYN 재전송 주체, `CLOSE_WAIT` 와 `close()`, `TIME_WAIT` 와 TCB, 지연 원인 가르기, Wireshark 판정 다섯 가지(재전송·빠른 재전송·중복 ACK·ZeroWindow·ZeroWindowProbe) |
| [03-03 실습 — 연결의 생애를 직접 잡기](./03-03.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20%EC%97%B0%EA%B2%B0%EC%9D%98%20%EC%83%9D%EC%95%A0%EB%A5%BC%20%EC%A7%81%EC%A0%91%20%EC%9E%A1%EA%B8%B0.md) | 실습 | 3장 실습 — 리눅스 컨테이너 둘 실측 캡처 7개, 40ms 지연 ACK 창과 3세그먼트 종료, 닫지 않는 클라이언트의 `CLOSE_WAIT` 패킷 흐름, 고아 `FIN_WAIT_2` 60초 만료와 ACK·RST 분기, `ip.id` 로 가르는 캡처 중복과 재전송 |
| [04-01 TLS 핸드셰이크 읽기](./04-01.TLS%20%ED%95%B8%EB%93%9C%EC%85%B0%EC%9D%B4%ED%81%AC%20%EC%9D%BD%EA%B8%B0.md) | 본편 | 4장 전반 — SSL/TLS 버전 연대, 메시지 열 가지와 필터 번호, Client·Server Hello 와 평문 SNI, cipher suite 이름 네 조각, 인증서와 조건부 메시지 |
| [04-02 인증서와 두 서명](./04-02.%EC%9D%B8%EC%A6%9D%EC%84%9C%EC%99%80%20%EB%91%90%20%EC%84%9C%EB%AA%85.md) | 본편 | 4장 중반 — 인증서의 CA 서명(주인 보증)과 ServerKeyExchange 의 서버 서명(소유 증명) 구분, 중간자 DH 값 바꿔치기, 인증서 발급 세 걸음과 `.crt`·`.key`·`ca.crt`, 장기 키와 세션 키 수명 |
| [04-03 열쇠와 실패](./04-03.%EC%97%B4%EC%87%A0%EC%99%80%20%EC%8B%A4%ED%8C%A8.md) | 본편 | 4장 후반 — 키 교환 방식의 역할, 디피-헬먼과 타원곡선 키 길이, 전방 비밀성, 정적 RSA 복호화와 세션 키 로그, `nmap`·`openssl` 핸드셰이크 실패 진단 |
| [04-04 실습 — TLS 핸드셰이크를 직접 잡기](./04-04.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20TLS%20%ED%95%B8%EB%93%9C%EC%85%B0%EC%9D%B4%ED%81%AC%EB%A5%BC%20%EC%A7%81%EC%A0%91%20%EC%9E%A1%EA%B8%B0.md) | 실습 | 4장 실습 — 리눅스 컨테이너 둘과 `openssl s_server` 3묶음 10단계. ClientHello 와 cipher 선택, ChangeCipherSpec 경계, SNI 분기, 정적 RSA 복호화 대 ECDHE 키 로그, Alert 40·70, TLS 1.3 키 유무 비교 |
| [04-05 암호화 시작과 Alert](./04-05.%EC%95%94%ED%98%B8%ED%99%94%20%EC%8B%9C%EC%9E%91%EA%B3%BC%20Alert.md) | 본편 | 4장 전반 후반부 (`04-01` 분리) — ChangeCipherSpec 이후 암호화 경계와 평문 잔존 필드, Finished 와 레코드 계층, Alert 번호 구간, 실패 판독 순서 |
| [04-06 TLS 1.3 에서 달라지는 것](./04-06.TLS%201.3%20%EC%97%90%EC%84%9C%20%EB%8B%AC%EB%9D%BC%EC%A7%80%EB%8A%94%20%EA%B2%83.md) | 심화 | 4장 심화 (`04-01` 분리) — TLS 1.2 와 1.3 비교, 키 없이 보이는 필드와 가려지는 필드 실측, 암호화 경계, 외부 인터랙티브 시나리오 대조 |
| [05-01 주소를 받아 오는 프로토콜](./05-01.%EC%A3%BC%EC%86%8C%EB%A5%BC%20%EB%B0%9B%EC%95%84%20%EC%98%A4%EB%8A%94%20%ED%94%84%EB%A1%9C%ED%86%A0%EC%BD%9C.md) | 본편 | 5장 전반 — DHCPv6 메시지 열셋과 SARR 네 걸음, rapid commit, DHCPv4 DORA, BOOTP 와 DHCP 의 관계 (실습은 05-03) |
| [05-02 이름과 요청](./05-02.%EC%9D%B4%EB%A6%84%EA%B3%BC%20%EC%9A%94%EC%B2%AD.md) | 본편 | 5장 후반 — DNS 세 구성요소와 리소스 레코드, 질의 타입별 `dig`·`nslookup`, HTTP 응답 시간(`http.time`) 찾기, 메서드와 상태 코드 필터 |
| [05-03 실습 — 주소를 직접 잡기](./05-03.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20%EC%A3%BC%EC%86%8C%EB%A5%BC%20%EC%A7%81%EC%A0%91%20%EC%9E%A1%EA%B8%B0.md) | 실습 | 5장 실습 전반 — 리눅스 컨테이너 일곱과 `dnsmasq` 묶음 A·B 10단계 실측. OFFER 의 MAC 전달, 브로드캐스트 관찰, 갱신·rapid commit, 복수 서버 선택(옵션 54), NAK·풀 소진, ICMP·ARP 확인과 DECLINE, 릴레이 `giaddr` |
| [05-04 실습 — 이름과 요청을 직접 잡기](./05-04.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20%EC%9D%B4%EB%A6%84%EA%B3%BC%20%EC%9A%94%EC%B2%AD%EC%9D%84%20%EC%A7%81%EC%A0%91%20%EC%9E%A1%EA%B8%B0.md) | 실습 | 5장 실습 후반 — 같은 랩의 묶음 C 8단계 실측. NXDOMAIN 대 RST, CNAME 추적, TC 비트와 EDNS(0), `http.time` 과 재조립 끝점, CONNECT 터널 안 평문 ClientHello, DoT·mDNS(원서 밖 확장) |
| [06-01 무선에서 잡기](./06-01.%EB%AC%B4%EC%84%A0%EC%97%90%EC%84%9C%20%EC%9E%A1%EA%B8%B0.md) | 본편 | 6장 전체 — monitor 모드가 더 보는 범위, 802.11 프레임 네 종류와 서브타입, STA 인증·결합 절차, EAPOL, 802.11 프로토콜 스택 |
| [07-01 서비스를 무너뜨리는 공격](./07-01.%EC%84%9C%EB%B9%84%EC%8A%A4%EB%A5%BC%20%EB%AC%B4%EB%84%88%EB%9C%A8%EB%A6%AC%EB%8A%94%20%EA%B3%B5%EA%B2%A9.md) | 본편 | 7장 전반 — DoS 네 갈래, SYN 홍수의 I/O Graphs 판정과 ACK 절반의 이유, ICMP 홍수와 Conversations 총량 읽기, SSL 홍수, 완화 계층 구분, DrDoS 반사·증폭 |
| [07-02 훔쳐보고 끼어드는 공격](./07-02.%ED%9B%94%EC%B3%90%EB%B3%B4%EA%B3%A0%20%EB%81%BC%EC%96%B4%EB%93%9C%EB%8A%94%20%EA%B3%B5%EA%B2%A9.md) | 본편 | 7장 후반 — Heartbleed 레코드 길이 판정, 스캔에서 감사와 공격이 겹치는 자리, ARP 중복 IP 와 중간자, Endpoints·Protocol Hierarchy 통계 창 |

같은 폴더의 [`_mistakes.md`](./_mistakes.md) 에 문항별 오답과 재확인 초안이 있습니다. 과거 회차 학습·검증 이력은 [`_history.md`](./_history.md) 에 보관합니다.



## 장 구성

> 1·2장에서 도구를 익히고 3장부터 TCP·TLS·응용 프로토콜·무선·보안 순으로 확장하는 7개 장 구성입니다.

절 단위 PDF 45편(161쪽, 23,372단어)의 장별 목표를 각 장 도입부의 "covering the following topics" 원문에서 옮겼습니다.

| 장 | 제목 | 원문이 밝힌 토픽 | 분량 |
|----|------|-----------------|------|
| 1 | Packet Analyzers | Uses for packet analyzers · Introducing Wireshark · Other packet analyzer tools · Mobile packet capturing | 8쪽 · 1,068단어 |
| 2 | Capturing Packets | Interface lists · Start options · Capture options · Filter examples · Packet List pane · Packet Details pane · Wireshark features · tcpdump과 snoop | 34쪽 · 4,536단어 |
| 3 | Analyzing the TCP Network | Recapping TCP · connection establishment and clearing · troubleshooting · latency issues · Wireshark TCP sequence analysis | 33쪽 · 4,894단어 |
| 4 | Analyzing SSL/TLS | SSL/TLS 소개 · Handshake Protocol · 통신 복호화 · handshake 실패 디버깅 | 27쪽 · 3,533단어 |
| 5 | Analyzing Application Layer Protocols | DHCPv6 · DHCPv4 · DNS · HTTP | 26쪽 · 3,959단어 |
| 6 | WLAN Capturing | 802.11 캡처 설정과 monitor 모드 · tcpdump 802.11 · 디스플레이 필터 · L2 프레임 종류 · 인증 과정 · 802.1X EAPOL · 프로토콜 스택 | 16쪽 · 2,318단어 |
| 7 | Security Analysis | Heartbleed · DoS SYN flood · DoS ICMP flood · 스캐닝 · ARP 중복 IP 탐지(MITM) · DrDoS · BitTorrent · endpoints와 protocol hierarchy | 17쪽 · 3,064단어 |



## 판본 주의 (1.12.6)

> 원서 화면은 Wireshark 1.12.6(2015년판)이고 이 폴더의 노트는 2026-09-05 조회 당시 안정판이던 4.6 기준으로 조작과 필터를 대조했습니다.

원서 스크린샷은 모두 **Wireshark 1.12.6** 기준입니다. 노트를 작성한 2026-09-05 당시 안정판은 **4.6** 계열(실측 `4.6.8`)이었습니다. 2026-12 기준 현행 안정판은 **5.0.1** 이며 4.6 계열은 `4.6.11` Old Stable 로 유지됩니다.

### 1.12.6 과 4.6 사이 핵심 변경

이 폴더의 노트에서 확인한 주요 판본 차이입니다(전수 목록은 아닙니다).

- `ssl` → `tls` 필터 개명: 3.0 에서 SSL 해석기가 TLS 로 개명됐습니다([02-02](./02-02.%EC%9E%A1%EC%9D%80%20%ED%8C%A8%ED%82%B7%EC%9D%84%20%EC%9D%BD%EB%8A%94%20%EB%B2%95.md)·[07-02](./07-02.%ED%9B%94%EC%B3%90%EB%B3%B4%EA%B3%A0%20%EB%81%BC%EC%96%B4%EB%93%9C%EB%8A%94%20%EA%B3%B5%EA%B2%A9.md)).[^ssl-tls]
- `bootp` → `dhcp` 필터 개명: 3.0 에서 BOOTP 해석기가 DHCP 로 바뀌었습니다. 옛 `bootp.dhcp` 는 호환에서 빠졌습니다([05-01](./05-01.%EC%A3%BC%EC%86%8C%EB%A5%BC%20%EB%B0%9B%EC%95%84%20%EC%98%A4%EB%8A%94%20%ED%94%84%EB%A1%9C%ED%86%A0%EC%BD%9C.md)).[^bootp-dhcp]
- `wlan_mgt` 접두사 제외: 원문은 802.11 관리 프레임 필터로 `wlan_mgt` 를 씁니다. 현행 레퍼런스에서는 802.11 필드가 `wlan.` 아래로 모여 `wlan_mgt` 접두사가 목록에 없습니다([06-01](./06-01.%EB%AC%B4%EC%84%A0%EC%97%90%EC%84%9C%20%EC%9E%A1%EA%B8%B0.md)).
- 필터 문법 규칙: 필드 이름은 여전히 대소문자를 가립니다. 영문 연산자 대소문자 구분 해제는 공식 문서 기준 5.0 부터라 4.6 에서는 기대하지 않는 편이 안전합니다([02-02](./02-02.%EC%9E%A1%EC%9D%80%20%ED%8C%A8%ED%82%B7%EC%9D%84%20%EC%9D%BD%EB%8A%94%20%EB%B2%95.md)).
- 시작 화면과 Capture Options 개편: 1.12 의 네 경로가 환영 화면의 스파크라인 인터페이스 목록으로 합쳐졌습니다. Capture Options 도 Input·Output·Options 세 탭으로 나뉘었습니다([02-01](./02-01.%ED%8C%A8%ED%82%B7%EC%9D%84%20%EC%9E%A1%EB%8A%94%20%EB%B2%95.md)).
- 메뉴 표기 변경: 원문 단수형 `Statistics | IO graph` 가 복수형 `Statistics → I/O Graphs` 로 달라졌습니다([02-03](./02-03.%EB%B6%84%EC%84%9D%EC%9D%84%20%EB%8F%95%EB%8A%94%20%EA%B8%B0%EB%8A%A5%EB%93%A4.md)).

1.12.6 과 4.6 사이의 변경은 아니지만 원문 표기와 다른 자리도 둘 있습니다. 원문 예제는 `.pcap` 을 쓰지만 Wireshark 기본 저장 형식은 1.8.0 부터 `.pcapng` 입니다([01-02](./01-02.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20%EC%BA%A1%EC%B2%98%20%ED%99%98%EA%B2%BD%EA%B3%BC%20%EC%B2%AB%20%ED%94%84%EB%A0%88%EC%9E%84.md)).[^pcapng-180] Wireshark 판본과 별개로 Linux 인터페이스 조회 명령은 원문의 `ifconfig` 대신 현행 배포판의 `ip link` 를 씁니다([02-01](./02-01.%ED%8C%A8%ED%82%B7%EC%9D%84%20%EC%9E%A1%EB%8A%94%20%EB%B2%95.md)).

### 표기 구분과 무버전 공식 문서

기초 개념은 판본을 타지 않으므로 원문을 1차 자료로 둡니다. 저장 전 거르는 캡처 필터와 저장 후 거르는 디스플레이 필터의 역할 분담([02-01](./02-01.%ED%8C%A8%ED%82%B7%EC%9D%84%20%EC%9E%A1%EB%8A%94%20%EB%B2%95.md)·[02-02](./02-02.%EC%9E%A1%EC%9D%80%20%ED%8C%A8%ED%82%B7%EC%9D%84%20%EC%9D%BD%EB%8A%94%20%EB%B2%95.md))이 대표적입니다. NIC 가 자기 주소 밖의 프레임까지 받아들이는 promiscuous 모드([01-01](./01-01.%ED%8C%A8%ED%82%B7%20%EB%B6%84%EC%84%9D%EA%B8%B0%EC%99%80%20Wireshark.md))와 네 창의 바이트 분할도 같습니다.

메뉴 경로와 필터가 판본에 따라 바뀐 자리는 본문을 4.6 기준으로 적고 원문 표기만 한 구절로 남깁니다. 원문 자체의 사실 오류와 보충 해석은 판본 차이와 구분해 적으며 표기 방식은 편마다 다릅니다. 본문에 그대로 녹인 자리 외에 아래 인용 블록을 함께 씁니다.

- `노트의 읽기`: `03-01`·`03-02`·`05-01`·`05-02`·`06-01`·`07-01`·`07-02` 의 보충 해석과 정정
- `원서와의 차이`: `04-01`·`04-03`·`04-05` 의 원서 설명과 현행 규격·환경 차이
- `원문 정오`: `05-01`·`06-01`·`07-01`·`07-02` 의 원문 수치·명령·필터 오류 정정

공식 문서 주소(`wsug_html_chunked/` 와 `dfref/`)에는 판본 번호가 들어 있지 않습니다. 2026-12-25 확인 기준 `dfref/` 는 안정판 5.0.1 을, `wsug_html_chunked/` 는 개발판 5.1.0 을 표시합니다. 4.6 기준 서술과 다르면 릴리스 노트로 변경 시점을 확인합니다.



## 이 책을 여기 두는 이유

> [《Networking and Kubernetes》(N&K) 정독본](../../../08_cloud/book/networking-and-kubernetes/README.md) 과 [docs/network/](../../docs/network/README.md) 가 패킷이 지나가는 길을 맡고 이 책이 그 길 위에 계측기를 대는 쪽을 맡습니다.

`02_os` 는 커널과 그 위의 자원·네트워크 실행 환경을 모으는 카테고리입니다. `08_cloud` 의 [N&K 정독본](../../../08_cloud/book/networking-and-kubernetes/README.md) 이 리눅스 커널과 컨테이너가 패킷을 나르는 내부 경로를 설명한다면 이 책은 그 패킷을 직접 살펴보는 법을 다룹니다. 카테고리는 다르지만 같은 대상을 반대편에서 보므로 서로 링크로 연결했습니다.

같은 카테고리의 [docs/network/](../../docs/network/README.md) 는 프로토콜 동작과 운영 진단 기준을 정리합니다. 패킷 분석기는 애플리케이션 소켓 아래와 네트워크 드라이버 사이에서 커널의 캡처 통로로 프레임 사본을 받습니다([01-01](./01-01.%ED%8C%A8%ED%82%B7%20%EB%B6%84%EC%84%9D%EA%B8%B0%EC%99%80%20Wireshark.md)). 이 통로는 Linux 에서 패킷 소켓이고 macOS·BSD 에서 `/dev/bpf*` 장치입니다. 동작 위치 자체가 OS 계층이라 `02_os` 에 뒀습니다.

[06_observability](../../../06_observability/README.md) 와는 관찰 층이 다릅니다. 그쪽은 애플리케이션과 인프라가 스스로 내보내는 메트릭·로그·트레이스를 모읍니다. 이 책은 아무도 로그로 남기지 않는 패킷을 선에서 직접 뜨므로 두 방식은 서로 보완합니다.



## 출처·톤 메모

> 이 폴더의 문서를 고칠 때 지키는 네 가지 기준이며 원문이 1차 자료라는 원칙이 중심입니다.

원서 대조와 외부 보강의 경계는 아래 네 가지로 유지합니다.

- **원문 1차 자료 원칙**: 사실·수치·필터 문자열·명령은 절 PDF 텍스트(`pdftotext`)와 페이지 이미지(`pdftoppm`)에서만 가져옵니다.
- **이미지 기반 표와 그림 판독**: 텍스트 추출 시 표 열 순서가 섞이고 본문이 스크린샷에만 의존하는 자리가 많아 300dpi 페이지 이미지로 직접 판독했습니다.
- **누락 그림 처리**: 1장의 지연 로딩 미렌더 그림은 없는 상태로 두고 도식을 임의로 지어내지 않았습니다.
- **외부 1차 보강과 정오 구분**: 4.6 대조 보강은 Wireshark 공식 문서·릴리스 노트·man page 로만 확인해 각주를 달고 원문에 없는 보충 해석은 "노트의 읽기"로 구분합니다.



## 작성자 학습 기록

> 이 절은 노트 작성자의 개인 복습 기록이므로 정독 노트만 찾는 독자는 건너뛰어도 됩니다. 7개 장 23편 집필은 끝났고 2026-09-26 기준 5장 이해 점검에서 막혀 선행 개념을 보완하는 단계입니다.

| 항목 | 2026-09-26 기준 작성자 기록 |
|------|-----------------------------|
| 작성자 이해도 단계 | 입문 — 책 난이도가 아니라 작성자의 회상 평가 단계(5장 점검 6문항 중 통과 0·부분 통과 3·막힘 3으로 하향) |
| 최근 자답 검증일 | 2026-09-26 — 노트를 보지 않고 스스로 답하는 점검 기준(3장 통과 · 4장 부분 통과 2·막힘 1 · 5장 미통과 · 1·2·6·7장 미실시) |
| 막힌 항목 수 | 6건 (5장 점검 기준 막힘 3 + 부분 통과 3) |
| 다음 학습 목표 | 선행 개념 표적 보완(ARP 전제·`giaddr` 인과·DHCP 확인 주체·`http.time` 끝점) 후 5장 재확인 |
| 오답·이력 링크 | 문항별 오답과 재확인 초안은 [`_mistakes.md`](./_mistakes.md), 과거 회차 학습·검증 이력과 미해소 백로그는 [`_history.md`](./_history.md) |

[^ssl-tls]: Wireshark 3.0.0 릴리스 노트 — "The SSL dissector has been renamed to TLS. As with BOOTP the old "ssl.\*" display filter fields are supported but may be removed in a future release." <https://www.wireshark.org/docs/relnotes/wireshark-3.0.0.html>
[^bootp-dhcp]: Wireshark 3.0.0 릴리스 노트 — "The BOOTP dissector has been renamed to DHCP. With the exception of "bootp.dhcp", the old "bootp.\*" display filter fields are still supported but may be removed in a future release." <https://www.wireshark.org/docs/relnotes/wireshark-3.0.0.html>
[^pcapng-180]: Wireshark 1.8.0 릴리스 노트 — "Wireshark and associated utilities now save files using the pcap-ng file format by default." <https://www.wireshark.org/docs/relnotes/wireshark-1.8.0.html>
