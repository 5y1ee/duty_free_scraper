"""
롯데면세점 크롤러 테스트 스크립트
"""

from scraper import DutyFreeScraper

def test_with_url():
    """실제 URL로 테스트"""
    scraper = DutyFreeScraper()
    
    # 롯데면세점 위스키 카테고리 URL 예시
    # 실제 URL로 변경해주세요
    url = "https://www.lottedfs.com/kr/display/category?ctgrNo=1000000019"
    
    print("크롤링 시작...")
    products = scraper.scrape_website(url)
    
    print(f"\n총 {len(products)}개 상품 수집")
    
    # 처음 5개만 출력
    for i, product in enumerate(products[:5], 1):
        print(f"\n{i}. [{product['brand']}] {product['name']}")
        print(f"   정가: {product['price_regular']} → 할인가: {product['price_sale']} ({product['sale_rate']})")
        print(f"   한화: {product['price_krw']}")
        if product['flags']:
            print(f"   태그: {product['flags']}")
    
    # 저장
    if products:
        scraper.save_to_json('lotte_products.json')
        scraper.save_to_csv('lotte_products.csv')
        scraper.save_to_sqlite('lotte_products.db')

def test_with_sample():
    """샘플 데이터로 테스트"""
    scraper = DutyFreeScraper()
    
    print("샘플 데이터 생성...")
    products = scraper.scrape_sample_data()
    
    print(f"\n총 {len(products)}개 샘플 상품")
    
    for i, product in enumerate(products, 1):
        print(f"\n{i}. [{product['brand']}] {product['name']}")
        print(f"   정가: {product['price_regular']} → 할인가: {product['price_sale']} ({product['sale_rate']})")
        print(f"   한화: {product['price_krw']}")
        if product['flags']:
            print(f"   태그: {product['flags']}")
    
    # 저장
    scraper.save_to_json('sample_products.json')
    scraper.save_to_csv('sample_products.csv')
    scraper.save_to_sqlite('sample_products.db')

if __name__ == "__main__":
    print("=" * 60)
    print("롯데면세점 크롤러 테스트")
    print("=" * 60)
    
    # 선택: 샘플 데이터 또는 실제 크롤링
    mode = input("\n1: 샘플 데이터 테스트\n2: 실제 크롤링 테스트\n선택 (1 또는 2): ")
    
    if mode == "1":
        test_with_sample()
    elif mode == "2":
        test_with_url()
    else:
        print("잘못된 선택입니다.")
    
    print("\n" + "=" * 60)
    print("테스트 완료!")
