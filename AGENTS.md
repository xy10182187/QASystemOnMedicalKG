# AGENTS.md

本文件定义本仓库二次开发的默认纪律。除非用户在当前任务中明确覆盖，所有开发者和自动化代理都必须遵守。

## 1. 项目定位与优先级

本仓库基于上游医疗知识图谱问答项目进行二次开发，当前技术栈为 Python 3.12、Neo4j 4.4、py2neo 和 pyahocorasick。

工程优先级按以下顺序执行：

1. 保持医疗数据、图谱 Schema 和问答语义正确。
2. 保持与上游数据格式和核心流程兼容。
3. 保证修改可测试、可回滚、可维护。
4. 控制修改范围，避免无关重构。
5. 不把实验性代码直接混入核心问答链路。

未经明确要求，不替换技术栈，不大规模调整目录结构，不重写无关模块。

## 2. 项目结构与职责

- `chatbot_graph.py`：命令行问答入口，串联分类、解析和检索。
- `question_classifier.py`：实体识别、领域词典和问题类型分类。
- `question_parser.py`：将分类结果转换为 Cypher 查询。
- `answer_search.py`：执行 Cypher 并格式化答案。
- `build_medicalgraph.py`：读取 `data/medical.json` 并构建 Neo4j 图谱。
- `dict/`：实体词典与否定词表，必须使用 UTF-8。
- `data/medical.json`：医疗图谱源数据，不得随意改写或重新分发。
- `prepare_data/`：数据采集和预处理脚本，不属于在线问答运行链路。
- `tests/`：回归测试和运行环境兼容性测试。
- `docker-compose.yml`：本地 Neo4j 4.4 开发环境。

核心调用链：

```text
用户问题
  -> QuestionClassifier
  -> QuestionPaser
  -> AnswerSearcher
  -> Neo4j
  -> 格式化答案
```

修改任何节点时，必须检查它与前后节点的数据契约。

## 3. 开始工作前

修改代码前必须：

1. 阅读本文件、`README.md` 和目标模块。
2. 执行 `git status --short`，识别并保留用户已有修改。
3. 确认当前分支、`origin` 和任务边界。
4. 阅读目标模块的调用方、依赖方和相关测试。
5. 明确成功标准、失败路径和验证命令。
6. 涉及 Neo4j 写操作时，先确认目标是本地开发库，不是共享或生产数据库。
7. 复杂任务先给出简短计划，再修改代码。

不得在未理解当前图谱 Schema、问题类型和 Cypher 返回字段时直接修改问答逻辑。

## 4. 上游兼容与修改边界

- 优先通过新增独立模块、适配层或配置实现需求。
- 谨慎修改 `data/medical.json`、`dict/`、标签名、关系类型和属性名。
- 不随意修改现有问题类型标识，例如 `disease_symptom`、`disease_drug`。
- 不随意修改 Cypher 返回字段；`answer_search.py` 依赖固定键名。
- 通用兼容修复与业务定制应分开提交或至少分开说明。
- 明显偏离上游行为的改动记录到 `docs/upstream-delta.md`；文件不存在时按需创建。
- 不删除上游已有数据字段、兼容逻辑、注释或示例，除非已证明无用且任务明确要求。

出现以下情况时，先停止实现并报告风险：

- 需要改变图谱 Schema、标签、关系方向或属性语义。
- 需要执行不可逆数据迁移或批量删除。
- 需要改变公开输入输出格式。
- 需要更换 Neo4j、py2neo 或核心分词/匹配方案。
- 预计修改超过 10 个文件或 500 行代码。

## 5. Python 编码纪律

- 使用 Python 3.12，并保持与 `requirements.txt` 的固定版本兼容。
- 文本文件和源数据统一使用 UTF-8；打开中文词典和 JSON 时显式指定 `encoding="utf-8"`。
- 新代码避免 `import *`；旧代码可保留，触及相关模块时逐步改为显式导入。
- 文件、网络连接和数据库资源必须明确关闭或使用上下文管理器。
- 函数保持单一职责；只有出现真实复用时才抽象公共组件。
- 不吞掉异常。错误信息应包含操作对象和失败阶段，但不得包含密码或敏感数据。
- 不在核心模块中加入临时打印；调试日志完成后必须删除。
- 新增配置优先读取环境变量，并提供安全的本地默认值或 `.env.example`。

## 6. Neo4j 与 Cypher 纪律

- 本地开发环境固定使用 Neo4j 4.4，除非任务明确包含升级与兼容验证。
- 默认开发连接为 `http://127.0.0.1:7474`，浏览器地址为 `http://localhost:7474`。
- 不在新代码中硬编码真实用户名、密码、令牌或远程数据库地址。
- 所有来自用户、接口或文件的动态值必须通过 Cypher 参数传递，禁止字符串拼接，避免注入风险。
- 查询必须明确标签和关系类型，避免无界 `MATCH (n)` 用于业务请求。
- 新增高频查询前评估索引；新增索引需同时提供创建和验证方式。
- 写入操作必须考虑重复执行。优先使用可重复运行且结果一致的 `MERGE` 或显式唯一约束。
- `build_medicalgraph.py` 当前不是安全的重复导入工具。运行前必须确认数据库为空或使用新的隔离数据卷，否则可能产生重复节点和关系。
- 未经用户明确授权，不执行 `MATCH (n) DETACH DELETE n`、删除卷、删除数据库或其他破坏性操作。
- 数据迁移必须先备份、给出回滚方案，并在小样本上验证。

## 7. 医疗数据与产品安全

