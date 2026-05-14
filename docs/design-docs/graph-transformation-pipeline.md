# 그래프 변환 파이프라인 설계

## 목적

이 문서는 `data/raw/sources.json`을 읽어 `data/processed/nodes.json`와 `data/processed/edges.json`로 변환하는 작은 파이프라인을 설계합니다.

현재 단계에서는 애플리케이션 코드를 구현하지 않고, 이후 최소 변환 스크립트가 따라야 할 흐름과 모듈 책임만 정의합니다.

## 입력과 출력

- 입력: `data/raw/sources.json`
- 출력 노드: `data/processed/nodes.json`
- 출력 엣지: `data/processed/edges.json`

현재 샘플 데이터 기준 예상 출력은 `KnowledgeSource` 노드 8개, `Concept` 노드 20개, `HAS_CONCEPT` 엣지 39개입니다.

## 변환 흐름

1. `sources.json`을 로드합니다.
2. 각 source 항목을 내부 객체로 변환합니다.
3. source 항목에서 지식 소스 엔터티를 추출합니다.
4. `concepts`, `topics`, `tools`, `methods` 배열에서 지식 노드 후보를 추출합니다.
5. 노드 ID 생성을 위해 이름을 정규화합니다.
6. 중복 노드를 제거하면서 노드 목록을 생성합니다.
7. source와 추출된 지식 노드 사이의 엣지를 생성합니다.
8. 중복 엣지를 제거합니다.
9. 노드와 엣지를 정렬 가능한 안정적 순서로 정리합니다.
10. `nodes.json`과 `edges.json`으로 직렬화합니다.

## 파이프라인 단계

### 1. Source Loading

- `data/raw/sources.json`을 JSON 배열로 읽습니다.
- 필수 필드인 `source_id`, `source_type`, `title`, `url`, `summary`를 확인합니다.
- 선택 필드인 `concepts`, `topics`, `tools`, `methods`는 없으면 빈 배열로 처리합니다.

### 2. Entity Extraction

- 각 source 항목은 하나의 `KnowledgeSource` 엔터티 후보가 됩니다.
- `concepts` 배열의 값은 `Concept` 엔터티 후보가 됩니다.
- `topics` 배열의 값은 `Topic` 엔터티 후보가 됩니다.
- `tools` 배열의 값은 `Tool` 엔터티 후보가 됩니다.
- `methods` 배열의 값은 `Method` 엔터티 후보가 됩니다.

현재 원천 데이터에는 `concepts`만 있으므로 첫 구현에서는 `KnowledgeSource`와 `Concept`만 처리해도 충분합니다.

### 3. Normalization

- 노드 ID에 들어갈 이름은 공통 정규화 함수를 사용합니다.
- 앞뒤 공백을 제거합니다.
- 영문자는 소문자로 변환합니다.
- 공백과 밑줄은 하이픈으로 변환합니다.
- 연속된 하이픈은 하나로 줄입니다.

예시:

- `Vector Search` -> `vector-search`
- `Knowledge Graph` -> `knowledge-graph`
- `Tool Use` -> `tool-use`

### 4. Node Generation

- source 항목은 `KnowledgeSource` 노드로 생성합니다.
- source 노드 ID는 `source:{source_id}`입니다.
- `name`은 `title`을 사용합니다.
- `source_type`, `url`, `summary`는 원천 값을 사용합니다.
- `properties.source_id`에 원래 `source_id`를 보존합니다.
- concept, topic, tool, method 노드는 각각의 ID 규칙을 따릅니다.

### 5. Edge Generation

- source와 concept 사이에는 `HAS_CONCEPT` 엣지를 생성합니다.
- source와 topic 사이에는 `BELONGS_TO_TOPIC` 엣지를 생성합니다.
- source와 tool 사이에는 `USES_TOOL` 엣지를 생성합니다.
- source와 method 사이에는 `EXPLAINS_METHOD` 엣지를 생성합니다.
- 엣지 `properties.origin`에는 `data/raw/sources.json`을 기록합니다.

### 6. Duplicate Handling

- 노드는 `id` 기준으로 중복을 제거합니다.
- 같은 concept, topic, tool, method 이름은 정규화 후 같은 ID를 가지면 하나의 노드로 병합합니다.
- 엣지는 `id` 기준으로 중복을 제거합니다.
- 같은 source, relationship type, target 조합은 하나의 엣지만 유지합니다.

