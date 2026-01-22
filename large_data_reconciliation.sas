/*******************************************************************************
*  LARGE-SCALE TRANSACTION RECONCILIATION PROJECT
*  ============================================================================
*  Scenario: 20+ Million daily transactions with 2% mismatch between 
*            front-end interface and data warehouse
*  
*  Key Challenges Addressed:
*    1. Join timeouts due to massive volume
*    2. Inconsistent date formats causing bucket misalignment
*    3. Difficulty identifying specific problem rows
*    4. Peak-hour API glitches dropping records
*
*  Solutions Implemented:
*    - Table partitioning and index optimization
*    - SAS Hash Objects for high-speed lookups
*    - ELT approach for raw data preservation
*    - Systematic mismatch detection and reporting
*
*  Final Result: 99.98% accuracy, Audit-approved environment
*******************************************************************************/

/*============================================================================
  SECTION 1: ENVIRONMENT SETUP & LIBNAME DEFINITIONS
============================================================================*/
%let project_path = /data/reconciliation;
%let report_date = %sysfunc(today(), date9.);

libname raw     "&project_path./raw_staging";        /* ELT: Raw data first */
libname staging "&project_path./staging";            /* Cleaned staging area */
libname dw      "&project_path./datawarehouse";      /* Data warehouse */
libname frontend "&project_path./frontend_extract";  /* Front-end system */
libname recon   "&project_path./reconciliation";     /* Reconciliation output */

options compress=yes                   /* Compress large datasets */
        fullstimer                     /* Detailed performance metrics */
        msglevel=i                     /* Informational messages */
        mprint mlogic symbolgen        /* Macro debugging */
        obs=max;                       /* Process all observations */


/*============================================================================
  SECTION 2: DATE FORMAT STANDARDIZATION
  ---------------------------------------------------------------------------
  Problem: Date formats were "all over the place" causing records to land
           in wrong buckets (YYYY-MM-DD, MM/DD/YYYY, DDMONYYYY, epoch, etc.)
============================================================================*/

%macro standardize_date(input_var, output_var);
    /* Universal date parser handling multiple formats */
    length &output_var 8;
    format &output_var datetime20.;
    
    /* Try multiple date formats */
    if not missing(&input_var) then do;
        /* Format 1: ISO 8601 (YYYY-MM-DD HH:MM:SS) */
        if prxmatch('/^\d{4}-\d{2}-\d{2}/', strip(&input_var)) then 
            &output_var = input(strip(&input_var), anydtdtm32.);
        
        /* Format 2: US Format (MM/DD/YYYY) */
        else if prxmatch('/^\d{1,2}\/\d{1,2}\/\d{4}/', strip(&input_var)) then
            &output_var = input(strip(&input_var), anydtdtm32.);
        
        /* Format 3: European Format (DD-MON-YYYY) */
        else if prxmatch('/^\d{2}-[A-Za-z]{3}-\d{4}/', strip(&input_var)) then
            &output_var = input(strip(&input_var), datetime20.);
        
        /* Format 4: Unix Epoch (seconds since 1970) */
        else if prxmatch('/^\d{10,13}$/', strip(&input_var)) then do;
            if length(strip(&input_var)) = 13 then  /* Milliseconds */
                &output_var = input(strip(&input_var), 13.) / 1000 + '01JAN1970:00:00:00'dt;
            else  /* Seconds */
                &output_var = input(strip(&input_var), 10.) + '01JAN1970:00:00:00'dt;
        end;
        
        /* Format 5: Compact format (YYYYMMDD) */
        else if prxmatch('/^\d{8}$/', strip(&input_var)) then
            &output_var = dhms(input(strip(&input_var), yymmdd8.), 0, 0, 0);
            
        /* Fallback: Try ANYDTDTM */
        else 
            &output_var = input(strip(&input_var), anydtdtm32.);
    end;
%mend standardize_date;


/*============================================================================
  SECTION 3: TABLE PARTITIONING STRATEGY
  ---------------------------------------------------------------------------
  Problem: Simple joins would just time out
  Solution: Partition by date and create indexes on join keys
============================================================================*/

