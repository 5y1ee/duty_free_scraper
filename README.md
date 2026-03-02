# 롯데면세점 주류 크롤러

Python으로 롯데면세점 웹사이트에서 주류 데이터를 수집하고 분석하는 프로젝트입니다.

## 🎯 특징

- ✅ **API 기반 크롤링** - 빠르고 안정적
- ✅ **품절 상품 필터링** - API 파라미터로 제어 가능
- ✅ **다양한 저장 형식** - JSON, CSV, SQLite
- ✅ **카테고리별 수집** - 위스키, 와인, 브랜디 등
- ✅ **핵심 정보 추출** - 필요한 정보만 간결하게
- ✅ **자동 폴더 정리** - output 폴더에 결과 저장

## 📦 설치 방법

```bash
# 가상환경 생성 (권장)
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Mac/Linux

# 패키지 설치
pip install --upgrade pip
pip install -r requirements.txt
```

## 🚀 빠른 시작

### 1. 기본 실행 (추천)

```bash
python scraper_api.py
```

실행 시 선택:
- **옵션 1**: 전체 상품 (품절 포함) - 데이터 분석용
- **옵션 2**: 품절 제외 - 실용적, 빠름

### 2. 기존 파일 정리

```bash
python cleanup.py
```

루트 디렉토리의 `.json`, `.csv`, `.db` 파일들을 `output/` 폴더로 이동합니다.

## 📁 출력 파일

모든 결과는 `output/` 폴더에 자동 저장됩니다:

### 전체 정보
- `output/lotte_api_products.json` - 모든 필드
- `output/lotte_api_products.csv` - 모든 필드
- `output/lotte_api.db` - SQLite DB

### 핵심 정보 (Essential)
- `output/lotte_products_essential.json` - 9개 핵심 필드
- `output/lotte_products_essential.csv` - 한글 헤더
- `output/lotte_essential.db` - 경량 DB

## 🎯 핵심 정보 필드

```json
{
  "product_no": "상품번호",
  "brand": "브랜드", 
  "name": "상품명",
  "price_regular": "정가(USD)",
  "price_sale": "할인가(USD)",
  "price_krw": "가격(원)",
  "discount_rate": "할인율",
  "is_sold_out": "품절 여부",
  "is_best": "베스트 여부"
}
```

## 📊 수집되는 전체 데이터

| 항목 | 설명 | 예시 |
|------|------|------|
| `product_no` | 상품 번호 | 20000842082 |
| `brand` | 브랜드명 | 글렌피딕 |
| `name` | 상품명 | 글렌피딕 18년... |
| `price_sale_usd` | 할인가 (USD) | $80.18 |
| `price_regular_usd` | 정가 (USD) | $145 |
| `price_krw` | 한화 가격 | 114,216원 |
| `discount_rate` | 할인율 | 45% |
| `image_url` | 이미지 URL | https://... |
| `flags` | 태그 | 면세단독, 베스트 |
| `is_adult` | 성인인증 | true/false |
| `is_sold_out` | 품절 여부 | true/false |
| `is_best` | 베스트 상품 | true/false |
| `is_new` | 신상품 | true/false |
| `is_dfs_only` | 면세점독점 | true/false |
| `scraped_at` | 수집 시간 | ISO 8601 |

## 🗂️ 프로젝트 구조

```
duty_free_scraper/
├── scraper_api.py          # API 크롤러 (메인, 추천)
├── scraper.py              # HTML 파싱 크롤러
├── scraper_selenium.py     # Selenium 크롤러  
├── scraper_html.py         # HTML 파싱 (대안)
├── api_examples.py         # API 사용 예제
├── cleanup.py              # 파일 정리 스크립트
├── requirements.txt        # 필요한 패키지
├── README.md              # 문서
├── .gitignore             # Git 제외 파일
└── output/                # 출력 폴더 (자동 생성)
    ├── *.json
    ├── *.csv
    └── *.db
```

## 📋 카테고리 코드

```python
CATEGORY_CODES = {
    '위스키': '10055924',
    '와인': '10055925',
    '샴페인_스파클링': '10055926',
    '브랜디_꼬냑': '10055927',
    '보드카_데킬라_럼_진': '10055928',
    '리큐르_기타주류': '10055929',
    '전통주': '10055930',
}
```

