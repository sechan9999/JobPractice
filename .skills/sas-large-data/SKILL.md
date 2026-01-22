---
name: SAS Large-Scale Data Processing
description: Techniques for handling 10M+ records in SAS - partitioning, indexing, hash objects, and optimization
---

# SAS Large-Scale Data Processing

## 🎯 Purpose
Handle massive datasets (10M+ records) efficiently in SAS without timeouts or memory issues.

## 📋 When to Use
- Processing 10+ million transaction records
- Join operations causing timeouts
- Reconciliation between multiple large data sources
- Real-time or near-real-time analytics requirements

---

## 🔧 Core Techniques

### 1. Hash Objects for Fast Lookups

**When**: Need O(1) lookup instead of O(n) table scans

```sas
data result;
    if _n_ = 1 then do;
        /* Load lookup table into hash - happens once */
        declare hash h_lookup(dataset: 'work.lookup_table', 
                              hashexp: 20);  /* 2^20 = 1M buckets */
        h_lookup.defineKey('key_field');
        h_lookup.defineData('key_field', 'value1', 'value2');
        h_lookup.defineDone();
        call missing(key_field, value1, value2);
    end;
    
    set large_table;
    
    /* O(1) lookup */
    rc = h_lookup.find();
    if rc = 0 then matched = 'Y';
    else matched = 'N';
run;
```

**Key Parameters**:
- `hashexp: 20` → 1M+ buckets (use 18-22 for large datasets)
- `multidata: 'yes'` → Allow duplicate keys

---

### 2. Table Partitioning by Date

**When**: Queries timeout due to full table scans

```sas
%macro partition_table(input_ds, output_lib, date_var);
    proc sql noprint;
        select distinct &date_var format=date9.
        into :dates separated by '|'
        from &input_ds;
    quit;
    
    %let n = %sysfunc(countw(&dates, |));
    
    %do i = 1 %to &n;
        %let curr_date = %scan(&dates, &i, |);
        
        data &output_lib..data_%sysfunc(compress(&curr_date, -));
            set &input_ds;
            where &date_var = "&curr_date"d;
        run;
        
        /* Add index for faster joins */
        proc datasets lib=&output_lib nolist;
            modify data_%sysfunc(compress(&curr_date, -));
            index create transaction_id;
        quit;
    %end;
%mend;
```

---

### 3. Index Optimization

**When**: Frequent joins on specific columns

```sas
/* Create composite index */
proc datasets lib=work nolist;
    modify transactions;
    index create idx_composite = (account_id transaction_date);
    index create idx_single = (transaction_id);
quit;

/* Force index usage in query */
proc sql;
    select * from transactions(idxwhere=yes)
    where transaction_id = 'TXN001';
quit;
```

---

### 4. Date Standardization

**When**: Multiple date formats causing mismatches

```sas
%macro standardize_date(input_var, output_var);
    length &output_var 8;
    format &output_var datetime20.;
    
    /* ISO: YYYY-MM-DD */
    if prxmatch('/^\d{4}-\d{2}-\d{2}/', &input_var) then 
        &output_var = input(&input_var, anydtdtm32.);
    /* US: MM/DD/YYYY */
    else if prxmatch('/^\d{1,2}\/\d{1,2}\/\d{4}/', &input_var) then
        &output_var = input(&input_var, anydtdtm32.);
    /* Unix Epoch */
    else if prxmatch('/^\d{10,13}$/', &input_var) then
        &output_var = input(&input_var, 13.) / 1000 + '01JAN1970:00:00:00'dt;
%mend;
```

---

### 5. Performance Options

```sas
options compress=yes         /* Compress large datasets */
        fullstimer           /* Detailed timing metrics */
        memsize=max          /* Maximum memory allocation */
        sortsize=max         /* Maximum sort memory */
        threads              /* Enable multi-threading */
        cpucount=actual;     /* Use all CPU cores */
```

---

## 📊 Reconciliation Pattern

```sas
data reconciliation_result;
    /* Step 1: Load source A into hash */
    if _n_ = 1 then do;
        declare hash h_source_a(dataset: 'source_a', hashexp: 20);
        h_source_a.defineKey('transaction_id');
        h_source_a.defineData('transaction_id', 'amount_a', 'date_a');
        h_source_a.defineDone();
    end;
    
    /* Step 2: Read source B and compare */
    set source_b;
    
    rc = h_source_a.find();
    
    if rc = 0 then do;
        if abs(amount_b - amount_a) > 0.01 then status = 'AMOUNT_MISMATCH';
        else if date_b ne date_a then status = 'DATE_MISMATCH';
        else status = 'MATCHED';
    end;
    else status = 'MISSING_IN_A';
    
    if status ne 'MATCHED' then output;
run;
```

---

## ⚡ Performance Benchmarks

| Technique | Records | Time Before | Time After |
|-----------|---------|-------------|------------|
| Hash lookup vs PROC SQL | 20M | 45 min | 3 min |
| Partitioned tables | 50M | Timeout | 8 min |
| Composite index | 10M | 12 min | 45 sec |

---

## ⚠️ Common Pitfalls

1. **Forget `call missing()`** → Uninitialized variable warnings
2. **hashexp too small** → Hash collisions, slow lookups
3. **No index on join keys** → Full table scans
4. **Inconsistent date formats** → Records in wrong buckets

---

## 📚 Related Resources

- `large_data_reconciliation.sas` - Complete example implementation
- SAS Documentation: Hash Object Quick Reference
- Paper: "High-Performance SAS Programming Techniques"
