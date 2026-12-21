# 实验三：中文手写数字识别（HOG + Spark MLlib 逻辑回归 + Django Web）

> 重庆大学《大数据架构与技术》课程实验 · 胡哲汛（20243194）、罗藩（20243936）

15 类中文手写数字（零壹…亿）图像分类：HOG 特征（1764 维）→ Spark MLlib 多类逻辑回归 → 混淆矩阵分析 → Django 在线识别。

## 结果
- 数据：15000 张 64×64 灰度图、15 类、每类 1000 张
- 划分：11250 训练 / 3750 测试
- 测试准确率 **83.63%（3136/3750）**
- 特征精度 %.1f → %.3f：81.39% → 83.63%（+2.24 个百分点）
- Web：Django 3.0.8，端口 8085，模型从 HDFS 的训练产物加载（本地副本 `model/model3_local`）

![混淆矩阵](screenshots/结果图/confusion.png)
![Web 演示](screenshots/web-demo.png)

## 结构
```
src/                 feature_hog.py / feature_hog_prec.py、rdd_logistic.py / rdd_logistic_prec.py、
                     df_logistic.py、ModelBasedSklearn.py、tsne_plot.py、confusion.py、plot_figs.py、
                     predict_demo.py、live_predict.py
web/                 Django 应用 handwrittenWords_frontend（views.py 已指向本地模型）
model/model3_local/  训练好的模型（data + metadata）
config/              requirements.txt、rec-ex4.service、运行配置说明.md
scripts/             演示/部署/接口测试脚本
data/samples/        30 张样例（全量 15000 张见课程资源包 RawDataset.zip）
docs/                实验三报告 PDF
screenshots/         结果图与 Web 界面截图
```

## 运行
```bash
python3 src/feature_hog_prec.py                 # 提 HOG 特征
spark-submit --master spark://master:7077 src/rdd_logistic_prec.py   # 训练
python3 src/live_predict.py                     # 命令行预测
cd web && python3 manage.py runserver 0.0.0.0:8085   # Web
```

## 依赖
numpy 1.19.5、scikit-image **0.17.2**（与训练一致）、pyspark 2.4.4、Django 3.0.8、Pillow 8.4.0

## 说明
- 模型与应用分离：训练产物在 HDFS `/home/hadoop/chn/model3`，Web 用本地副本；
- 部署踩坑：模型路径被解析到 HDFS、Django X-Frame-Options、systemd 环境变量（详见报告 4.9）。

## License
MIT