## 💡 사용 예제

### 예제 1: 기본 사용

```python
from scraper_api import LotteDFSApiScraper, CATEGORY_CODES

# 크롤러 생성 (output 폴더에 자동 저장)
scraper = LotteDFSApiScraper()

# 위스키 전체 수집
products = scraper.scrape_category(
    category_code=CATEGORY_CODES['위스키'],
    max_products=5000,  # 전체 수집
    delay=0.5,
    exclude_sold_out=False  # 품절 포함
)

# 저장 (전체 정보 + 핵심 정보)
scraper.save_to_json()
scraper.save_to_json_essential()
scraper.save_to_csv()
scraper.save_to_csv_essential()
scraper.save_to_sqlite()
scraper.save_to_sqlite_essential()
```

### 예제 2: 품절 제외하고 수집

```python
scraper = LotteDFSApiScraper()

# 품절 상품 제외 (so_YN=Y 파라미터 사용)
products = scraper.scrape_category(
    category_code=CATEGORY_CODES['위스키'],
    max_products=5000,
    exclude_sold_out=True  # ⭐ 품절 제외
)

# 핵심 정보만 저장
scraper.save_to_json_essential()
scraper.save_to_csv_essential()
```


### 예제 3: 여러 카테고리 수집

```python
scraper = LotteDFSApiScraper()

categories = ['위스키', '와인', '브랜디_꼬냑']
for category in categories:
    print(f"\n{category} 수집 중...")
    scraper.scrape_category(
        category_code=CATEGORY_CODES[category],
        max_products=100,
        exclude_sold_out=True
    )

scraper.save_to_sqlite('all_liquor.db')
```

### 예제 4: 데이터 분석

```python
import pandas as pd

# CSV 파일 읽기
df = pd.read_csv('output/lotte_products_essential.csv')

# 품절이 아닌 상품만
available = df[df['품절'] == '']

# 할인율 30% 이상
high_discount = df[df['할인율'].str.replace('%', '').astype(float) >= 30]

# 브랜드별 평균 가격
brand_avg = df.groupby('브랜드')['가격(원)'].mean()
print(brand_avg.head(10))
```

## 🗃️ 데이터베이스 조회

```python
from scraper_api import LotteDFSApiScraper

scraper = LotteDFSApiScraper()

# 품절 상품만 조회
sold_out = scraper.query_database(
    'output/lotte_essential.db',
    "SELECT * FROM products WHERE is_sold_out = 1"
)

# 할인율 높은 순
high_discount = scraper.query_database(
    'output/lotte_essential.db',
    "SELECT * FROM products ORDER BY discount_rate DESC LIMIT 10"
)

# 특정 브랜드 검색
glenfiddich = scraper.query_database(
    'output/lotte_essential.db',
    "SELECT * FROM products WHERE brand LIKE '%글렌피딕%'"
)
```
```

## ⚙️ 고급 설정

### 요청 간격 조절

```python
# 빠르게 (0.3초 간격)
products = scraper.scrape_category(
    category_code=CATEGORY_CODES['위스키'],
    max_products=100,
    delay=0.3
)

# 안전하게 (1초 간격)
products = scraper.scrape_category(
    category_code=CATEGORY_CODES['위스키'],
    max_products=100,
    delay=1.0
)
```

### 정렬 옵션

API 요청 시 정렬 방식 변경 가능:

- `ORD_QTY/DESC` - 판매량 높은 순
- `DSCNT_RT/DESC` - 할인율 높은 순
- `RSPRC/ASC` - 가격 낮은 순
- `RVWR_CNT/DESC` - 리뷰 많은 순

```python
# scraper_api.py의 params 수정
params = {
    'sort': 'DSCNT_RT/DESC',  # 할인율 높은 순으로 변경
    ...
}
```

## 📋 파일 구조

```
duty_free_scraper/
├── scraper_api.py          # API 크롤러 (추천)
├── scraper.py              # HTML 파싱 크롤러
├── scraper_selenium.py     # Selenium 크롤러
├── api_examples.py         # API 사용 예제
├── test_scraper.py         # 테스트 스크립트
├── query_examples.py       # 데이터베이스 조회 예제
├── requirements.txt        # 필요한 패키지
└── README.md              # 문서
```

## 🔍 실제 웹사이트 크롤링 (HTML 파싱)

API가 막혔을 때 대안:

### 1단계: 개발자 도구로 HTML 구조 분석
1. 크롬 브라우저에서 목표 페이지 열기
2. F12 키를 눌러 개발자 도구 열기
3. Elements 탭에서 상품 정보가 있는 HTML 구조 확인

### 2단계: 코드 수정
```python
# scraper.py에서 실제 HTML 구조에 맞게 수정
name = soup.find('span', class_='name').text.strip()
price = soup.find('span', class_='price03').text.strip()
```
```
## 🌐 면세점별 URL