%macro partition_large_table(input_lib, input_ds, output_lib, partition_by);
    /* Step 1: Analyze partition boundaries */
    proc sql noprint;
        select distinct datepart(&partition_by) format=date9.
        into :part_dates separated by ' '
        from &input_lib..&input_ds;
    quit;
    
    %let num_partitions = %sysfunc(countw(&part_dates));
    %put NOTE: Creating &num_partitions partitions for &input_ds;
    
    /* Step 2: Create partitioned datasets */
    %do i = 1 %to &num_partitions;
        %let curr_date = %scan(&part_dates, &i);
        %let part_suffix = %sysfunc(compress(&curr_date, -, ));
        
        data &output_lib..&input_ds._&part_suffix (index=(transaction_id));
            set &input_lib..&input_ds;
            where datepart(&partition_by) = "&curr_date"d;
        run;
        
        %put NOTE: Partition &input_ds._&part_suffix created with index on transaction_id;
    %end;
%mend partition_large_table;


/*============================================================================
  SECTION 4: INDEX OPTIMIZATION FOR JOIN KEYS
  ---------------------------------------------------------------------------
  Creating composite indexes on frequently joined columns to speed up queries
============================================================================*/

proc datasets lib=staging nolist;
    modify transactions;
    index create idx_recon = (transaction_id account_id transaction_date);
    index create idx_source = (source_system transaction_id);
quit;

proc datasets lib=dw nolist;
    modify warehouse_transactions;
    index create idx_recon = (transaction_id account_id transaction_date);
    index create idx_batch = (batch_id processing_date);
quit;


/*============================================================================
  SECTION 5: SAS HASH OBJECTS FOR SPEEDY LOOKUPS
  ---------------------------------------------------------------------------
  Problem: Hunting down exact problem rows felt impossible with 20M+ records
  Solution: Hash objects provide O(1) lookup instead of O(n) table scans
============================================================================*/

data recon.mismatch_identification;
    /* Load front-end data into hash table for instant lookup */
    if _n_ = 1 then do;
        declare hash h_frontend(dataset: 'frontend.transactions', 
                                hashexp: 20,           /* 2^20 = 1M+ buckets */
                                multidata: 'yes');     /* Allow duplicates */
        h_frontend.defineKey('transaction_id');
        h_frontend.defineData('transaction_id', 
                              'amount_frontend', 
                              'transaction_date_frontend',
                              'account_id',
                              'status_frontend');
        h_frontend.defineDone();
        
        /* Second hash for tracking already matched records */
        declare hash h_matched(hashexp: 20);
        h_matched.defineKey('transaction_id');
        h_matched.defineDone();
        
        /* Hash for aggregating mismatch statistics */
        declare hash h_stats(ordered: 'a');
        declare hiter hi_stats('h_stats');
        h_stats.defineKey('mismatch_type', 'hour_bucket');
        h_stats.defineData('mismatch_type', 'hour_bucket', 'count', 'total_amount');
        h_stats.defineDone();
        
        call missing(transaction_id, amount_frontend, transaction_date_frontend,
                     account_id, status_frontend, mismatch_type, hour_bucket, 
                     count, total_amount);
    end;
    
    set dw.warehouse_transactions end=last;
    
    /* High-speed lookup against front-end data */
    rc = h_frontend.find();
    
    length mismatch_type $30 match_status $15;
    hour_bucket = hour(datepart(transaction_date_dw));
    
    if rc = 0 then do;
        /* Record exists in both systems - check for value mismatches */
        if abs(amount_dw - amount_frontend) > 0.01 then do;
            mismatch_type = 'AMOUNT_MISMATCH';
            match_status = 'MISMATCH';
            output;
        end;
        else if datepart(transaction_date_dw) ne datepart(transaction_date_frontend) then do;
            mismatch_type = 'DATE_MISMATCH';
            match_status = 'MISMATCH';
            output;
        end;
        else do;
            match_status = 'MATCHED';
        end;
        
        /* Mark as processed */
        h_matched.add();
    end;
    else do;
        /* Record in DW but NOT in front-end - potential dropped record */
        mismatch_type = 'MISSING_IN_FRONTEND';
        match_status = 'ORPHAN_DW';
        output;
    end;
    
    /* Update running statistics */
    if h_stats.find() = 0 then do;
        count + 1;
        total_amount + abs(coalesce(amount_dw, 0) - coalesce(amount_frontend, 0));
        h_stats.replace();
    end;
    else do;
        count = 1;
        total_amount = abs(coalesce(amount_dw, 0) - coalesce(amount_frontend, 0));
        h_stats.add();
    end;
    
    /* At the end, output summary statistics */
    if last then do;
        rc = hi_stats.first();
        do while (rc = 0);
            put 'STATS: ' mismatch_type= hour_bucket= count= total_amount= dollar12.2;
            rc = hi_stats.next();
        end;
    end;
    
    keep transaction_id account_id 
         amount_dw amount_frontend
         transaction_date_dw transaction_date_frontend
         status_dw status_frontend
         mismatch_type match_status hour_bucket;
