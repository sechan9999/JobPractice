"""
================================================================================
📄 Real-World Document Processing with OCR
================================================================================
실무에서 사용하는 OCR 기반 문서 처리 워크플로우
- Invoice 처리
- Receipt 데이터 추출
- ID 카드/여권 파싱
- 의료 기록 분석
================================================================================
"""

import re
import json
from dataclasses import dataclass, asdict
from typing import Optional, List, Dict, Any
from datetime import datetime
from abc import ABC, abstractmethod

# ============================================================================
# 1. 기본 OCR 도구 (시뮬레이션)
# ============================================================================

class MockOCREngine:
    """
    실제 환경에서는 다음 라이브러리 사용:
    - pytesseract (Tesseract OCR)
    - easyocr
    - Azure Document Intelligence
    - Google Cloud Vision
    - AWS Textract
    """
    
    @staticmethod
    def extract_text(image_path: str) -> str:
        """이미지에서 텍스트 추출 (시뮬레이션)"""
        # 실제 구현 예시:
        # import pytesseract
        # from PIL import Image
        # return pytesseract.image_to_string(Image.open(image_path))
        
        # 데모용 샘플 텍스트 반환
        sample_texts = {
            "invoice": """
                INVOICE #INV-2024-0042
                Date: 2024-01-15
                
                Bill To:
                ABC Corporation
                123 Business St, Suite 100
                New York, NY 10001
                
                Items:
                1. Cloud Services (Monthly)      $1,200.00
                2. Support Package               $  500.00
                3. Data Storage (500GB)          $  150.00
                
                Subtotal:                        $1,850.00
                Tax (8.25%):                     $  152.63
                TOTAL DUE:                       $2,002.63
                
                Due Date: 2024-02-15
                Payment Terms: Net 30
            """,
            "receipt": """
                WALMART
                Store #4521
                123 Main Street
                Los Angeles, CA 90001
                
                Date: 01/20/2024 14:32
                
                GROCERY
                Milk 2% 1gal          $4.99
                Bread Whole Wheat     $3.49
                Eggs Large 12ct       $5.99
                Bananas 2.3lb         $1.84
                
                SUBTOTAL              $16.31
                TAX                   $0.00
                TOTAL                 $16.31
                
                VISA ****1234         $16.31
                
                Thank you for shopping!
            """,
            "id_card": """
                DRIVER LICENSE
                STATE OF CALIFORNIA
                
                DL NO: D1234567
                CLASS: C
                
                EXPIRES: 01-15-2028
                DOB: 03-22-1990
                
                NAME: SMITH, JOHN MICHAEL
                ADDRESS: 456 OAK AVENUE
                         SAN FRANCISCO CA 94102
                
                SEX: M  HAIR: BRN  EYES: BLU
                HGT: 5-11  WGT: 175
                
                RESTRICTIONS: NONE
            """,
        }
        
        for doc_type, text in sample_texts.items():
            if doc_type in image_path.lower():
                return text
        return sample_texts["invoice"]


# ============================================================================
# 2. 데이터 모델 정의
# ============================================================================

@dataclass
class InvoiceData:
    """Invoice 추출 데이터"""
    invoice_number: str
    invoice_date: str
    due_date: str
    vendor_name: Optional[str] = None
    customer_name: Optional[str] = None
    customer_address: Optional[str] = None
    items: List[Dict[str, Any]] = None
    subtotal: float = 0.0
    tax: float = 0.0
    total: float = 0.0
    payment_terms: Optional[str] = None
    confidence_score: float = 0.0


@dataclass
class ReceiptData:
    """Receipt 추출 데이터"""
    store_name: str
    store_address: Optional[str] = None
    transaction_date: str = None
    transaction_time: str = None
    items: List[Dict[str, Any]] = None
    subtotal: float = 0.0
    tax: float = 0.0
    total: float = 0.0
    payment_method: Optional[str] = None
    card_last_four: Optional[str] = None


@dataclass 
class IDCardData:
    """ID 카드 추출 데이터"""
    document_type: str
    document_number: str
    full_name: str
    date_of_birth: str
    expiry_date: str
    address: Optional[str] = None
    gender: Optional[str] = None
    additional_info: Dict[str, str] = None


# ============================================================================
# 3. Document Parser 추상 클래스
# ============================================================================

