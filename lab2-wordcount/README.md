# 实验二：Spark 词频统计（WordCount）+ 可视化

> 重庆大学《大数据架构与技术》课程实验 · 胡哲汛（20243194）、罗藩（20243936）

在 Hadoop 2.8.5 + Spark 2.4.4 集群上用 PySpark 对知乎“择偶观”回答做中文分词与词频统计，
输出 Top20 与饼图/词云。

## 结果
Top20：身高 2627、家庭 2018、父母 2002、性格 1882、男生 1640、朋友 1618、条件 1568、学历 1445…
饼图 Top10：身高 15.0%、家庭 11.5%、父母 11.5%、性格 10.8%、男生 9.4%…

![词云](screenshots/词云可视化.png)
![饼图](screenshots/饼图可视化.png)

## 结构
```
src/WordCount_demo.py    jiebaCut（reduce 拼接）+ wordcount（filter-filter-map-reduceByKey-sortBy）
src/visualize.py         rdd2dic + drawPie + drawWordCloud（matplotlib Agg 出 PNG）
src/模板-原始WordCount.py  课程模板（3 处留空，用于对照）
scripts/run_wordcount.sh 演示脚本（含 --name 20243194_WordCount）
data/                    停用词表 + 样例（全量 answers 3107 行见课程资源包）
docs/                    实验报告 PDF、运行日志
screenshots/             词云、饼图、集群拓扑
```

## 运行
```bash
pip install -r src/requirements.txt      # jieba 0.42.1 / wordcloud 1.8.1 / matplotlib 3.3.4
spark-submit --name 20243194_WordCount --master spark://master:7077 \
  --driver-memory 700m --executor-memory 600m src/WordCount_demo.py
```

## 说明
- 模板可视化用 pyecharts + selenium（需 Chrome），云服务器无图形界面，改用 matplotlib 直接输出 PNG，数据与统计结果一致；
- 停用词表 2057 词，两遍 filter 去掉停用词与单字；
- 数据来源：课程资源包 Ex2_WordCount/src/answers.txt（3107 行）。

## License
MIT
