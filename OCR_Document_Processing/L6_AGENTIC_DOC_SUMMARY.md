# 📝 Lab 3: Building Agentic Document Understanding (L6)

## 학습 목표
- PaddleOCR + LayoutReader로 Reading Order 결정
- VLM(Vision-Language Model) 도구로 차트/표 분석
- LangChain Agent 통합

---

## 핵심 아키텍처

```
┌──────────────────────────────────────────────────────────────────┐
│                    Agentic Document Understanding                 │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  📷 Document Image                                                │
│       │                                                           │
│       ├────────────────────────────────────────┐                  │
│       ▼                                        ▼                  │
│  🔤 PaddleOCR               🗺️ Layout Detection                  │
│  (텍스트 추출)                (영역 분류)                          │
│       │                           │                               │
│       ▼                           ▼                               │
│  📖 LayoutReader            🖼️ Region Cropping                   │
│  (Reading Order)              (영역별 이미지)                      │
│       │                           │                               │
│       ▼                           ▼                               │
│  📝 Ordered Text            🔍 VLM Analysis                       │
│                              (Chart/Table 분석)                   │
│       │                           │                               │
│       └───────────┬───────────────┘                               │
│                   ▼                                               │
│            🤖 LangChain Agent                                     │
│               (도구 호출 & 응답 생성)                               │
│                                                                   │
└──────────────────────────────────────────────────────────────────┘
```

---

## 1. OCR + Reading Order

### 1.1 OCRRegion 데이터클래스
```python
@dataclass
class OCRRegion:
    text: str
    bbox: list  # [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
    confidence: float
    
    @property
    def bbox_xyxy(self):
        """[x1, y1, x2, y2] 포맷 반환"""
        x_coords = [p[0] for p in self.bbox]
        y_coords = [p[1] for p in self.bbox]
        return [min(x_coords), min(y_coords), max(x_coords), max(y_coords)]
```

### 1.2 LayoutReader (Reading Order)
```python
from transformers import LayoutLMv3ForTokenClassification
from layoutreader.v3.helpers import prepare_inputs, boxes2inputs, parse_logits

# 모델 로드
model = LayoutLMv3ForTokenClassification.from_pretrained("hantian/layoutreader")

def get_reading_order(ocr_regions):
    # 1. 좌표 정규화 (0-1000 범위)
    boxes = []
    for region in ocr_regions:
        x1, y1, x2, y2 = region.bbox_xyxy
        left = int((x1 / image_width) * 1000)
        top = int((y1 / image_height) * 1000)
        boxes.append([left, top, right, bottom])
    
    # 2. 모델 추론
    inputs = boxes2inputs(boxes)
    logits = model(**inputs).logits
    reading_order = parse_logits(logits, len(boxes))
    
    return reading_order
```

**LayoutReader가 필요한 이유:**
- 단순 top→bottom, left→right 정렬은 다단 레이아웃에서 실패
- 표의 캡션이 표 아래에 있어도 논리적 순서 유지
- 플로팅 요소(사이드바, 각주) 올바른 위치에 삽입

---

## 2. Layout Detection

### 2.1 LayoutRegion 데이터클래스
```python
@dataclass
class LayoutRegion:
    region_id: int
    region_type: str  # 'text', 'table', 'chart', 'figure', etc.
    bbox: list
    confidence: float
```

### 2.2 영역 크롭 (VLM 입력용)
```python
def crop_region(image, bbox, padding=10):
    """영역 크롭 + 패딩"""
    x1, y1, x2, y2 = bbox
    return image.crop((x1-padding, y1-padding, x2+padding, y2+padding))

def image_to_base64(img):
    """PIL Image → Base64 (Vision API용)"""
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    return base64.b64encode(buffer.getvalue()).decode('utf-8')
```

**크롭의 장점:**
- VLM이 해당 영역에만 집중
- 주변 텍스트 간섭 제거
- API 비용 절감 (작은 이미지)

---

## 3. VLM 도구 (Agent Tools)

### 3.1 AnalyzeChart Tool
```python
@tool
def analyze_chart(region_id: int) -> str:
    """차트 분석 도구"""
    image_b64 = region_images[region_id]['base64']
    
    prompt = """이 차트를 분석하고 다음을 추출하세요:
    - 차트 유형 (bar, line, pie, etc.)
    - X축/Y축 라벨
    - 주요 데이터 포인트
    - 트렌드 또는 패턴
    JSON 형식으로 반환하세요."""
    
    response = vlm.invoke([HumanMessage(content=[
        {"type": "text", "text": prompt},
        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{image_b64}"}}
    ])])
    return response.content
```

### 3.2 AnalyzeTable Tool
```python
@tool
def analyze_table(region_id: int) -> str:
    """표 분석 도구"""
    image_b64 = region_images[region_id]['base64']
    
    prompt = """이 표를 분석하고 다음을 추출하세요:
    - 열 헤더
    - 행 데이터
    - 합계/총계 행 (있는 경우)
    JSON 형식으로 반환하세요."""
    
    response = vlm.invoke(...)
    return response.content
```

---

## 4. LangChain Agent 구성

### 4.1 시스템 프롬프트
```python
system_prompt = """
당신은 문서 분석 어시스턴트입니다.

사용 가능한 도구:
1. analyze_chart(region_id) - 차트 분석
2. analyze_table(region_id) - 표 분석

문서 컨텍스트:
{ordered_text}

감지된 영역:
{layout_regions}

질문에 답변할 때:
1. 먼저 ordered_text에서 관련 정보를 찾으세요
2. 차트나 표가 필요하면 적절한 도구를 호출하세요
3. 모든 정보를 종합하여 답변하세요
"""
```

### 4.2 Agent 생성
```python
from langchain.agents import create_tool_calling_agent, AgentExecutor

tools = [analyze_chart, analyze_table]
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

agent = create_tool_calling_agent(llm, tools, prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
```

---

## 5. 전체 워크플로우 예시

```python
# 1. OCR 실행
result = ocr.predict("report.png")
ocr_regions = [OCRRegion(...) for ...]

# 2. Reading Order 결정
reading_order = get_reading_order(ocr_regions)
ordered_text = get_ordered_text(ocr_regions, reading_order)

# 3. Layout Detection
layout_regions = process_document("report.png")

# 4. 영역 크롭
for region in layout_regions:
    cropped = crop_region(pil_image, region.bbox)
    region_images[region.region_id] = {
        'image': cropped,
        'base64': image_to_base64(cropped)
    }

# 5. Agent 실행
response = agent_executor.invoke({
    "input": "이 문서에서 2023년 매출 성장률을 분석해주세요."
})
```

---

## 핵심 포인트

| 구성요소 | 역할 |
|----------|------|
| **PaddleOCR** | 텍스트 추출 + 바운딩 박스 |
| **LayoutReader** | 논리적 읽기 순서 결정 |
| **Layout Detection** | 문서 영역 분류 (text, table, chart) |
| **VLM Tools** | 차트/표 시각적 분석 |
| **LangChain Agent** | 도구 오케스트레이션 + 응답 생성 |

> **핵심:** OCR → Reading Order → Layout Detection → VLM Tools → Agent 
> 각 단계가 연결되어 복잡한 문서도 정확하게 이해!
