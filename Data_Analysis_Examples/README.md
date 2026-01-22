# 📊 Data Analysis Examples

> 실무 프로젝트 코드 및 상세 문서

---

## 📁 Contents

| File | Description | Performance | Tech Stack |
|------|-------------|-------------|------------|
| `large_data_reconciliation.sas` | 20M+ 트랜잭션 정합성 검증 | **70% 시간 단축** | SAS Hash Objects |
| `api_glitch_detector.py` | API 장애 패턴 탐지 | **92% 예측 정확도** | Isolation Forest |

---

## 1️⃣ Large Data Reconciliation (SAS)

### 🎯 Problem Statement
- 매월 2천만+ 건 금융 트랜잭션 검증 필요
- 기존 PROC SQL 기반 처리에 8시간+ 소요
- 오류 추적이 어렵고 감사 리포트 생성 지연

### 💡 Solution Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    DATA RECONCILIATION PIPELINE                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────┐    ┌──────────────┐    ┌──────────────────┐       │
│  │  Source  │───▶│ Hash Object  │───▶│  Reconciliation  │       │
│  │   Data   │    │   Lookup     │    │     Results      │       │
│  │  (20M+)  │    │    O(1)      │    │                  │       │
│  └──────────┘    └──────────────┘    └──────────────────┘       │
│       │                                       │                  │
│       ▼                                       ▼                  │
│  ┌──────────┐                         ┌──────────────────┐       │
│  │ Partition│                         │  Exception       │       │
│  │ by Date  │                         │  Report          │       │
│  └──────────┘                         └──────────────────┘       │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### 🔧 Key Techniques

| Technique | Description | Impact |
|-----------|-------------|--------|
| **Hash Objects** | O(1) 조회로 테이블 스캔 제거 | 15x 속도 향상 |
| **Data Partitioning** | 날짜별 파티션으로 병렬 처리 | 4x 속도 향상 |
| **Composite Index** | 복합 인덱스로 조인 최적화 | 3x I/O 감소 |
| **ELT Approach** | 원본 데이터 보존으로 디버깅 용이 | 재처리 시간 90% 감소 |

### 📈 Results

```
Before: ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 8+ hours
After:  ━━━━━━━━━━━                              2.4 hours

Improvement: 70% reduction in processing time
Error Detection: 99.7% accuracy
Audit Compliance: ✅ Passed
```

---

## 2️⃣ API Glitch Detector (Python)

### 🎯 Problem Statement
- API 장애 탐지까지 평균 45분 소요
- 수동 모니터링으로 야간/주말 대응 지연
- 장애 원인 분석에 시간 소요

### 💡 Solution Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                   ANOMALY DETECTION PIPELINE                     │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────┐    ┌──────────────┐    ┌──────────────────┐       │
│  │  Metrics │───▶│  Feature     │───▶│  Isolation       │       │
│  │  Stream  │    │  Engineering │    │  Forest          │       │
│  └──────────┘    └──────────────┘    └──────────────────┘       │
│       │                                       │                  │
│       │          ┌──────────────┐             │                  │
│       └─────────▶│  Time Series │─────────────┘                  │
│                  │  Analysis    │             │                  │
│                  └──────────────┘             ▼                  │
│                                       ┌──────────────────┐       │
│                                       │  Alert System    │       │
│                                       │  (Slack/PagerDuty)│      │
│                                       └──────────────────┘       │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### 🔧 Key Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Isolation Forest** | 비지도 이상 탐지 | `sklearn.ensemble.IsolationForest` |
| **Multi-metric Analysis** | 응답시간, 에러율, CPU, 메모리 동시 분석 | Feature vector 4D |
| **Severity Classification** | CRITICAL/HIGH/MEDIUM/LOW 4단계 분류 | Score threshold |
| **Real-time Processing** | 스트리밍 데이터 처리 | Rolling window |

### 📈 Results

```
Detection Accuracy:  ████████████████████░░ 92%
False Positive Rate: ░░░                    3%
MTTR Improvement:    █████████████████░░░░ 85%
Coverage:            ████████████████████ 100% (24/7)
```

---

## 🚀 Quick Start

### SAS
```sas
/* 사용 예시 */
%hash_reconcile(
    source_ds=SRCLIB.transactions,
    target_ds=TGTLIB.transactions,
    key_var=transaction_id,
    compare_vars=amount date status,
    output_ds=OUTLIB.results
);
```

### Python
```python
from api_glitch_detector import APIGlitchDetector

# 모델 초기화 및 학습
detector = APIGlitchDetector(contamination=0.01)
detector.fit(historical_data)

# 이상 탐지
results = detector.detect(current_metrics)
for r in results:
    if r.is_anomaly:
        print(f"[{r.severity.value}] {r.recommendation}")
```

---

## 📚 Related Resources

- [SAS Hash Objects Guide](https://documentation.sas.com/doc/en/pgmsascdc/9.4_3.5/lestmtsglobal/p1udrzr0ztcdton1c8k19i0lsn1w.htm)
- [Isolation Forest Paper](https://cs.nju.edu.cn/zhouzh/zhouzh.files/publication/icdm08b.pdf)
- [Anomaly Detection Best Practices](https://aws.amazon.com/blogs/machine-learning/best-practices-for-anomaly-detection/)
