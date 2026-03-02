"""
롯데면세점 실제 API 찾기 가이드

현재 URL이 JSON을 반환하지 않으므로, 
브라우저에서 실제 API를 찾는 방법을 안내합니다.
"""

print("=" * 70)
print("롯데면세점 실제 API 찾기 가이드")
print("=" * 70)

print("\n📋 단계별 가이드:\n")

print("1️⃣  크롬 브라우저에서 롯데면세점 접속")
print("   https://www.lottedfs.com/kr/display/category?ctgrNo=1000000019\n")

print("2️⃣  개발자 도구 열기 (F12)")
print("   - 또는 마우스 우클릭 → 검사\n")

print("3️⃣  Network 탭 선택")
print("   - 상단 메뉴에서 'Network' 클릭\n")

print("4️⃣  필터 설정")
print("   - 'XHR' 또는 'Fetch' 클릭하여 필터링")
print("   - 이렇게 하면 JSON API 호출만 보입니다\n")

print("5️⃣  페이지 새로고침 (F5)")
print("   - 네트워크 요청들이 나타납니다\n")

print("6️⃣  API 찾기")
print("   다음 키워드가 포함된 요청을 찾으세요:")
print("   - 'search', 'api', 'ajax', 'product', 'goods' 등")
print("   - 예: searchShopAjax, getProductList 등\n")

print("7️⃣  API 상세 정보 확인")
print("   해당 요청을 클릭하고 다음을 복사하세요:")
print("   - Headers 탭:")
print("     • Request URL (전체 URL)")
print("     • Request Method (GET/POST)")
print("     • Request Headers (특히 Cookie, Authorization)")
print("   - Payload 탭:")
print("     • 요청 파라미터들")
print("   - Response 탭:")
print("     • JSON 응답인지 확인\n")

print("8️⃣  코드에 반영")
print("   찾은 정보로 scraper_api.py를 수정하세요:")

print("""
   예시:
   
   class LotteDFSApiScraper:
       def __init__(self):
           # 실제 API URL로 변경
           self.base_url = "찾은_API_URL"
           
           # 필요한 헤더 추가
           self.headers = {
               'User-Agent': '...',
               'Cookie': '...',  # 필요시
               'Authorization': '...',  # 필요시
               ...
           }
""")

print("\n" + "=" * 70)
print("💡 팁:")
print("=" * 70)
print("""
• API 요청이 여러 개 있다면, 응답 크기가 큰 것을 찾으세요
• 응답 탭에서 JSON 형식인지 꼭 확인하세요
• 일부 사이트는 로그인이 필요할 수 있습니다
• 페이지를 스크롤하면 추가 API 호출이 발생할 수 있습니다
""")

print("\n" + "=" * 70)
print("🔄 대안: HTML 파싱 사용")
print("=" * 70)
print("""
API를 찾기 어렵다면, HTML 파싱 방식을 사용하세요:

1. scraper.py 사용 (이미 롯데면세점 구조에 맞게 수정됨)
   python scraper.py

2. scraper_selenium.py 사용 (JavaScript 동적 로딩용)
   python scraper_selenium.py

HTML 파싱은 느리지만 대부분의 경우 작동합니다.
""")

print("\n" + "=" * 70)
print("📧 찾은 API 정보를 알려주시면 코드를 수정해드릴게요!")
print("=" * 70)
