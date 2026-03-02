"""
롯데면세점 API 크롤러
공식 API를 호출하여 HTML fragment를 파싱
"""

import requests
from bs4 import BeautifulSoup
import json
import csv
import sqlite3
from datetime import datetime
from typing import List, Dict
import time
import re
import os
from pathlib import Path


class LotteDFSApiScraper:
    def __init__(self, output_dir: str = 'output'):
        self.base_url = "https://kor.lottedfs.com/kr/search/searchShopAjax"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36',
            'Accept': 'text/html, */*; q=0.01',
            'Accept-Language': 'ko,ko-KR;q=0.9,en-US;q=0.8,en;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br, zstd',
            'Referer': 'https://kor.lottedfs.com/kr/display/category/first',
            'X-Requested-With': 'XMLHttpRequest',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-origin'
        }
        self.products = []
        self.output_dir = Path(output_dir)
        
        # 출력 디렉토리 생성
        self.output_dir.mkdir(exist_ok=True)
        print(f"📁 출력 폴더: {self.output_dir.absolute()}")
    
    def scrape_category(self, category_code: str, max_products: int = 240, delay: float = 1.0, exclude_sold_out: bool = False):
        """
        특정 카테고리의 상품 수집
        
        Args:
            category_code: 카테고리 코드 (예: '10055924' - 위스키)
            max_products: 최대 수집 상품 수
            delay: 요청 간 대기 시간 (초)
            exclude_sold_out: True면 품절 상품 제외 (API 파라미터 사용)
        """
        products = []
        start_count = 0
        list_count = 120  # 한 번에 가져올 상품 수
        
        while len(products) < max_products:
            params = {
                'collection': 'GOODS',
                'shopSchYn': 'Y',
                'startCount': start_count,
                'listCount': list_count,
                'sort': 'ORD_QTY/DESC,PRD_OPT_NO_INT/DESC',
                'tcatCD': category_code,
                'clickPoint': 'B003',
                'priceMin': '0.0',
                'priceMax': '0.0',
            }
            
            # 품절 제외 옵션
            if exclude_sold_out:
                params['so_YN'] = 'Y'  # 품절 상품 제외
            
            try:
                print(f"\n요청 중... (시작: {start_count}, 요청 수: {list_count})" + 
                      (" [품절 제외]" if exclude_sold_out else ""))
                response = requests.get(
                    self.base_url, 
                    params=params, 
                    headers=self.headers,
                    timeout=15
                )
                response.raise_for_status()
                
                print(f"✓ 응답 수신 (상태: {response.status_code}, 크기: {len(response.text)} 글자)")
                
                # HTML 파싱 (API가 HTML fragment를 반환)
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # 상품 목록 찾기
                product_items = soup.find_all('li')
                
                if not product_items:
                    print("더 이상 상품이 없습니다.")
                    break
                
                print(f"✓ {len(product_items)}개 상품 발견")
                
                # 각 상품 정보 파싱
                page_products = []
                for item in product_items:
                    product = self._parse_product_html(item)
                    if product and product.get('name'):
                        page_products.append(product)
                
                if not page_products:
                    print("파싱된 상품이 없습니다. 종료합니다.")
                    break
                
                products.extend(page_products)
                print(f"✓ {len(page_products)}개 상품 파싱 완료 (누적: {len(products)}개)")
                
                # 최대 수 도달하면 종료
                if len(products) >= max_products:
                    products = products[:max_products]
                    break
                
                # 다음 페이지
                start_count += list_count
                time.sleep(delay)
                
            except requests.RequestException as e:
                print(f"API 요청 에러: {e}")
                break
            except Exception as e:
                print(f"예상치 못한 에러: {e}")
                import traceback
                traceback.print_exc()
                break
        
        self.products.extend(products)
        return products
    
    def _parse_product_html(self, item) -> dict:
        """HTML fragment에서 상품 정보 추출"""
        try:
            # 상품 링크 (data-prdno 또는 data-prdNo)
            link = item.find('a', class_='unit_link')
            if not link:
                return None
            
            product_no = link.get('data-prdno') or link.get('data-prdNo', '')
            if not product_no:
                return None
            
            # 브랜드
            brand_elem = item.find('i', class_='kor')
            if not brand_elem:
                brand_elem = item.find('span', class_='brand')
            brand = brand_elem.text.strip() if brand_elem else ''
            
            # 상품명
            name_elem = item.find('span', class_='name')
            name = name_elem.text.strip() if name_elem else ''
            
            # 가격 정보
            price_regular_elem = item.find('span', class_='price01')
            price_regular = price_regular_elem.text.strip() if price_regular_elem else ''
            
            price_sale = ''
            discount_rate = ''
            price_sale_elem = item.find('strong', class_='price02')
            if price_sale_elem:
                # <th:bock>$80.18</th:bock> 또는 텍스트 형태
                price_text = price_sale_elem.get_text()
                
                # 가격 추출 ($80.18 형태)
                price_match = re.search(r'\$[\d,]+\.?\d*', price_text)
                if price_match:
                    price_sale = price_match.group(0)
                
                # 할인율 추출 (45% 형태)
                rate_elem = price_sale_elem.find('i', class_='sale')
                if rate_elem:
                    discount_rate = rate_elem.text.strip()
            
            price_krw_elem = item.find('span', class_='price03')
            price_krw = price_krw_elem.text.strip() if price_krw_elem else ''
            
            # 이미지
            img_elem = item.find('img', class_='Layzimg')
            if not img_elem:
                img_elem = item.find('img')
            image_url = img_elem.get('src', '') if img_elem else ''
            
            # 태그/플래그
            flags = []
            flag_elems = item.select('span.cod1, span.cod2, span.cod3')
            for flag in flag_elems:
                flag_text = flag.text.strip()
                if flag_text:
                    flags.append(flag_text)
            
            # 성인인증
            adult_only = bool(item.find('span', class_='ico_adult'))
            
            # 품절 여부 체크 (soldout_img 클래스 확인)
            img_div = item.find('div', class_='unit_img')
            is_sold_out = False
            if img_div:
                div_classes = img_div.get('class', [])
                is_sold_out = 'soldout_img' in div_classes
            
            # 베스트 여부
            is_best = '베스트' in ', '.join(flags)
            is_new = '신상품' in ', '.join(flags) or '3시간전' in ', '.join(flags)
            is_dfs_only = '면세단독' in ', '.join(flags) or '면세점독점' in ', '.join(flags)
            
            return {
                'product_no': product_no,
                'brand': brand,
                'name': name,
                'price_sale_usd': price_sale,
                'price_regular_usd': price_regular,
                'price_krw': price_krw,
                'discount_rate': discount_rate,
                'image_url': image_url,
                'flags': ', '.join(flags),
                'is_adult': adult_only,
                'is_sold_out': is_sold_out,
                'is_best': is_best,
                'is_new': is_new,
                'is_dfs_only': is_dfs_only,
                'scraped_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            # 디버깅용: 에러 무시하고 계속
            return None
    
    def save_to_json(self, filename: str = 'lotte_api_products.json'):
        """JSON 파일로 저장"""
        filepath = self.output_dir / filename
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.products, f, ensure_ascii=False, indent=2)
        print(f"\n✓ {filepath}에 저장 완료 ({len(self.products)}개 상품)")
    
    def save_to_json_essential(self, filename: str = 'lotte_products_essential.json'):
        """핵심 정보만 JSON 파일로 저장"""
        essential_data = []
        for p in self.products:
            essential_data.append({
                'product_no': p.get('product_no'),
                'brand': p.get('brand'),
                'name': p.get('name'),
                'price_regular': p.get('price_regular_usd'),
                'price_sale': p.get('price_sale_usd'),
                'price_krw': p.get('price_krw'),
                'discount_rate': p.get('discount_rate'),
                'is_sold_out': p.get('is_sold_out', False),
                'is_best': p.get('is_best', False)
            })
        
        filepath = self.output_dir / filename
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(essential_data, f, ensure_ascii=False, indent=2)
        print(f"✓ {filepath}에 저장 완료 ({len(essential_data)}개 상품, 핵심 정보만)")
    
    def save_to_csv(self, filename: str = 'lotte_api_products.csv'):
        """CSV 파일로 저장"""
        if not self.products:
            print("저장할 데이터가 없습니다.")
            return
        
        filepath = self.output_dir / filename
        keys = self.products[0].keys()
        with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(self.products)
        print(f"✓ {filepath}에 저장 완료 ({len(self.products)}개 상품)")
    
    def save_to_csv_essential(self, filename: str = 'lotte_products_essential.csv'):
        """핵심 정보만 CSV 파일로 저장"""
        if not self.products:
            print("저장할 데이터가 없습니다.")
            return
        
        essential_data = []
        for p in self.products:
            essential_data.append({
                '상품번호': p.get('product_no'),
                '브랜드': p.get('brand'),
                '상품명': p.get('name'),
                '정가(USD)': p.get('price_regular_usd'),
                '할인가(USD)': p.get('price_sale_usd'),
                '가격(원)': p.get('price_krw'),
                '할인율': p.get('discount_rate'),
                '품절': '품절' if p.get('is_sold_out') else '',
                '베스트': '✓' if p.get('is_best') else ''
            })
        
        filepath = self.output_dir / filename
        keys = essential_data[0].keys()
        with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(essential_data)
        print(f"✓ {filepath}에 저장 완료 ({len(essential_data)}개 상품, 핵심 정보만)")
    
    def save_to_sqlite_essential(self, db_name: str = 'lotte_essential.db'):
        """핵심 정보만 SQLite 데이터베이스로 저장"""
        filepath = self.output_dir / db_name
        conn = sqlite3.connect(str(filepath))
        cursor = conn.cursor()
        
        # 기존 테이블 삭제 후 재생성
        cursor.execute('DROP TABLE IF EXISTS products')
        
        # 간소화된 테이블 생성
        cursor.execute('''
            CREATE TABLE products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_no TEXT,
                brand TEXT,
                name TEXT NOT NULL,
                price_regular_usd TEXT,
                price_sale_usd TEXT,
                price_krw TEXT,
                discount_rate TEXT,
                is_sold_out INTEGER,
                is_best INTEGER
            )
        ''')
        
        # 데이터 삽입
        for product in self.products:
            cursor.execute('''
                INSERT INTO products (
                    product_no, brand, name, price_regular_usd, price_sale_usd,
                    price_krw, discount_rate, is_sold_out, is_best
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                product.get('product_no'),
                product.get('brand'),
                product.get('name'),
                product.get('price_regular_usd'),
                product.get('price_sale_usd'),
                product.get('price_krw'),
                product.get('discount_rate'),
                1 if product.get('is_sold_out') else 0,
                1 if product.get('is_best') else 0
            ))
        
        conn.commit()
        conn.close()
        print(f"✓ {filepath}에 저장 완료 ({len(self.products)}개 상품, 핵심 정보만)")
    
    def save_to_sqlite(self, db_name: str = 'lotte_api.db'):
        """SQLite 데이터베이스로 저장"""
        filepath = self.output_dir / db_name
        conn = sqlite3.connect(str(filepath))
        cursor = conn.cursor()
        
        # 기존 테이블 삭제 후 재생성 (구조 변경 대응)
        cursor.execute('DROP TABLE IF EXISTS products')
        
        # 테이블 생성
        cursor.execute('''
            CREATE TABLE products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_no TEXT,
                brand TEXT,
                name TEXT NOT NULL,
                price_sale_usd TEXT,
                price_regular_usd TEXT,
                price_krw TEXT,
                discount_rate TEXT,
                image_url TEXT,
                flags TEXT,
                is_adult INTEGER,
                is_sold_out INTEGER,
                is_best INTEGER,
                is_new INTEGER,
                is_dfs_only INTEGER,
                scraped_at TEXT
            )
        ''')
        
        # 데이터 삽입
        for product in self.products:
            cursor.execute('''
                INSERT INTO products (
                    product_no, brand, name, price_sale_usd, price_regular_usd,
                    price_krw, discount_rate, image_url, flags,
                    is_adult, is_sold_out, is_best, is_new, is_dfs_only, scraped_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                product.get('product_no'),
                product.get('brand'),
                product.get('name'),
                product.get('price_sale_usd'),
                product.get('price_regular_usd'),
                product.get('price_krw'),
                product.get('discount_rate'),
                product.get('image_url'),
                product.get('flags'),
                1 if product.get('is_adult') else 0,
                1 if product.get('is_sold_out') else 0,
                1 if product.get('is_best') else 0,
                1 if product.get('is_new') else 0,
                1 if product.get('is_dfs_only') else 0,
                product.get('scraped_at')
            ))
        
        conn.commit()
        conn.close()
        print(f"✓ {filepath}에 저장 완료 ({len(self.products)}개 상품)")
    
    def query_database(self, db_name: str = 'lotte_api.db', query: str = None):
        """데이터베이스 조회"""
        filepath = self.output_dir / db_name
        if not filepath.exists():
            print(f"⚠️  데이터베이스 파일이 없습니다: {filepath}")
            return []
        
        conn = sqlite3.connect(str(filepath))
        cursor = conn.cursor()
        
        if query is None:
            query = "SELECT * FROM products"
        
        cursor.execute(query)
        results = cursor.fetchall()
        
        # 컬럼명 가져오기
        columns = [description[0] for description in cursor.description]
        
        conn.close()
        
        # 결과를 딕셔너리 리스트로 변환
        return [dict(zip(columns, row)) for row in results]


