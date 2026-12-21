#!/bin/bash
# 在华为云 master 上部署推荐界面（静态单页，systemd 守护，端口 8000）
set -e
UI=/home/hadoop/rec/ui
mkdir -p $UI
cp /home/hadoop/rec/rec_ui.html $UI/index.html
chown -R hadoop:hadoop $UI

cat > /etc/systemd/system/rec-ui.service <<'EOF'
[Unit]
Description=Movie Recommender Web UI
After=network.target

[Service]
Type=simple
User=hadoop
WorkingDirectory=/home/hadoop/rec/ui
ExecStart=/usr/bin/python3 -m http.server 8000 --bind 0.0.0.0 --directory /home/hadoop/rec/ui
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable rec-ui >/dev/null 2>&1
systemctl restart rec-ui
sleep 2
systemctl is-active rec-ui
ss -tlnp | grep ':8000' || true
echo "---- 本机访问测试 ----"
curl -s -o /dev/null -w "HTTP %{http_code}  %{size_download} bytes\n" http://127.0.0.1:8000/
curl -s http://127.0.0.1:8000/ | head -c 200
