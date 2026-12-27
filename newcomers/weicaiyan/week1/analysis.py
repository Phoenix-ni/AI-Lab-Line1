import pandas as pd                                  #自己写完之后，丢给豆包对比之后做出一点改动
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

plt.rcPararms['font.sans-serif']=['SimHei']
plt.rcParams['axes.unicode_minus'] = False

data = {
    '姓名': ['小明', '小红', '李华'],
    '第一次月考': [557, 567, 589],
    '第二次月考': [546, 589, 605],
    '第三次月考': [520, 600, 598]
}

df = pd.DataFrame(data)
print("----- 原始成绩单 -----")
print(df)
print("\n")

names_list = []
avg_list = []
max_list = []
min_list = []

for i in range(len(df)):
    name = df.loc[i, '姓名']
    names_list.append(name)
    
    score1 = df.loc[i, '第一次月考']
    score2 = df.loc[i, '第二次月考']
    score3 = df.loc[i, '第三次月考']
    
    scores = [score1, score2, score3]
    
    total_score = score1 + score2 + score3
    avg = total_score / 3
    avg_list.append(avg)
    
    max_score = max(scores)
    max_list.append(max_score)
    
    min_score = min(scores)
    min_list.append(min_score)
    
    print("姓名:", name, "| 平均分:", round(avg, 2), "| 最高分:", max_score, "| 最低分:", min_score)

print("\n")

sns.set_theme(style="whitegrid")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

x_labels = ['第一次月考', '第二次月考', '第三次月考']

ax1.plot(x_labels, [557, 546, 520], marker='o', label='小明', color='blue')
ax1.plot(x_labels, [567, 589, 600], marker='s', label='小红', color='orange')
ax1.plot(x_labels, [589, 605, 598], marker='^', label='李华', color='green')

ax1.set_title('学生月考成绩走势图')
ax1.set_xlabel('考试场次')
ax1.set_ylabel('分数')
ax1.legend()

ax1.text(0, 557+5, '557', ha='center')
ax1.text(1, 546+5, '546', ha='center')
ax1.text(2, 520+5, '520', ha='center')

ax1.text(0, 567+5, '567', ha='center')
ax1.text(1, 589+5, '589', ha='center')
ax1.text(2, 600+5, '600', ha='center')

ax1.text(0, 589+5, '589', ha='center')
ax1.text(1, 605+5, '605', ha='center')
ax1.text(2, 598+5, '598', ha='center')

sns.barplot(x=names_list, y=avg_list, ax=ax2, palette='viridis')
ax2.set_title('学生平均分对比')
ax2.set_ylabel('平均分')

for i in range(len(names_list)):
    ax2.text(i, avg_list[i] + 1, str(round(avg_list[i], 1)), ha='center')
plt.tight_layout()
plt.savefig('final_grade_chart.png', dpi=200) 
print("----- 处理完成！图表已保存为 final_grade_chart.png -----")
