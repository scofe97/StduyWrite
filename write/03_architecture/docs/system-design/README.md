---
title: "시스템 설계 패턴과 파이프라인"
tags: [moc, architecture, system-design, image-pipeline, object-storage, cdn]
status: draft
related:
  - ../../README.md
  - ../../architecture-keywords.md
  - ../tradeoff/README.md
  - ../../book/system-design/README.md
  - ../../book/bytebytego-system-design/README.md
updated: "2026-12-25"
---

# 시스템 설계 패턴

---

> 대규모 백엔드 시스템에서 반복되는 핵심 파이프라인과 운영 설계 패턴을 1차 공식 문서 근거와 함께 정리합니다. 단행본 장별 정독과 강의 지도는 인접 폴더에 위임합니다.

## 번호별 주제

> 01장 묶음에서 미디어 업로드·가공·안전 격리·서빙 파이프라인 설계를 다룹니다.

- 01 미디어·데이터 파이프라인 (1편) — [이미지 업로드·변환·서빙 파이프라인 설계](./01-01.이미지%20업로드·변환·서빙%20파이프라인%20설계.md): 5단계 병목 진화, Presigned POST 정책과 S3 이벤트 연동, 사전 변환 대 엣지 온더플라이, 격리 보안 검증, 메타데이터 상태 머신과 DLQ



## 관련 문서

- [03_architecture MOC](../../README.md) — 아키텍처 카테고리 전체 지도와 하위 폴더 안내
- [아키텍처 개발 키워드](../../architecture-keywords.md) — 5~6단계 시스템 설계 핵심 부품과 사례 키워드 표
- [가상 면접 시스템 설계](../../book/system-design/README.md) — YouTube 트랜스코딩·알림 시스템 등 장별 정독 노트
- [ByteByteGo 시스템 설계](../../book/bytebytego-system-design/README.md) — 객체 저장소·이레이저 코딩·CDN 기초 정독 노트
- [아키텍처 트레이드오프](../tradeoff/README.md) — 4축 인프라 의사결정과 ADR 기록 절차
