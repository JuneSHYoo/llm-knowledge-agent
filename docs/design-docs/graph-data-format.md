# 그래프 데이터 포맷

## 문서 목적

이 문서는 `data/raw/sources.json`의 원천 지식 소스 데이터를 그래프 처리에 적합한 `nodes.json`과 `edges.json`으로 변환하는 규칙을 정의합니다.

현재 단계에서는 구현 코드를 작성하지 않고, 이후 변환 스크립트와 GraphRAG 인덱싱 작업이 따를 데이터 계약만 정합니다.

## 처리 데이터 파일

- `data/processed/nodes.json`: 그래프 노드 목록
- `data/processed/edges.json`: 그래프 엣지 목록

두 파일은 JSON 배열 형식으로 저장합니다.

## nodes.json 스키마

```json
{
  "id": "source:src-paper-rag-2020",
  "type": "KnowledgeSource",
  "name": "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks",
  "source_type": "paper",
  "url": "https://arxiv.org/abs/2005.11401",
  "summary": "RAG의 대표적인 초기 논문으로, 생성 모델이 외부 지식 인덱스를 검색해 답변 품질과 근거성을 높이는 접근을 설명한다.",
  "properties": {}
}
```

### 필드 설명

- `id`: 그래프 전체에서 고유한 노드 ID입니다.
- `type`: 온톨로지 엔터티 타입입니다.
- `name`: 사람이 읽을 수 있는 노드 이름입니다.
- `source_type`: 원천 자료 유형입니다. 지식 소스가 아닌 노드는 `null`을 사용합니다.
- `url`: 원천 URL입니다. URL이 없는 노드는 `null`을 사용합니다.
- `summary`: 노드 설명 또는 요약입니다. 값이 없으면 빈 문자열을 사용합니다.
- `properties`: 추가 메타데이터를 담는 객체입니다.

## edges.json 스키마

```json
{
  "id": "source:src-paper-rag-2020:HAS_CONCEPT:concept:rag",
  "source": "source:src-paper-rag-2020",
  "target": "concept:rag",
  "type": "HAS_CONCEPT",
  "properties": {}
}
```

### 필드 설명

- `id`: 그래프 전체에서 고유한 엣지 ID입니다.
- `source`: 시작 노드 ID입니다.
- `target`: 도착 노드 ID입니다.
- `type`: 온톨로지 관계 타입입니다.
- `properties`: 관계의 근거, 신뢰도, 추출 방식 등 추가 정보를 담는 객체입니다.

## 노드 ID 규칙

노드 ID는 소문자와 하이픈을 사용하는 정규화 이름을 기본으로 합니다.

- 지식 소스: `source:{source_id}`
- 개념: `concept:{normalized_concept_name}`
- 주제: `topic:{normalized_topic_name}`
- 도구: `tool:{normalized_tool_name}`
- 방법: `method:{normalized_method_name}`

### 정규화 규칙

- 앞뒤 공백을 제거합니다.
- 영문자는 소문자로 변환합니다.
- 공백과 밑줄은 하이픈으로 변환합니다.
- 연속된 하이픈은 하나로 줄입니다.
- 예시: `Vector Search` -> `vector-search`
- 예시: `Knowledge Graph` -> `knowledge-graph`

## 엣지 ID 규칙

엣지 ID는 다음 형식을 사용합니다.

```text
{source_node_id}:{relationship_type}:{target_node_id}
```

예시:

```text
source:src-paper-rag-2020:HAS_CONCEPT:concept:rag
```

같은 소스, 관계, 대상 조합은 하나의 엣지만 가져야 합니다.

## 변환 규칙

### 지식 소스 노드

- `data/raw/sources.json`의 각 항목은 하나의 `KnowledgeSource` 노드가 됩니다.
- 노드 ID는 `source:{source_id}` 형식입니다.
- `name`은 `title` 값을 사용합니다.
- `source_type`, `url`, `summary`는 원천 값을 그대로 사용합니다.
- 세부 유형인 `paper`, `blog`, `youtube`, `documentation`은 `source_type`에 보관합니다.

