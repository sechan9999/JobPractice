# 📄 OCR Document Processing

OCR(광학 문자 인식)과 LLM을 활용한 문서 처리 학습 자료

## 📁 폴더 구조

```
OCR_Document_Processing/
├── README.md                    # 이 파일
│
├── 📓 Notebooks (실습)
│   ├── L2.ipynb                 # Lab 1: Tesseract OCR 기초
│   ├── L4.ipynb                 # Lab 2: PaddleOCR + Layout Detection
│   ├── L6.ipynb                 # Lab 3: Agentic Document Understanding
│   ├── L8.ipynb                 # Lab 4: ADE (Agentic Document Extraction)
│   └── L11.ipynb                # Lab 5: RAG with ADE
│
├── 📝 요약 정리
│   ├── OCR_SUMMARY.md           # Tesseract OCR 핵심 요약
│   ├── PADDLEOCR_SUMMARY.md     # PaddleOCR 핵심 요약
│   ├── L6_AGENTIC_DOC_SUMMARY.md    # LayoutReader + VLM Agent
│   ├── L8_ADE_SUMMARY.md        # ADE Parse/Extract API
│   └── L11_RAG_SUMMARY.md       # RAG + ChromaDB + LangChain
│
└── 🐍 Python 구현
    └── document_ocr_workflow.py # 실무 OCR 워크플로우
```

## 🎯 학습 목표

1. **문서 파싱 및 정보 추출** - OCR로 이미지에서 텍스트 추출
2. **에이전트 구축** - LangChain + OCR 도구를 가진 에이전트 생성
3. **OCR 한계 이해** - 실패 사례와 해결 방법

## 🔧 필요 라이브러리

```bash
pip install pillow pytesseract langchain langchain-openai python-dotenv
```

## ⚡ 핵심 워크플로우

```
📷 Image → 🔤 OCR (텍스트 추출) → 🤖 LLM (의미 파악) → 📊 Structured Data
```

## 📚 파일 설명

### 1. L2.ipynb (실습 노트북)
- Deeplearning AI 강의 Lab 자료
- Invoice, Table, 손글씨, 영수증 OCR 실습
- Regex vs LLM 비교

### 2. document_ocr_workflow.py (실무 구현)
- Invoice, Receipt, ID Card 파서
- 데이터 검증 로직
- LLM 에이전트 통합
- OCR 한계점 데모

## 📊 OCR 성능 비교

| 문서 유형 | OCR 성공률 | 주요 이슈 |
|-----------|------------|-----------|
| 깨끗한 Invoice | ⭐⭐⭐⭐⭐ | 거의 완벽 |
| 복잡한 표 | ⭐⭐ | 컬럼 정렬 깨짐 |
| 손글씨 | ⭐ | 개인 필체 인식 불가 |
| 저품질 영수증 | ⭐⭐ | 숫자 오인 ($7.95→$7.99) |

## 🚀 Quick Start

```python
from document_ocr_workflow import DocumentProcessingAgent

agent = DocumentProcessingAgent()
result = agent.process_document("invoice.png")
print(result)
```

## 📖 References

- [LangChain Documentation](https://python.langchain.com/)
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract)
- [Azure Document Intelligence](https://azure.microsoft.com/en-us/products/ai-services/ai-document-intelligence)
