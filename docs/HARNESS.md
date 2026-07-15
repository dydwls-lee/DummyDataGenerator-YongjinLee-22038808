# HARNESS — dummy-data-generator

이 저장소는 통합 저장소(`SampleOrderSystem-YongjinLee-22038808`)의 에이전틱 개발 오케스트레이션 중 `implementer`/`test-reviewer` 두 에이전트가 담당하는 모듈이다. 전체 파이프라인과 다른 에이전트(`main`, `docs-checker`, `integration-builder`, `compliance-reviewer`, `scenario-tester`)의 역할은 통합 저장소의 `docs/HARNESS.md`를 따른다.

## implementer (dummy-data-generator)

- 요구사항 원천: [PRD.md](PRD.md), 공유 스키마 `docs/SCHEMA.md`(통합 저장소 루트)
- `data-persistence`가 사용하는 저장소(Repository 또는 JSON 파일 규칙)에 직접 데이터를 추가 — 별도 파일을 새로 만들지 않는다
- 생성되는 Order의 `sampleId`는 항상 존재하는 Sample을 참조해야 한다 (참조 무결성)
- `test-driven-development` 스킬에 따라 RED → GREEN → REFACTOR로 구현
- 커밋은 `[ACTION]` 접두사만 사용

## test-reviewer (dummy-data-generator)

- [PRD.md](PRD.md)의 "완료 기준"과 실제 구현/테스트를 대조
- 확인 항목: 생성된 레코드의 스키마 유효성, 참조 무결성(`sampleId` 존재 여부), 주문 상태 분포 다양성(`RESERVED`/`REJECTED`/`PRODUCING`/`CONFIRMED`/`RELEASE` 각 1개 이상)
- 미충족 시 구체적 사유와 함께 `implementer`에 반려, 통과 시 통합 저장소 `main`에 "통합 준비 완료" 보고
