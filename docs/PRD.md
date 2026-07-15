# PRD — dummy-data-generator (Dummy 데이터 생성 Tool)

상위 컨텍스트: [../../../docs/PRD.md](../../../docs/PRD.md)

## 목적

테스트를 위한 Dummy Sample/Order 데이터를 생성하여 `data-persistence`가 사용하는 저장소(JSON 파일)에 추가하는 독립 도구.

## 데이터 소스 연동

`data-persistence`의 Repository(또는 동일 JSON 파일 규칙)를 통해 데이터를 기록한다. 새 파일을 별도로 만들지 않고 실제 시스템이 읽는 저장소에 직접 추가한다.

## 생성 규칙

필드 목록·타입·필수 여부는 **[../../../docs/SCHEMA.md](../../../docs/SCHEMA.md)** 를 따른다. 아래는 각 필드에 대해 이 도구가 생성하는 값의 범위/규칙이다 (스키마 자체가 아니라 값 생성 정책).

### Dummy Sample
- 개수: 실행 인자 또는 프롬프트로 지정 (기본값 예: 10개)
- `id`: 기존 데이터와 충돌하지 않는 순번 기반 ID (`S-XXX`)
- `name`: 반도체 시료명 후보 목록에서 랜덤 선택 또는 조합 생성
- `avgProductionTime`: 현실적 범위 내 랜덤값 (예: 0.2 ~ 1.0 min/ea)
- `yield`: 0.7 ~ 0.99 사이 랜덤값
- `stock`: 0 ~ 1000 사이 랜덤값 (재고 0인 "고갈" 케이스도 일부 포함되도록 분포 구성)

### Dummy Order
- 개수: 실행 인자 또는 프롬프트로 지정
- `orderId`: 주문번호 형식(`ORD-YYYYMMDD-NNNN`) 규칙에 맞는 고유값
- `sampleId`: 기존에 등록된 Sample 중 랜덤 선택 (Sample이 먼저 존재해야 함)
- `customerName`: 가상 고객사명 후보 목록에서 랜덤 선택
- `quantity`: 1 ~ 500 사이 랜덤값
- `status`: 상태 분포를 다양화하여 생성 — 최소한 `RESERVED`, `CONFIRMED`, `PRODUCING`, `RELEASE`, `REJECTED` 각 상태가 한 번 이상 나오도록 구성 (모니터링/승인/출고 화면 테스트를 위해 필요)
- `createdAt`: 현재 시각 또는 과거 임의 시각

## 실행 형태

독립 실행 가능한 콘솔 스크립트/앱(별도 entry point). 실행할 때마다 지정된 개수만큼 데이터를 저장소에 append한다(기존 데이터 덮어쓰지 않음).

## 완료 기준

- 실행 후 `data-persistence` 저장소에 유효한 스키마의 Sample/Order 레코드가 추가된다.
- 생성된 Order의 `sampleId`는 항상 존재하는 Sample을 참조한다 (참조 무결성 보장).
- 생성된 데이터로 메인 시스템의 승인/거절, 모니터링, 생산라인, 출고 화면을 모두 시나리오 테스트할 수 있다 (상태 다양성 확보).
