# 📝 Lab 6: Research Paper Chatbot (Cloud Deployment)

> **Lab 1-5의 집대성: AWS 클라우드에서 RAG 챗봇 배포하기**

GitHub: https://github.com/sechan9999/sc-landingai

---

## 🎯 학습 목표

- AWS 서버리스 아키텍처 (Lambda + S3)
- LandingAI ADE 클라우드 통합
- Bedrock Knowledge Base 설정
- Strands Agent Framework 사용
- Visual Grounding 프로덕션 구현

---

## 🔧 아키텍처

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Research Paper Chatbot Pipeline                  │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  📄 PDF Upload (S3)                                                 │
│       │                                                             │
│       ▼                                                             │
│  ┌─────────────────────────────────────────────────────────────┐    │
│  │ 1️⃣ Document Processing (AWS Lambda)                         │    │
│  │    - S3 이벤트 트리거                                         │    │
│  │    - LandingAI ADE 호출                                       │    │
│  │    - 청크 + 바운딩 박스 추출                                   │    │
│  └─────────────────────────────────────────────────────────────┘    │
│       │                                                             │
│       ▼                                                             │
│  ┌─────────────────────────────────────────────────────────────┐    │
│  │ 2️⃣ Knowledge Base (AWS Bedrock)                             │    │
│  │    - 청크 JSON 자동 인덱싱                                    │    │
│  │    - 메타데이터 검색 지원                                      │    │
│  └─────────────────────────────────────────────────────────────┘    │
│       │                                                             │
│       ▼                                                             │
│  ┌─────────────────────────────────────────────────────────────┐    │
│  │ 3️⃣ Chatbot (Strands Agent)                                  │    │
│  │    - 대화 흐름 관리                                           │    │
│  │    - Memory Service로 컨텍스트 유지                           │    │
│  │    - Visual Grounding 제공                                   │    │
│  └─────────────────────────────────────────────────────────────┘    │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 📁 프로젝트 구조

```
sc-landingai/
├── L6.ipynb                      # 메인 실습 노트북
├── ade_s3_handler.py             # Lambda 함수 (문서 처리)
├── lambda_helpers.py             # Lambda 배포 헬퍼
├── visual_grounding_helper.py    # 청크 이미지 크롭 함수
├── medical/                      # 샘플 의료 논문 PDF (8개)
│   ├── Common_cold_clinincal_evidence.pdf
│   ├── CT_Study_of_the_Common_Cold.pdf
│   ├── Evaluation_of_echinacea_for_common_cold.pdf
│   └── ... (5개 더)
└── README.md
```

---

## 🛠️ 사용 AWS 서비스

| 서비스 | 역할 |
|--------|------|
| **S3** | PDF 저장, 출력 저장 |
| **Lambda** | 서버리스 문서 처리 |
| **IAM** | 권한 관리 |
| **Bedrock** | Knowledge Base + Claude LLM |
| **CloudWatch** | 로그 모니터링 |

---

## 🔑 필요한 라이브러리

```bash
# AWS SDK
pip install boto3 python-dotenv

# 문서 처리
pip install Pillow PyMuPDF landingai-ade

# Agent Framework
pip install bedrock-agentcore strands-agents pandas
```

---

## ⚙️ 환경 설정

### .env 파일
```env
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
AWS_REGION=us-west-2
S3_BUCKET=your-bucket-name
VISION_AGENT_API_KEY=your_landingai_api_key
BEDROCK_MODEL_ID=us.anthropic.claude-sonnet-4-5-20250929-v1:0
BEDROCK_KB_ID=your_knowledge_base_id
```

---

## 🚀 실행 단계

### Step 0: AWS 리소스 설정
```bash
# S3 버킷 폴더 구조
your-bucket/
├── input/     # PDF 업로드 위치
└── output/    # 처리 결과 저장
    ├── medical/              # Markdown
    ├── medical_grounding/    # 바운딩 박스 데이터
    ├── medical_chunks/       # 청크 JSON (KB용)
    └── medical_chunk_images/ # 크롭된 이미지
```

### Step 1: Lambda 함수 배포
```python
# lambda_helpers.py 사용
deploy_lambda_function(
    function_name="ade-document-processor",
    handler="ade_s3_handler.lambda_handler",
    timeout=900,
    memory=1024
)
```

### Step 2: S3 트리거 설정
```python
# input/ 폴더에 PDF 업로드 시 Lambda 자동 실행
add_s3_trigger(bucket_name, "input/", lambda_arn)
```

### Step 3: 문서 처리
```python
# PDF 업로드만 하면 자동 처리!
s3_client.upload_file("medical/paper.pdf", bucket, "input/paper.pdf")
# → Lambda 실행 → output/medical_chunks/ 에 결과 저장
```

### Step 4: Knowledge Base 인덱싱
```python
# output/medical_chunks/ 를 데이터 소스로 연결
response = bedrock_agent.start_ingestion_job(
    knowledgeBaseId=BEDROCK_KB_ID,
    dataSourceId=DATA_SOURCE_ID
)
```

