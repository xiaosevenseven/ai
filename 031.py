import json


def parse_config(text):
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError("配置内容不是合法 JSON。") from exc


try:
    parse_config("{")
except ValueError as exc:
    print(exc)
    print(type(exc.__cause__).__name__)