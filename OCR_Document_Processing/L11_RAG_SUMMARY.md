# 📝 Lab 5: RAG with Agentic Document Extraction (L11)

## 학습 목표
- RAG의 3단계: Preprocess → Retrieve → Generate
- ChromaDB 벡터 데이터베이스 설정
- Visual Grounding으로 추적 가능한 정보 검색

---

## RAG 개요

### 왜 RAG가 필요한가?
- 키워드 검색은 동의어/유사 표현에 실패
- LLM만으로는 문서 내용을 알 수 없음
- → **의미 검색** + **문서 컨텍스트 제공**

### RAG 3단계
```
┌───────────────────────────────────────────────────────────────┐
│                         RAG Pipeline                          │
├───────────────────────────────────────────────────────────────┤
│                                                               │
│  📄 Documents                                                 │
│       │                                                       │
│       ▼                                                       │
│  ┌─────────────────────────────────────────────┐              │
│  │ 1️⃣ PREPROCESS                               │              │
│  │    ADE Parse → Chunks                       │              │
│  │    OpenAI Embed → Vectors                   │              │
│  │    ChromaDB → Store                         │              │
│  └─────────────────────────────────────────────┘              │
│       │                                                       │
│       ▼                                                       │
│  ┌─────────────────────────────────────────────┐              │
│  │ 2️⃣ RETRIEVE                                 │              │
│  │    Query → Embed → Similarity Search        │              │
│  │    Filter by metadata (type, page)          │              │
│  └─────────────────────────────────────────────┘              │
│       │                                                       │
│       ▼                                                       │
│  ┌─────────────────────────────────────────────┐              │
│  │ 3️⃣ GENERATE                                 │              │
│  │    Retrieved chunks → Context               │              │
│  │    LLM → Grounded Answer                    │              │
│  └─────────────────────────────────────────────┘              │
│                                                               │
└───────────────────────────────────────────────────────────────┘
```

---

## 1. ADE 파싱 데이터 로드

### 청크 구조
```python
# 74페이지 Apple 10-K → 453개 청크
loaded_chunks = json.load(open("apple_10k_chunks.json"))

# 청크 구조
{
    "chunk_id": "abc123",
    "chunk_type": "text" | "table" | "figure",
    "text": "Apple Inc. reported...",
    "bbox": [x0, y0, x1, y1],  # 정규화 0-1
    "page": 5
}
```

---

## 2. 벡터 데이터베이스 (ChromaDB)

### 2.1 설정
```python
import chromadb
import openai

EMBEDDING_MODEL = "text-embedding-3-small"  # 1536차원

# 클라이언트 초기화
chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection(name="ade_documents")
```

### 2.2 임베딩 및 저장
```python
for chunk in loaded_chunks:
    text = chunk["text"]
    
    # 1. OpenAI 임베딩 생성
    embedding = openai.embeddings.create(
        input=text,
        model=EMBEDDING_MODEL
    ).data[0].embedding
    
    # 2. 메타데이터 준비
    metadata = {
        "chunk_type": chunk["chunk_type"],
        "page": chunk["page"],
        "bbox_x0": chunk["bbox"][0],
        "bbox_y0": chunk["bbox"][1],
        "bbox_x1": chunk["bbox"][2],
        "bbox_y1": chunk["bbox"][3]
    }
    
    # 3. ChromaDB에 저장
    collection.add(
        documents=[text],
        ids=[chunk["chunk_id"]],
        metadatas=[metadata],
        embeddings=[embedding]
    )
```

---

## 3. 쿼리 함수

### 3.1 기본 쿼리
```python
def rag_query(question, top_k=3, threshold=0.25, show_images=True):
    # 1. 질문 임베딩
    q_embed = openai.embeddings.create(
        model=EMBEDDING_MODEL,
        input=question
    ).data[0].embedding
    
    # 2. 유사도 검색
    results = collection.query(
        query_embeddings=[q_embed],
        n_results=top_k,
        include=["documents", "metadatas", "distances"]
    )
    
    # 3. 결과 파싱
    for text, meta, dist in zip(results["documents"][0], 
                                 results["metadatas"][0],
                                 results["distances"][0]):
        similarity = 1 - dist  # L2 거리 → 유사도
        
        if similarity >= threshold:
            print(f"Similarity: {similarity:.3f}")
            print(f"Type: {meta['chunk_type']}, Page: {meta['page']}")
            print(f"Text: {text[:200]}...")
            
            # Visual Grounding 표시
            if show_images:
                bbox = [meta['bbox_x0'], meta['bbox_y0'], 
                        meta['bbox_x1'], meta['bbox_y1']]
                chunk_img = extract_chunk_image(pdf_path, meta['page'], bbox)
                display(chunk_img)
```

