from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import pandas as pd
import time


def get_fresh_elements(wd, selector_type, selector):
    """DOM이 업데이트될 때마다 새로운 요소를 가져옴"""
    return wd.find_elements(selector_type, selector)


def MegaCoffee_store(result):
    MEGA_URL = "https://www.mega-mgccoffee.com/store/find/"
    wd = webdriver.Chrome()
    wd.get(MEGA_URL)
    time.sleep(3)

    collected_stores = set()

    try:
        wait = WebDriverWait(wd, 10)

        # 지역검색 탭 클릭
        region_tab = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//div[@class='map_search_tab']//li[contains(text(), '지역검색')]")
            )
        )
        region_tab.click()
        time.sleep(2)

        # 모든 시/도 목록 가져오기
        html = wd.page_source
        soup = BeautifulSoup(html, 'html.parser')
        region_elements = soup.select("#store_area_search_list li[data-store-area-name]")
        region_names = [r.get('data-store-area-name') for r in region_elements]

        print(f"총 {len(region_names)}개 시/도 발견: {', '.join(region_names)}\n")

        for region_idx, region_name in enumerate(region_names):
            print("\n" + "=" * 60)
            print(f"[{region_idx + 1}/{len(region_names)}] {region_name} 지역 크롤링 시작")
            print("=" * 60)

            try:
                region_elem = wait.until(
                    EC.element_to_be_clickable(
                        (By.XPATH, f"//li[@data-store-area-name='{region_name}']")
                    )
                )
                region_elem.click()
                time.sleep(2)

                html = wd.page_source
                soup = BeautifulSoup(html, 'html.parser')
                district_elements = soup.select(
                    "#store_area_search_list_result .store_area_search_list[data-sigungu]"
                )

                districts = [
                    {
                        'index': idx,
                        'sigungu_code': d.get('data-sigungu'),
                        'sigungu_name': d.text.strip()
                    }
                    for idx, d in enumerate(district_elements)
                ]

                print(f"{region_name}에 {len(districts)}개 시/군/구 발견\n")

                for dist_idx, district_info in enumerate(districts):
                    sigungu_code = district_info['sigungu_code']
                    sigungu_name = district_info['sigungu_name']

                    try:
                        print(f" [{dist_idx + 1}/{len(districts)}] {sigungu_name} 크롤링 중...", end=" ")

                        district_elem = wait.until(
                            EC.element_to_be_clickable(
                                (By.XPATH,
                                 f"//ul[@id='store_area_search_list_result']//li[@data-sigungu='{sigungu_code}']")
                            )
                        )
                        district_elem.click()
                        time.sleep(3)

                        visible_marker_indices = wd.execute_script("""
                            var visibleIndices = [];
                            for (var i = 0; i < markers.length; i++) {
                                if (markers[i].getMap() !== null) {
                                    visibleIndices.push(i);
                                }
                            }
                            return visibleIndices;
                        """)

                        store_count = len(visible_marker_indices)

                        if store_count == 0:
                            print("매장 없음")
                            back_btn = wait.until(
                                EC.element_to_be_clickable((By.ID, "store_area_search_back"))
                            )
                            back_btn.click()
                            time.sleep(1)
                            continue

                        print(f"{store_count}개 매장 발견 (화면 내)")

                        wd.execute_script("""
                            window.originalPanTo = map.panTo;
                            map.panTo = function() {};
                        """)

                        new_stores = 0

                        for marker_idx in visible_marker_indices:
                            try:
                                wd.execute_script(f"""
                                    for (var i = 0; i < infowindows.length; i++) {{
                                        infowindows[i].close();
                                    }}
                                    kakao.maps.event.trigger(markers[{marker_idx}], 'click');
                                """)
                                time.sleep(0.3)

                                html = wd.page_source
                                soup = BeautifulSoup(html, 'html.parser')
                                info_window = soup.select_one(".map_point_info")

                                if not info_window:
                                    continue

                                store_name_elem = info_window.select_one(".cont_text_title b")
                                if not store_name_elem:
                                    continue

                                store_name = store_name_elem.text.strip()

                                if store_name in collected_stores:
                                    continue

                                collected_stores.add(store_name)
                                new_stores += 1

                                info_texts = info_window.select(".cont_text_info")
                                store_address = info_texts[0].text.strip() if info_texts else ""
                                store_phone = info_texts[1].text.strip() if len(info_texts) > 1 else ""

                                options = []
                                option_items = info_window.select(".map_point_info_list li")
                                for opt in option_items:
                                    if 'none' not in opt.get('class', []):
                                        img = opt.select_one('img')
                                        if img:
                                            option_name = img.get('src', '').split('/')[-1].replace('.gif', '')
                                            options.append(option_name)

                                result.append([
                                    store_name,
                                    store_address,
                                    store_phone,
                                    region_name,
                                    sigungu_name,
                                    ', '.join(options)
                                ])
                            except Exception:
                                continue

                        print(f" → 신규 {new_stores}개 수집 (누적: {len(collected_stores)}개)")

                        wd.execute_script("""
                            if (window.originalPanTo) {
                                map.panTo = window.originalPanTo;
                            }
                        """)

                    except Exception as e:
                        print(f"\n ✗ 오류: {str(e)[:100]}")
                        continue

                print(f"\n{region_name} 지역 완료!")

                back_btn = wait.until(
                    EC.element_to_be_clickable((By.ID, "store_area_search_back"))
                )
                back_btn.click()
                time.sleep(1)

            except Exception as e:
                print(f"\n{region_name} 지역 오류: {str(e)[:100]}")
                try:
                    back_btn = wd.find_element(By.ID, "store_area_search_back")
                    back_btn.click()
                    time.sleep(1)
                except Exception:
                    pass
                continue

        print("\n\n" + "=" * 60)
        print(f"전체 크롤링 완료! 총 {len(collected_stores)}개 매장 수집")
        print("=" * 60)

    except Exception as e:
        print(f"\n치명적 오류 발생: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        wd.quit()

    return result


def main():
    result = []
    print('=' * 60)
    print('MegaCoffee 매장 정보 크롤링 시작')
    print('=' * 60)

    MegaCoffee_store(result)

    if not result:
        print("\n수집된 데이터가 없습니다.")
        return

    df = pd.DataFrame(result, columns=('store', 'address', 'phone', 'region', 'district', 'options'))
    df = df.drop_duplicates(subset=['store', 'address'], keep='first')

    df.to_csv('./MegaCoffee.csv', encoding='utf-8-sig', mode='w', index=True)

    print('\n' + '=' * 60)
    print('CSV 파일 저장 완료: MegaCoffee.csv')
    print(f'총 {len(df)}개 매장 정보 저장')
    print('=' * 60)

    print('\n=== 지역별 매장 수 ===')
    region_count = df['region'].value_counts()
    for region, count in region_count.items():
        print(f"{region}: {count}개")

    print('\n=== 수집된 데이터 미리보기 (처음 10개) ===')
    print(df.head(10).to_string())


if __name__ == '__main__':
    main()
