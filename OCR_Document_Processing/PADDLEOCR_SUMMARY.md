# 📝 PaddleOCR 핵심 요약 (L4)

## 1. PaddleOCR vs Tesseract

| 항목 | Tesseract | PaddleOCR |
|------|-----------|-----------|
| **기술** | 전통적 규칙 기반 | 딥러닝 (Neural Network) |
| **출력** | 텍스트만 | 텍스트 + Bounding Box + 신뢰도 |
| **전처리** | 수동 필요 | 자동 (회전, 노이즈 제거) |
| **$7.95 인식** | ❌ $7.99로 오인 | ✅ 정확 |

## 2. PaddleOCR 기본 사용법

```python
from paddleocr import PaddleOCR

# 초기화 (영어)
ocr = PaddleOCR(lang='en')

# OCR 실행
result = ocr.predict("image.png")

# 결과 파싱
page = result[0]
texts = page['rec_texts']      # 인식된 텍스트
scores = page['rec_scores']    # 신뢰도 점수
boxes = page['rec_polys']      # 바운딩 박스
```

## 3. LangChain Tool로 변환

```python
from langchain.tools import tool

@tool
def paddle_ocr_read_document(image_path: str) -> List[Dict]:
    """이미지에서 텍스트+바운딩박스+신뢰도 추출"""
    result = ocr.predict(image_path)
    page = result[0]
    
    extracted_items = []
    for text, box, score in zip(texts, boxes, scores):
        extracted_items.append({
            'text': text,
            'bbox': [min_x, min_y, max_x, max_y],
            'confidence': score
        })
    return extracted_items
```

## 4. PaddleOCR 한계점

### 4.1 차트 인식 불가
```
문제: 차트를 영역으로 인식 못함
     축 라벨만 개별 텍스트로 추출
해결: Layout Detection 사용
```

### 4.2 다단 레이아웃 혼동
```
문제: 왼→오른쪽으로 읽어서 컬럼 무시
예시: 
  원본: "in most of the Westernized countries that undertake..."
  OCR:  "in most of the Westernized countries system based on..." 
해결: Layout Detection으로 영역 분리
```

## 5. Layout Detection (해결책!)

```python
from paddleocr import LayoutDetection

# 레이아웃 엔진 초기화
layout_engine = LayoutDetection()

# 문서 영역 감지
layout_result = layout_engine.predict("document.png")

# 결과 파싱
for box in layout_result[0]['boxes']:
    label = box['label']       # 영역 타입 (text, table, chart...)
    score = box['score']       # 신뢰도
    coords = box['coordinate'] # [x1, y1, x2, y2]
```

### 감지 가능한 영역 타입
- `text` - 본문 텍스트
- `paragraph_title` - 단락 제목
- `document_title` - 문서 제목
- `table` - 표
- `chart` - 차트/그래프
- `abstract` - 초록
- `footer` - 바닥글
- `footnote` - 각주
- `number` - 페이지 번호 등

## 6. 시각화 함수

```python
def visualize_layout(image_path, min_confidence=0.5):
    layout_result = layout_engine.predict(image_path)
    img = cv2.imread(image_path)
    
    for box in layout_result[0]['boxes']:
        if box['score'] < min_confidence:
            continue
        
        label = box['label']
        coords = box['coordinate']
        x1, y1, x2, y2 = [int(c) for c in coords]
        
        cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
        cv2.putText(img, label, (x1, y1-8), ...)
    
    return img
```

## 7. 실전 적용 예시

### 영수증 검증
```python
task = """
Process the document at 'receipt.jpg' and evaluate 
that the total is correct.
"""
response = agent_executor.invoke({"input": task})
# → 합계 검증 성공!
```

### 표에서 데이터 추출
```python
task = """
Extract the Training Cost (FLOPs) for EN-DE from table.png.
Return as a list with model name and training cost.
"""
# → 과학적 표기법 자동 보정 (1020 → 10^20)
```

### 손글씨 워크시트
```python
task = """
Extract student name and answers from 'handwritten.jpg'.
Do not correct any grammatical errors.
"""
# → 문법 오류 보존 (is → is, 수정 안함)
```

## 8. 복잡한 문서 처리

### Bank Statement 처리
```python
result_image = visualize_layout("bank_statement.png", min_confidence=0.5)
# → 여러 테이블, 헤더, 법적 고지문 영역 분리
```

## 9. 핵심 워크플로우

```
┌──────────────────────────────────────────────────────────┐
│                    PaddleOCR Pipeline                    │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  📷 원본 이미지                                           │
│       │                                                  │
│       ▼                                                  │
│  🔄 자동 전처리 (회전, 노이즈 제거)                         │
│       │                                                  │
│       ├──────────────────────────────┐                   │
│       ▼                              ▼                   │
│  📍 Text Detection              🗺️ Layout Detection      │
│  (텍스트 영역 찾기)               (문서 영역 분류)          │
│       │                              │                   │
│       ▼                              ▼                   │
│  🔤 Text Recognition            📦 영역별 처리            │
│  (문자 디코딩)                   (차트/표/본문 분리)       │
│       │                              │                   │
│       ▼                              ▼                   │
│  📊 구조화된 출력 (JSON)                                  │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

## 10. 설치 방법

```bash
pip install paddlepaddle paddleocr
```

---

> **핵심:** PaddleOCR = 텍스트 감지 + 인식 + 레이아웃 분석  
> Tesseract보다 정확하고 구조화된 출력 제공!