### Step 5: 챗봇 실행
```python
# Strands Agent로 대화형 챗봇
chatbot = ResearchChatbot(
    knowledge_base_id=BEDROCK_KB_ID,
    model_id=BEDROCK_MODEL_ID
)

response = chatbot.ask("감기 예방에 비타민C가 효과적인가요?")
# → Visual Grounding과 함께 답변 제공
```

---

## 🔍 핵심 기능

### 1. 자동 문서 처리 파이프라인
```
PDF 업로드 → S3 이벤트 → Lambda 트리거 → ADE 처리 → 청크 저장
```

### 2. Visual Grounding
```python
def extract_chunk_image(pdf_path, page_num, bbox, highlight=True):
    """청크 영역 크롭 + 빨간 테두리 하이라이트"""
    import pymupdf
    
    doc = pymupdf.open(pdf_path)
    page = doc[page_num]
    
    # 바운딩 박스로 크롭
    rect = pymupdf.Rect(bbox)
    
    # 하이라이트 추가
    if highlight:
        page.draw_rect(rect, color=(1, 0, 0), width=2)
    
    return page.get_pixmap(clip=rect)
```

### 3. 청크 기반 검색
```python
def search_medical_chunks(query, s3_client, bucket):
    """S3에서 청크 검색"""
    # 1. Bedrock KB 검색
    results = search_knowledge_base(query)
    
    # 2. 청크 메타데이터 로드
    for result in results:
        chunk_id = result['chunk_id']
        chunk_data = load_chunk_from_s3(chunk_id)
        
        # 3. Visual Grounding 생성
        image = extract_chunk_image(
            pdf_path=chunk_data['source_pdf'],
            page_num=chunk_data['page'],
            bbox=chunk_data['bbox']
        )
        
    return results
```

---

## 📊 Lab 1-5 vs Lab 6 비교

| 구분 | Lab 1-5 (로컬) | Lab 6 (클라우드) |
|------|---------------|------------------|
| **문서 처리** | PaddleOCR, Tesseract | LandingAI ADE |
| **벡터 DB** | ChromaDB (로컬) | Bedrock KB (관리형) |
| **Agent** | LangChain | Strands Agent |
| **파일 저장** | 로컬 파일시스템 | S3 |
| **실행 환경** | Jupyter 노트북 | Lambda (서버리스) |
| **확장성** | 제한적 | 자동 스케일링 |

---

## 🔧 모니터링 & 디버깅

### CloudWatch 로그 확인
```python
# Lambda 실행 로그 조회
logs = monitor_lambda_processing(logs_client, s3_client, bucket)

# 로그 내용:
# - 처리 상태 (성공/실패)
# - 에러 메시지
# - 처리 시간
```

### S3 출력 확인
```python
# 처리된 파일 목록
response = s3_client.list_objects_v2(
    Bucket=bucket,
    Prefix='output/'
)
```

---

## ⚠️ 트러블슈팅

| 문제 | 해결 방법 |
|------|-----------|
| Lambda Timeout | 타임아웃 900초로 증가 |
| Memory Error | Lambda 메모리 1024MB로 증가 |
| IAM 권한 오류 | S3, CloudWatch 권한 추가 |
| Python 버전 | Python 3.10 사용 |
| KB 못 찾음 | KB ID, 리전 설정 확인 |

---

## 💰 비용 주의사항

⚠️ **AWS 서비스 비용 발생!**

사용 후 리소스 정리:
```python
# Lambda 함수 삭제
lambda_client.delete_function(FunctionName='ade-document-processor')

# S3 버킷 비우기
delete_all_objects(bucket)

# Knowledge Base 삭제
bedrock_agent.delete_knowledge_base(knowledgeBaseId=KB_ID)
```

---

## 🎓 핵심 학습 포인트

1. **서버리스 아키텍처**: S3 이벤트 → Lambda 트리거
2. **관리형 서비스**: Bedrock KB로 벡터 DB 관리 부담 제거
3. **프로덕션 배포**: 로컬 → 클라우드 마이그레이션
4. **모니터링**: CloudWatch로 운영 관리
5. **Visual Grounding**: 답변 출처 시각화

---

## 🔗 관련 리소스

- [AWS S3 문서](https://docs.aws.amazon.com/s3/)
- [AWS Lambda 문서](https://docs.aws.amazon.com/lambda/)
- [AWS Bedrock 문서](https://docs.aws.amazon.com/bedrock/)
- [Strands Agents](https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-frameworks/strands-agents.html)
- [LandingAI](https://va.landing.ai) (무료 API 키!)

---

> **요약:** Lab 6 = Lab 1-5의 클라우드 프로덕션 배포 버전!
> 서버리스 + 관리형 서비스로 확장 가능한 RAG 시스템 구축
