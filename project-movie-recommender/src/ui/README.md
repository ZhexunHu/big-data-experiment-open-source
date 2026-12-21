# 推荐界面（已部署到华为云）

## 公网地址
http://<服务器公网IP>:8000/

## 形态：全部电影一起筛（不分用户）
- 顶部：2000 部电影 / 78305 条评分 / RMSE 0.8369
- 筛选：类型多选、年份区间、口碑下限、热度下限、片名搜索
- 排序：综合推荐（贝叶斯平均）/ 口碑 / 热度 / 年份
- 数量：18 / 36 / 60
- 每条理由：类型口碑排名 + 评分人数 + 年份，例：Crime 类口碑第 1 / 203 ｜ 4.4 分（317 人评）｜ 1994 年

## 部署
- 位置 /home/hadoop/rec/ui/index.html（hadoop）
- systemd rec-ui.service（python3 -m http.server 8000，Restart=always，开机自启）
- 安全组 sg-bigdata 入方向 TCP 8000-8088，源 39.144.224.0/24
- 验证：systemctl status rec-ui ｜ curl -I http://127.0.0.1:8000/

## 本地兜底
双击 数据实验\推荐界面-双击打开.html（同一份）
