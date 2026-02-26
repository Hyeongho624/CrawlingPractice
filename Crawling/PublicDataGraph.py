import pandas as pd
import matplotlib.pyplot as plt
import platform

# 1. 한글 폰트 설정
if platform.system() == 'Windows':
    plt.rcParams['font.family'] = 'Malgun Gothic'
elif platform.system() == 'Darwin':  # Mac
    plt.rcParams['font.family'] = 'AppleGothic'
else:
    plt.rcParams['font.family'] = 'NanumGothic'

plt.rcParams['axes.unicode_minus'] = False # 마이너스 기호 깨짐 방지

# 2. 데이터 불러오기 (중국 데이터 파일)
filename = "중국_방한외래관광객_2023_202412.csv"
try:
    df = pd.read_csv(filename, encoding='cp949')
except Exception as e:
    print(f"cp949 인코딩으로 실패하여 euc-kr로 재시도합니다.")
    df = pd.read_csv(filename, encoding='euc-kr')

# 3. 데이터 전처리
df['입국연월_str'] = df['입국연월'].astype(str)
df['short_date'] = df['입국연월_str'].apply(lambda x: f"{x[2:4]}.{x[4:6]}") # 23.01 형식

# 성장률 계산
df['성장율'] = df['입국자 수'].pct_change() * 100
df['성장율'] = df['성장율'].fillna(0)

# 4. 그래프 그리기
fig, ax1 = plt.subplots(figsize=(14, 8))

# [막대 그래프] 입국자 수
bars = ax1.bar(df.index, df['입국자 수'], color='skyblue', label='해외여행객', alpha=0.7)
ax1.set_xlabel('입국연월')
ax1.set_ylabel('입국자 수 (명)', color='blue')
ax1.tick_params(axis='y', labelcolor='blue')
ax1.set_xticks(df.index)
ax1.set_xticklabels(df['short_date'], rotation=45)

# 막대 위에 값 표시
for bar in bars:
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height, f'{int(height):,}',
             ha='center', va='bottom', fontsize=9)

# [꺾은선 그래프] 성장률
ax2 = ax1.twinx()
line = ax2.plot(df.index, df['성장율'], color='red', marker='o', linestyle='-', linewidth=2, label='성장율')
ax2.set_ylabel('성장율 (%)', color='red')
ax2.tick_params(axis='y', labelcolor='red')

# 꺾은선 위에 값 표시 (첫 달 제외)
for i, txt in enumerate(df['성장율']):
    if i == 0: continue
    ax2.text(i, txt, f'{txt:.1f}%', ha='center', va='bottom', color='red', fontsize=9)

# 제목 및 범례 설정 (중국 제목으로 변경)
plt.title('중국의 해외여행객 입국 현황 (단위: 명)', fontsize=16)
lines_1, labels_1 = ax1.get_legend_handles_labels()
lines_2, labels_2 = ax2.get_legend_handles_labels()
ax1.legend(lines_1 + lines_2, labels_1 + labels_2, loc='upper left')

plt.tight_layout()

# 5. 파일로 저장하기
save_file_name = '중국_방한객_그래프.png'
plt.savefig(save_file_name, dpi=300)

print(f"그래프가 '{save_file_name}' 파일로 저장되었습니다.")
plt.show() 