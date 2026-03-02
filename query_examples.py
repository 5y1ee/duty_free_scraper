"""
SQLite 데이터베이스 조회 예제 모음
"""

import sqlite3
import pandas as pd


def connect_db(db_name='duty_free.db'):
    """데이터베이스 연결"""
    return sqlite3.connect(db_name)


def query_all_products():
    """모든 상품 조회"""
    conn = connect_db()
    query = "SELECT * FROM products"
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df


def query_by_category(category):
    """카테고리별 조회"""
    conn = connect_db()
    query = "SELECT * FROM products WHERE category = ?"
    df = pd.read_sql_query(query, conn, params=(category,))
    conn.close()
    return df


def query_by_price_range(min_price, max_price):
    """가격대별 조회"""
    conn = connect_db()
    query = "SELECT * FROM products WHERE price BETWEEN ? AND ?"
    df = pd.read_sql_query(query, conn, params=(min_price, max_price))
    conn.close()
    return df


def query_top_expensive(limit=10):
    """가장 비싼 상품 Top N"""
    conn = connect_db()
    query = f"SELECT * FROM products ORDER BY price DESC LIMIT {limit}"
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df


def query_statistics():
    """통계 정보"""
    conn = connect_db()
    
    stats = {}
    
    # 전체 상품 수
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM products")
    stats['total_count'] = cursor.fetchone()[0]
    
    # 카테고리별 개수
    cursor.execute("SELECT category, COUNT(*) as count FROM products GROUP BY category")
    stats['by_category'] = cursor.fetchall()
    
    # 평균 가격
    cursor.execute("SELECT AVG(price) FROM products")
    stats['avg_price'] = cursor.fetchone()[0]
    
    # 최고/최저 가격
    cursor.execute("SELECT MAX(price), MIN(price) FROM products")
    max_price, min_price = cursor.fetchone()
    stats['max_price'] = max_price
    stats['min_price'] = min_price
    
    conn.close()
    return stats


def search_by_name(keyword):
    """상품명으로 검색"""
    conn = connect_db()
    query = "SELECT * FROM products WHERE name LIKE ?"
    df = pd.read_sql_query(query, conn, params=(f'%{keyword}%',))
    conn.close()
    return df


def main():
    print("=" * 60)
    print("면세점 주류 데이터베이스 조회 예제")
    print("=" * 60)
    
    # 1. 전체 상품 조회
    print("\n[1] 전체 상품 목록")
    print("-" * 60)
    all_products = query_all_products()
    print(all_products.to_string(index=False))
    
    # 2. 카테고리별 조회
    print("\n[2] 위스키 카테고리만 조회")
    print("-" * 60)
    whisky = query_by_category('위스키')
    print(whisky.to_string(index=False))
    
    # 3. 가격대별 조회
    print("\n[3] 10만원 ~ 20만원 상품")
    print("-" * 60)
    mid_range = query_by_price_range(100000, 200000)
    print(mid_range.to_string(index=False))
    
    # 4. 가장 비싼 상품
    print("\n[4] 가장 비싼 상품 Top 5")
    print("-" * 60)
    expensive = query_top_expensive(5)
    print(expensive[['name', 'price', 'category']].to_string(index=False))
    
    # 5. 통계 정보
    print("\n[5] 통계 정보")
    print("-" * 60)
    stats = query_statistics()
    print(f"총 상품 수: {stats['total_count']}개")
    print(f"평균 가격: {stats['avg_price']:,.0f}원")
    print(f"최고 가격: {stats['max_price']:,}원")
    print(f"최저 가격: {stats['min_price']:,}원")
    print("\n카테고리별 상품 수:")
    for category, count in stats['by_category']:
        print(f"  - {category}: {count}개")
    
    # 6. 키워드 검색
    print("\n[6] 'Johnnie' 검색 결과")
    print("-" * 60)
    search_result = search_by_name('Johnnie')
    print(search_result.to_string(index=False))
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
