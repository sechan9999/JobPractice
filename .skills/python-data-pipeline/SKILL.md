---
name: Python Data Pipeline Standards
description: Best practices for ETL, pandas optimization, API integration, and data pipeline architecture
---

# Python Data Pipeline Standards

## 🎯 Purpose
Build efficient, maintainable, and scalable data pipelines in Python.

## 📋 When to Use
- ETL/ELT pipeline development
- API data integration
- Large DataFrame processing
- Real-time data streaming

---

## 🔧 Core Patterns

### 1. ELT vs ETL Approach

**ELT (Recommended for troubleshooting)**:
```python
# 1. EXTRACT: Get raw data as-is
raw_data = pd.read_csv('source.csv', dtype=str)  # Keep everything as string
raw_data['_load_timestamp'] = datetime.now()
raw_data['_source_file'] = 'source.csv'

# 2. LOAD: Save raw to staging (preserve originals)
raw_data.to_parquet('staging/raw_data.parquet')

# 3. TRANSFORM: Clean in separate step
clean_data = transform_data(raw_data)
clean_data.to_parquet('warehouse/clean_data.parquet')
```

**Benefits**:
- Raw data preserved for debugging
- Can re-transform without re-extracting
- Full audit trail

---

### 2. Pandas Optimization for Large Data

```python
import pandas as pd
import numpy as np

# ✅ Use appropriate dtypes
dtype_map = {
    'id': 'int32',           # Not int64 if < 2B records
    'amount': 'float32',     # Not float64 if precision OK
    'category': 'category',  # For low-cardinality strings
    'flag': 'bool'           # Not object
}
df = pd.read_csv('large.csv', dtype=dtype_map)

# ✅ Chunked processing for huge files
chunks = pd.read_csv('huge.csv', chunksize=100_000)
results = []
for chunk in chunks:
    processed = process_chunk(chunk)
    results.append(processed)
final_df = pd.concat(results)

# ✅ Use query() instead of boolean indexing
# Slower:
df[df['amount'] > 1000 & df['status'] == 'active']
# Faster:
df.query('amount > 1000 and status == "active"')

# ✅ Vectorized operations
# Slower (apply):
df['new_col'] = df['col'].apply(lambda x: x * 2)
# Faster (vectorized):
df['new_col'] = df['col'] * 2
```

---

### 3. API Integration Pattern

```python
import requests
from typing import Generator
import time
from dataclasses import dataclass

@dataclass
class APIConfig:
    base_url: str
    api_key: str
    rate_limit: float = 0.5  # seconds between calls
    max_retries: int = 3

class APIClient:
    def __init__(self, config: APIConfig):
        self.config = config
        self.session = requests.Session()
        self.session.headers['Authorization'] = f'Bearer {config.api_key}'
    
    def fetch_with_retry(self, endpoint: str) -> dict:
        """Fetch with exponential backoff retry."""
        for attempt in range(self.config.max_retries):
            try:
                response = self.session.get(
                    f'{self.config.base_url}/{endpoint}',
                    timeout=30
                )
                response.raise_for_status()
                time.sleep(self.config.rate_limit)
                return response.json()
            except requests.RequestException as e:
                wait_time = 2 ** attempt
                logging.warning(f'Attempt {attempt + 1} failed: {e}. Waiting {wait_time}s')
                time.sleep(wait_time)
        raise Exception(f'Failed after {self.config.max_retries} attempts')
    
    def fetch_paginated(self, endpoint: str) -> Generator[dict, None, None]:
        """Generator for paginated API responses."""
        page = 1
        while True:
            data = self.fetch_with_retry(f'{endpoint}?page={page}')
            if not data.get('results'):
                break
            yield from data['results']
            page += 1
```

---

### 4. Data Validation Pipeline

```python
from pydantic import BaseModel, validator
from typing import Optional
from datetime import date

class TransactionRecord(BaseModel):
    transaction_id: str
    amount: float
    transaction_date: date
    account_id: str
    status: str
    
    @validator('amount')
    def amount_must_be_positive(cls, v):
        if v < 0:
            raise ValueError('Amount must be positive')
        return round(v, 2)
    
    @validator('status')
    def status_must_be_valid(cls, v):
        valid_statuses = {'pending', 'completed', 'failed', 'refunded'}
        if v.lower() not in valid_statuses:
            raise ValueError(f'Status must be one of {valid_statuses}')
        return v.lower()

def validate_dataframe(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Validate DataFrame and separate valid/invalid records."""
    valid_records = []
    invalid_records = []
    
    for idx, row in df.iterrows():
        try:
            record = TransactionRecord(**row.to_dict())
            valid_records.append(record.dict())
        except Exception as e:
            invalid_records.append({**row.to_dict(), '_error': str(e)})
    
    return pd.DataFrame(valid_records), pd.DataFrame(invalid_records)
```

---

### 5. Logging & Monitoring

```python
import logging
from datetime import datetime
import json

class PipelineLogger:
    def __init__(self, pipeline_name: str):
        self.pipeline_name = pipeline_name
        self.start_time = None
        self.metrics = {}
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(f'logs/{pipeline_name}_{datetime.now():%Y%m%d}.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(pipeline_name)
    
    def start(self):
        self.start_time = datetime.now()
        self.logger.info(f'Pipeline {self.pipeline_name} started')
    
    def log_metric(self, name: str, value: any):
        self.metrics[name] = value
        self.logger.info(f'Metric: {name} = {value}')
    
    def complete(self, status: str = 'SUCCESS'):
        duration = (datetime.now() - self.start_time).total_seconds()
        self.metrics['duration_seconds'] = duration
        self.metrics['status'] = status
        
        self.logger.info(f'Pipeline completed: {json.dumps(self.metrics)}')
```

---

## 📁 Project Structure

```
data_pipeline/
├── src/
│   ├── __init__.py
│   ├── extractors/         # Data source connectors
│   ├── transformers/       # Business logic
│   ├── loaders/            # Output writers
│   └── utils/              # Helpers
├── config/
│   ├── settings.py         # Configuration
│   └── .env               # Secrets (gitignored)
├── tests/
│   ├── test_extractors.py
│   └── test_transformers.py
├── logs/
├── staging/                # Raw data (gitignored)
├── output/                 # Processed data
└── requirements.txt
```

---

## ⚡ Performance Tips

| Technique | Speedup |
|-----------|---------|
| Use `category` dtype for strings | 5-10x memory reduction |
| `pd.read_parquet` vs CSV | 3-5x faster reads |
| Chunked processing | Handles files > RAM |
| `numba` JIT compilation | 10-100x for numeric ops |
| `dask` for parallel processing | Linear scaling with cores |

---

## ⚠️ Common Pitfalls

1. **Loading entire file into memory** → Use chunking or Dask
2. **String columns as object dtype** → Use category for efficiency
3. **No error handling in API calls** → Always retry with backoff
4. **Missing data validation** → Use Pydantic for type safety
5. **No logging** → Can't debug production issues

---

## 📚 Related Resources

- `api_glitch_detector.py` - API analysis example
- Pandas best practices documentation
- Real Python: Data Engineering tutorials
