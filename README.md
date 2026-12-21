# 人工智能学习


## 1. Python 基础与开发环境


- 创建虚拟环境：`python3 -m venv .venv`
- 激活虚拟环境：`source .venv/bin/activate`


| Python 类型 | 含义 | AI 应用场景 |
|---|---|---|
| `str` | 字符串 | 用户问题、模型回答 |
| `int` | 整数 | Token 数量、消息数量 |
| `float` | 浮点数 | 相似度、耗时 |
| `bool` | 布尔值 | 是否执行工具 |
| `list` | 列表 | 聊天记录、检索结果 |
| `dict` | 字典 | 模型参数、JSON 数据 |
| `tuple` | 元组 | 返回多个固定位置的值 |
| `None` | 空值 | 没有检索到资料 |

| 容器 | 主要用途 | 本周用途 |
|---|---|---|
| `list` | 有顺序的一批元素 | 文档列表、标签列表 |
| `dict` | 按字段名组织数据 | 一篇文档 |
| `tuple` | 固定结构的一组值 | 标签和数量的组合 |
| `set` | 去重、成员判断 | 记录已经出现过的标签 |

## 2. 文件、异常与模块化

| 函数 | 输入 | 结果 |
|---|---|---|
| `json.dumps(data)` | Python 数据 | 返回 JSON 字符串 |
| `json.loads(text)` | JSON 字符串 | 返回 Python 数据 |
| `json.dump(data, file)` | Python 数据、文件对象 | 把 JSON 写入文件 |
| `json.load(file)` | 文件对象 | 从文件读取并返回 Python 数据 |


日志级别

| 级别 | 适合记录什么 |
|---|---|
| `DEBUG` | 排查时需要的细节 |
| `INFO` | 正常业务事件 |
| `WARNING` | 需要关注，但通常仍能继续 |
| `ERROR` | 某项操作失败 |
| `CRITICAL` | 严重到影响核心运行的失败 |

日志 字段含义

| 字段 | 含义 |
|---|---|
| `timestamp` | 事件发生的时间 |
| `level` | 日志级别 |
| `logger` | 哪个模块记录了这条日志 |
| `event` | 发生了什么事件 |
| `operation_id` | 本次操作的标识 |
| `count` | 搜索结果数量 |
| `duration_ms` | 操作耗时，单位为毫秒 |
## 3. 类型注解与 Pydantic

| 参数 | 含义 |
|---|---|
| `gt=0` | 大于 0 |
| `ge=0` | 大于或等于 0 |
| `le=50` | 小于或等于 50 |
| `min_length=1` | 最小长度 |
| `max_length=100` | 最大长度 |
| `default_factory=list` | 缺省时调用 `list()` 创建列表 |

## 4-5. HTTP 与异步编程

| 类型 | 限制什么 |
|---|---|
| Connect timeout | 等待建立连接 |
| Read timeout | 等待接收数据 |
| Write timeout | 等待发送数据 |
| Pool timeout | 等待从连接池获得连接 |

## 6-7. FastAPI、Redis 与 Docker




| role | 含义 |
|---|---|
| system | 系统指令 |
| user | 用户输入 |
| assistant | AI 助手回复 |
| tool | 工具执行结果 |