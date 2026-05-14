# llm-knowledge-agent

LLM 관련 논문, 기술 문서, 개념 간 관계를 온톨로지와 그래프 기반 검색으로 탐색하는 AI Agent 프로젝트입니다.

## 목적

- LLM 연구 문헌과 기술 문서를 체계적으로 수집하고 구조화합니다.
- 개념, 방법론, 모델, 벤치마크, 논문 사이의 관계를 그래프로 표현합니다.
- 사용자가 질문을 던지면 관련 근거와 연결 관계를 함께 탐색할 수 있는 GraphRAG 기반 에이전트를 구축합니다.

## 현재 단계

초기 저장소 구조, 설계 문서, 샘플 데이터, 최소 그래프 변환 스크립트를 준비한 단계입니다.

현재 변환 범위는 `KnowledgeSource`, `Concept`, `Topic`, `Tool`, `Method` 노드와 기본 source 관계 생성입니다.

## 저장소 구조

```text
docs/
  product-specs/
  design-docs/
  quality/
  exec-plans/
    active/
    completed/
data/
  raw/
  processed/
src/
tests/
```

## MVP 범위

- LLM 관련 문서 메타데이터와 핵심 개념을 정의합니다.
- 온톨로지 초안과 그래프 스키마를 설계합니다.
- 소규모 문서 집합을 대상으로 개념 관계를 추출하고 검증합니다.
- GraphRAG 질의 흐름을 설계하고, 이후 단계에서 구현합니다.

## 주요 문서

- `AGENTS.md`: 에이전트와 기여자의 작업 규칙
- `docs/product-specs/project-overview.md`: 제품 목적과 MVP 범위
- `docs/design-docs/architecture-rules.md`: 아키텍처 원칙
- `docs/design-docs/ontology-schema.md`: 초기 온톨로지 스키마
- `docs/design-docs/graph-data-format.md`: 그래프 처리 데이터 포맷
- `docs/design-docs/graph-transformation-pipeline.md`: 그래프 변환 파이프라인 설계
- `docs/quality/acceptance-criteria.md`: 인수 기준

## 변환 스크립트 실행

원천 데이터 `data/raw/sources.json`을 읽어 생성 결과를 `data/processed/generated_nodes.json`와 `data/processed/generated_edges.json`에 씁니다.

```bash
python3 -m src.main
```

기존 수동 샘플 파일인 `data/processed/nodes.json`와 `data/processed/edges.json`는 덮어쓰지 않습니다.

## 개발 의존성 설치

테스트 실행을 위해 개발 의존성을 설치합니다.

```bash
python3 -m pip install -r requirements-dev.txt
```

## 애플리케이션 의존성 설치

임시 FastAPI 검색 MVP를 실행하기 위해 애플리케이션 의존성을 설치합니다.

```bash
python3 -m pip install -r requirements.txt
```

## API 서버 실행

생성된 그래프 데이터 `data/processed/generated_nodes.json`와 `data/processed/generated_edges.json`를 읽어 간단한 검색 API를 실행합니다.

```bash
python3 -m uvicorn src.api.app:app --reload
```

브라우저에서 다음 주소를 엽니다.

```text
http://127.0.0.1:8000
```

## 임시 그래프 브라우저

서버 실행 후 `http://127.0.0.1:8000`에서 임시 그래프 브라우저를 열 수 있습니다.

- 왼쪽에서 concept 목록을 확인합니다.
- 검색 입력으로 concept를 필터링합니다.
- 중앙 그래프 캔버스에서 concept/source 노드와 `HAS_CONCEPT` 엣지를 확인합니다.
- concept 또는 source 노드를 클릭하면 연결된 노드와 지원 엣지를 확인합니다.
- 오른쪽에서 전체 source 목록을 확인합니다.

시각화는 임시 UI이며 `vis-network`를 CDN으로 불러옵니다. Neo4j, 임베딩, LLM 호출은 사용하지 않습니다.

## 예시 API 엔드포인트

```text
GET  /health
GET  /graph/summary
GET  /graph/visualization
GET  /graph/concepts
GET  /graph/concepts/concept:graphrag
GET  /graph/sources
GET  /graph/sources/source:src-doc-ms-graphrag
POST /ask
```

## 테스트 실행

```bash
python3 -m pytest
```

## 다음 단계

생성된 그래프 데이터를 조회하는 최소 API와 임시 UI를 붙여 그래프 탐색 MVP를 검증합니다.
