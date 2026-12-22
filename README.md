# Database Table Manager｜数据库表管理工具

基于 **Python + Streamlit** 的本地数据库管理网页工具，支持 **Oracle** 和 **MySQL 8.0+**。当前仓库整理基线为 `v12`。

> **发布状态**：此包是仓库准备稿，不代表已通过公司发布审批、已选择开源许可证、CI 已在 GitHub 运行，或已完成真实数据库集成测试。请优先建立经授权的私有仓库，并先在测试库验证。

## 功能概览

| 模块 | 功能 |
| --- | --- |
| 表数据维护 | 多列组合筛选、更新、按模板上传新增、模拟数据预览后直接新增、指定行删除、差异高亮及结果下载 |
| 创建表 | 上传 Excel/CSV 表头和样本、配置字段定义与主键、预览 DDL、可选导入样本 |
| 表任务 | 为已有/新建表创建通用无参数 Procedure 和定时 Job，支持跨 Schema 及可见关联防重复检查 |

### v12 的模拟数据能力
- 数值范围、小数位、递增数列；文本字符集、前后缀、序号、UUID。
- 日期/TIME 区间和序列；固定或随机步长，随机范围或列表。
- 候选列表：手工输入，或下载/上传字段候选 Excel 模板；支持选工作表和候选列。
- NULL 概率、默认值、本批唯一限制、可选字段大小关系及派生时间链。
- 生成后预览并直接新增，不再需要先下载再 Upload；文件下载保留为可选备份。

## 环境与启动

需要 Python **3.10+**、访问目标数据库的网络、获授权的数据库账号。建议使用单位批准的受维护 Python 版本和独立虚拟环境。

```bash
python -m venv .venv
```

Windows PowerShell：
```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python database_tool_v12.py
```

macOS/Linux：
```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
python database_tool_v12.py
```

也可双击脚本；首次缺少依赖时输入 `y` 允许安装。双击使用哪套 Python 由系统文件关联决定；如需确保使用虚拟环境，请使用上述终端方式。

启动后会打开本机 `127.0.0.1` 网页，端口随机。保持启动终端运行，按 `Ctrl+C` 结束。关闭网页/工具**不会停用数据库中已启用的 Job/Event**。

**不要直接用 `streamlit run` 替代上述入口**：脚本通过内部启动标志区分启动器和网页运行阶段，普通用户请运行 `python database_tool_v12.py`。

## 连接说明

- **Oracle**：填写 `主机名:端口/服务名`、用户名和密码。默认 Schema 取数据库实际返回的 `CURRENT_SCHEMA`，不假定它必然等于用户名；旧库/认证要求可能需要 Oracle Client Thick 模式。
- **MySQL**：分别填写主机、端口、默认数据库（可选）和账号。Schema 就是数据库，不是用户名。支持 TLS 证书/主机名验证；只在获批准的可信网络考虑非 TLS 连接。
- 密码不写入脚本或输出文件，但会存在于运行中的会话/进程内。不要将本地网页改成公网共享服务。

本仓库发布副本只把原来的内部连接默认示例替换为 `db.example.local:1521/service.example.local`，并把业务表默认选择示例替换为 `EXAMPLE_TABLE`；其余业务代码未改动。通用示例不是可用的真实数据库配置。

## 两种新增方式

1. **按模板上传**：下载当前表模板 → 填写 → 同功能区 Upload → 校验/预览 → 确认新增。新 Excel 模板携带目标/结构关联标记；旧普通 Excel/CSV 仍按字段校验。
2. **模拟直接新增**：按表结构配置 → 生成模拟数据并预览 → 确认 → 点击“新增行”。不会混入第一功能区已上传的数据。

模拟生成/候选附件上传本身不写入数据库。同一已提交预览不能重复提交；提交回复不确定时，不要盲目重试。

## 重要规则与边界

- 多列筛选：同一行各列 **AND**；不同条件行 **OR**，不进行任意交叉组合。
- 空白：更新时跳过；新增时使用默认值；建表样本导入时为 NULL。`<NULL>` 明确空值；`<TEXT>` 用于字面转义；MySQL 的 `<EMPTY>` 明确空字符串。
- 更新/删除使用定位信息及支持字段原值校验；MySQL 要求主键/完整非空唯一索引，写入仅支持 InnoDB。
- Oracle 使用原生 Procedure / `DBMS_SCHEDULER`；MySQL 使用 Procedure / Event Scheduler。任务默认停用，不自动立即调用过程；工具不打开 MySQL 全局调度开关。
- 表/过程/任务 DDL 不能当作可回滚数据更新。建表成功但样本导入失败时保留表，不自动 DROP。
- 复杂类型、带时区时间戳等存在支持限制；关联检查不能穷尽动态 SQL、数据库链接、外部调度或不可见对象。
- Excel 尾部空白格式列目前可能触发表头校验；详见已知问题文档，未在此整理包中偷偷修改解析逻辑。

## 文档导航

- [完整用户手册](docs/USER_GUIDE.md)
- [Excel/CSV 与候选模板规则](docs/EXCEL_FORMATS.md)
- [数据库权限与运维边界](docs/OPERATIONS.md)
- [实现结构与数据流](docs/ARCHITECTURE.md)
- [已知问题/故障排查](docs/KNOWN_ISSUES.md)
- [本次整理校验报告](docs/VALIDATION.md)
- [GitHub 上传与发布检查表](docs/GITHUB_PUBLISH.md)
- [许可证及发布授权待确认事项](docs/LICENSING.md)
- [安全说明](SECURITY.md) / [贡献指南](CONTRIBUTING.md) / [变更记录](CHANGELOG.md)
- [纯模拟示例](examples/README.md)

## 测试

```bash
python -m unittest discover -s tests -v
```

测试仅覆盖本地纯模拟生成、候选/模板文件解析及假的事务连接控制，不需要数据库账号，不发起真实数据库连接。

仓库带有 GitHub Actions 示例，使用官方 Actions 的固定提交 SHA 和只读权限，在 Python 3.12 上安装依赖并运行单元测试。**工作流文件存在不等于 CI 已通过**，以实际仓库运行记录为准。测试也不能证明生产库权限、驱动/Client、排序规则、触发器、DDL 和任务调度已实测。

## 许可证与反馈

当前尚未指定开源许可证，**没有自动附加 MIT/Apache 授权**。请由有权决策的代码所有者/所属单位确认授权后再添加真实 `LICENSE`。

缺陷报告请使用仓库 Issue 表单，提供去敏错误、数据库类型和最小模拟样本。不要提交真实业务 Excel、SQL、凭据、内网地址或含敏感数据的截图。
