from pathlib import Path

print("当前工作目录：")
print(Path.cwd())

print("当前脚本的绝对路径：")
print(Path(__file__).resolve())

print("当前脚本所在目录：")
print(Path(__file__).resolve().parent)