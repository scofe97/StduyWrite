---
title: 배포 경로별 설정
tags: [moc, devops, deploy, jvm-options]
status: draft
related:
  - ../../README.md
  - ../helm/README.md
  - ../jenkins/README.md
updated: 2026-12-07
---

# 배포 경로별 설정

---

> 이미 배포된 서비스의 설정을 바꿀 때 배포 경로마다 고치는 자리가 다릅니다. 이 폴더는 여러 경로(Helm·VM·Jenkins 노드·이미지)를 나란히 놓고 보는 글을 모읍니다.

## 01. JVM 옵션 주입

- 01-01. JVM 옵션을 JVM 이 어디서 읽는지(명령줄·`JDK_JAVA_OPTIONS`·`JAVA_TOOL_OPTIONS`)와 우선순위, 경로별로 넣는 자리·재시작·되돌리기, 넣은 뒤 확인법, 임시 완화 옵션을 패치 뒤에 걷는 법
