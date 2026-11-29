import matplotlib.pyplot as plt
import matplotlib
import pandas as pd
matplotlib.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
matplotlib.rcParams["axes.unicode_minus"] = False
df = pd.DataFrame({
    "姓名": ["张三", "李四", "常五", "王六"],
    "第一次考试" : [93, 84, 78, 88],
    "第二次考试" : [86, 94, 72, 91],
    "第三次考试" : [79, 82, 97, 85],
})
print(df[["第一次考试", "第二次考试", "第三次考试"]].mean(axis=1))
print(df[["第一次考试", "第二次考试", "第三次考试"]].max(axis=1))
print(df[["第一次考试", "第二次考试", "第三次考试"]].min(axis=1))
x = ["第一次", "第二次", "第三次"]   
zhang = [93, 86, 79]               
li = [84, 94, 82]
chang = [78,72,97]
wang = [88, 91, 85]

plt.subplot(2, 2, 1)                
plt.plot(x, zhang, marker="o")
plt.title("张三")

plt.subplot(2, 2, 2)                 
plt.plot(x, li, marker="o")
plt.title("李四")

plt.subplot(2, 2, 3)                 
plt.plot(x, chang, marker="o")
plt.title("常五")

plt.subplot(2, 2, 4)                 
plt.plot(x, wang, marker="o")
plt.title("王六")

plt.tight_layout()
plt.savefig("考核图.png")
