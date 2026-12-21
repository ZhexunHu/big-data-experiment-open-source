import base64
import io
import json
import os
import random
import urllib.parse
import urllib.request

from PIL import Image

RAW = "/home/hadoop/chn/RawDataset"
URL = "http://127.0.0.1:8085/handwrittenBoard/?img="
CN = ['零', '一', '二', '三', '四', '五', '六', '七', '八', '九', '十', '百', '千', '万', '亿']

names = sorted(os.listdir(RAW))
pick = random.sample(names, 5)
ok = 0
print("实验四 web 接口自测：随机抽 5 张，调用 http://127.0.0.1:8085/handwrittenBoard/")
print("-" * 56)
for name in pick:
    im = Image.open(os.path.join(RAW, name)).convert("RGBA").resize((64, 64))
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    b64 = base64.urlsafe_b64encode(buf.getvalue()).decode()
    req = urllib.request.Request(URL + urllib.parse.quote(b64),
                                 headers={"X-Requested-With": "XMLHttpRequest"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            data = json.loads(r.read().decode("utf-8"))
        s = name.strip("Locate{}.jpg")
        idx = int(s[-s[::-1].index(","):]) - 1
        true = CN[idx] if 0 <= idx < len(CN) else "?"
        hit = data.get("res") == true
        ok += 1 if hit else 0
        print("%-22s 预测 %s  真实 %s  %s" % (name, data.get("res"), true, "√" if hit else "×"))
    except Exception as e:
        print(name, "请求失败:", e)
print("-" * 56)
print("本次命中 %d / %d" % (ok, len(pick)))