# 주요 카테고리 코드 (실제 API에서 사용하는 코드)
CATEGORY_CODES = {
    '위스키': '10055924',
    '와인': '10055925',
    '샴페인_스파클링': '10055926',
    '브랜디_꼬냑': '10055927',
    '보드카_데킬라_럼_진': '10055928',
    '리큐르_기타주류': '10055929',
    '전통주': '10055930',
}


def main():
    print("=" * 60)
    print("롯데면세점 API 크롤러")
    print("=" * 60)
    
    print("\n옵션 선택:")
    print("1. 전체 상품 (품절 포함)")
    print("2. 품절 제외")
    
    choice = input("\n선택 (1 또는 2, Enter=1): ").strip()
    exclude_sold_out = (choice == "2")
    
    scraper = LotteDFSApiScraper()
    
    # 위스키 카테고리 크롤링
    print("\n[1] 위스키 카테고리 수집 중...")
    print("=" * 60)
    
    category_code = CATEGORY_CODES['위스키']
    products = scraper.scrape_category(
        category_code=category_code,
        max_products=5000,  # 최대 5000개 (충분히 큰 값)
        delay=0.5,  # 0.5초 대기
        exclude_sold_out=exclude_sold_out
    )
    
    print(f"\n✓ 총 {len(products)}개 상품 수집 완료")
    
    if not products:
        print("\n⚠️  상품을 수집하지 못했습니다.")
        print("가능한 원인:")
        print("1. 인터넷 연결 문제")
        print("2. 웹사이트 구조 변경")
        print("3. 접근 차단 (봇 감지)")
        return
    
    # 처음 5개 상품 출력
    print("\n[2] 수집된 상품 샘플 (5개)")
    print("=" * 60)
    for i, product in enumerate(products[:5], 1):
        print(f"\n{i}. [{product['brand']}] {product['name']}")
        if product['price_sale_usd']:
            print(f"   정가: {product['price_regular_usd']} → 할인가: {product['price_sale_usd']}", end='')
            if product['discount_rate']:
                print(f" ({product['discount_rate']})")
            else:
                print()
        if product['price_krw']:
            print(f"   한화: {product['price_krw']}")
        
        flags = []
        if product['is_best']: flags.append('베스트')
        if product['is_new']: flags.append('신상품')
        if product['is_dfs_only']: flags.append('면세점독점')
        if flags:
            print(f"   태그: {', '.join(flags)}")
    
    # 저장
    print("\n[3] 데이터 저장 중...")
    print("=" * 60)
    
    # 전체 정보 저장
    print("\n[전체 정보 저장]")
    scraper.save_to_json()
    scraper.save_to_csv()
    scraper.save_to_sqlite()
    
    # 핵심 정보만 저장
    print("\n[핵심 정보만 저장]")
    scraper.save_to_json_essential()
    scraper.save_to_csv_essential()
    scraper.save_to_sqlite_essential()
    
    # 통계
    print("\n[4] 데이터 분석")
    print("=" * 60)
    
    # 품절 상품 수
    sold_out_count = sum(1 for p in products if p.get('is_sold_out'))
    available_count = len(products) - sold_out_count
    print(f"\n전체 상품: {len(products)}개")
    print(f"  ├─ 구매 가능: {available_count}개")
    print(f"  └─ 품절: {sold_out_count}개")
    
    # 브랜드별 상품 수
    brands = {}
    for p in products:
        brand = p['brand']
        if brand:
            brands[brand] = brands.get(brand, 0) + 1
    
    print("\n브랜드별 상품 수 (Top 10):")
    for brand, count in sorted(brands.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"  • {brand}: {count}개")
    
    # 할인율 통계
    discount_rates = []
    for p in products:
        if p['discount_rate']:
            try:
                rate = float(p['discount_rate'].replace('%', ''))
                discount_rates.append(rate)
            except:
                pass
    
    if discount_rates:
        avg_discount = sum(discount_rates) / len(discount_rates)
        print(f"\n평균 할인율: {avg_discount:.1f}%")
        print(f"최대 할인율: {max(discount_rates):.0f}%")
    
    # 베스트 상품 수
    best_count = sum(1 for p in products if p['is_best'])
    print(f"베스트 상품: {best_count}개")
    
    print("\n" + "=" * 60)
    print("완료!")


if __name__ == "__main__":
    main()