class DocumentParser(ABC):
    """문서 파서 기본 클래스"""
    
    def __init__(self, ocr_engine=None):
        self.ocr = ocr_engine or MockOCREngine()
    
    @abstractmethod
    def parse(self, image_path: str) -> Any:
        """문서 파싱 메인 메소드"""
        pass
    
    @abstractmethod
    def validate(self, data: Any) -> tuple[bool, List[str]]:
        """추출 데이터 검증"""
        pass
    
    def extract_text(self, image_path: str) -> str:
        """OCR로 텍스트 추출"""
        return self.ocr.extract_text(image_path)
    
    @staticmethod
    def clean_text(text: str) -> str:
        """텍스트 정규화"""
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    @staticmethod
    def extract_amount(text: str) -> float:
        """금액 추출"""
        match = re.search(r'\$?([\d,]+\.?\d*)', text)
        if match:
            return float(match.group(1).replace(',', ''))
        return 0.0


# ============================================================================
# 4. Invoice 파서
# ============================================================================

class InvoiceParser(DocumentParser):
    """Invoice 문서 파서"""
    
    # 정규식 패턴
    PATTERNS = {
        'invoice_number': r'(?:INVOICE|INV)[\s#:]*([A-Z0-9\-]+)',
        'date': r'(?:Date|DATE)[\s:]*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|\d{4}[-/]\d{1,2}[-/]\d{1,2})',
        'due_date': r'(?:Due Date|DUE DATE|Due)[\s:]*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|\d{4}[-/]\d{1,2}[-/]\d{1,2})',
        'total': r'(?:TOTAL|Total|TOTAL DUE|Amount Due)[\s:]*\$?([\d,]+\.?\d*)',
        'subtotal': r'(?:SUBTOTAL|Subtotal|Sub-?total)[\s:]*\$?([\d,]+\.?\d*)',
        'tax': r'(?:TAX|Tax|Sales Tax)[\s\(\d\.%\)]*[\s:]*\$?([\d,]+\.?\d*)',
        'payment_terms': r'(?:Payment Terms|Terms)[\s:]*([A-Za-z0-9\s]+)',
        'bill_to': r'(?:Bill To|BILL TO|Billed To)[\s:]*\n?([\s\S]*?)(?=\n\n|Items|Description)',
    }
    
    def parse(self, image_path: str) -> InvoiceData:
        """Invoice 파싱"""
        raw_text = self.extract_text(image_path)
        
        # 기본 정보 추출
        invoice_number = self._extract_pattern('invoice_number', raw_text) or "UNKNOWN"
        invoice_date = self._extract_pattern('date', raw_text) or ""
        due_date = self._extract_pattern('due_date', raw_text) or ""
        
        # 금액 추출
        total = self._extract_amount('total', raw_text)
        subtotal = self._extract_amount('subtotal', raw_text)
        tax = self._extract_amount('tax', raw_text)
        
        # 항목 추출
        items = self._extract_line_items(raw_text)
        
        # 고객 정보 추출
        bill_to = self._extract_pattern('bill_to', raw_text)
        customer_name, customer_address = self._parse_address_block(bill_to)
        
        # 신뢰도 계산
        confidence = self._calculate_confidence(invoice_number, invoice_date, total)
        
        return InvoiceData(
            invoice_number=invoice_number,
            invoice_date=invoice_date,
            due_date=due_date,
            customer_name=customer_name,
            customer_address=customer_address,
            items=items,
            subtotal=subtotal,
            tax=tax,
            total=total,
            payment_terms=self._extract_pattern('payment_terms', raw_text),
            confidence_score=confidence
        )
    
    def _extract_pattern(self, pattern_name: str, text: str) -> Optional[str]:
        """패턴으로 값 추출"""
        pattern = self.PATTERNS.get(pattern_name)
        if pattern:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return None
    
    def _extract_amount(self, pattern_name: str, text: str) -> float:
        """금액 패턴 추출"""
        value = self._extract_pattern(pattern_name, text)
        if value:
            return float(value.replace(',', ''))
        return 0.0
    
    def _extract_line_items(self, text: str) -> List[Dict[str, Any]]:
        """라인 아이템 추출"""
        items = []
        # 간단한 패턴: "설명 $금액" 형태
        pattern = r'^\s*\d*\.?\s*([A-Za-z\s\(\)]+)\s+\$?\s*([\d,]+\.?\d*)\s*$'
        
        for line in text.split('\n'):
            match = re.match(pattern, line.strip())
            if match:
                description = match.group(1).strip()
                amount = float(match.group(2).replace(',', ''))
                if description and amount > 0:
                    items.append({
                        'description': description,
                        'amount': amount
                    })
        return items
    
    def _parse_address_block(self, block: str) -> tuple[Optional[str], Optional[str]]:
        """주소 블록 파싱"""
        if not block:
            return None, None
        lines = [l.strip() for l in block.strip().split('\n') if l.strip()]
        if len(lines) >= 1:
            name = lines[0]
            address = ', '.join(lines[1:]) if len(lines) > 1 else None
            return name, address
        return None, None
    
    def _calculate_confidence(self, inv_no: str, date: str, total: float) -> float:
        """신뢰도 점수 계산"""
        score = 0.0
        if inv_no and inv_no != "UNKNOWN":
            score += 0.4
        if date:
            score += 0.3
        if total > 0:
            score += 0.3
        return round(score, 2)
    
    def validate(self, data: InvoiceData) -> tuple[bool, List[str]]:
        """Invoice 데이터 검증"""
        errors = []
        
        if not data.invoice_number or data.invoice_number == "UNKNOWN":
            errors.append("Invoice number is missing")
        if not data.invoice_date:
            errors.append("Invoice date is missing")
        if data.total <= 0:
            errors.append("Total amount is invalid")
        if data.subtotal > 0 and data.tax >= 0:
            expected_total = data.subtotal + data.tax
            if abs(data.total - expected_total) > 0.01:
                errors.append(f"Total mismatch: {data.total} vs calculated {expected_total}")
        
        return len(errors) == 0, errors


