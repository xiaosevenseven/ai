# 人工智能学习


## 1. Python 基础与开发环境


- 创建虚拟环境：`python3 -m venv .venv`
- 激活虚拟环境：`source .venv/bin/activate`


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
## 3. 类型注解与 Pydantic


## 4-5. HTTP 与异步编程

## 6-7. FastAPI、Redis 与 Docker