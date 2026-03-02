"""
롯데면세점 주류 크롤러
requests + BeautifulSoup 사용
"""

import requests
from bs4 import BeautifulSoup
import json
import csv
import sqlite3
from datetime import datetime
from typing import List, Dict


class DutyFreeScraper:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        self.products = []
    
    def scrape_sample_data(self):
        """
        샘플 데이터 생성 (롯데면세점 구조)
        실제 사용시에는 scrape_website() 메서드 사용
        """
        # 롯데면세점 형식의 샘플 데이터
        sample_products = [
            {
                'product_no': '20000842082',
                'brand': '글렌피딕',
                'name': '글렌피딕 18년 벳4 퍼페추얼 컬렉션 700ml',
                'price_regular': '$145',
                'price_sale': '$80.18',
                'price_krw': '114,216원',
                'sale_rate': '45%',
                'image_url': 'https://static.lottedfs.com/prod/prd-img/21/61/08/01/00/02/20001086121_4.jpg/dims/resize/400x400',
                'flags': '면세단독, 베스트, 3시간전',
                'adult_only': True,
                'scraped_at': datetime.now().isoformat()
            },
            {
                'product_no': '20000842083',
                'brand': '조니워커',
                'name': 'Johnnie Walker Blue Label 750ml',
                'price_regular': '$200',
                'price_sale': '$150',
                'price_krw': '213,750원',
                'sale_rate': '25%',
                'image_url': '',
                'flags': '베스트',
                'adult_only': True,
                'scraped_at': datetime.now().isoformat()
            },
            {
                'product_no': '20000842084',
                'brand': '헤네시',
                'name': 'Hennessy XO 700ml',
                'price_regular': '$220',
                'price_sale': '$180',
                'price_krw': '256,500원',
                'sale_rate': '18%',
                'image_url': '',
                'flags': '면세단독',
                'adult_only': True,
                'scraped_at': datetime.now().isoformat()
            }
        ]
        self.products = sample_products
        return sample_products
    
    def scrape_website(self, url: str):
        """
        롯데면세점 웹사이트 크롤링 함수
        """
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 상품 목록 파싱 (li 태그로 각 상품 감싸져 있음)
            products = []
            product_items = soup.find_all('li', class_='')  # 빈 class의 li 태그들
            
            if not product_items:
                # class 없이 모든 li 태그 시도
                product_items = soup.find_all('li')
            
            print(f"발견된 상품 수: {len(product_items)}")
            
            for item in product_items:
                try:
                    # 상품 번호 (필수 체크 - 상품인지 확인)
                    link = item.find('a', class_='unit_link')
                    if not link or not link.get('data-prdno'):
                        continue
                    
                    product_no = link.get('data-prdno')
                    
                    # 브랜드
                    brand_elem = item.find('i', class_='kor')
                    brand = brand_elem.text.strip() if brand_elem else ''
                    
                    # 상품명
                    name_elem = item.find('span', class_='name')
                    name = name_elem.text.strip() if name_elem else ''
                    
                    # 가격 정보
                    price_regular_elem = item.find('span', class_='price01')
                    price_regular = price_regular_elem.text.strip() if price_regular_elem else ''
                    
                    price_sale_elem = item.find('strong', class_='price02')
                    price_sale = price_sale_elem.text.strip() if price_sale_elem else ''
                    
                    price_krw_elem = item.find('span', class_='price03')
                    price_krw = price_krw_elem.text.strip() if price_krw_elem else ''
                    
                    sale_rate_elem = item.find('i', class_='sale')
                    sale_rate = sale_rate_elem.text.strip() if sale_rate_elem else ''
                    
                    # 이미지 URL
                    img_elem = item.find('img', class_='Layzimg')
                    image_url = img_elem.get('src', '') if img_elem else ''
                    
                    # 태그/플래그 정보
                    flags = []
                    flag_elems = item.find_all('span', class_=['cod1', 'cod2', 'cod3'])
                    for flag in flag_elems:
                        flags.append(flag.text.strip())
                    
                    # 성인인증 여부
                    adult_only = bool(item.find('span', class_='ico_adult'))
                    
                    # 상품 정보 딕셔너리
                    product = {
                        'product_no': product_no,
                        'brand': brand,
                        'name': name,
                        'price_regular': price_regular,
                        'price_sale': price_sale,
                        'price_krw': price_krw,
                        'sale_rate': sale_rate,
                        'image_url': image_url,
                        'flags': ', '.join(flags),
                        'adult_only': adult_only,
                        'scraped_at': datetime.now().isoformat()
                    }
                    
                    products.append(product)
                    
                except Exception as e:
                    print(f"상품 파싱 에러: {e}")
                    continue
            
            self.products.extend(products)
            return products
            
        except requests.RequestException as e:
            print(f"크롤링 에러: {e}")
            return []
    
    def save_to_json(self, filename: str = 'duty_free_products.json'):
        """JSON 파일로 저장"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.products, f, ensure_ascii=False, indent=2)
        print(f"✓ {filename}에 저장 완료 ({len(self.products)}개 상품)")
    
    def save_to_csv(self, filename: str = 'duty_free_products.csv'):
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
    
    def save_to_sqlite(self, db_name: str = 'duty_free.db'):
        """SQLite 데이터베이스로 저장"""
        conn = sqlite3.connect(db_name)
        cursor = conn.cursor()
        
        # 테이블 생성 (롯데면세점 구조에 맞게)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_no TEXT,
                brand TEXT,
                name TEXT NOT NULL,
                price_regular TEXT,
                price_sale TEXT,
                price_krw TEXT,
                sale_rate TEXT,
                image_url TEXT,
                flags TEXT,
                adult_only INTEGER,
                scraped_at TEXT
            )
        ''')
        
        # 데이터 삽입
        for product in self.products:
            cursor.execute('''
                INSERT INTO products (product_no, brand, name, price_regular, price_sale, 
                                     price_krw, sale_rate, image_url, flags, adult_only, scraped_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                product.get('product_no'),
                product.get('brand'),
                product.get('name'),
                product.get('price_regular'),
                product.get('price_sale'),
                product.get('price_krw'),
                product.get('sale_rate'),
                product.get('image_url'),
                product.get('flags'),
                1 if product.get('adult_only') else 0,
                product.get('scraped_at')
            ))
        
        conn.commit()
        conn.close()
        print(f"✓ {db_name}에 저장 완료 ({len(self.products)}개 상품)")
    
    def query_database(self, db_name: str = 'duty_free.db', query: str = None):
        """데이터베이스 조회"""
        conn = sqlite3.connect(db_name)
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


def main():
    print("=" * 50)
    print("롯데면세점 주류 크롤러")
    print("=" * 50)
    
    scraper = DutyFreeScraper()
    
    # 1. 샘플 데이터 수집 (테스트용)
    print("\n[1] 샘플 데이터 수집 중...")
    # products = scraper.scrape_sample_data()
    # print(f"✓ {len(products)}개 상품 수집 완료")
    
    # 실제 웹사이트 크롤링 예제 (주석 처리)
    # url = "https://kor.lottedfs.com/kr/display/category/first?dispShopNo1=10055924&treDpth=1"
    url = "https://kor.lottedfs.com/kr/display/category/first?dispShopNo1=10055924&treDpth=1"
    
    products = scraper.scrape_website(url)
    
    # 2. 다양한 형식으로 저장
    print("\n[2] 데이터 저장 중...")
    scraper.save_to_json()
    scraper.save_to_csv()
    scraper.save_to_sqlite()
    
    # 3. 데이터베이스 조회 예제
    print("\n[3] 데이터베이스 조회 예제")
    print("-" * 50)
    
    # 전체 조회
    all_products = scraper.query_database()
    for product in all_products:
        print(f"• [{product['brand']}] {product['name']}")
        print(f"  가격: {product['price_sale']} ({product['price_krw']}) {product['sale_rate']}")
        if product['flags']:
            print(f"  태그: {product['flags']}")
        print()
    
    # 브랜드별 조회
    print("\n글렌피딕 브랜드 조회:")
    brand_products = scraper.query_database(query="SELECT * FROM products WHERE brand='글렌피딕'")
    for product in brand_products:
        print(f"• {product['name']} - {product['price_krw']}")
    
    # 할인율 높은 순 정렬
    print("\n할인율 높은 순:")
    sorted_products = scraper.query_database(query="SELECT * FROM products ORDER BY sale_rate DESC")
    for product in sorted_products:
        print(f"• {product['name']} - {product['sale_rate']}")
    
    print("\n" + "=" * 50)
    print("완료!")


if __name__ == "__main__":
    main()