# ============================================================================
# 5. Receipt 파서
# ============================================================================

class ReceiptParser(DocumentParser):
    """영수증 파서"""
    
    def parse(self, image_path: str) -> ReceiptData:
        """Receipt 파싱"""
        raw_text = self.extract_text(image_path)
        lines = raw_text.strip().split('\n')
        
        # 가게 이름 (보통 첫 줄)
        store_name = lines[0].strip() if lines else "Unknown Store"
        
        # 날짜/시간 추출
        date_match = re.search(r'(\d{1,2}/\d{1,2}/\d{2,4})\s*(\d{1,2}:\d{2})?', raw_text)
        trans_date = date_match.group(1) if date_match else None
        trans_time = date_match.group(2) if date_match and date_match.group(2) else None
        
        # 아이템 추출
        items = []
        item_pattern = r'([A-Za-z\s\d\.]+?)\s+\$?([\d]+\.[\d]{2})'
        for match in re.finditer(item_pattern, raw_text):
            desc = match.group(1).strip()
            if not any(kw in desc.upper() for kw in ['SUBTOTAL', 'TAX', 'TOTAL', 'VISA', 'MASTERCARD']):
                items.append({
                    'description': desc,
                    'amount': float(match.group(2))
                })
        
        # 금액 추출
        total_match = re.search(r'TOTAL\s+\$?([\d]+\.[\d]{2})', raw_text, re.IGNORECASE)
        total = float(total_match.group(1)) if total_match else 0.0
        
        subtotal_match = re.search(r'SUBTOTAL\s+\$?([\d]+\.[\d]{2})', raw_text, re.IGNORECASE)
        subtotal = float(subtotal_match.group(1)) if subtotal_match else 0.0
        
        tax_match = re.search(r'TAX\s+\$?([\d]+\.[\d]{2})', raw_text, re.IGNORECASE)
        tax = float(tax_match.group(1)) if tax_match else 0.0
        
        # 결제 수단
        payment_match = re.search(r'(VISA|MASTERCARD|AMEX|DISCOVER)\s*\*+(\d{4})', raw_text, re.IGNORECASE)
        payment_method = payment_match.group(1) if payment_match else None
        card_last_four = payment_match.group(2) if payment_match else None
        
        return ReceiptData(
            store_name=store_name,
            transaction_date=trans_date,
            transaction_time=trans_time,
            items=items,
            subtotal=subtotal,
            tax=tax,
            total=total,
            payment_method=payment_method,
            card_last_four=card_last_four
        )
    
    def validate(self, data: ReceiptData) -> tuple[bool, List[str]]:
        """Receipt 데이터 검증"""
        errors = []
        if not data.store_name:
            errors.append("Store name is missing")
        if data.total <= 0:
            errors.append("Total is invalid")
        return len(errors) == 0, errors


# ============================================================================
# 6. ID 카드 파서
# ============================================================================

