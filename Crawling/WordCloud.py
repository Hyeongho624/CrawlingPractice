import json
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import re
from collections import Counter

# ==========================================================
# ⚠️ 1. 필수 설정: 파일 경로 및 폰트 경로를 수정하세요
# ==========================================================
# 수능 뉴스 데이터가 담긴 JSON 파일 경로 (파일명 수정됨)
# 앞서 크롤링 코드에서 저장한 파일명 형식: '검색어_naver_news.json'
file_path = r'C:\Users\user\PycharmProjects\BigData\수능_naver_news.json'

# 한글 폰트 경로 (사용자 환경에 맞게 반드시 수정해야 합니다!)
# Windows 예시: 'C:/Windows/Fonts/malgun.ttf'
FONT_PATH = 'C:/Windows/Fonts/malgun.ttf'

# ==========================================================
# 2. 데이터 불러오기 및 추출
# ==========================================================
print(f"Loading data from: {file_path}")
try:
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    print("Data successfully loaded.")
except FileNotFoundError:
    print(f"Error: File not found at {file_path}")
    print("크롤링 코드를 먼저 실행하여 json 파일을 생성했는지 확인해주세요.")
    exit()
except json.JSONDecodeError:
    print("Error: Invalid JSON format. Check file content.")
    exit()

# 검색어 추출 및 빈도수 계산
word_counts = {}

# Case 3: JSON이 딕셔너리 리스트인 경우 (네이버 뉴스 크롤링 결과 구조)
# 구조: [{"title": "...", "description": "...", ...}, ...]
if isinstance(data, list) and len(data) > 0:
    all_text = ""
    print("Extracting text from 'title' and 'description'...")

    for item in data:
        if isinstance(item, dict):
            # 제목(title)과 요약 내용(description)을 모두 합쳐서 분석 정확도를 높임
            title = item.get('title', '')
            description = item.get('description', '')

            # 제목과 내용을 이어 붙임
            all_text += f"{title} {description} "

    # 텍스트가 추출된 경우만 처리 진행
    if all_text:
        # 간단한 토큰화 (띄어쓰기 기준으로 나눔)
        # 참고: 더 정교한 분석을 위해서는 KoNLPy(Okt) 같은 형태소 분석기를 사용하는 것이 좋습니다.
        tokens = all_text.split()
        word_counts = Counter(tokens)

    if not word_counts and all_text:
        print("Warning: Data extraction resulted in empty counts.")

else:
    print("Error: JSON format not recognized. Please check if the crawling finished successfully.")
    exit()

if not word_counts:
    print("Error: No words extracted.")
    exit()

# ==========================================================
# 3. 데이터 클리닝 및 불용어 처리
# ==========================================================
# 뉴스 기사에서 자주 나오는 무의미한 단어들 (불용어) 설정
stopwords = set([
    '이', '그', '것', '저', '수', '좀', '있다', '하다', '등', '및', '의', '에', '가', '은', '는', '으로', '와', '과',
    '기자', '뉴스', '속보', '사진', '오늘', '내일', '지난', '이번', '무단', '배포', '금지', '전재', '기사'
])

cleaned_word_counts = {}
for word, count in word_counts.items():
    # 1. 특수문자 제거 (한글, 영문, 숫자만 남기기)
    clean_word = re.sub(r'[^가-힣a-zA-Z0-9]', '', str(word)).strip()

    # 2. 불용어 제거 및 단어가 최소 두 글자 이상인 경우만 포함
    # '수능' 키워드 자체는 결과에 너무 압도적으로 나올 수 있으므로 제외하고 싶다면 아래 주석을 해제하세요.
    # if clean_word == '수능': continue

    if clean_word and len(clean_word) >= 2 and clean_word not in stopwords:
        cleaned_word_counts[clean_word] = cleaned_word_counts.get(clean_word, 0) + count

final_word_counts = cleaned_word_counts

# ==========================================================
# 4. 워드 클라우드 생성 및 시각화
# ==========================================================

if not final_word_counts:
    print("Error: After cleaning, no words remain to generate the word cloud.")
    exit()

print(f"--- 최종 워드 클라우드 생성 단어 수: {len(final_word_counts)} (상위 빈도 단어)")

# WordCloud 객체 생성 설정
wc = WordCloud(
    font_path=FONT_PATH,
    width=1000,
    height=500,
    max_words=100,  # 화면에 보여질 최대 단어 수
    background_color='white',
    colormap='viridis'  # 색상 테마 (Set2, viridis, plasma 등 변경 가능)
)

# 단어-빈도수 딕셔너리를 기반으로 워드 클라우드 생성
try:
    wordcloud_image = wc.generate_from_frequencies(final_word_counts)
except ValueError as e:
    print(f"Error during WordCloud generation: {e}")
    exit()

# 시각화 (Matplotlib 이용)
plt.figure(figsize=(12, 6))
plt.imshow(wordcloud_image, interpolation='bilinear')
plt.axis('off')  # 축 정보 숨기기
plt.title("Suneung News Keywords Word Cloud", fontsize=15)  # 제목 변경
plt.show()

# 워드 클라우드 이미지를 파일로 저장하려면 아래 주석을 해제하세요
# wordcloud_image.to_file("suneung_wordcloud.png")