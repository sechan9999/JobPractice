# 📝 OCR 핵심 개념 요약

## 1. OCR이란?

**Optical Character Recognition (광학 문자 인식)**
- 이미지/스캔 문서에서 텍스트를 추출하는 기술
- 픽셀 → 문자 변환

## 2. 주요 OCR 엔진

| 엔진 | 특징 | 가격 |
|------|------|------|
| **Tesseract** | 오픈소스, 로컬 실행 | 무료 |
| **EasyOCR** | 다국어 지원 우수 | 무료 |
| **Azure Document Intelligence** | 표/양식 특화, 클라우드 | 유료 |
| **Google Cloud Vision** | 고정확도, API | 유료 |
| **AWS Textract** | AWS 생태계 통합 | 유료 |
| **CLOVA OCR** | 한국어 최적화 | 유료 |

## 3. LangChain OCR Tool 만들기

```python
from langchain.tools import tool
import pytesseract
from PIL import Image

@tool
def ocr_read_document(image_path: str) -> str:
    """이미지에서 텍스트 추출"""
    text = pytesseract.image_to_string(Image.open(image_path))
    return text
```

## 4. Regex vs LLM 정보 추출

### Regex (정규식)
```python
import re
tax_match = re.search(r'Tax\s*\$?([0-9.,]+)', ocr_text)
```
- ✅ 빠름, 정확한 패턴에 유리
- ❌ 형식 변화에 취약 ("Tax" vs "Tax @" vs "TAX")

### LLM (대형 언어 모델)
```python
task = """
invoice.png에서 다음 정보를 JSON으로 추출:
- tax
- total
"""
response = agent_executor.invoke({"input": task})
```
- ✅ 문맥 이해, 유연함
- ❌ OCR 오류에 의존, 할루시네이션 가능

## 5. OCR 한계점

### 5.1 복잡한 표 (Tables)
```
문제: 컬럼 정렬 깨짐, 지수가 아포스트로피로 변환
예시: 3.8×10¹⁸ → 3'8x10'18
해결: LayoutParser, Document AI 사용
```

### 5.2 손글씨 (Handwriting)
```
문제: 개인별 필체 차이로 인식 실패
해결: Azure Form Recognizer, Human-in-the-loop
```

### 5.3 저품질 스캔/영수증
```
문제: 저해상도, 그림자, 구겨짐으로 숫자 오인
예시: $7.95 → $7.99 (계산 오류 발생)
해결: 이미지 전처리 (이진화, 노이즈 제거)
```

## 6. 이미지 전처리 기법

```python
import cv2

def preprocess_image(image_path):
    img = cv2.imread(image_path)
    
    # 1. 그레이스케일
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # 2. 노이즈 제거
    denoised = cv2.GaussianBlur(gray, (5, 5), 0)
    
    # 3. 이진화 (Thresholding)
    _, binary = cv2.threshold(denoised, 0, 255, 
                              cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    # 4. 기울기 보정 (Optional)
    # deskewed = deskew(binary)
    
    return binary
```

## 7. LLM + OCR 하이브리드 워크플로우

```
┌─────────────────────────────────────────────────────────────┐
│  1. 전처리          2. OCR           3. LLM          4. 검증  │
│  ┌─────────┐      ┌─────────┐      ┌─────────┐     ┌─────────┐│
│  │ 이미지   │ ──▶ │ 텍스트   │ ──▶ │ 구조화   │ ──▶ │ 비즈니스 ││
│  │ 정규화   │      │ 추출    │      │ 데이터   │     │ 룰 체크  ││
│  └─────────┘      └─────────┘      └─────────┘     └─────────┘│
│       │                │                │               │     │
│       ▼                ▼                ▼               ▼     │
│   노이즈제거      Raw Text        JSON/Dict      Valid/Error  │
└─────────────────────────────────────────────────────────────┘
```

## 8. 문서 타입별 파서

### Invoice (송장)
```python
PATTERNS = {
    'invoice_number': r'(?:INVOICE|INV)[\s#:]*([A-Z0-9\-]+)',
    'date': r'(?:Date|DATE)[\s:]*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})',
    'total': r'(?:TOTAL|Total)[\s:]*\$?([\d,]+\.?\d*)',
}
```

### Receipt (영수증)
```python
# 가게명: 첫 줄
# 날짜: MM/DD/YYYY 패턴
# 아이템: "설명 $금액" 패턴
# 결제: VISA ****1234 패턴
```

### ID Card (신분증)
```python
# 문서번호: DL NO, ID NO 등
# 이름: NAME: 패턴
# 생년월일: DOB, DATE OF BIRTH
# 만료일: EXPIRES, EXP
```

## 9. 신뢰도 관리

```python
def calculate_confidence(parsed_data):
    score = 0.0
    
    if parsed_data.invoice_number:
        score += 0.4
    if parsed_data.date:
        score += 0.3
    if parsed_data.total > 0:
        score += 0.3
    
    # 낮은 신뢰도 → 수동 검토 큐
    if score < 0.7:
        send_to_manual_review(parsed_data)
    
    return score
```

## 10. 실무 Best Practices

1. **항상 이미지 전처리** - 품질이 곧 정확도
2. **validate 파라미터 활용** - 데이터 무결성 체크
3. **신뢰도 기반 분기** - 낮으면 수동 검토
4. **LLM 컨텍스트 활용** - OCR 오류 보정
5. **Human-in-the-loop** - 100% 자동화는 위험

---

> **핵심:** OCR은 도구일 뿐, LLM으로 의미를 파악하고 검증 로직이 품질을 보장한다!