class IDCardParser(DocumentParser):
    """ID/여권/운전면허 파서"""
    
    def parse(self, image_path: str) -> IDCardData:
        """ID 카드 파싱"""
        raw_text = self.extract_text(image_path)
        
        # 문서 타입 감지
        doc_type = "UNKNOWN"
        if "DRIVER" in raw_text.upper() or "LICENSE" in raw_text.upper():
            doc_type = "DRIVER_LICENSE"
        elif "PASSPORT" in raw_text.upper():
            doc_type = "PASSPORT"
        elif "ID" in raw_text.upper() or "IDENTIFICATION" in raw_text.upper():
            doc_type = "ID_CARD"
        
        # 문서 번호
        doc_num_match = re.search(r'(?:DL NO|ID NO|PASSPORT NO|NO)[:\s]*([A-Z0-9]+)', raw_text, re.IGNORECASE)
        doc_number = doc_num_match.group(1) if doc_num_match else "UNKNOWN"
        
        # 이름
        name_match = re.search(r'NAME[:\s]*([A-Z\s,]+)', raw_text, re.IGNORECASE)
        full_name = name_match.group(1).strip() if name_match else "UNKNOWN"
        
        # 생년월일
        dob_match = re.search(r'(?:DOB|DATE OF BIRTH|BORN)[:\s]*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})', raw_text, re.IGNORECASE)
        dob = dob_match.group(1) if dob_match else ""
        
        # 만료일
        exp_match = re.search(r'(?:EXPIRES?|EXP|VALID UNTIL)[:\s]*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})', raw_text, re.IGNORECASE)
        expiry = exp_match.group(1) if exp_match else ""
        
        # 주소
        addr_match = re.search(r'ADDRESS[:\s]*\n?(.+?)(?=\n\n|SEX|HGT|$)', raw_text, re.IGNORECASE | re.DOTALL)
        address = addr_match.group(1).strip().replace('\n', ', ') if addr_match else None
        
        # 성별
        sex_match = re.search(r'SEX[:\s]*([MF])', raw_text, re.IGNORECASE)
        gender = "Male" if sex_match and sex_match.group(1).upper() == 'M' else "Female" if sex_match else None
        
        # 추가 정보
        additional = {}
        height_match = re.search(r'HGT[:\s]*([\d\-]+)', raw_text)
        if height_match:
            additional['height'] = height_match.group(1)
        weight_match = re.search(r'WGT[:\s]*(\d+)', raw_text)
        if weight_match:
            additional['weight'] = weight_match.group(1)
        
        return IDCardData(
            document_type=doc_type,
            document_number=doc_number,
            full_name=full_name,
            date_of_birth=dob,
            expiry_date=expiry,
            address=address,
            gender=gender,
            additional_info=additional if additional else None
        )
    
    def validate(self, data: IDCardData) -> tuple[bool, List[str]]:
        """ID 데이터 검증"""
        errors = []
        if data.document_number == "UNKNOWN":
            errors.append("Document number not found")
        if data.full_name == "UNKNOWN":
            errors.append("Name not found")
        if not data.expiry_date:
            errors.append("Expiry date not found")
        return len(errors) == 0, errors


# ============================================================================
# 7. Document Processing Agent
# ============================================================================

class DocumentProcessingAgent:
    """
    LLM 기반 문서 처리 에이전트
    실제 구현 시 OpenAI, Claude, 또는 로컬 LLM 사용
    """
    
    def __init__(self):
        self.parsers = {
            'invoice': InvoiceParser(),
            'receipt': ReceiptParser(),
            'id_card': IDCardParser(),
        }
        self.processing_history = []
    
    def detect_document_type(self, text: str) -> str:
        """문서 타입 자동 감지"""
        text_upper = text.upper()
        
        if any(kw in text_upper for kw in ['INVOICE', 'INV-', 'BILL TO', 'DUE DATE']):
            return 'invoice'
        elif any(kw in text_upper for kw in ['RECEIPT', 'STORE', 'THANK YOU FOR SHOPPING']):
            return 'receipt'
        elif any(kw in text_upper for kw in ['LICENSE', 'PASSPORT', 'DOB', 'EXPIRES']):
            return 'id_card'
        return 'unknown'
    
    def process_document(self, image_path: str, doc_type: str = None) -> Dict[str, Any]:
        """문서 처리 메인 메소드"""
        start_time = datetime.now()
        
        # OCR 텍스트 추출
        ocr = MockOCREngine()
        raw_text = ocr.extract_text(image_path)
        
        # 문서 타입 감지
        if not doc_type:
            doc_type = self.detect_document_type(raw_text)
        
        # 파서 선택 및 실행
        parser = self.parsers.get(doc_type)
        if not parser:
            return {
                'status': 'error',
                'message': f'Unknown document type: {doc_type}',
                'raw_text': raw_text
            }
        
        # 파싱
        parsed_data = parser.parse(image_path)
        
        # 검증
        is_valid, errors = parser.validate(parsed_data)
        
        # 결과 구성
        processing_time = (datetime.now() - start_time).total_seconds()
        
        result = {
            'status': 'success' if is_valid else 'partial',
            'document_type': doc_type,
            'data': asdict(parsed_data),
            'validation': {
                'is_valid': is_valid,
                'errors': errors
            },
            'metadata': {
                'processing_time_seconds': processing_time,
                'image_path': image_path,
                'timestamp': datetime.now().isoformat()
            }
        }
        
        self.processing_history.append(result)
        return result
    
    def batch_process(self, image_paths: List[str]) -> List[Dict[str, Any]]:
        """배치 처리"""
        results = []
        for path in image_paths:
            result = self.process_document(path)
            results.append(result)
        return results
    
    def export_to_json(self, output_path: str):
        """처리 결과 JSON 내보내기"""
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.processing_history, f, indent=2, ensure_ascii=False)


