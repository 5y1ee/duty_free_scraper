"""
롯데면세점 HTML 파싱 크롤러 (API 대안)
API가 JSON을 반환하지 않을 때 사용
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


class LotteDFSHtmlScraper:
    def __init__(self):
        self.base_url = "https://www.lottedfs.com/kr/display/category"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7',
            'Referer': 'https://www.lottedfs.com/'
        }
        self.products = []
    
    def scrape_category(self, category_code: str, max_pages: int = 3, delay: float = 1.0):
        """
        특정 카테고리 페이지 크롤링
        
        Args:
            category_code: 카테고리 코드 (예: '1000000019' - 위스키)
            max_pages: 최대 크롤링 페이지 수
            delay: 요청 간 대기 시간 (초)
        """
        products = []
        
        for page in range(1, max_pages + 1):
            params = {
                'ctgrNo': category_code,
                'page': page
            }
            
            try:
                print(f"\n페이지 {page} 크롤링 중...")
                response = requests.get(
                    self.base_url,
                    params=params,
                    headers=self.headers,
                    timeout=15
                )
                response.raise_for_status()
                
                # HTML 파싱
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # 상품 목록 찾기
                product_items = soup.find_all('li', class_='')
                
                if not product_items:
                    # 다른 방법 시도
                    product_items = soup.select('div.goods_list li')
                
                if not product_items:
                    print(f"페이지 {page}에서 상품을 찾을 수 없습니다.")
                    break
                
                print(f"✓ {len(product_items)}개 상품 발견")
                
                # 각 상품 파싱
                page_products = []
                for item in product_items:
                    product = self._parse_product_html(item)
                    if product and product.get('name'):
                        page_products.append(product)
                
                products.extend(page_products)
                print(f"✓ {len(page_products)}개 상품 파싱 완료 (누적: {len(products)}개)")
                
                # 다음 페이지 전 대기
                time.sleep(delay)
                
            except requests.RequestException as e:
                print(f"크롤링 에러: {e}")
                break
            except Exception as e:
                print(f"예상치 못한 에러: {e}")
                break
        
        self.products.extend(products)
        return products
    
    def _parse_product_html(self, item) -> dict:
        """HTML 요소에서 상품 정보 추출"""
        try:
            # 상품 링크
            link = item.find('a', class_='unit_link')
            if not link:
                return None
            
            product_no = link.get('data-prdno', '') or link.get('data-prdNo', '')
            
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
            
            price_sale_elem = item.find('strong', class_='price02')
            if price_sale_elem:
                # 할인가와 할인율 분리
                price_text = price_sale_elem.get_text(strip=True)
                sale_match = re.search(r'\$[\d.]+', price_text)
                rate_match = re.search(r'(\d+)%', price_text)
                
                price_sale = sale_match.group(0) if sale_match else ''
                sale_rate = rate_match.group(1) if rate_match else ''
            else:
                price_sale = ''
                sale_rate = ''
            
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
            
            # 베스트 여부
            is_best = 'best' in item.get('class', []) or '베스트' in ', '.join(flags)
            
            return {
                'product_no': product_no,
                'brand': brand,
                'name': name,
                'price_regular_usd': price_regular,
                'price_sale_usd': price_sale,
                'price_krw': price_krw,
                'discount_rate': sale_rate,
                'image_url': image_url,
                'flags': ', '.join(flags),
                'is_adult': adult_only,
                'is_best': is_best,
                'scraped_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"상품 파싱 에러: {e}")
            return None
    
    def save_to_json(self, filename: str = 'lotte_html_products.json'):
        """JSON 파일로 저장"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.products, f, ensure_ascii=False, indent=2)
        print(f"\n✓ {filename}에 저장 완료 ({len(self.products)}개 상품)")
    
    def save_to_csv(self, filename: str = 'lotte_html_products.csv'):
        """CSV 파일로 저장"""
        if not self.products:
            print("저장할 데이터가 없습니다.")
            return
        
        keys = self.products[0].keys()
        with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(self.products)
        print(f"✓ {filename}에 저장 완료 ({len(self.products)}개 상품)")
    
    def save_to_sqlite(self, db_name: str = 'lotte_html.db'):
        """SQLite 데이터베이스로 저장"""
        conn = sqlite3.connect(db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_no TEXT,
                brand TEXT,
                name TEXT NOT NULL,
                price_regular_usd TEXT,
                price_sale_usd TEXT,
                price_krw TEXT,
                discount_rate TEXT,
                image_url TEXT,
                flags TEXT,
                is_adult INTEGER,
                is_best INTEGER,
                scraped_at TEXT
            )
        ''')
        
        for product in self.products:
            cursor.execute('''
                INSERT INTO products (
                    product_no, brand, name, price_regular_usd, price_sale_usd,
                    price_krw, discount_rate, image_url, flags,
                    is_adult, is_best, scraped_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                product.get('product_no'),
                product.get('brand'),
                product.get('name'),
                product.get('price_regular_usd'),
                product.get('price_sale_usd'),
                product.get('price_krw'),
                product.get('discount_rate'),
                product.get('image_url'),
                product.get('flags'),
                1 if product.get('is_adult') else 0,
                1 if product.get('is_best') else 0,
                product.get('scraped_at')
            ))
        
        conn.commit()
        conn.close()
        print(f"✓ {db_name}에 저장 완료 ({len(self.products)}개 상품)")


# 카테고리 코드
CATEGORY_CODES = {
    '위스키': '1000000019',
    '와인': '1000000020',
    '샴페인_스파클링': '1000000021',
    '브랜디_꼬냑': '1000000022',
    '보드카_데킬라_럼_진': '1000000023',
}


def main():
    print("=" * 60)
    print("롯데면세점 HTML 파싱 크롤러")
    print("=" * 60)
    
    scraper = LotteDFSHtmlScraper()
    
    # 위스키 카테고리 크롤링
    print("\n[1] 위스키 카테고리 수집 중...")
    print("=" * 60)
    
    products = scraper.scrape_category(
        category_code=CATEGORY_CODES['위스키'],
        max_pages=2,  # 2페이지만
        delay=1.0
    )
    
    print(f"\n✓ 총 {len(products)}개 상품 수집 완료")
    
    if products:
        # 처음 5개 상품 출력
        print("\n[2] 수집된 상품 샘플 (5개)")
        print("=" * 60)
        for i, product in enumerate(products[:5], 1):
            print(f"\n{i}. [{product['brand']}] {product['name']}")
            if product['price_sale_usd']:
                print(f"   정가: {product['price_regular_usd']} → 할인가: {product['price_sale_usd']}", end='')
                if product['discount_rate']:
                    print(f" ({product['discount_rate']}%)")
                else:
                    print()
            if product['price_krw']:
                print(f"   한화: {product['price_krw']}")
            if product['flags']:
                print(f"   태그: {product['flags']}")
        
        # 저장
        print("\n[3] 데이터 저장 중...")
        print("=" * 60)
        scraper.save_to_json()
        scraper.save_to_csv()
        scraper.save_to_sqlite()
    else:
        print("\n⚠️  수집된 상품이 없습니다.")
        print("해결 방법:")
        print("1. 인터넷 연결 확인")
        print("2. 웹사이트 접속 가능 여부 확인")
        print("3. HTML 구조가 변경되었을 수 있습니다")
    
    print("\n" + "=" * 60)
    print("완료!")


if __name__ == "__main__":
    main()
