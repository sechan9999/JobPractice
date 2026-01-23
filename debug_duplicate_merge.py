import pandas as pd

print("=" * 60)
print("🔍 Pandas Merge 중복 키 디버깅")
print("=" * 60)

# 데이터 생성 (df2 수정 - 행 개수 맞춤)
df1 = pd.DataFrame({'id': [1, 1, 2, 3], 'name': ['A', 'A_dup', 'B', 'C']})
df2 = pd.DataFrame({'id': [1, 1, 4], 'dept': ['HR', 'Sales', 'IT']})  # 3개 행으로 수정

print("\n=== 원본 데이터 ===")
print("df1:")
print(df1)
print(f"  → id=1이 {(df1['id']==1).sum()}개 존재")

print("\ndf2:")
print(df2)
print(f"  → id=1이 {(df2['id']==1).sum()}개 존재")

# 문제의 merge
print("\n" + "=" * 60)
print("⚠️  문제: Cartesian Product (카티션 곱) 발생!")
print("=" * 60)
merged = pd.merge(df1, df2, on='id', how='left')
print(merged)

print(f"\n📊 결과 분석:")
print(f"  - df1 행 수: {len(df1)}")
print(f"  - df2 행 수: {len(df2)}")
print(f"  - merged 행 수: {len(merged)} ← 예상보다 많음!")
print(f"\n💡 원인: id=1이 df1에 2개, df2에 2개 → 2×2 = 4개 조합 생성!")

# 해결 방법 1: merge 전 중복 확인
print("\n" + "=" * 60)
print("✅ 해결 방법 1: merge 전 중복 확인")
print("=" * 60)

def check_merge_keys(left, right, key):
    left_dups = left[left.duplicated(subset=[key], keep=False)]
    right_dups = right[right.duplicated(subset=[key], keep=False)]
    
    print(f"Left DataFrame 중복 키:")
    if len(left_dups) > 0:
        print(left_dups)
    else:
        print("  없음")
    
    print(f"\nRight DataFrame 중복 키:")
    if len(right_dups) > 0:
        print(right_dups)
    else:
        print("  없음")
    
    return len(left_dups), len(right_dups)

check_merge_keys(df1, df2, 'id')

# 해결 방법 2: drop_duplicates 후 merge
print("\n" + "=" * 60)
print("✅ 해결 방법 2: drop_duplicates 후 merge")
print("=" * 60)

df2_unique = df2.drop_duplicates(subset=['id'], keep='first')
print("df2 중복 제거 후:")
print(df2_unique)

merged_clean = pd.merge(df1, df2_unique, on='id', how='left')
print("\n중복 제거 후 merge 결과:")
print(merged_clean)
print(f"  → 행 수: {len(merged_clean)} (정상!)")

# 해결 방법 3: validate 파라미터 사용
print("\n" + "=" * 60)
print("✅ 해결 방법 3: validate 파라미터로 사전 체크")
print("=" * 60)

print("""
pd.merge() validate 옵션:
  - 'one_to_one' or '1:1'  → 양쪽 키 중복 불가
  - 'one_to_many' or '1:m' → 왼쪽 키만 유일해야 함
  - 'many_to_one' or 'm:1' → 오른쪽 키만 유일해야 함
  - 'many_to_many' or 'm:m' → 중복 허용 (기본값)
""")

try:
    pd.merge(df1, df2, on='id', how='left', validate='one_to_one')
except pd.errors.MergeError as e:
    print(f"❌ validate='one_to_one' 에러: {e}")

try:
    pd.merge(df1, df2_unique, on='id', how='left', validate='many_to_one')
    print("✅ validate='many_to_one' 성공! (df2 중복 제거 후)")
except pd.errors.MergeError as e:
    print(f"❌ validate='many_to_one' 에러: {e}")

# 해결 방법 4: groupby + agg 후 merge
print("\n" + "=" * 60)
print("✅ 해결 방법 4: groupby 집계 후 merge")
print("=" * 60)

df2_agg = df2.groupby('id')['dept'].agg(list).reset_index()
df2_agg.columns = ['id', 'dept_list']
print("df2 집계 결과:")
print(df2_agg)

merged_agg = pd.merge(df1, df2_agg, on='id', how='left')
print("\n집계 후 merge 결과:")
print(merged_agg)
