import pandas as pd

# 문제 재현용 샘플
df1 = pd.DataFrame({'id': [1,2,3,4], 'name': ['A','B','C','D'], 'score': [85,90,78,92]})
df2 = pd.DataFrame({'id': [2,3,5,1], 'dept': ['HR','IT','Fin','Sales'], 'sal': [70,85,95,60]})

print("=== DataFrame 1 ===")
print(df1)
print("\n=== DataFrame 2 ===")
print(df2)

# 정상 merge
print("\n=== 정상 merge (left join on 'id') ===")
merged = pd.merge(df1, df2, on='id', how='left', suffixes=('_left', '_right'))
print(merged)

# 의도적 에러 재현: 키 이름 다름
print("\n=== 에러 재현: 키 이름이 다른 경우 ===")
try:
    df2_renamed = df2.rename(columns={'id': 'cust_id'})
    print("df2 renamed columns:", df2_renamed.columns.tolist())
    bad_merge = pd.merge(df1, df2_renamed, on='id')  # → KeyError
except KeyError as e:
    print(f"KeyError 발생: {e}")
    print("해결 방법: left_on, right_on 파라미터 사용")
    
    # 올바른 해결 방법
    correct_merge = pd.merge(df1, df2_renamed, left_on='id', right_on='cust_id')
    print("\n=== 해결된 merge (left_on='id', right_on='cust_id') ===")
    print(correct_merge)
