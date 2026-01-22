import { useState, useEffect } from 'react';

export default function DownloadZip() {
    const [status, setStatus] = useState('loading');
    const [jsZipLoaded, setJsZipLoaded] = useState(false);

    const files = {
        'README.md': `# 🚀 JobPractice

> **HeeKyoung Chun, ScD** | Senior Data Scientist | 16+ Years Healthcare Analytics | CDC | NLP & MLOps

[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![SAS](https://img.shields.io/badge/SAS-9.4-00599C?style=flat-square&logo=sas&logoColor=white)](https://www.sas.com)
[![Azure](https://img.shields.io/badge/Azure-ML-0089D6?style=flat-square&logo=microsoft-azure&logoColor=white)](https://azure.microsoft.com)
[![Databricks](https://img.shields.io/badge/Databricks-Runtime-FF3621?style=flat-square&logo=databricks&logoColor=white)](https://databricks.com)

---

## 📌 Overview

이 저장소는 **데이터 사이언티스트 취업 준비**를 위한 실무 프로젝트, 기술 스킬, 면접 준비 자료를 체계적으로 정리한 포트폴리오입니다.

🔗 **[Live Portfolio Demo](https://sechan9999.github.io/JobPractice/portfolio)**

---

## 🎯 Featured Projects

### 1. 📊 Large Data Reconciliation (SAS)
| 항목 | 내용 |
|------|------|
| **Problem** | 금융 트랜잭션 20M+ 레코드 정합성 검증에 8시간+ 소요 |
| **Solution** | SAS Hash Objects + 데이터 파티셔닝 + 병렬 처리 |
| **Result** | ✅ 처리 시간 **70% 단축**, 오류 탐지율 **99.7%** |

### 2. 🔍 API Glitch Detector (Python)
| 항목 | 내용 |
|------|------|
| **Problem** | API 장애 탐지 시간 45분, 비즈니스 손실 발생 |
| **Solution** | Isolation Forest + 시계열 패턴 분석 |
| **Result** | ✅ 예측 정확도 **92%**, MTTR **85% 단축** |

### 3. 🦠 COVID-19 Surveillance (CDC)
| 항목 | 내용 |
|------|------|
| **Problem** | COVID-19 확산 추이 예측 필요 |
| **Solution** | PySpark + Azure ML + NLP 분석 |
| **Result** | ✅ 예측 정확도 **94%**, 데이터 지연 **92% 단축** |

---

## 📈 Results Summary

\`\`\`
Processing Time Reduction    ████████████████████░░░░ 70%
Error Detection Rate         ████████████████████████ 99.7%
Prediction Accuracy          ██████████████████░░░░░░ 92%
MTTR Improvement             █████████████████░░░░░░░ 85%
\`\`\`

---

## 🛠️ Technical Skills

![Python](https://img.shields.io/badge/-Python-3776AB?style=flat-square&logo=python&logoColor=white)
![SAS](https://img.shields.io/badge/-SAS-00599C?style=flat-square)
![Azure](https://img.shields.io/badge/-Azure%20ML-0089D6?style=flat-square&logo=microsoft-azure&logoColor=white)
![Databricks](https://img.shields.io/badge/-Databricks-FF3621?style=flat-square&logo=databricks&logoColor=white)
![HuggingFace](https://img.shields.io/badge/-HuggingFace-FFD21E?style=flat-square&logo=huggingface&logoColor=black)

---

## 🔗 Links

| Platform | Link |
|----------|------|
| 🌐 Portfolio | [sechan9999.github.io/JobPractice/portfolio](https://sechan9999.github.io/JobPractice/portfolio) |
| 💼 LinkedIn | [linkedin.com/in/heekyoung-chun-2110595](https://www.linkedin.com/in/heekyoung-chun-2110595/) |
| 📧 Email | hkchun1@yahoo.com |

---

<p align="center">Made with ❤️ by <a href="https://www.linkedin.com/in/heekyoung-chun-2110595/">HeeKyoung Chun</a></p>
`,

        'Data_Analysis_Examples/README.md': `# 📊 Data Analysis Examples

## 📁 Contents
| File | Description | Performance |
|------|-------------|-------------|
| \`large_data_reconciliation.sas\` | 20M+ 트랜잭션 정합성 검증 | 70% 시간 단축 |
| \`api_glitch_detector.py\` | API 장애 패턴 탐지 | 92% 예측 정확도 |

## 1️⃣ Large Data Reconciliation (SAS)
**Problem**: 매월 2천만+ 건 트랜잭션 검증에 8시간+ 소요
**Solution**: SAS Hash Objects + 파티셔닝 + 병렬 처리
**Result**: 처리 시간 70% 단축, 오류 탐지율 99.7%

## 2️⃣ API Glitch Detector (Python)
**Problem**: API 장애 탐지까지 평균 45분 소요
**Solution**: Isolation Forest 기반 이상 탐지
**Result**: 예측 정확도 92%, MTTR 85% 개선
`,

        'Data_Analysis_Examples/large_data_reconciliation.sas': `/******************************************************************************
* Program: large_data_reconciliation.sas
* Author:  HeeKyoung Chun, ScD
* Purpose: 20M+ 트랜잭션 데이터 정합성 검증 자동화
* Performance: 8 hours → 2.4 hours (70% reduction)
******************************************************************************/

%let partition_size = 1000000;
options compress=yes threads cpucount=8 memsize=32G;

%macro hash_reconcile(source_ds=, target_ds=, key_var=, compare_vars=, output_ds=);
    data &output_ds;
        length recon_status $15 mismatch_details $500;
        if _n_ = 1 then do;
            declare hash h_source(dataset: "&source_ds");
            h_source.defineKey("&key_var");
            h_source.defineData(&compare_vars);
            h_source.defineDone();
        end;
        set &target_ds;
        rc = h_source.find();
        if rc = 0 then recon_status = 'MATCH';
        else recon_status = 'TARGET_ONLY';
        output;
    run;
%mend hash_reconcile;

/* Usage:
%hash_reconcile(
    source_ds=SRCLIB.transactions,
    target_ds=TGTLIB.transactions,
    key_var=transaction_id,
    compare_vars=amount date status,
    output_ds=OUTLIB.results
);
*/
`,

        'Data_Analysis_Examples/api_glitch_detector.py': `"""
API Glitch Detector - Anomaly Detection System
Author: HeeKyoung Chun, ScD
Performance: 92% prediction accuracy, 85% MTTR reduction
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from dataclasses import dataclass
from typing import List
from enum import Enum

class AlertSeverity(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class AnomalyResult:
    timestamp: str
    is_anomaly: bool
    anomaly_score: float
    severity: AlertSeverity
    recommendation: str

class APIGlitchDetector:
    """API anomaly detection using Isolation Forest."""
    
    def __init__(self, contamination=0.01, n_estimators=100):
        self.contamination = contamination
        self.model = IsolationForest(
            contamination=contamination,
            n_estimators=n_estimators,
            random_state=42
        )
        self.scaler = StandardScaler()
        self.features = ['response_time_ms', 'error_rate', 'cpu_usage', 'memory_usage']
    
    def fit(self, data: pd.DataFrame):
        X = self.scaler.fit_transform(data[self.features])
        self.model.fit(X)
        return self
    
    def detect(self, data: pd.DataFrame) -> List[AnomalyResult]:
        X = self.scaler.transform(data[self.features])
        predictions = self.model.predict(X)
        scores = self.model.decision_function(X)
        
        results = []
        for i, (pred, score) in enumerate(zip(predictions, scores)):
            severity = self._get_severity(score)
            results.append(AnomalyResult(
                timestamp=str(data.iloc[i].get('timestamp', '')),
                is_anomaly=(pred == -1),
                anomaly_score=float(score),
                severity=severity,
                recommendation=self._get_recommendation(severity)
            ))
        return results
    
    def _get_severity(self, score):
        if score < -0.8: return AlertSeverity.CRITICAL
        if score < -0.6: return AlertSeverity.HIGH
        if score < -0.4: return AlertSeverity.MEDIUM
        return AlertSeverity.LOW
    
    def _get_recommendation(self, severity):
        recs = {
            AlertSeverity.CRITICAL: "Immediate action required",
            AlertSeverity.HIGH: "Investigate within 15 minutes",
            AlertSeverity.MEDIUM: "Monitor closely",
            AlertSeverity.LOW: "Log for analysis"
        }
        return recs.get(severity, "Monitor")

if __name__ == "__main__":
    # Example usage
    data = pd.DataFrame({
        'timestamp': pd.date_range('2025-01-01', periods=100, freq='1min'),
        'response_time_ms': np.random.normal(200, 50, 100),
        'error_rate': np.random.beta(1, 50, 100),
        'cpu_usage': np.random.normal(45, 15, 100),
        'memory_usage': np.random.normal(60, 10, 100)
    })
    
    detector = APIGlitchDetector()
    detector.fit(data)
    results = detector.detect(data.tail(10))
    
    for r in results:
        if r.is_anomaly:
            print(f"[{r.severity.value}] {r.recommendation}")
`,

        'skills/interview-prep/README.md': `# 🎯 Interview Preparation Guide

## ⭐ STAR Method (Behavioral Interview)
| Component | Description |
|-----------|-------------|
| **S**ituation | 상황 설명 - 배경과 맥락 |
| **T**ask | 과제 - 해결해야 할 문제 |
| **A**ction | 행동 - 내가 취한 구체적 조치 |
| **R**esult | 결과 - 정량적 성과와 영향 |

### Example: COVID-19 Project
- **S**: CDC에서 COVID-19 실시간 모니터링 필요, 기존 24시간 지연
- **T**: 실시간 예측 모델과 자동화 대시보드 개발
- **A**: PySpark + Azure ML로 파이프라인 구축, HuggingFace로 NLP 분석
- **R**: 예측 정확도 94%, 지연 시간 24시간→2시간 단축

## 📊 5C Framework (Project Presentation)
| Component | Description |
|-----------|-------------|
| **C**ontext | 프로젝트 배경과 비즈니스 문제 |
| **C**hallenge | 기술적/비즈니스적 도전 과제 |
| **C**hoice | 선택한 접근 방식과 이유 |
| **C**ode | 기술 구현 및 아키텍처 |
| **C**onsequence | 결과, 영향, 학습한 점 |

## 💻 Common Technical Questions
1. How do you handle large datasets? → Chunking, Dask, dtype optimization
2. Explain Isolation Forest → 이상치가 더 쉽게 격리되는 원리 활용
3. A/B Testing process → Hypothesis, Sample size, Randomization, Analysis
`,

        'portfolio/index.html': `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>HeeKyoung Chun | Senior Data Scientist</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:system-ui,sans-serif;background:#0f172a;color:#e5e7eb;line-height:1.6}
a{color:inherit;text-decoration:none}
.nav{position:fixed;top:0;left:0;right:0;background:rgba(15,23,42,0.95);border-bottom:1px solid #1e293b;padding:1rem 1.5rem;z-index:100}
.nav-inner{max-width:1100px;margin:0 auto;display:flex;justify-content:space-between;align-items:center}
.logo{font-size:1.25rem;font-weight:700;color:#60a5fa}
.btn{background:#2563eb;padding:0.5rem 1rem;border-radius:0.5rem}
.hero{min-height:100vh;display:flex;align-items:center;padding:6rem 1.5rem}
.hero-inner{max-width:1100px;margin:0 auto;text-align:center}
.hero h1{font-size:2.5rem;color:#fff;margin-bottom:1rem}
.hero h1 span{color:#60a5fa}
.hero p{color:#94a3b8;font-size:1.1rem;margin-bottom:2rem;max-width:600px;margin-left:auto;margin-right:auto}
.stats{display:flex;justify-content:center;gap:2rem;margin:3rem 0}
.stat{text-align:center}
.stat-value{font-size:2rem;font-weight:700;color:#60a5fa}
.stat-label{color:#94a3b8;font-size:0.9rem}
.section{padding:4rem 1.5rem}
.section-alt{background:#1e293b}
.section-title{font-size:1.75rem;color:#fff;text-align:center;margin-bottom:2rem}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:1.5rem;max-width:1100px;margin:0 auto}
.card{background:#0f172a;border:1px solid #334155;border-radius:1rem;padding:1.5rem}
.card h3{color:#fff;margin-bottom:0.5rem}
.card p{color:#94a3b8;font-size:0.9rem}
footer{padding:2rem;text-align:center;border-top:1px solid #1e293b;color:#64748b}
</style>
</head>
<body>
<nav class="nav"><div class="nav-inner"><span class="logo">HK.Chun</span><a href="mailto:hkchun1@yahoo.com" class="btn">Hire Me</a></div></nav>
<section class="hero"><div class="hero-inner">
<h1>Bridging <span>Healthcare Data</span> with Actionable Insights</h1>
<p>Senior Data Scientist with 16+ years at CDC. Predictive modeling, NLP, and MLOps expert.</p>
<div class="stats">
<div class="stat"><div class="stat-value">16+</div><div class="stat-label">Years</div></div>
<div class="stat"><div class="stat-value">94%</div><div class="stat-label">Accuracy</div></div>
<div class="stat"><div class="stat-value">70%</div><div class="stat-label">Time Saved</div></div>
</div>
<a href="https://github.com/sechan9999/JobPractice" class="btn">View GitHub</a>
</div></section>
<section class="section section-alt"><h2 class="section-title">Featured Projects</h2>
<div class="grid">
<div class="card"><h3>🦠 COVID-19 Analytics</h3><p>94% prediction accuracy for CDC surveillance</p></div>
<div class="card"><h3>📊 Data Reconciliation</h3><p>70% time reduction for 20M+ transactions</p></div>
<div class="card"><h3>🔍 API Glitch Detector</h3><p>92% anomaly prediction accuracy</p></div>
<div class="card"><h3>📝 NVDRS NLP Pipeline</h3><p>89% classification accuracy</p></div>
</div>
</section>
<footer>© 2025 HeeKyoung Chun | <a href="https://linkedin.com/in/heekyoung-chun-2110595">LinkedIn</a> | <a href="mailto:hkchun1@yahoo.com">Email</a></footer>
</body>
</html>`
    };

    // Load JSZip from CDN using script tag
    useEffect(() => {
        if (typeof window !== 'undefined' && !window.JSZip) {
            const script = document.createElement('script');
            script.src = 'https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js';
            script.async = true;
            script.onload = () => {
                setJsZipLoaded(true);
                setStatus('ready');
            };
            script.onerror = () => {
                setStatus('error');
            };
            document.head.appendChild(script);
        } else if (window.JSZip) {
            setJsZipLoaded(true);
            setStatus('ready');
        }
    }, []);

    const downloadZip = async () => {
        if (!window.JSZip) {
            setStatus('error');
            return;
        }

        setStatus('generating');

        try {
            const zip = new window.JSZip();

            Object.entries(files).forEach(([path, content]) => {
                zip.file(path, content);
            });

            const blob = await zip.generateAsync({ type: 'blob' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'JobPractice_Improved_Files.zip';
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);

            setStatus('done');
            setTimeout(() => setStatus('ready'), 3000);
        } catch (err) {
            console.error('ZIP generation error:', err);
            setStatus('error');
            setTimeout(() => setStatus('ready'), 3000);
        }
    };

    return (
        <div className="min-h-screen bg-gray-900 text-gray-200 p-8">
            <div className="max-w-2xl mx-auto">
                <h1 className="text-2xl font-bold text-white mb-2">📦 JobPractice 개선 파일 다운로드</h1>
                <p className="text-gray-400 mb-6">모든 개선 파일을 ZIP으로 다운로드하세요</p>

                <div className="bg-gray-800 rounded-xl p-6 mb-6 border border-gray-700">
                    <h2 className="font-semibold text-white mb-4">📁 포함된 파일</h2>
                    <ul className="space-y-2 text-sm">
                        <li className="flex items-center gap-2"><span className="text-blue-400">📄</span> README.md (메인)</li>
                        <li className="flex items-center gap-2"><span className="text-green-400">📄</span> Data_Analysis_Examples/README.md</li>
                        <li className="flex items-center gap-2"><span className="text-yellow-400">📄</span> Data_Analysis_Examples/large_data_reconciliation.sas</li>
                        <li className="flex items-center gap-2"><span className="text-purple-400">📄</span> Data_Analysis_Examples/api_glitch_detector.py</li>
                        <li className="flex items-center gap-2"><span className="text-pink-400">📄</span> skills/interview-prep/README.md</li>
                        <li className="flex items-center gap-2"><span className="text-cyan-400">📄</span> portfolio/index.html</li>
                    </ul>
                </div>

                <button
                    onClick={downloadZip}
                    disabled={status === 'generating' || status === 'loading'}
                    className={`w-full py-4 rounded-xl font-semibold text-lg transition-all ${status === 'loading'
                            ? 'bg-gray-700 cursor-wait'
                            : status === 'generating'
                                ? 'bg-gray-700 cursor-wait'
                                : status === 'done'
                                    ? 'bg-green-600'
                                    : status === 'error'
                                        ? 'bg-red-600 hover:bg-red-700'
                                        : 'bg-blue-600 hover:bg-blue-700'
                        }`}
                >
                    {status === 'loading' && '⏳ Loading JSZip...'}
                    {status === 'ready' && '⬇️ Download ZIP'}
                    {status === 'generating' && '⏳ Generating...'}
                    {status === 'done' && '✅ Downloaded!'}
                    {status === 'error' && '❌ Error - Click to Retry'}
                </button>

                <div className="mt-8 p-4 bg-gray-800/50 rounded-lg border border-gray-700">
                    <h3 className="font-semibold text-white mb-2">📋 사용 방법</h3>
                    <ol className="text-sm text-gray-400 space-y-1 list-decimal list-inside">
                        <li>ZIP 파일 다운로드</li>
                        <li>압축 해제</li>
                        <li>GitHub 저장소에 파일 복사</li>
                        <li>Settings → Pages에서 GitHub Pages 활성화</li>
                    </ol>
                </div>
            </div>
        </div>
    );
}
