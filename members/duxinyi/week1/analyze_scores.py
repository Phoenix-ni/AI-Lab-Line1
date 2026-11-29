import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

#导入数据
data = {
    '姓名':['小明','小红','李华'],
    '第一次月考':[557,567,589],
    '第二次月考':[546,589,605],
    '第三次月考':[520,600,598],
    '第四次月考':[530,595,602],
    '第五次月考':[549,605,607]
}
df = pd.DataFrame(data,columns=['姓名','第一次月考','第二次月考','第三次月考',\
                                '第四次月考','第五次月考'])

#分析数据：平均分、最高分、最低分
score_columns =['第一次月考','第二次月考','第三次月考','第四次月考','第五次月考']
df['平均分'] = df[score_columns].mean(axis=1)
df['最高分'] = df[score_columns].max(axis=1)
df['最低分'] = df[score_columns].min(axis=1)
print("成绩分析\n")
print(df)

#设置中文字体，防乱码
plt.rcParams['font.sans-serif']=['SimHei']
plt.rcParams['axes.unicode_minus']=False

exams = ['第一次月考','第二次月考','第三次月考','第四次月考','第五次月考']
x_pos = range(len(exams))

#子图1：三人分数折线图总览
figure,axes=plt.subplots(1,2,figsize=(14,5))
figure.suptitle('学生月考成绩趋势对比',fontsize=16,fontweight='bold')

ax1 = axes[0]
ax1.set_ylim(bottom=510,top=630)
for index,row in df.iterrows():
    line,=ax1.plot(x_pos,row[exams],marker='o',linewidth=2,label=row['姓名'])
    #添加数据标注
    for i,v in enumerate(row[exams]):
        offset = 4 if index==0 else(3 if index == 1 else 9)
        ax1.text(i,v+offset,str(v),ha='center',va='bottom',fontsize=9,color=line.get_color())

ax1.set_xticks(x_pos)
ax1.set_xticklabels(exams,rotation=15)
ax1.set_title('成绩走势总览')
ax1.set_xlabel('考试场次')
ax1.set_ylabel('分数')
ax1.legend(loc='best')
ax1.grid(alpha=0.3)

#子图2：三人平均分对比
ax2 = axes[1]
sns.barplot(x='姓名',y='平均分',data=df,ax=ax2,palette='viridis',capsize=0.1)
ax2.set_title('各同学平均分对比')
ax2.set_ylabel('平均分')
ax2.grid(alpha=0.3,axis='y')

plt.tight_layout()
plt.savefig('score_analysis.png',dpi=300,bbox_inches='tight')
print("图表已成功导出\n")
plt.show()

