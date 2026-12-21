#!/bin/bash
# 部署实验（文字识别）的 Django 可视化应用，端口 8085
set -e
UI=/home/hadoop/chn
FE=$UI/handwrittenWords_frontend
JAVA_HOME_REAL=$(readlink -f "$(command -v java)" | sed 's:/bin/java::')
PY4J=$(ls /usr/local/spark/python/lib/py4j-*.zip | head -1)

echo "== 1. 模型从 HDFS 取到本地 =="
rm -rf $UI/model3_local
su - hadoop -c "/usr/local/hadoop/bin/hdfs dfs -get /home/hadoop/chn/model3 /home/hadoop/chn/model3_local" >/dev/null
ls $UI/model3_local || { echo "模型取出失败"; exit 1; }

echo "== 2. 解压前端 =="
chown hadoop:hadoop $UI/handwrittenWords_frontend.zip
su - hadoop -c "cd $UI && rm -rf handwrittenWords_frontend && unzip -q -o handwrittenWords_frontend.zip"
ls $FE | head -5

echo "== 3. 安装 Django =="
pip3 install -q "Django==3.0.8" 2>&1 | tail -2
python3 -c "import django; print('django', django.get_version())"

echo "== 4. 改模型路径 + ALLOWED_HOSTS =="
su - hadoop -c "python3 - <<'PY'
p='/home/hadoop/chn/handwrittenWords_frontend/handwrittenBoard/views.py'
s=open(p,encoding='utf-8').read()
s=s.replace('LogisticRegressionModel.load(sc, \"./model_sk\")', 'LogisticRegressionModel.load(sc, \"/home/hadoop/chn/model3_local\")')
open(p,'w',encoding='utf-8').write(s)
q='/home/hadoop/chn/handwrittenWords_frontend/handwrittenWords_frontend/settings.py'
t=open(q,encoding='utf-8').read()
t=t.replace('ALLOWED_HOSTS = []', 'ALLOWED_HOSTS = [\"*\"]')
open(q,'w',encoding='utf-8').write(t)
print('patched views.py / settings.py')
PY"

echo "== 5. systemd 服务 =="
cat > /etc/systemd/system/rec-ex4.service <<EOF
[Unit]
Description=Handwritten Chinese digits Django app
After=network.target

[Service]
Type=simple
User=hadoop
WorkingDirectory=$FE
Environment=JAVA_HOME=$JAVA_HOME_REAL
Environment=SPARK_HOME=/usr/local/spark
Environment=PYTHONPATH=/usr/local/spark/python:$PY4J
ExecStart=/usr/bin/python3 manage.py runserver 0.0.0.0:8085 --noreload
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable rec-ex4 >/dev/null 2>&1
systemctl restart rec-ex4

echo "== 6. 等待启动（首次加载模型会慢） =="
for i in $(seq 1 20); do
  sleep 3
  code=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8085/ || true)
  echo "  第 $i 次: HTTP $code"
  [ "$code" = "200" ] && break
done
systemctl is-active rec-ex4
ss -tln | grep 8085 || echo "8085 未监听"
echo "==== 日志 ===="
journalctl -u rec-ex4 -n 20 --no-pager | tail -20
