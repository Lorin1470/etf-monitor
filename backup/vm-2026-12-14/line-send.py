from datetime import datetime
import runpy
import sys
from urllib.request import build_opener, install_opener
from zoneinfo import ZoneInfo

opener = build_opener()
opener.addheaders = [('User-Agent', 'ETF-Monitor/1.0')]
install_opener(opener)
script = '/opt/etf-monitor-demo/line/notify.py'
sys.argv = [script, '--date', datetime.now(ZoneInfo('Asia/Taipei')).date().isoformat()]
runpy.run_path(script, run_name='__main__')
