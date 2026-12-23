class NoUsableText(ValueError):
    pass


def summarize(text: str, max_chars: int) -> str:
    normalized = " ".join(text.split())

    if not normalized:
        raise NoUsableText()

    if len(normalized) <= max_chars:
        return normalized

    return normalized[:max_chars - 1] + "...."

if __name__ == '__main__':
    print(summarize("Python 后台任务 ", 20))
    print(summarize("ABCDEFGHIJKLMNOPQRSTUVWXYZ", 20,))
    try:
        summarize("   ", 20)
    except NoUsableText:
        print("没有可处理文本")