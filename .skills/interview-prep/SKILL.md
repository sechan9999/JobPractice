---
name: Technical Interview Preparation
description: Comprehensive guide for data science technical interviews - coding, system design, and behavioral
---

# Technical Interview Preparation

## 🎯 Purpose
Prepare for Senior Data Scientist / Data Engineer technical interviews with structured approaches.

---

## 📋 Interview Types & Preparation

### 1. Technical Coding (45-60 min)

**Common Topics**:
- SQL queries (joins, window functions, CTEs)
- Python/Pandas data manipulation
- Algorithm optimization
- Statistical concepts

**Preparation Checklist**:
- [ ] Practice SQL on LeetCode/HackerRank (medium difficulty)
- [ ] Review pandas operations (groupby, merge, pivot)
- [ ] Refresh probability & statistics basics
- [ ] Prepare coding environment (laptop, IDE, settings)

---

### 2. System Design (45-60 min)

**Common Questions**:
- "Design a real-time fraud detection system"
- "Build a data pipeline for 10M daily transactions"
- "Architect a recommendation engine"

**Framework (DREDS)**:

```
D - Define Requirements
    - Functional: What must it do?
    - Non-functional: Scale, latency, availability
    - Constraints: Budget, timeline, existing systems

R - Rough Estimation
    - Data volume: X records/day, Y GB/day
    - QPS: Queries per second
    - Storage: 5 years retention = Z TB

E - Explore Options
    - Batch vs streaming
    - SQL vs NoSQL
    - Cloud services vs custom

D - Detailed Design
    - Component diagram
    - Data flow
    - API contracts

S - Scale & Trade-offs
    - Bottlenecks and solutions
    - CAP theorem considerations
    - Cost vs performance
```

---

### 3. Case Study / Take-Home (2-4 hours)

**Typical Tasks**:
- Analyze dataset and present findings
- Build predictive model
- Create data pipeline
- Write production-quality code

**Evaluation Criteria**:
| Aspect | Weight | What They Look For |
|--------|--------|-------------------|
| Code Quality | 25% | Clean, documented, follows standards |
| Methodology | 30% | Correct approach, statistical rigor |
| Communication | 25% | Clear explanations, visualizations |
| Completeness | 20% | Addresses all requirements |

---

### 4. Behavioral (30-45 min)

**Use STAR Method** (see `star-method` skill)

**Common Questions**:
1. "Tell me about a challenging project"
2. "How do you handle disagreements with stakeholders?"
3. "Describe a time you failed and what you learned"
4. "How do you prioritize competing requests?"

---

## 💡 Technical Questions Bank

### SQL

```sql
-- Q: Find customers with orders in last 30 days but not in previous 30 days
WITH recent AS (
    SELECT DISTINCT customer_id 
    FROM orders 
    WHERE order_date >= CURRENT_DATE - 30
),
previous AS (
    SELECT DISTINCT customer_id 
    FROM orders 
    WHERE order_date BETWEEN CURRENT_DATE - 60 AND CURRENT_DATE - 31
)
SELECT r.customer_id
FROM recent r
LEFT JOIN previous p ON r.customer_id = p.customer_id
WHERE p.customer_id IS NULL;

-- Q: Running total by date
SELECT 
    order_date,
    amount,
    SUM(amount) OVER (ORDER BY order_date) as running_total
FROM orders;

-- Q: Rank customers by total spend
SELECT 
    customer_id,
    SUM(amount) as total_spend,
    DENSE_RANK() OVER (ORDER BY SUM(amount) DESC) as spend_rank
FROM orders
GROUP BY customer_id;
```

### Python/Pandas

```python
# Q: Remove duplicates keeping latest record
df.sort_values('date').drop_duplicates(subset='id', keep='last')

# Q: Calculate moving average
df['ma_7'] = df.groupby('category')['value'].transform(
    lambda x: x.rolling(7).mean()
)

# Q: Pivot table with multiple aggregations
pd.pivot_table(
    df, 
    values='amount',
    index='customer_id',
    columns='product_category',
    aggfunc=['sum', 'count']
)

# Q: Memory-efficient large file processing
def process_large_file(filepath):
    chunks = pd.read_csv(filepath, chunksize=100_000)
    return pd.concat([process(chunk) for chunk in chunks])
```

### Statistics

**Key Concepts to Review**:
- [ ] Hypothesis testing (t-test, chi-square, A/B testing)
- [ ] Confidence intervals and p-values
- [ ] Correlation vs causation
- [ ] Bias-variance tradeoff
- [ ] Regularization (L1, L2)
- [ ] Cross-validation strategies

---

## 🎤 Sample Answers

### "Walk me through your biggest project"

> "I led a reconciliation project processing 20 million daily transactions. We had a 2% mismatch between front-end and data warehouse systems, and simple joins would timeout.
>
> **Challenge**: Volume was massive, date formats varied across systems, and pinpointing problems was nearly impossible.
>
> **Solution**: I partitioned tables by date and indexed join keys to speed up queries. Used SAS Hash Objects for O(1) lookups instead of expensive table scans. Built a Python script to analyze API logs, which revealed peak-hour timeouts during 10-11 AM.
>
> **Result**: Improved accuracy from 98% to 99.98%. Audit signed off on the environment, and I documented all quirks in a shared wiki for future reference."

### "How do you handle large-scale data?"

> "I follow a few key principles:
>
> 1. **Partition and index** - Never query full tables when you can partition by date or region
> 2. **Right tool for the job** - Hash objects for lookups, chunked processing for files larger than RAM
> 3. **ELT over ETL** - Load raw data first, transform later. Preserves originals for debugging.
> 4. **Profile before optimizing** - Use fullstimer in SAS or %%timeit in Python to find actual bottlenecks"

---

## 📝 Pre-Interview Checklist

### Day Before
- [ ] Review job description and required skills
- [ ] Research company's data stack and recent news
- [ ] Prepare 3-5 STAR stories
- [ ] Test video/audio setup
- [ ] Prepare questions to ask interviewer

### Day Of
- [ ] Quiet location, good lighting
- [ ] Water and notes nearby
- [ ] Close unnecessary applications
- [ ] Join 5 minutes early
- [ ] Have resume and job description visible

### Questions to Ask Interviewer
- "What does a typical day look like for this role?"
- "What are the biggest data challenges the team faces?"
- "How is success measured for this position?"
- "What's the tech stack for the data platform?"
- "What opportunities are there for growth?"

---

## 📚 Recommended Resources

| Resource | Type | Focus |
|----------|------|-------|
| LeetCode Database | Practice | SQL |
| Ace the Data Science Interview | Book | All topics |
| Designing Data-Intensive Apps | Book | System Design |
| StatQuest (YouTube) | Video | Statistics |
| Kaggle | Practice | ML Projects |