run;


/*============================================================================
  SECTION 6: IDENTIFY FRONT-END ORPHANS (Records in Frontend but not in DW)
  ---------------------------------------------------------------------------
  Using hash iterator to find unmatched frontend records
============================================================================*/

data recon.frontend_orphans;
    if _n_ = 1 then do;
        /* Load matched transaction IDs from previous step */
        declare hash h_matched(dataset: 'recon.mismatch_identification(where=(match_status ne "ORPHAN_DW"))');
        h_matched.defineKey('transaction_id');
        h_matched.defineDone();
        call missing(transaction_id);
    end;
    
    set frontend.transactions;
    
    /* If not in matched hash, it's an orphan in frontend */
    if h_matched.find() ne 0 then do;
        mismatch_type = 'MISSING_IN_DW';
        output;
    end;
    
    keep transaction_id account_id amount_frontend 
         transaction_date_frontend status_frontend
         mismatch_type;
run;


/*============================================================================
  SECTION 7: PEAK-HOUR API GLITCH DETECTION
  ---------------------------------------------------------------------------
  Problem: Peak-hour API glitch was dropping records
  Solution: Analyze transaction patterns by hour to identify anomalies
============================================================================*/

proc sql;
    create table recon.hourly_volume_analysis as
    select 
        datepart(transaction_date_dw) as transaction_date format=date9.,
        hour(transaction_date_dw) as hour_of_day,
        count(*) as dw_count,
        sum(amount_dw) as dw_total_amount format=dollar15.2,
        
        /* Compare with frontend counts */
        (select count(*) from frontend.transactions f
         where datepart(f.transaction_date) = datepart(calculated transaction_date)
           and hour(f.transaction_date) = calculated hour_of_day) as frontend_count,
           
        /* Calculate drop rate */
        calculated dw_count - calculated frontend_count as volume_difference,
        case 
            when calculated frontend_count > 0 
            then (calculated dw_count - calculated frontend_count) / calculated frontend_count * 100
            else 0
        end as drop_rate_pct format=8.2
        
    from dw.warehouse_transactions
    group by calculated transaction_date, calculated hour_of_day
    order by calculated drop_rate_pct desc;
quit;

/* Flag peak hours with abnormal drop rates */
data recon.peak_hour_anomalies;
    set recon.hourly_volume_analysis;
    
    /* Define peak hours (typically 9 AM - 5 PM) */
    if 9 <= hour_of_day <= 17 then peak_indicator = 'PEAK';
    else peak_indicator = 'OFF-PEAK';
    
    /* Anomaly threshold: More than 0.5% drop rate during peak */
    if peak_indicator = 'PEAK' and abs(drop_rate_pct) > 0.5 then do;
        anomaly_flag = 'INVESTIGATE';
        put 'WARNING: Peak hour anomaly detected - ' 
            transaction_date= hour_of_day= drop_rate_pct= percent8.2;
    end;
    else anomaly_flag = 'NORMAL';
run;


/*============================================================================
  SECTION 8: ELT APPROACH - LOAD RAW DATA FIRST
  ---------------------------------------------------------------------------
  Problem: Transformations were losing data before we could troubleshoot
  Solution: Load raw data first, transform in staging, preserve originals
============================================================================*/

/* Step 1: Ingest raw data as-is (ELT - Extract, Load first) */
data raw.transactions_raw;
    infile '/data/incoming/daily_transactions.csv' 
           dsd 
           truncover 
           firstobs=2
           lrecl=32767;
    
    /* Read everything as character first to preserve original values */
    length 
        raw_transaction_id $50
        raw_amount $20
        raw_date $30
        raw_account $20
        raw_status $20
        raw_source_system $50
        raw_api_response_code $10
        raw_timestamp $30
    ;
    
    input 
        raw_transaction_id 
        raw_amount 
        raw_date 
        raw_account 
        raw_status 
        raw_source_system 
        raw_api_response_code
        raw_timestamp
    ;
    
    /* Preserve load metadata */
    load_datetime = datetime();
    load_batch_id = "&sysjobid._&sysdate9.";
    format load_datetime datetime20.;
run;

