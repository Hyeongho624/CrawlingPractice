import pandas as pd


def main():
    # encoding='cp949' 옵션을 넣어 인코딩 오류를 방지합니다.
    df = pd.read_csv('./hollys.csv', index_col=0, encoding='cp949')

    # 전체 행의 개수(=매장 수)를 셉니다.
    total_count = len(df)

    print("-" * 30)
    print(f"전국 홀리스 매장 총 개수: {total_count}개")
    print("-" * 30)


if __name__ == '__main__':
    main()