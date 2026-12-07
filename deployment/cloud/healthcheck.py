"""檢查 VM 本機 API、模擬門檻與實際提供的前端版本。"""
import json
from pathlib import Path
import sys
from urllib.request import urlopen


def check(root, api_origin='http://127.0.0.1:8000', web_origin='http://127.0.0.1:8080'):
    with urlopen(api_origin + '/api/market', timeout=5) as response:
        market = json.load(response)
    assert market['symbol'] == '0050' and market['history'], '行情資料不完整'
    for price in (98.1, 98.0, 97.9, 100.0):
        with urlopen(api_origin + '/api/demo/quote?price=' + str(price), timeout=5) as response:
            quote = json.load(response)
        assert quote['price'] == price and quote['target'] == 98, '模擬價格或門檻不符'
        assert quote['triggered'] is (price <= 98), '到價邊界錯誤'
    with urlopen(web_origin + '/app.js', timeout=5) as response:
        actual = response.read()
    assert actual == (Path(root) / 'frontend/app.js').read_bytes(), '前端仍為另一個版本'


if __name__ == '__main__':
    check(Path(sys.argv[1]))
    print('VM_HEALTH_OK')
