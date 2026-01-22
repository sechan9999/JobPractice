---
name: Quality Assurance Checklists
description: Data validation, reconciliation testing, and QA procedures for data pipelines
---

# Quality Assurance Checklists

## 🎯 Purpose
Ensure data accuracy, completeness, and consistency across data pipelines and analytical outputs.

---

## ✅ Pre-Processing Checklist

### Source Data Validation
- [ ] **Row counts match** expected from source system
- [ ] **No duplicate primary keys** in source data
- [ ] **Date ranges are expected** (no future dates, no ancient dates)
- [ ] **Null/missing values** within acceptable thresholds
- [ ] **Data types** match schema expectations
- [ ] **File encoding** is correct (UTF-8, ASCII, etc.)

### Schema Validation
```python
def validate_schema(df: pd.DataFrame, expected_schema: dict) -> list:
    """Validate DataFrame against expected schema."""
    errors = []
    
    # Check required columns exist
    missing_cols = set(expected_schema.keys()) - set(df.columns)
    if missing_cols:
        errors.append(f"Missing columns: {missing_cols}")
    
    # Check data types
    for col, expected_type in expected_schema.items():
        if col in df.columns:
            actual_type = str(df[col].dtype)
            if expected_type not in actual_type:
                errors.append(f"Column {col}: expected {expected_type}, got {actual_type}")
    
    return errors
```

---

## ✅ Transformation Checklist

### Business Logic Validation
- [ ] **Calculations verified** with manual spot checks
- [ ] **Aggregations sum correctly** (group totals = grand total)
- [ ] **No data loss** during joins (count before == count after, or explained)
- [ ] **Lookup values** all found (no orphan foreign keys)
- [ ] **Date conversions** preserve timezone correctly

### Data Quality Metrics
```python
def calculate_quality_metrics(df: pd.DataFrame) -> dict:
    """Calculate comprehensive data quality metrics."""
    total_rows = len(df)
    total_cells = df.size
    
    return {
        'total_rows': total_rows,
        'total_columns': len(df.columns),
        'null_count': df.isnull().sum().sum(),
        'null_percentage': (df.isnull().sum().sum() / total_cells) * 100,
        'duplicate_rows': df.duplicated().sum(),
        'memory_usage_mb': df.memory_usage(deep=True).sum() / 1024 / 1024,
        'completeness_score': ((total_cells - df.isnull().sum().sum()) / total_cells) * 100
    }
```

---

## ✅ Reconciliation Checklist

### Cross-System Comparison
- [ ] **Record counts match** between systems (or variance explained)
- [ ] **Monetary totals match** (within acceptable tolerance)
- [ ] **Key fields identical** (IDs, dates, statuses)
- [ ] **Mismatch rate** below threshold (e.g., < 0.02%)
- [ ] **All exceptions documented** and categorized

### Reconciliation Report Template
```
============================================
RECONCILIATION REPORT
Date: [YYYY-MM-DD]
Systems: [Source A] vs [Source B]
============================================

SUMMARY
-------
Source A Records:     1,234,567
Source B Records:     1,234,550
Matched Records:      1,234,500  (99.995%)
Mismatches:                  50  (0.004%)
Missing in A:                17
Missing in B:                 0

MISMATCH BREAKDOWN
------------------
Amount Mismatch:      25 (50%)
Date Mismatch:        15 (30%)
Status Mismatch:      10 (20%)

TOP ISSUES
----------
1. Peak hour API drops (10:00-11:00 AM) - 25 records
2. Date format inconsistency - 15 records  
3. Manual adjustments not synced - 10 records

ACTION ITEMS
------------
[ ] Investigate API timeout during peak hours
[ ] Standardize date format in source system
[ ] Implement real-time sync for adjustments

SIGN-OFF
--------
Prepared by: [Name]
Reviewed by: [Name]
Approved by: [Name]
============================================
```

---

## ✅ Post-Processing Checklist

### Output Validation
- [ ] **Output file generated** in correct location
- [ ] **File size reasonable** (not empty, not unexpectedly large)
- [ ] **Format correct** (CSV, Parquet, JSON validated)
- [ ] **Encoding correct** for downstream systems
- [ ] **Timestamps current** (file date matches run date)

### Notification & Logging
- [ ] **Success/failure logged** with details
- [ ] **Stakeholders notified** of completion
- [ ] **Metrics captured** for trending
- [ ] **Exceptions reported** with context

---

## ✅ Audit Trail Requirements

### For Regulatory Compliance
```python
@dataclass
class AuditRecord:
    timestamp: datetime
    user_id: str
    action: str  # CREATE, UPDATE, DELETE, TRANSFORM
    table_name: str
    record_id: str
    before_value: Optional[dict]
    after_value: Optional[dict]
    pipeline_run_id: str
    
def log_audit_trail(records: list[AuditRecord], audit_table: str):
    """Log all changes to audit table."""
    df = pd.DataFrame([asdict(r) for r in records])
    df.to_sql(audit_table, engine, if_exists='append', index=False)
```

### Audit Checklist
- [ ] **All transformations logged** with before/after values
- [ ] **User/system identified** for each change
- [ ] **Timestamp with timezone** for each action
- [ ] **Audit logs immutable** (append-only)
- [ ] **Retention policy met** (7 years for financial data)

---

## 📊 Quality Thresholds

| Metric | Warning | Critical |
|--------|---------|----------|
| Null rate | > 5% | > 10% |
| Duplicate rate | > 0.1% | > 1% |
| Mismatch rate | > 0.5% | > 2% |
| Schema violations | Any | Any |
| Processing time | > 2x baseline | > 5x baseline |

---

## 🔄 Automated Testing

```python
import pytest

class TestDataPipeline:
    
    def test_no_null_primary_keys(self, processed_df):
        assert processed_df['transaction_id'].isnull().sum() == 0
    
    def test_amounts_are_positive(self, processed_df):
        assert (processed_df['amount'] >= 0).all()
    
    def test_dates_in_valid_range(self, processed_df):
        min_date = pd.Timestamp('2020-01-01')
        max_date = pd.Timestamp.now()
        assert (processed_df['date'] >= min_date).all()
        assert (processed_df['date'] <= max_date).all()
    
    def test_reconciliation_threshold(self, source_a, source_b):
        merged = source_a.merge(source_b, on='id', how='outer', indicator=True)
        mismatch_rate = (merged['_merge'] != 'both').mean()
        assert mismatch_rate < 0.0002, f"Mismatch rate {mismatch_rate:.4%} exceeds 0.02%"
```

---

## 📚 Related Resources

- ISO 8000 Data Quality Standards
- DAMA DMBOK Data Management Framework
- FDA 21 CFR Part 11 (for healthcare data)
