# 合成示例（无真实业务数据）

- `create_table_sample.csv`：用于创建表上传；示例订单/日期/渠道均为虚构。字段定义和主键须人工确认，不直接用于生产。
- `candidates_CHANNEL.xlsx`：普通单列候选Excel，CHANNEL列仅DEMO_A/B/C。它不是从当前数据库下载的带绑定模板；正式操作建议网页下载当前字段模板。可用候选上传入口选择/映射该列。
- `oracle_procedure_body.sql` / `mysql_procedure_body.sql`：只含空操作业务内容，供自定义过程内容框演示。不是完整创建SQL，不会执行真实业务写入。

不要把真实业务附件放入examples。`.gitignore`只允许这几个已审查的样例文件，不对白名单目录里任意文件放行。
