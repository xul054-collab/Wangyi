import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
for p in ['/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc']: fm.fontManager.addfont(p)
plt.rcParams.update({'font.family':'Noto Sans CJK JP','font.size':10,'axes.spines.top':False,'axes.spines.right':False,
 'axes.edgecolor':'#999','xtick.color':'#444','ytick.color':'#444','axes.labelcolor':'#444','axes.unicode_minus':False})
B='#257de0'; G='#b8b8b8'; O='#f47230'; T='#191919'; R='#c8102e'
d=lambda n: pd.read_csv(f'data/{n}.csv')
def save(fig,n): fig.tight_layout(); fig.savefig(f'charts/{n}.png',dpi=220); plt.close(fig)
def title(ax,t): ax.set_title(t,fontsize=10.5,loc='left',color=T)

# 1 revenue structure
df=d('revenue_annual').dropna(subset=['total_100m']); x=np.arange(len(df)); w=0.36
fig,ax=plt.subplots(figsize=(4.2,2.7))
ax.bar(x-w/2,df.online_music_100m,w,color=B,label='在线音乐服务'); ax.bar(x+w/2,df.social_ent_100m,w,color=G,label='社交娱乐及其他')
for i,(a,b) in enumerate(df[['online_music_100m','social_ent_100m']].values):
    ax.text(i-w/2,a+1,f'{a:.1f}',ha='center',fontsize=8.5,color=T); ax.text(i+w/2,b+1,f'{b:.1f}',ha='center',fontsize=8.5,color=T)
ax.set_xticks(x); ax.set_xticklabels(df.period.astype(str)); ax.set_ylim(0,72); ax.set_ylabel('收入（亿元）')
ax.legend(frameon=False,fontsize=8,loc='upper left'); title(ax,'收入结构：在线音乐接棒社交娱乐')
save(fig,'c1_structure')

# 2 gross margin
gm=[('2022',14.4),('2023',26.7),('2024',33.7),('2025',35.7),('2026H1',37.2)]
fig,ax=plt.subplots(figsize=(4.2,2.7)); xs=[a for a,_ in gm]; ys=[b for _,b in gm]
ax.plot(xs,ys,color=B,lw=2,marker='o',ms=6)
for a,b in gm: ax.annotate(f'{b:.1f}%',(a,b),textcoords='offset points',xytext=(0,8),ha='center',fontsize=9,color=T)
ax.set_ylim(0,45); ax.set_ylabel('毛利率（%）'); ax.grid(axis='y',color='#eee'); title(ax,'毛利率持续改善')
save(fig,'c2_margin')

# 3 subscription growth
df=d('subscription_growth'); fig,ax=plt.subplots(figsize=(4.2,2.7))
cols=[B if not p.endswith('H1') else '#7fb2ee' for p in df.period]
ax.bar(df.period,df.sub_growth_pct,color=cols,width=0.55)
for p,v in zip(df.period,df.sub_growth_pct): ax.text(p,v+0.5,f'+{v:.1f}%',ha='center',fontsize=9,color=T)
ax.set_ylim(0,26); ax.set_ylabel('会员订阅收入同比（%）'); title(ax,'会员订阅增速明显放缓')
save(fig,'c3_subgrowth')

# 4 incremental H1
items=[('收入',1.32),('毛利',0.81),('销售及市场费用',1.32),('营业利润',-0.99)]
fig,ax=plt.subplots(figsize=(4.2,2.7))
cols=[B,B,O,R]
ax.bar([a for a,_ in items],[b for _,b in items],color=cols,width=0.55)
for a,b in items: ax.text(a,b+(0.05 if b>0 else -0.15),f'{b:+.2f}亿',ha='center',fontsize=9,color=T)
ax.axhline(0,color='#999',lw=0.8); ax.set_ylim(-1.3,1.7); ax.set_ylabel('同比变化（亿元）')
title(ax,'2026H1 同比变化：新增收入 ≈ 新增销售费用')
save(fig,'c4_incremental')

# 5 peer compare
lab=['2025 全年','最新一期\n（云音乐 26H1 / TME 26Q3）']; ncm=[13.3,5.3]; tme=[16.0,9.2]; x=np.arange(2); w=0.34
fig,ax=plt.subplots(figsize=(4.2,2.7))
ax.bar(x-w/2,ncm,w,color=B,label='网易云音乐 会员订阅'); ax.bar(x+w/2,tme,w,color=G,label='腾讯音乐 订阅 / 会员服务')
for i in range(2):
    ax.text(i-w/2,ncm[i]+0.4,f'+{ncm[i]}%',ha='center',fontsize=9,color=T); ax.text(i+w/2,tme[i]+0.4,f'+{tme[i]}%',ha='center',fontsize=9,color=T)
ax.set_xticks(x); ax.set_xticklabels(lab,fontsize=8.5); ax.set_ylim(0,21); ax.set_ylabel('同比（%）')
ax.legend(frameon=False,fontsize=7.8,loc='upper right'); title(ax,'会员收入增速：云音乐落后于腾讯音乐')
save(fig,'c5_peer')
