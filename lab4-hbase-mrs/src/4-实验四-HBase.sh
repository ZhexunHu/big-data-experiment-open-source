#!/bin/bash
# 4-实验四：HBase 现场演示（建表 → 写入 → 改价 → 查历史价 → 删表）
# 用法：bash /home/hadoop/demo/4-实验四-HBase.sh
export PATH=/usr/local/hadoop/bin:/usr/local/hbase/bin:$PATH

echo "==================== 实验四：华为 MRS / HBase ===================="

if ! jps | grep -q HMaster; then
  echo "HBase 未启动，先启动 ..."
  su - hadoop -c "/usr/local/hbase/bin/start-hbase.sh" 2>&1 | tail -2
  sleep 12
fi

echo "---- 进程 ----"
jps | grep -E 'HQuorumPeer|HMaster|HRegionServer' || echo "  未发现 HBase 进程"

# 若表已存在，先删掉，保证可重复演示
cat > /tmp/hb_drop.hb <<'EOF'
disable 'huawei_phones'
drop 'huawei_phones'
quit
EOF
su - hadoop -c "hbase shell /tmp/hb_drop.hb" >/dev/null 2>&1

echo
echo "---- 现场执行：建表 / 写入 / 改价 / 查历史价 / 删表 ----"
cat > /tmp/hb_demo.hb <<'EOF'
create 'huawei_phones',{NAME => 'base_info', VERSIONS =>2},{NAME => 'sale_info', VERSIONS =>10}
describe 'huawei_phones'
put 'huawei_phones','001','base_info:name','mate50'
put 'huawei_phones','001','sale_info:price','4999'
put 'huawei_phones','002','base_info:name','p50'
put 'huawei_phones','002','sale_info:price','4488'
count 'huawei_phones'
put 'huawei_phones','002','sale_info:price','3758'
get 'huawei_phones','002', {COLUMN=>'sale_info:price',VERSIONS=>2}
scan 'huawei_phones'
disable 'huawei_phones'
drop 'huawei_phones'
list
quit
EOF
su - hadoop -c "hbase shell /tmp/hb_demo.hb" 2>/dev/null \
  | grep -vE 'SLF4J|^HBase|^Version|^\s*$' | head -60

echo
echo "==================== 结束 ===================="
echo "讲法：表是刚建的，两条价格是我刚写进去的；改价之后再查，3758 和 4488 两条同时返回，说明 HBase 按时间戳保留历史版本。"