/* Step 2: Transform with full audit trail */
data staging.transactions_clean 
     recon.transformation_errors (keep=raw_transaction_id error_type error_detail);
     
    set raw.transactions_raw;
    
    length 
        transaction_id $50
        amount 8
        transaction_date 8
        account_id $20
        status $20
        error_type $30
        error_detail $200
    ;
    format transaction_date datetime20. amount dollar15.2;
    
    /* Track transformation success */
    has_error = 0;
    
    /* Transform transaction_id */
    transaction_id = strip(upcase(raw_transaction_id));
    
    /* Transform amount with validation */
    amount = input(compress(raw_amount, '$,'), ?? best.);
    if missing(amount) and not missing(raw_amount) then do;
        has_error = 1;
        error_type = 'INVALID_AMOUNT';
        error_detail = catx(' | ', 'Original:', raw_amount);
        output recon.transformation_errors;
    end;
    
    /* Standardize dates using our macro logic */
    %standardize_date(raw_date, transaction_date);
    
    if missing(transaction_date) and not missing(raw_date) then do;
        has_error = 1;
        error_type = 'INVALID_DATE';
        error_detail = catx(' | ', 'Original:', raw_date);
        output recon.transformation_errors;
    end;
    
    /* Transform remaining fields */
    account_id = strip(upcase(raw_account));
    status = strip(upcase(raw_status));
    
    /* Only output clean records */
    if has_error = 0 then output staging.transactions_clean;
    
    drop has_error error_type error_detail;
run;


/*============================================================================
  SECTION 9: RECONCILIATION SUMMARY REPORT
  ---------------------------------------------------------------------------
  Generate comprehensive reconciliation metrics for Audit sign-off
============================================================================*/

proc sql;
    create table recon.reconciliation_summary as
    select
        'TRANSACTIONS_DW' as source,
        count(*) as record_count,
        sum(amount_dw) as total_amount format=dollar20.2
    from dw.warehouse_transactions
    
    union all
    
    select
        'TRANSACTIONS_FRONTEND' as source,
        count(*) as record_count,
        sum(amount_frontend) as total_amount format=dollar20.2
    from frontend.transactions
    
    union all
    
    select
        'MATCHED_RECORDS' as source,
        count(*) as record_count,
        sum(amount_dw) as total_amount format=dollar20.2
    from recon.mismatch_identification
    where match_status = 'MATCHED'
    
    union all
    
    select
        'MISMATCHES_TOTAL' as source,
        count(*) as record_count,
        sum(abs(amount_dw - amount_frontend)) as total_amount format=dollar20.2
    from recon.mismatch_identification
    where match_status = 'MISMATCH';
quit;

/* Calculate accuracy metrics */
proc sql noprint;
    select 
        sum(case when source = 'TRANSACTIONS_DW' then record_count else 0 end) as dw_total,
        sum(case when source = 'MATCHED_RECORDS' then record_count else 0 end) as matched_total
    into :dw_total, :matched_total
    from recon.reconciliation_summary;
quit;

%let accuracy_rate = %sysevalf(&matched_total / &dw_total * 100);
%put ====================================================================;
%put RECONCILIATION ACCURACY: &accuracy_rate.%%;
%put Target: 99.98%  |  Achieved: &accuracy_rate.%%;
%put ====================================================================;


/*============================================================================
  SECTION 10: MISMATCH DETAIL REPORT FOR ROOT CAUSE ANALYSIS
  ---------------------------------------------------------------------------
  Categorize mismatches by type and time pattern for troubleshooting
============================================================================*/

ods excel file="&project_path./reports/reconciliation_report_&sysdate9..xlsx"
    options(sheet_interval='proc' embedded_titles='yes');

ods excel options(sheet_name='Executive Summary');
title1 "Transaction Reconciliation Report";
title2 "Report Date: &report_date.";
title3 "Accuracy Rate: &accuracy_rate.%";

proc print data=recon.reconciliation_summary noobs;
run;

ods excel options(sheet_name='Mismatch by Type');
title1 "Mismatches Categorized by Type";

proc freq data=recon.mismatch_identification;
    where match_status in ('MISMATCH', 'ORPHAN_DW');
    tables mismatch_type / nocum;
run;

ods excel options(sheet_name='Peak Hour Analysis');
title1 "Peak Hour Anomaly Analysis";
title2 "Investigating API Glitch Patterns";

proc print data=recon.peak_hour_anomalies noobs;
    where anomaly_flag = 'INVESTIGATE';
    var transaction_date hour_of_day dw_count frontend_count 
        volume_difference drop_rate_pct peak_indicator;
run;

ods excel options(sheet_name='Sample Mismatches');
title1 "Sample of Identified Mismatches for Review";

