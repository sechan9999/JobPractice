# 📝 Lab 4: Agentic Document Extraction (ADE) (L8)

## 학습 목표
- LandingAI ADE의 Parse API로 문서 → Markdown 변환
- JSON Schema로 Key-Value 추출
- 어려운 문서 처리 (차트, 손글씨, 복잡한 표)

---

## ADE 핵심 개념

### 3가지 접근 방식
1. **Vision-First**: 문서를 시각적 객체로 인식 (레이아웃, 구조, 공간 관계)
2. **Data-Centric**: 대규모 다양한 데이터셋으로 훈련
3. **Agentic**: 계획 → 실행 → 검증 → 품질 만족까지 반복

### Document Pre-trained Transformer (DPT)
- 텍스트 파싱 + 레이아웃 감지 + 읽기 순서 + 멀티모달 추론 통합

---

## 1. 기본 사용법

### 1.1 클라이언트 초기화
```python
from landingai_ade import LandingAIADE
from landingai_ade.types import ParseResponse, ExtractResponse

client = LandingAIADE()
```

### 1.2 Parse API
```python
# 문서 파싱
parse_result: ParseResponse = client.parse(
    document="utility_bill.pdf",
    model="dpt-2-latest"
)

# 결과 확인
print(f"Total pages: {len(parse_result.splits)}")
print(f"Total chunks: {len(parse_result.chunks)}")
print(f"Markdown length: {len(parse_result.markdown)}")
```

### Parse 결과 구조
- **chunks**: 의미 단위 영역들 (text, table, figure, logo, marginalia)
- **markdown**: Chunk ID가 포함된 구조화된 마크다운
- **bounding boxes**: 각 청크의 좌표

---

## 2. Chunk 타입

| 타입 | 설명 |
|------|------|
| `text` | 일반 텍스트 |
| `table` | 표 (HTML 형식) |
| `figure` | 차트, 그래프, 이미지 |
| `logo` | 로고 |
| `marginalia` | 여백 주석 |

### Chunk 정보 접근
```python
chunk = parse_result.chunks[0]
print(f"ID: {chunk.id}")
print(f"Type: {chunk.type}")
print(f"Page: {chunk.grounding.page}")
print(f"Box: {chunk.grounding.box}")
```

---

## 3. Extract API (Key-Value 추출)

### 3.1 JSON Schema 정의
```python
schema = {
    "type": "object",
    "properties": {
        "account_summary": {
            "type": "object",
            "properties": {
                "current_charges": {
                    "type": "number",
                    "description": "이번 청구 금액"
                },
                "total_amount_due": {
                    "type": "number",
                    "description": "총 청구 금액"
                }
            }
        },
        "gas_summary": {
            "type": "object",
            "properties": {
                "total_therms_used": {"type": "number"},
                "gas_usage_chart": {"type": "boolean"}
            }
        }
    }
}
```

### 3.2 Extract 호출
```python
extraction_result: ExtractResponse = client.extract(
    schema=json.dumps(schema),
    markdown=parse_result.markdown,
    model="extract-latest"
)

# 추출 결과
print(extraction_result.extraction)

# 메타데이터 (출처 위치)
print(extraction_result.extraction_metadata)
```

### Visual Grounding
- 짧은 ID (예: `0-a`): 테이블 셀 참조
- 긴 UUID: 텍스트/도표 청크 참조
- → 추출 값의 정확한 출처 확인 가능!

---

## 4. 어려운 문서 처리 (Exercise 2)

### 4.1 차트 & 플로우차트
```python
# 플로우차트: 화살표가 여러 방향으로
parse_document("hr_process_flowchart.png")
# → 논리적 순서로 마크다운 생성!
```

**기존 OCR 문제:** "Select candidate"가 페이지에서 위쪽에 있어도 화살표 따라 나중에 읽어야 함
**ADE 해결:** 시각적 흐름 이해

### 4.2 복잡한 표
```python
# 1000+ 셀, 병합된 행/열, 누락된 그리드라인
parse_document("sales_volume.png")
```

**LLM 한계:** 큰 표는 컨텍스트에 못 담아 할루시네이션
**ADE 해결:** 시각적으로 표 처리, 컨텍스트 제한 없음

### 4.3 손글씨 양식
```python
# 체크박스 + 동그라미 선택 + 손글씨
parse_document("patient_intake.pdf")
# → 체크된 항목, 동그라미 선택 인식!
```

### 4.4 수학 손글씨
```python
# 적분, 제곱근, 분수
parse_document("calculus_BC_answer_sheet.jpg")
# → LaTeX 형식으로 변환
```

### 4.5 일러스트레이션
```python
# 텍스트 없는 그림
parse_document("illustration.png")
# → 그림 설명 마크다운 생성
```

### 4.6 도장 & 서명
```python
# 공식 도장, 손 서명
parse_document("stamped_document.pdf")
# → 도장/서명 영역 감지 및 텍스트화
```

---

## 5. 활용 예시: Utility Bill

```python
# 1. 파싱
parse_result = client.parse("utility_bill.pdf", model="dpt-2-latest")

# 2. 스키마 정의
schema = {
    "properties": {
        "current_charges": {"type": "number"},
        "gas_usage": {"type": "number"},
        "electric_usage": {"type": "number"},
        "due_date": {"type": "string"}
    }
}

# 3. 추출
extraction = client.extract(
    schema=json.dumps(schema),
    markdown=parse_result.markdown
)

# 4. 결과
print(extraction.extraction)
# {'current_charges': 156.78, 'gas_usage': 45, 'electric_usage': 320, ...}
```

---

## 핵심 비교표

| 항목 | 기존 OCR + LLM | ADE |
|------|---------------|-----|
| **표 처리** | 컨텍스트 제한으로 할루시네이션 | 시각적 처리, 1000+ 셀 OK |
| **플로우차트** | 읽기 순서 오류 | 화살표 방향 인식 |
| **손글씨** | 필체 인식 실패 | 체크박스, 동그라미 인식 |
| **수식** | 잘못된 해석 | LaTeX 변환 |
| **출처 추적** | 불가능 | Visual Grounding 제공 |

---

## 무료 API 키 얻기

https://va.landing.ai 에서 무료 API 키 생성 가능!

> **핵심:** ADE = OCR + Layout + Reading Order + 멀티모달 + Agentic 검증
> 하나의 API로 복잡한 문서 처리 완료!
