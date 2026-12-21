#!/usr/bin/env python3
# 作者：胡哲汛 20243194 ／ 罗藩 20243936   《大数据架构与技术》实验
#coding: UTF-8
"""
实验二：词频统计
@author: 胡哲汛
说明：本文件补全了模板中 3 处留空（jiebaCut / wordcount / 无）
"""
from pyspark import SparkConf, SparkContext
from visualize import visualize
import jieba

SRCPATH = '/home/hadoop/Experiment/Ex2_WordCount/src/'

conf = SparkConf().setAppName("ex2").setMaster("local[*]")
sc = SparkContext(conf=conf)
sc.setLogLevel("WARN")


def getStopWords(stopWordsFilePath):
    """读取停用词表，返回 list"""
    with open(stopWordsFilePath, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f.readlines()]


def jiebaCut(answersFilePath):
    """
    结巴分词
    :param answersFilePath: answers.txt 路径
    :return: 分词后的词列表
    """
    # 读取 answers.txt，每一行对应一个回答
    answersRdd = sc.textFile(answersFilePath)

    # 【填空 1】用 RDD.reduce 把所有回答拼成一个长字符串
    merged = answersRdd.reduce(lambda a, b: a + b)

    # 结巴分词：把长字符串切成词列表
    words_list = jieba.lcut(merged)
    return words_list


def wordcount(isvisualize=False):
    """
    词频统计主流程
    :param isvisualize: 是否生成可视化
    :return: 按词频降序排列的 RDD
    """
    stopwords = getStopWords(SRCPATH + 'stop_words.txt')
    words_list = jiebaCut("file://" + SRCPATH + "answers.txt")

    # 把 Python list 变成 RDD，进入分布式计算
    wordsRdd = sc.parallelize(words_list)

    # 【填空 2】filter 去停用词 -> filter 去单字 -> map 成 (词,1) -> reduceByKey 汇总 -> sortBy 降序
    resRdd = wordsRdd \
        .filter(lambda word: word not in stopwords) \
        .filter(lambda word: len(word) > 1) \
        .map(lambda word: (word, 1)) \
        .reduceByKey(lambda a, b: a + b) \
        .sortBy(ascending=False, numPartitions=None, keyfunc=lambda x: x[1])

    if isvisualize:
        v = visualize()
        # 饼图：Top10
        pieDic = v.rdd2dic(resRdd, 10)
        v.drawPie(pieDic)
        # 词云：Top50
        wwDic = v.rdd2dic(resRdd, 50)
        v.drawWordCloud(wwDic)
    return resRdd


if __name__ == '__main__':
    resRdd = wordcount(isvisualize=False)
    top = resRdd.take(20)
    print("========== Top20 高频词 ==========")
    for i, (w, c) in enumerate(top, 1):
        print(f"{i:>2}. {w}\t{c}")