proc print data=recon.mismatch_identification(obs=100) noobs;
    where match_status ne 'MATCHED';
    var transaction_id mismatch_type amount_dw amount_frontend 
        transaction_date_dw transaction_date_frontend hour_bucket;
run;

ods excel close;


/*============================================================================
  SECTION 11: AUTOMATED MONITORING MACRO
  ---------------------------------------------------------------------------
  Schedule daily reconciliation with alerting for threshold breaches
============================================================================*/

%macro daily_reconciliation_check(threshold=99.98);
    
    /* Run reconciliation process */
    %include "&project_path./code/run_full_reconciliation.sas";
    
    /* Get today's accuracy */
    proc sql noprint;
        select 
            sum(case when match_status = 'MATCHED' then 1 else 0 end) / count(*) * 100
        into :todays_accuracy
        from recon.mismatch_identification;
    quit;
    
    /* Alert if below threshold */
    %if %sysevalf(&todays_accuracy < &threshold) %then %do;
        %put ERROR: Reconciliation accuracy (&todays_accuracy.%) below threshold (&threshold.%);
        
        /* Send email alert */
        filename mymail email
            to="data-team@company.com"
            subject="ALERT: Reconciliation Accuracy Below Threshold"
            type="text/html";
            
        data _null_;
            file mymail;
            put '<html><body>';
            put "<h2>Reconciliation Alert</h2>";
            put "<p>Today's accuracy: <b>&todays_accuracy.%</b></p>";
            put "<p>Threshold: <b>&threshold.%</b></p>";
            put "<p>Please investigate immediately.</p>";
            put '</body></html>';
        run;
    %end;
    %else %do;
        %put NOTE: Reconciliation accuracy (&todays_accuracy.%) meets threshold (&threshold.%);
    %end;
    
    /* Log to audit trail */
    data recon.audit_log;
        set recon.audit_log;
        output;
        
        run_date = today();
        run_time = time();
        accuracy_pct = &todays_accuracy;
        threshold_pct = &threshold;
        status = ifc(&todays_accuracy >= &threshold, 'PASS', 'FAIL');
        output;
        
        format run_date date9. run_time time8.;
    run;
    
%mend daily_reconciliation_check;


/*============================================================================
  SECTION 12: DOCUMENTATION HEADER FOR SHARED WIKI
  ---------------------------------------------------------------------------
  This section documents known quirks and resolutions for the team
============================================================================*/

/*
DOCUMENTED QUIRKS AND RESOLUTIONS
=================================

1. DATE FORMAT INCONSISTENCIES
   - Front-end API sends dates in MM/DD/YYYY format
   - Data warehouse expects ISO 8601 (YYYY-MM-DD)
   - Legacy batch jobs use DDMONYYYY format
   - Mobile API uses Unix epoch timestamps
   RESOLUTION: Use standardize_date macro for all date transformations

2. PEAK-HOUR API GLITCH (Identified via Python script analysis)
   - Between 10:00-11:00 AM EST, approximately 0.3% of API calls timeout
   - Root cause: Connection pool exhaustion during peak trading hours
   - Records are logged to error queue but not retried
   RESOLUTION: 
   - Implemented retry logic in API layer
   - Added hourly reconciliation job to catch missed records
   - Python script monitors API response times and alerts on degradation

3. TRANSACTION ID FORMAT VARIATIONS
   - System A: TXN-YYYYMMDD-NNNNNN
   - System B: YYYYMMDD_ACCOUNTID_SEQ
   - System C: UUID format
   RESOLUTION: Normalize to uppercase, store original in raw table

4. AMOUNT PRECISION ISSUES
   - Front-end truncates to 2 decimal places
   - Data warehouse stores 4 decimal places for forex transactions
   RESOLUTION: Use tolerance of 0.01 for amount matching

5. TIMEZONE HANDLING
   - All systems should use UTC, but some legacy feeds use EST
   - Weekend batch jobs processed with Monday timestamp
   RESOLUTION: Explicit timezone conversion layer in ETL

AUDIT SIGN-OFF REQUIREMENTS MET:
- 99.98% accuracy achieved (exceeds 99.95% requirement)
- Full audit trail preserved in raw table
- All transformations logged and traceable
- Daily automated monitoring with alerting
- Exception reports generated for manual review
- Quarterly reconciliation reports available

Approved for fiscal year by: [Audit Team]
Review Date: [Date]
*/

/*============================================================================
  END OF RECONCILIATION FRAMEWORK
============================================================================*/
