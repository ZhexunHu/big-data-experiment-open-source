#!/usr/bin/env python3
#coding: UTF-8
"""
实验二：词频可视化（饼图 + 词云）
说明：服务器无图形界面/浏览器，用 matplotlib 替代 pyecharts 输出 PNG（效果等价）
"""
import os
import matplotlib
matplotlib.use('Agg')          # 无显示器环境下必须使用 Agg 后端
import matplotlib.pyplot as plt
from wordcloud import WordCloud

SAVAPATH = '/home/hadoop/Experiment/Ex2_WordCount/results/'
FONT = '/usr/share/fonts/wqy-microhei/wqy-microhei.ttc'

# 让 matplotlib 正常显示中文
plt.rcParams['font.sans-serif'] = ['WenQuanYi Micro Hei', 'Noto Sans CJK SC', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


class visualize:

    def rdd2dic(self, resRdd, topK):
        """
        【填空 3】把 (词, 频次) 的 RDD 转成字典，只保留前 topK 个
        :param resRdd: 按词频降序排序的结果 RDD
        :param topK: 截取长度
        :return: dict
        """
        resDic = resRdd.collectAsMap()            # RDD -> dict
        # 按频次降序排序后截取前 K 个
        items = sorted(resDic.items(), key=lambda kv: kv[1], reverse=True)[:topK]
        wordDicK = dict(items)
        return wordDicK

    def drawWordCloud(self, wordDic):
        """根据词频字典生成词云"""
        wc = WordCloud(font_path=FONT,
                       background_color='white',
                       max_words=2000,
                       width=1920, height=1080,
                       margin=5)
        wc.generate_from_frequencies(wordDic)
        os.makedirs(SAVAPATH, exist_ok=True)
        wc.to_file(os.path.join(SAVAPATH, '词云可视化.png'))

    def drawPie(self, wordDic):
        """根据词频字典画饼图"""
        labels = list(wordDic.keys())
        values = list(wordDic.values())
        fig, ax = plt.subplots(figsize=(10, 8))
        ax.pie(values, labels=labels, autopct='%1.1f%%', startangle=90,
               textprops={'fontsize': 11})
        ax.set_title('青年群体择偶观 · Top10 高频词占比', fontsize=15)
        os.makedirs(SAVAPATH, exist_ok=True)
        plt.tight_layout()
        plt.savefig(os.path.join(SAVAPATH, '饼图可视化.png'), dpi=150)
        plt.close(fig)