### Concept 노드

- 각 항목의 `concepts` 배열 값은 `Concept` 노드가 됩니다.
- 노드 ID는 `concept:{normalized_concept_name}` 형식입니다.
- 같은 개념이 여러 소스에 등장하면 하나의 노드로 병합합니다.
- 지식 소스와 개념은 `HAS_CONCEPT` 엣지로 연결합니다.

### Topic 노드

- 원천 데이터에 `topics` 배열이 있는 경우 각 값은 `Topic` 노드가 됩니다.
- 노드 ID는 `topic:{normalized_topic_name}` 형식입니다.
- 지식 소스와 주제는 `BELONGS_TO_TOPIC` 엣지로 연결합니다.
- 현재 샘플 데이터에는 `topics` 필드가 없으므로 생성하지 않습니다.

### Tool 노드

- 원천 데이터에 `tools` 배열이 있는 경우 각 값은 `Tool` 노드가 됩니다.
- 노드 ID는 `tool:{normalized_tool_name}` 형식입니다.
- 지식 소스와 도구는 `USES_TOOL` 엣지로 연결합니다.
- 현재 샘플 데이터에는 `tools` 필드가 없으므로 생성하지 않습니다.

### Method 노드

- 원천 데이터에 `methods` 배열이 있는 경우 각 값은 `Method` 노드가 됩니다.
- 노드 ID는 `method:{normalized_method_name}` 형식입니다.
- 지식 소스와 방법은 `EXPLAINS_METHOD` 엣지로 연결합니다.
- 현재 샘플 데이터에는 `methods` 필드가 없으므로 생성하지 않습니다.

## 관계 변환 요약

| 원천 필드 | 생성 노드 타입 | 생성 관계 |
| --- | --- | --- |
| `concepts` | `Concept` | `HAS_CONCEPT` |
| `topics` | `Topic` | `BELONGS_TO_TOPIC` |
| `tools` | `Tool` | `USES_TOOL` |
| `methods` | `Method` | `EXPLAINS_METHOD` |

## nodes.json 예시

```json
[
  {
    "id": "source:src-paper-rag-2020",
    "type": "KnowledgeSource",
    "name": "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks",
    "source_type": "paper",
    "url": "https://arxiv.org/abs/2005.11401",
    "summary": "RAG의 대표적인 초기 논문으로, 생성 모델이 외부 지식 인덱스를 검색해 답변 품질과 근거성을 높이는 접근을 설명한다.",
    "properties": {
      "source_id": "src-paper-rag-2020"
    }
  },
  {
    "id": "concept:rag",
    "type": "Concept",
    "name": "RAG",
    "source_type": null,
    "url": null,
    "summary": "",
    "properties": {}
  },
  {
    "id": "concept:vector-search",
    "type": "Concept",
    "name": "Vector Search",
    "source_type": null,
    "url": null,
    "summary": "",
    "properties": {}
  }
]
```

## edges.json 예시

```json
[
  {
    "id": "source:src-paper-rag-2020:HAS_CONCEPT:concept:rag",
    "source": "source:src-paper-rag-2020",
    "target": "concept:rag",
    "type": "HAS_CONCEPT",
    "properties": {
      "origin": "data/raw/sources.json"
    }
  },
  {
    "id": "source:src-paper-rag-2020:HAS_CONCEPT:concept:vector-search",
    "source": "source:src-paper-rag-2020",
    "target": "concept:vector-search",
    "type": "HAS_CONCEPT",
    "properties": {
      "origin": "data/raw/sources.json"
    }
  }
]
```

## 검증 기준

- 모든 엣지의 `source`와 `target`은 `nodes.json`에 존재해야 합니다.
- 모든 노드 ID와 엣지 ID는 중복되지 않아야 합니다.
- `KnowledgeSource` 노드는 원천 데이터의 `source_id`를 `properties.source_id`에 보존해야 합니다.
- 현재 샘플 데이터 기준으로 최소 `KnowledgeSource` 노드와 `Concept` 노드, `HAS_CONCEPT` 엣지가 생성되어야 합니다.
