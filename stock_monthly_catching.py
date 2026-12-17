# 2026/10/8更新：模組化get_stock_monthly以供其他程式使用
import pandas as pd
import requests

url = "https://www.twse.com.tw/rwd/zh/afterTrading/STOCK_DAY"


def _parse_float(value):
    text = str(value).replace(",", "").strip()
    if text in ("", "--", "X0.00"):
        return None
    return float(text)


def get_stock_monthly(stock, year, month):
    params = {
        "stockNo": stock,
        "date": f"{year}{int(month):02d}01",
        "response": "json"
    }
    headers = {"User-Agent": "Mozilla/5.0"}

    response = requests.get(url, params=params, headers=headers, timeout=10)
    if response.status_code != 200:  # 檢查 HTTP 狀態
        return None

    data = response.json()
    if data.get("stat") != "OK":  # 檢查 TWSE 查詢結果
        return None

    rows = data.get("data", [])
    rows_data = []

    for row in rows:
        roc_year, m, day = row[0].split("/")
        date = f"{int(roc_year) + 1911}/{m}/{day}"

        volume = int(row[1].replace(",", "")) if row[1].replace(",", "").isdigit() else 0
        opening = _parse_float(row[3])
        highest = _parse_float(row[4])
        lowest = _parse_float(row[5])
        closing = _parse_float(row[6])

        # 若當日無收盤價（例如停牌或零成交），略過該筆避免整月失敗
        if closing is None:
            continue

        rows_data.append([
            date,
            opening,
            highest,
            lowest,
            closing,
            volume
        ])

    if not rows_data:
        return None

    return pd.DataFrame(
        rows_data,
        columns=["date", "opening", "highest", "lowest", "closing", "volume"]
    )


# 判斷如果是由其他程式匯入此模組，則以下部分不執行
if __name__ == "__main__":
    while True:
        stock = input("輸入股票代號(輸入q結束詢問)：")
        if stock == "q":
            break
        year = input("輸入欲查詢西元年分：")
        month = input("輸入欲查詢月份：")
        df = get_stock_monthly(stock, year, month)
        if df is None:
            print("查無資料")
        else:
            print(df)