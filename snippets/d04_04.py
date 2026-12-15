title = "  Python 入门  "
title = title.strip()

if not title:
    print("标题不能为空。")
elif len(title) > 40:
    print("标题太长。")
else:
    print(f"标题有效：{title}")
