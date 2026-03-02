"""
기존 출력 파일들을 output 폴더로 정리하는 스크립트
"""

import os
import shutil
from pathlib import Path

# 이동할 파일 패턴
patterns_to_move = [
    '*.json',
    '*.csv', 
    '*.db'
]

# 제외할 파일
exclude_files = [
    'requirements.txt',
]

def cleanup_files():
    """루트 디렉토리의 출력 파일들을 output 폴더로 이동"""
    root = Path('.')
    output_dir = root / 'output'
    
    # output 디렉토리 생성
    output_dir.mkdir(exist_ok=True)
    
    moved_count = 0
    
    # 각 패턴에 대해 파일 검색 및 이동
    for pattern in patterns_to_move:
        for file in root.glob(pattern):
            # 제외 파일 체크
            if file.name in exclude_files:
                continue
            
            # 파일이면 이동
            if file.is_file():
                dest = output_dir / file.name
                
                # 이미 존재하면 백업
                if dest.exists():
                    backup_name = dest.stem + '_backup' + dest.suffix
                    backup_path = output_dir / backup_name
                    shutil.move(str(dest), str(backup_path))
                    print(f"  기존 파일 백업: {dest.name} -> {backup_name}")
                
                shutil.move(str(file), str(dest))
                print(f"[OK] {file.name} -> output/{file.name}")
                moved_count += 1
    
    print(f"\n총 {moved_count}개 파일 이동 완료!")
    print(f"출력 폴더: {output_dir.absolute()}")

if __name__ == "__main__":
    print("=" * 60)
    print("파일 정리 스크립트")
    print("=" * 60)
    print("\n기존 출력 파일들을 output 폴더로 이동합니다...\n")
    
    cleanup_files()
    
    print("\n" + "=" * 60)
    print("완료!")
