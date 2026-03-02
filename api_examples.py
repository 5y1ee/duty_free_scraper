"""
롯데면세점 API 크롤러 사용 예제
"""

from scraper_api import LotteDFSApiScraper, CATEGORY_CODES


def example_1_single_category():
    """예제 1: 단일 카테고리 크롤링"""
    print("\n" + "=" * 60)
    print("예제 1: 위스키 카테고리 크롤링")
    print("=" * 60)
    
    scraper = LotteDFSApiScraper()
    
    # 위스키 카테고리에서 50개 상품 수집
    products = scraper.scrape_category(
        category_code=CATEGORY_CODES['위스키'],
        max_products=50,
        delay=0.5
    )
    
    print(f"\n✓ {len(products)}개 상품 수집 완료")
    
    # JSON, CSV, SQLite로 저장
    scraper.save_to_json('whisky_products.json')
    scraper.save_to_csv('whisky_products.csv')
    scraper.save_to_sqlite('whisky_products.db')


def example_2_multiple_categories():
    """예제 2: 여러 카테고리 크롤링"""
    print("\n" + "=" * 60)
    print("예제 2: 여러 카테고리 크롤링")
    print("=" * 60)
    
    scraper = LotteDFSApiScraper()
    
    # 여러 카테고리 수집
    categories = ['위스키', '와인', '브랜디_꼬냑']
    
    for category_name in categories:
        print(f"\n[{category_name}] 수집 중...")
        products = scraper.scrape_category(
            category_code=CATEGORY_CODES[category_name],
            max_products=30,
            delay=0.5
        )
        print(f"✓ {len(products)}개 수집")
    
    print(f"\n총 {len(scraper.products)}개 상품 수집 완료")
    
    # 통합 저장
    scraper.save_to_json('all_liquor_products.json')
    scraper.save_to_csv('all_liquor_products.csv')
    scraper.save_to_sqlite('all_liquor_products.db')


def example_3_filter_and_query():
    """예제 3: 데이터 필터링 및 조회"""
    print("\n" + "=" * 60)
    print("예제 3: 데이터 수집 후 필터링")
    print("=" * 60)
    
    scraper = LotteDFSApiScraper()
    
    # 위스키 수집
    products = scraper.scrape_category(
        category_code=CATEGORY_CODES['위스키'],
        max_products=100,
        delay=0.5
    )
    
    # 저장
    scraper.save_to_sqlite('whisky_analysis.db')
    
    # 조회 예제들
    print("\n[조회 1] 할인율 30% 이상 상품:")
    high_discount = scraper.query_database(
        'whisky_analysis.db',
        "SELECT brand, name, discount_rate, price_krw FROM products WHERE CAST(discount_rate AS REAL) >= 30 ORDER BY discount_rate DESC"
    )
    for p in high_discount[:5]:
        print(f"  • [{p['brand']}] {p['name']} - {p['discount_rate']}% 할인 ({p['price_krw']}원)")
    
    print("\n[조회 2] 베스트 상품:")
    best_products = scraper.query_database(
        'whisky_analysis.db',
        "SELECT brand, name, rating, review_count FROM products WHERE is_best = 1 ORDER BY CAST(rating AS REAL) DESC"
    )
    for p in best_products[:5]:
        print(f"  • [{p['brand']}] {p['name']} - ⭐{p['rating']} ({p['review_count']}개 리뷰)")
    
    print("\n[조회 3] 특정 브랜드 검색 (글렌):")
    glen_products = scraper.query_database(
        'whisky_analysis.db',
        "SELECT brand, name, price_krw FROM products WHERE brand LIKE '%글렌%'"
    )
    for p in glen_products[:5]:
        print(f"  • [{p['brand']}] {p['name']} - {p['price_krw']}원")


def example_4_custom_analysis():
    """예제 4: 가격 분석"""
    print("\n" + "=" * 60)
    print("예제 4: 가격 분석")
    print("=" * 60)
    
    scraper = LotteDFSApiScraper()
    
    # 위스키 수집
    products = scraper.scrape_category(
        category_code=CATEGORY_CODES['위스키'],
        max_products=100,
        delay=0.5
    )
    
    # 가격대별 분류
    price_ranges = {
        '10만원 미만': 0,
        '10-20만원': 0,
        '20-30만원': 0,
        '30만원 이상': 0
    }
    
    for p in products:
        try:
            price = float(p['price_krw'].replace(',', ''))
            if price < 100000:
                price_ranges['10만원 미만'] += 1
            elif price < 200000:
                price_ranges['10-20만원'] += 1
            elif price < 300000:
                price_ranges['20-30만원'] += 1
            else:
                price_ranges['30만원 이상'] += 1
        except:
            pass
    
    print("\n가격대별 분포:")
    for range_name, count in price_ranges.items():
        percentage = (count / len(products) * 100) if len(products) > 0 else 0
        print(f"  {range_name}: {count}개 ({percentage:.1f}%)")
    
    # 가격 통계
    prices = []
    for p in products:
        try:
            price = float(p['price_krw'].replace(',', ''))
            prices.append(price)
        except:
            pass
    
    if prices:
        print(f"\n가격 통계:")
        print(f"  평균: {sum(prices)/len(prices):,.0f}원")
        print(f"  최저: {min(prices):,.0f}원")
        print(f"  최고: {max(prices):,.0f}원")


def main():
    print("\n" + "=" * 70)
    print("롯데면세점 API 크롤러 - 사용 예제")
    print("=" * 70)
    
    print("\n실행할 예제를 선택하세요:")
    print("1. 단일 카테고리 크롤링 (위스키 50개)")
    print("2. 여러 카테고리 크롤링 (위스키, 와인, 브랜디)")
    print("3. 데이터 필터링 및 조회 (할인율, 베스트, 브랜드 검색)")
    print("4. 가격 분석 (가격대별 분포, 통계)")
    
    choice = input("\n선택 (1-4): ")
    
    if choice == '1':
        example_1_single_category()
    elif choice == '2':
        example_2_multiple_categories()
    elif choice == '3':
        example_3_filter_and_query()
    elif choice == '4':
        example_4_custom_analysis()
    else:
        print("잘못된 선택입니다.")
        return
    
    print("\n" + "=" * 70)
    print("완료!")


if __name__ == "__main__":
    main()
