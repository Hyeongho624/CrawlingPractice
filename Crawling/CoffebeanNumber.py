import pandas as pd


def main():
    # 크롤링 코드가 './6장_data/CoffeeBean.csv' 경로에 cp949로 저장하므로
    # 동일한 경로와 인코딩으로 파일을 읽어옵니다.
    # 만약 파일이 현재 폴더에 있다면 경로를 './CoffeeBean.csv'로 수정하세요.
    try:
        csv_path = './6장_data/CoffeeBean.csv'
        df = pd.read_csv(csv_path, index_col=0, encoding='cp949')
    except FileNotFoundError:
        # 경로에 파일이 없을 경우 현재 디렉토리에서 찾기
        csv_path = './CoffeeBean.csv'
        df = pd.read_csv(csv_path, index_col=0, encoding='cp949')

    # 총 매장 수 출력
    total_count = len(df)

    print("-" * 30)
    print(f"전국 커피빈 매장 총 개수: {total_count}개")
    print("-" * 30)


if __name__ == '__main__':
    main()