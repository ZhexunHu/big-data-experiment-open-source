# 实验四：华为特色实验 —— 基于 MRS / HBase 的电商数据库实践

> 重庆大学《大数据架构与技术》课程实验 · 胡哲汛（20243194）、罗藩（20243936）

用 HBase 存电商手机表，演示“按访问模式分列族 + 多版本保留历史价”。

## 核心结论
表 `huawei_phones`：`base_info`（VERSIONS=2，基础信息）、`sale_info`（VERSIONS=10，价格）。
改价后再 `put` 同一个 cell，HBase **不覆盖**，而是按时间戳追加版本：

```
get 'huawei_phones','002',{COLUMN=>'sale_info:price',VERSIONS=>2}
  sale_info:price  timestamp=...436, value=3758   ← 新价
  sale_info:price  timestamp=...413, value=4488   ← 旧价（仍保留）
```

![终端运行截图](screenshots/hbase-terminal.png)

## 结构
```
src/4-实验四-HBase.sh   建表 → describe → put → count → 改价 → get 版本 → scan → drop
config/                  hbase-site.xml（伪分布式配置）、运行配置说明.md、MRS参数与端口.txt
scripts/run_hbase_demo.sh 演示脚本
data/                    huawei_phones.csv（样例数据与说明）
docs/                    实验四报告 docx、MRS集群实操清单、MRS-HBase 步骤、HBase 运行结果
screenshots/             HBase 终端运行截图
```

## 运行
```bash
bash scripts/run_hbase_demo.sh
# 或手工：hbase shell 逐条执行 src/4-实验四-HBase.sh 中的命令
```

## MRS 路线
华为云 MRS 集群（分析集群、LTS、含 HBase）→ 买 1 Mbit/s EIP 绑到主管理节点 → 安全组放行 9022 →
https://<EIP>:9022 用 admin 登录 Manager → HBase Shell。详见 `docs/MRS文档/MRS集群实操清单`。

## License
MIT
