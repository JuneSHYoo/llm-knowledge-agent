# 온톨로지 스키마

## 목적

이 문서는 `data/raw/sources.json`의 초기 지식 소스 데이터를 그래프 구조로 표현하기 위한 최소 온톨로지를 정의합니다.

현재 단계의 목표는 구현이 아니라, 소스 문서와 개념 관계를 일관된 방식으로 설명하는 것입니다.

## 설계 범위

- 작은 샘플 데이터셋에 맞춘 단순한 스키마를 사용합니다.
- 모든 원천 자료는 `KnowledgeSource`로 표현합니다.
- `Paper`, `Blog`, `YouTube`, `Documentation`은 `KnowledgeSource`의 세부 유형입니다.
- `Concept`, `Topic`, `Tool`, `Method`는 검색과 관계 탐색을 위한 지식 노드입니다.

## 엔터티 타입

### KnowledgeSource

- 목적: 논문, 블로그, 영상, 문서 등 모든 지식 원천의 공통 상위 엔터티입니다.
- 주요 속성: `source_id`, `source_type`, `title`, `url`, `summary`
- 예시: `src-paper-rag-2020`

### Paper

- 목적: 연구 논문 또는 아카이브 논문을 표현합니다.
- 주요 속성: `source_id`, `title`, `url`, `summary`
- 예시: `Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks`

### Blog

- 목적: 기업, 연구자, 기술 커뮤니티가 작성한 설명형 글을 표현합니다.
- 주요 속성: `source_id`, `title`, `url`, `summary`
- 예시: `GraphRAG with MongoDB Atlas: Integrating Knowledge Graphs with LLMs`

### YouTube

- 목적: LLM 관련 개념을 설명하는 영상 자료를 표현합니다.
- 주요 속성: `source_id`, `title`, `url`, `summary`
- 예시: `RAG Explained: How Retrieval Augmented Generation Actually Works`

### Documentation

- 목적: 공식 문서나 기술 가이드를 표현합니다.
- 주요 속성: `source_id`, `title`, `url`, `summary`
- 예시: `Microsoft GraphRAG Documentation`

### Concept

- 목적: 문서에서 다루는 핵심 개념을 표현합니다.
- 주요 속성: `name`, `description`
- 예시: `RAG`, `GraphRAG`, `Embedding`, `Vector Search`, `Knowledge Graph`

### Topic

- 목적: 여러 개념과 지식 소스를 묶는 상위 주제를 표현합니다.
- 주요 속성: `name`, `description`
- 예시: `Graph-based Retrieval`, `LLM Application Architecture`

### Tool

- 목적: 개념이나 방법을 구현하거나 설명하는 데 사용되는 도구와 프레임워크를 표현합니다.
- 주요 속성: `name`, `description`, `url`
- 예시: `Microsoft GraphRAG`, `LangChain`, `MongoDB Atlas`

### Method

- 목적: 문제 해결 방식, 알고리즘, 처리 절차를 표현합니다.
- 주요 속성: `name`, `description`
- 예시: `Retrieval-Augmented Generation`, `Entity Extraction`, `Community Detection`, `Chunking`

## 관계 타입

### HAS_CONCEPT

- 소스 엔터티: `KnowledgeSource`
- 대상 엔터티: `Concept`
- 의미: 지식 소스가 특정 개념을 다룹니다.
- 예시: `src-paper-rag-2020` `HAS_CONCEPT` `RAG`

### BELONGS_TO_TOPIC

- 소스 엔터티: `KnowledgeSource` 또는 `Concept`
- 대상 엔터티: `Topic`
- 의미: 지식 소스나 개념이 더 큰 주제 영역에 속합니다.
- 예시: `GraphRAG` `BELONGS_TO_TOPIC` `Graph-based Retrieval`

### USES_TOOL

- 소스 엔터티: `KnowledgeSource`, `Method`, 또는 `Concept`
- 대상 엔터티: `Tool`
- 의미: 지식 소스, 방법, 개념이 특정 도구나 프레임워크와 연결됩니다.
- 예시: `src-doc-langchain-agents` `USES_TOOL` `LangChain`

### EXPLAINS_METHOD

- 소스 엔터티: `KnowledgeSource`
- 대상 엔터티: `Method`
- 의미: 지식 소스가 특정 방법이나 절차를 설명합니다.
- 예시: `src-youtube-rag-explained` `EXPLAINS_METHOD` `Chunking`

### RELATED_TO

- 소스 엔터티: `Concept`, `Topic`, `Tool`, 또는 `Method`
- 대상 엔터티: `Concept`, `Topic`, `Tool`, 또는 `Method`
- 의미: 두 지식 노드가 일반적인 관련성을 가집니다.
- 예시: `RAG` `RELATED_TO` `Vector Search`

### PREREQUISITE_OF

- 소스 엔터티: `Concept` 또는 `Method`
- 대상 엔터티: `Concept` 또는 `Method`
- 의미: 한 개념이나 방법이 다른 개념이나 방법을 이해하기 위한 선행 지식입니다.
- 예시: `Embedding` `PREREQUISITE_OF` `Vector Search`

## 초기 매핑 규칙

- `sources.json`의 각 항목은 하나의 `KnowledgeSource` 노드로 생성할 수 있습니다.
- `source_type` 값에 따라 `Paper`, `Blog`, `YouTube`, `Documentation` 중 하나의 세부 유형을 함께 부여합니다.
- `concepts` 배열의 각 값은 `Concept` 노드 후보입니다.
- 지식 소스와 각 개념은 `HAS_CONCEPT` 관계로 연결합니다.
- `Tool`, `Method`, `Topic`은 이후 수동 검토나 추출 규칙을 통해 점진적으로 추가합니다.

## 현재 샘플에 적합한 예시 그래프

```text
(Paper:KnowledgeSource {source_id: "src-paper-rag-2020"})
  -[:HAS_CONCEPT]-> (Concept {name: "RAG"})
  -[:HAS_CONCEPT]-> (Concept {name: "Embedding"})
  -[:HAS_CONCEPT]-> (Concept {name: "Vector Search"})

(Concept {name: "Embedding"})
  -[:PREREQUISITE_OF]-> (Concept {name: "Vector Search"})

(Concept {name: "GraphRAG"})
  -[:BELONGS_TO_TOPIC]-> (Topic {name: "Graph-based Retrieval"})
  -[:RELATED_TO]-> (Concept {name: "Knowledge Graph"})
```

## 제약 사항

- 현재 문서는 구현 세부사항이나 그래프 데이터베이스 제품을 고정하지 않습니다.
- 관계의 방향은 질의와 설명이 쉬운 방향으로 우선 정의합니다.
- 자동 추출보다 사람이 검토 가능한 단순 구조를 우선합니다.