### 3.2 사용 예시
```python
rag_query("What was Apple's net sales in 2023?", top_k=5, threshold=0.32)
```

---

## 4. Hybrid Search (메타데이터 필터링)

```python
# 표에서만 검색 (재무 데이터는 대부분 표에 있음)
results = collection.query(
    query_embeddings=[q_embed],
    n_results=5,
    where={"chunk_type": "table"},  # 필터!
)

# 특정 페이지에서만 검색
results = collection.query(
    query_embeddings=[q_embed],
    n_results=5,
    where={"page": {"$gte": 10, "$lte": 20}},
)

# 복합 조건
results = collection.query(
    query_embeddings=[q_embed],
    n_results=5,
    where={
        "$and": [
            {"chunk_type": "table"},
            {"page": {"$lte": 30}}
        ]
    },
)
```

---

## 5. LangChain RAG Chain

### 5.1 Retriever 설정
```python
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings, ChatOpenAI

vectordb = Chroma(
    collection_name="ade_documents",
    embedding_function=OpenAIEmbeddings(model=EMBEDDING_MODEL),
    persist_directory="./chroma_db"
)

retriever = vectordb.as_retriever()
```

### 5.2 RAG Chain 생성
```python
from langchain.chains import create_retrieval_chain
from langchain_core.prompts import ChatPromptTemplate

# 프롬프트 템플릿
system_prompt = """
다음 검색된 컨텍스트를 사용하여 사용자 질문에 답변하세요.
답을 모르면 모른다고 말하세요.

{context}
"""

prompt = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    ("human", "{input}")
])

# LLM
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# RAG Chain 생성
rag_chain = create_retrieval_chain(retriever, prompt | llm)
```

### 5.3 질문하기
```python
# 단일 질문
response = rag_chain.invoke({"input": "Apple의 2023년 순매출은?"})
print(response["answer"])

# 트렌드 분석
response = rag_chain.invoke({
    "input": "2022년과 2023년 사이 iPhone 매출 트렌드는?"
})
print(response["answer"])
```

---

## 6. Visual Grounding

### 청크 이미지 추출
```python
def extract_chunk_image(pdf_path, page_num, bbox, highlight=True, padding=10):
    """PDF에서 청크 영역 추출 및 하이라이트"""
    import pymupdf
    
    doc = pymupdf.open(pdf_path)
    page = doc[page_num]
    
    # 정규화된 bbox → 픽셀 좌표
    x0, y0, x1, y1 = bbox
    rect = pymupdf.Rect(
        x0 * page.rect.width - padding,
        y0 * page.rect.height - padding,
        x1 * page.rect.width + padding,
        y1 * page.rect.height + padding
    )
    
    # 하이라이트 박스 추가
    if highlight:
        page.draw_rect(rect, color=(1, 0, 0), width=2)
    
    # 이미지로 렌더링
    pix = page.get_pixmap(clip=rect)
    return pix.tobytes()
```

**Visual Grounding의 장점:**
- 검색 결과의 출처 확인
- 추출 오류 디버깅
- 사용자 신뢰도 향상

---

## 핵심 요약표

| 단계 | 구성요소 | 목적 |
|------|----------|------|
| **Parse** | ADE Parse API | PDF → 구조화된 청크 |
| **Embed** | OpenAI text-embedding-3-small | 텍스트 → 1536차원 벡터 |
| **Store** | ChromaDB | 벡터 + 메타데이터 저장 |
| **Query** | Similarity Search | 쿼리와 유사한 청크 찾기 |
| **Filter** | Hybrid Search | 타입/페이지로 결과 필터링 |
| **Generate** | LangChain RAG Chain | 검색 결과 기반 답변 생성 |

---

## 실무 팁

### Threshold 튜닝
- 0.25: 넓은 검색 (재현율 ↑)
- 0.35: 좁은 검색 (정밀도 ↑)

### Top-K 설정
- 간단한 질문: top_k=3
- 복잡한 분석: top_k=10

### Chunk Type 활용
- 숫자/통계: `"chunk_type": "table"`
- 설명/정책: `"chunk_type": "text"`
- 차트 해석: `"chunk_type": "figure"`

---

> **핵심:** ADE로 파싱 → ChromaDB로 저장 → Hybrid Search로 검색 → LangChain으로 응답
> Visual Grounding으로 모든 답변의 출처 추적 가능!