- 本项目输出仅用于知识检索和技术演示，不得表述为诊断、处方或个体化医疗建议。
- 新增回答模板时，避免确定性诊断措辞；涉及治疗、用药、禁忌和概率时保留来源与适用边界。
- 不引入真实患者信息、病历、身份证明、联系方式或其他个人敏感数据。
- 测试使用仓库自带数据、合成数据或脱敏数据。
- 不把医疗输入、完整问答记录或数据库凭据写入日志、快照和提交记录。
- 修改医疗数据前确认来源、许可、时效和可追溯性。仓库现有数据不得商用，遵循上游 README 的授权说明。
- 数据质量问题与程序缺陷分开处理，不能用代码静默掩盖错误数据。

## 8. 标准工作流

每个开发任务按以下顺序执行：

1. 复现问题或确认当前行为。
2. 定位最小相关调用链。
3. 阅读相关测试和相邻实现。
4. 写出可验证的成功标准。
5. 缺陷修复先增加能复现问题的回归测试。
6. 实现满足目标的最小修改。
7. 运行聚焦测试。
8. 根据影响范围运行完整测试和真实连接验证。
9. 检查最终 diff、生成文件和日志。
10. 汇报修改、验证结果和剩余风险。

“代码写完”不代表任务完成；必须有验证证据。

## 9. 环境与常用命令

所有命令从仓库根目录运行。

```powershell
# 创建虚拟环境
python -m venv .venv

# 安装依赖
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 启动 Neo4j
docker compose up -d neo4j

# 查看容器状态
docker compose ps

# 首次导入数据，仅允许在空数据库中运行
.\.venv\Scripts\python.exe build_medicalgraph.py

# 启动命令行问答
.\.venv\Scripts\python.exe chatbot_graph.py

# 运行完整测试
.\.venv\Scripts\python.exe -m unittest discover -s tests -v

# 检查 Python 语法
.\.venv\Scripts\python.exe -m compileall -q .
```

Neo4j 浏览器连接参数：

- URL：`neo4j://localhost:7687`
- Database：`neo4j`
- 用户名和密码仅限本地开发配置，不得复制到生产环境或公开文档。

无法运行某项验证时，必须说明原因，不能将“未运行”写成“通过”。

## 10. 测试要求

- 新增行为必须有测试覆盖。
- 修复缺陷必须先增加回归测试，并确认测试在修复前失败。
- 优先测试公开行为，不只检查实现细节。
- 分类器修改至少覆盖实体识别、否定词和新增问题类型。
- 解析器修改至少断言生成的 Cypher 结构、参数和返回字段。
- 答案格式修改至少覆盖空结果、重复结果、数量限制和中文输出。
- Neo4j 集成测试必须使用本地隔离数据库，不依赖共享环境。
- 数据导入修改至少测试重复执行策略、UTF-8、缺失字段和异常记录。
- 不通过删除测试、跳过断言或降低断言强度解决失败。

## 11. 依赖管理

新增或升级依赖前必须确认：

1. 标准库和现有依赖无法合理解决。
2. 许可证允许项目使用。
3. 依赖仍在维护，并兼容 Python 3.12 和 Neo4j 4.4。
4. 不会明显增加安全风险和安装复杂度。
5. 已更新 `requirements.txt` 并说明版本选择原因。

未经明确要求，不批量升级依赖，不更换包管理方式，不升级 Neo4j 主版本。

## 12. Git 纪律

- 不执行 `git push`、发布或部署，除非用户明确要求。
- 不自动提交，除非用户明确要求创建提交。
- 不覆盖、回滚或删除用户已有修改。
- 不使用 `git reset --hard`、`git checkout --` 等破坏性命令清理工作区。
- 不提交 `.venv/`、`__pycache__/`、导入日志、数据库卷或临时文件。
- 每次完成后检查：

```powershell
git status --short
git diff --check
git diff
```

最终 diff 必须与任务目标一致，不含无关格式化、调试代码和意外生成文件。

## 13. 完成标准

只有同时满足以下条件才能宣布完成：

- 成功标准已逐项验证。
- 新增或修改行为有测试覆盖。
- 聚焦测试通过，必要的完整测试通过。
- Python 语法检查通过。
- Neo4j 相关修改已在兼容版本上验证。
- 未修改无关代码，未覆盖用户现有改动。
- 未引入未说明的依赖、Schema 变化或数据迁移。
- 已说明未验证内容、已知限制和剩余风险。

## 14. 最终汇报格式

```markdown
### 修改内容
- 修改了什么，以及为什么这样修改。

### 涉及文件
- `path/to/file`：作用说明。

### 验证结果
- `<command>`：通过、失败或未运行，并说明原因。

### 数据与兼容性
- 是否改变图谱 Schema、数据格式或上游行为。
- 是否需要重新导入数据或执行迁移。

### 风险与遗留项
- 尚未验证的内容、已知限制和建议后续工作。
```

## 15. Web demo addendum

- backend/ contains FastAPI routes, services, Pydantic models, and pytest coverage.
- frontend/ contains the Vue 3 and Cytoscape demonstration client.
- Do not construct a Neo4j client at module import time. Create it lazily from configuration and make test doubles injectable.
- Run backend tests with .\.venv\Scripts\python.exe -m pytest backend/tests -q.
- Run frontend tests with pnpm -C frontend test and build with pnpm -C frontend build.
- Keep front-end API fields in camelCase because they mirror public API response models.
- Stop Neo4j with docker compose stop neo4j during low-memory development; never use docker compose down -v unless the user explicitly requests data removal.