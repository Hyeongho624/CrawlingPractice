from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import pandas as pd
import time
import warnings

# 경고 메시지 무시
warnings.filterwarnings(action='ignore')

# 1. 크롬 드라이버 설정
chrome_driver_path = r'C:\Users\user\PycharmProjects\BigData\chromedriver.exe'
service = Service(executable_path=chrome_driver_path)
driver = webdriver.Chrome(service=service)

url = 'https://www.starbucks.co.kr/index.do'
driver.maximize_window()
driver.get(url)

wait = WebDriverWait(driver, 10)
action = ActionChains(driver)

print("--- 스타벅스 전국 매장 통합 크롤링 시작 ---")

# ------------------------------------------------------------------
# [1단계] 매장 찾기 페이지로 이동
# ------------------------------------------------------------------
parent_level_menu = driver.find_element(By.CLASS_NAME, "gnb_nav03")
action.move_to_element(parent_level_menu).perform()
time.sleep(1)

xpath_store = '//*[@id="gnb"]/div/nav/div/ul/li[3]/div/div/div/ul[1]/li[3]/a'
child_level_menu = wait.until(EC.element_to_be_clickable((By.XPATH, xpath_store)))
child_level_menu.click()
time.sleep(2)

# ------------------------------------------------------------------
# [2단계] 지역 검색 탭 진입
# ------------------------------------------------------------------
try:
    wait.until(EC.invisibility_of_element_located((By.CLASS_NAME, 'loading_dimm')))
except:
    pass

loca_search_xpath = '//*[@id="container"]/div/form/fieldset/div/section/article[1]/article/header[2]/h3/a'
loca_search_btn = wait.until(EC.element_to_be_clickable((By.XPATH, loca_search_xpath)))
driver.execute_script("arguments[0].click();", loca_search_btn)
time.sleep(2)

# ------------------------------------------------------------------
# [3단계] 전국(세종 포함) 순회 크롤링 시작
# ------------------------------------------------------------------

all_starbucks_list = []

# 지역 개수 파악
sido_list = driver.find_elements(By.CSS_SELECTOR, "ul.sido_arae_box li")
sido_count = len(sido_list)

print(f"총 {sido_count}개의 지역을 발견했습니다.")

for i in range(sido_count):

    # 반복마다 지역 검색 탭을 눌러 목록을 초기화 (필수)
    loca_search_btn = wait.until(EC.element_to_be_clickable((By.XPATH, loca_search_xpath)))
    driver.execute_script("arguments[0].click();", loca_search_btn)
    time.sleep(1)

    # 요소 재탐색 (StaleElement 방지)
    sido_list = driver.find_elements(By.CSS_SELECTOR, "ul.sido_arae_box li")
    target_sido = sido_list[i]
    sido_name = target_sido.text.strip()

    print(f"[{i + 1}/{sido_count}] {sido_name} 크롤링 준비 중...")

    # 1. 지역 클릭
    driver.execute_script("arguments[0].click();", target_sido.find_element(By.TAG_NAME, "a"))
    time.sleep(1)

    # ===============================================================
    # [핵심 로직] 세종시 vs 그 외 지역 분기 처리
    # ===============================================================

    # Case A: 세종시인 경우 ('전체' 버튼이 없음 -> 바로 데이터 수집)
    if "세종" in sido_name:
        print(f"  -> 특수 지역(세종) 감지: '전체' 버튼 클릭 없이 진행합니다.")
        time.sleep(3)  # 목록 로딩 대기

    # Case B: 그 외 지역 (서울, 경기 등 -> '전체' 버튼 클릭 필요)
    else:
        try:
            # '전체' 버튼 클릭
            all_btn_xpath = '//*[@id="mCSB_2_container"]/ul/li[1]/a'
            all_btn = wait.until(EC.presence_of_element_located((By.XPATH, all_btn_xpath)))
            driver.execute_script("arguments[0].click();", all_btn)
            time.sleep(3)  # 목록 로딩 대기
        except Exception as e:
            print(f"  -> '전체' 버튼 클릭 중 오류 발생 (혹은 데이터 없음): {e}")
            continue

    # ===============================================================
    # [공통 로직] 데이터 수집 (BeautifulSoup)
    # ===============================================================

    try:
        html = driver.page_source
        soup = BeautifulSoup(html, 'html.parser')
        starbucks_store_list = soup.select('li.quickResultLstCon')

        count = len(starbucks_store_list)
        print(f"  -> {sido_name}: {count}개 매장 수집됨")

        for store in starbucks_store_list:
            try:
                store_name = store.select('strong')[0].text.strip()
                store_lat = store['data-lat']
                store_long = store['data-long']
                store_type = store.select('i')[0]['class'][0][4:]

                addr_raw = store.select('p.result_details')[0].decode_contents()
                if '<br/>' in addr_raw:
                    Addr_And_CallNum = addr_raw.split('<br/>')
                    store_addr = Addr_And_CallNum[0]
                    store_tel = Addr_And_CallNum[1]
                else:
                    store_addr = addr_raw
                    store_tel = ""

                # 결과 리스트에 지역 이름(sido_name)도 같이 저장
                all_starbucks_list.append(
                    [store_name, store_lat, store_long, store_type, store_addr, store_tel, sido_name])

            except Exception as e:
                continue

    except Exception as e:
        print(f"  -> 데이터 파싱 중 오류: {e}")
        continue

print("--- 모든 지역 크롤링 완료 ---")

# ------------------------------------------------------------------
# [4단계] 엑셀 저장
# ------------------------------------------------------------------
columns = ['매장이름', '위도주소', '경도주소', '매장타입', '매장주소', '매장전화', '지역']
df = pd.DataFrame(all_starbucks_list, columns=columns)

file_name = '스타벅스_전국매장_통합리스트.xlsx'
df.to_excel(file_name, index=False)

print(f"최종 파일 저장 완료: {file_name}")
print(f"총 수집된 매장 수: {len(all_starbucks_list)}개")

driver.close()