# ============================================================================
# 8. OCR 한계점 및 해결 방법
# ============================================================================

class OCRLimitationsDemo:
    """OCR 한계점과 해결 방법 데모"""
    
    @staticmethod
    def demonstrate_limitations():
        """OCR 한계점 설명"""
        print("""
╔══════════════════════════════════════════════════════════════════════╗
║                     ⚠️  OCR 한계점 및 해결 방법                        ║
╠══════════════════════════════════════════════════════════════════════╣

📍 1. 이미지 품질 문제
   ├─ 문제: 저해상도, 흐림, 왜곡
   ├─ 해결: 전처리 (이진화, 노이즈 제거, 기울기 보정)
   └─ 코드: cv2.threshold(), cv2.GaussianBlur()

📍 2. 복잡한 레이아웃
   ├─ 문제: 다단 구조, 표, 혼합 콘텐츠
   ├─ 해결: Layout Analysis (레이아웃 분석) 선행
   └─ 도구: LayoutParser, Document AI

📍 3. 손글씨 인식
   ├─ 문제: 개인별 필체 차이
   ├─ 해결: 손글씨 전용 모델 (Azure Form Recognizer)
   └─ 대안: Human-in-the-loop 검증

📍 4. 다국어/특수 문자
   ├─ 문제: 언어별 인식률 차이
   ├─ 해결: 언어별 모델 또는 다국어 모델
   └─ 한국어: Tesseract 'kor' / CLOVA OCR

📍 5. 신뢰도 관리
   ├─ 문제: OCR 결과의 확신도 부재
   ├─ 해결: 신뢰도 점수 기반 분기 처리
   └─ 방법: 낮은 신뢰도 → 수동 검토 큐

╠══════════════════════════════════════════════════════════════════════╣
║                     💡 LLM + OCR 하이브리드 접근                        ║
╠══════════════════════════════════════════════════════════════════════╣

📌 워크플로우:
   1. OCR → Raw Text 추출
   2. LLM → 컨텍스트 이해 및 구조화
   3. 검증 → 비즈니스 룰 체크
   4. 보정 → 오류 수정 또는 수동 검토

📌 LLM 프롬프트 예시:
   "다음은 OCR로 추출한 Invoice 텍스트입니다.
    송장번호, 날짜, 총액을 JSON으로 추출해주세요.
    OCR 오류가 있다면 문맥에 맞게 보정해주세요."

╚══════════════════════════════════════════════════════════════════════╝
        """)


# ============================================================================
# 9. 메인 실행
# ============================================================================

def main():
    """메인 데모 실행"""
    print("=" * 70)
    print("📄 Document Processing with OCR - Demo")
    print("=" * 70)
    
    # Agent 생성
    agent = DocumentProcessingAgent()
    
    # 1. Invoice 처리
    print("\n🧾 [1] Invoice 처리")
    print("-" * 50)
    invoice_result = agent.process_document("sample_invoice.png", "invoice")
    print(json.dumps(invoice_result, indent=2, ensure_ascii=False))
    
    # 2. Receipt 처리
    print("\n🛒 [2] Receipt 처리")
    print("-" * 50)
    receipt_result = agent.process_document("sample_receipt.jpg", "receipt")
    print(json.dumps(receipt_result, indent=2, ensure_ascii=False))
    
    # 3. ID 카드 처리
    print("\n🪪 [3] ID Card 처리")
    print("-" * 50)
    id_result = agent.process_document("sample_id_card.png", "id_card")
    print(json.dumps(id_result, indent=2, ensure_ascii=False))
    
    # 4. OCR 한계점 설명
    print("\n" + "=" * 70)
    OCRLimitationsDemo.demonstrate_limitations()
    
    # 5. 결과 저장
    # agent.export_to_json("ocr_results.json")
    # print("\n✅ Results saved to ocr_results.json")


if __name__ == "__main__":
    main()