### 7. JSON Serialization

- 노드와 엣지는 JSON 배열로 저장합니다.
- 들여쓰기는 사람이 읽기 쉬운 2칸 또는 2칸에 준하는 형식을 사용합니다.
- 출력 파일은 항상 유효한 JSON이어야 합니다.
- 생성된 엣지의 `source`와 `target`은 반드시 `nodes.json`에 존재해야 합니다.

## 계획된 src 모듈 구조

```text
src/
  ingestion/
  transformation/
  graph/
  utils/
```

## 모듈 책임

### ingestion/

- 원천 JSON 파일을 읽습니다.
- 입력 파일 존재 여부와 JSON 형식을 확인합니다.
- 원천 데이터를 내부 객체로 넘깁니다.

예상 책임:

- `sources.json` 로딩
- 필수 필드 검증
- 선택 필드 기본값 처리

### transformation/

- 원천 source 항목을 그래프 노드와 엣지 후보로 변환합니다.
- 온톨로지 매핑 규칙을 적용합니다.
- source, concept, topic, tool, method 추출 흐름을 담당합니다.

예상 책임:

- `KnowledgeSource` 노드 생성
- `Concept`, `Topic`, `Tool`, `Method` 노드 후보 생성
- 관계 후보 생성

### graph/

- 그래프 데이터 구조를 관리합니다.
- 노드와 엣지의 중복을 제거합니다.
- 최종 `nodes.json`, `edges.json` 형식을 맞춥니다.

예상 책임:

- 노드 저장소
- 엣지 저장소
- 노드 참조 무결성 검증
- 출력 순서 정리

### utils/

- 공통 유틸리티를 제공합니다.
- ID 정규화와 JSON 직렬화 같은 작은 공통 기능만 둡니다.

예상 책임:

- 이름 정규화
- 노드 ID 생성
- 엣지 ID 생성
- JSON 파일 쓰기

## ID 생성 규칙

### 노드 ID

- source: `source:{source_id}`
- concept: `concept:{normalized_concept_name}`
- topic: `topic:{normalized_topic_name}`
- tool: `tool:{normalized_tool_name}`
- method: `method:{normalized_method_name}`

### 엣지 ID

```text
{source_node_id}:{relationship_type}:{target_node_id}
```

예시:

```text
source:src-paper-rag-2020:HAS_CONCEPT:concept:rag
```

## 실행 흐름 예시

```text
data/raw/sources.json
  -> source 내부 객체 목록
  -> KnowledgeSource, Concept 후보 추출
  -> 중복 제거된 nodes 목록
  -> HAS_CONCEPT edges 목록
  -> data/processed/nodes.json
  -> data/processed/edges.json
```

예시 변환:

```text
source_id: src-paper-rag-2020
concepts: ["RAG", "Embedding", "Vector Search"]

-> source:src-paper-rag-2020
-> concept:rag
-> concept:embedding
-> concept:vector-search
-> source:src-paper-rag-2020:HAS_CONCEPT:concept:rag
```

## 첫 구현 검증 기준

- 현재 `sources.json` 기준으로 노드 28개를 생성합니다.
- 현재 `sources.json` 기준으로 엣지 39개를 생성합니다.
- 중복 concept 노드는 하나로 병합합니다.
- 모든 엣지의 `source`와 `target`은 생성된 노드에 존재해야 합니다.
- 수동 샘플인 `data/processed/nodes.json`, `data/processed/edges.json`와 구조적으로 같은 결과를 생성해야 합니다.

## 제외 범위

- 웹 크롤링
- 임베딩 생성
- 그래프 데이터베이스 적재
- LLM 호출
- 자동 개념 추출
- GraphRAG 질의 실행

## 구현 원칙

- 첫 구현은 단일 입력 파일과 두 출력 파일만 다룹니다.
- 외부 서비스나 데이터베이스에 의존하지 않습니다.
- 작은 함수 단위로 나누되, 추상화를 과하게 만들지 않습니다.
- 현재 샘플 데이터에 필요한 범위부터 구현하고, `topics`, `tools`, `methods`는 필드가 추가될 때 확장합니다.