- **롯데면세점**: https://www.lottedfs.com
- **신라면세점**: https://www.shilladfs.com
- **현대면세점**: https://www.hdfdfs.com

## ⚠️ 주의사항

### 법적 고려사항
- ✅ **교육 및 연구 목적**으로만 사용
- ✅ 크롤링 전 해당 웹사이트의 **이용약관** 확인 필수
- ✅ `robots.txt` 파일 확인 (`사이트주소/robots.txt`)
- ✅ 서버에 과부하를 주지 않도록 **적절한 딜레이** 추가
- ⚠️ 상업적 사용 시 별도 승인 필요

### 기술적 고려사항
```python
# 요청 간 딜레이 추가 (권장: 0.5~1초)
import time
time.sleep(0.5)

# User-Agent 헤더 사용 (봇 차단 방지)
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) ...'
}

# 에러 처리
try:
    response = requests.get(url, timeout=10)
    response.raise_for_status()
except requests.RequestException as e:
    print(f"에러: {e}")
```

## 🚀 확장 기능 아이디어

1. **자동 업데이트**: 스케줄러로 정기적 크롤링, 가격 변동 추적
2. **가격 알림**: Telegram/Email로 특정 상품 가격 하락 알림
3. **비교 기능**: 여러 면세점의 같은 상품 가격 비교
4. **대시보드**: Streamlit/Flask로 웹 대시보드 구축
5. **데이터 분석**: pandas로 트렌드 분석 리포트 생성
6. **ML 활용**: 가격 예측, 추천 시스템

## 🛠️ 문제 해결

### 1. requests 설치 오류 (pandas, lxml)

**증상**: pandas/lxml 빌드 실패

**해결**:
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

requirements.txt가 이미 최신 버전(>=)으로 설정되어 있어 휠 파일로 설치됩니다.

### 2. Chrome Driver 오류 (Selenium 사용 시)

**해결**:
```bash
pip install webdriver-manager
```

```python
from selenium import webdriver
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service

service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service)
```

### 3. API 응답 없음

**원인**: 
- 네트워크 연결 문제
- API 엔드포인트 변경
- 요청 헤더 문제

**해결**:
```python
# 타임아웃 증가
response = requests.get(url, timeout=30)

# 헤더 확인
headers = {
    'User-Agent': '...',
    'Referer': 'https://www.lottedfs.com/'
}
```

### 4. 인코딩 오류 (CSV 한글 깨짐)

**해결**: 
- 엑셀에서 "데이터 → 텍스트/CSV 가져오기" 사용
- 또는 UTF-8-BOM 인코딩 사용 (이미 `utf-8-sig` 적용됨)

### 5. 빈 데이터 또는 파싱 실패

**확인 사항**:
```python
# 응답 확인
print(response.status_code)
print(response.text[:500])

# JSON 구조 확인
import json
data = response.json()
print(json.dumps(data, indent=2, ensure_ascii=False)[:1000])
```

## 📞 도움말

문제가 계속되면:
1. GitHub Issues 등록
2. 에러 메시지 전체 복사
3. Python 버전 명시 (`python --version`)
4. OS 정보 명시

## 📄 라이센스

MIT License - 개인 학습 및 연구 목적으로 사용하세요.

**상업적 사용 시 주의**: 면세점 이용약관을 반드시 확인하세요.

---

Made with ❤️ for learning purposes
