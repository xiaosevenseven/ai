for raw_value in ["2", "0", "abc"]:
    print(f"\n当前输入：{raw_value}")

    try:
        number = int(raw_value)
        result = 10 / number
    except ValueError:
        print("输入不是整数。")
    except ZeroDivisionError:
        print("输入不能为零。")
    else:
        print(f"计算结果：{result}")