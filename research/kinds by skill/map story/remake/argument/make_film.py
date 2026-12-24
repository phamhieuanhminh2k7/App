# writes film.json (easier to keep right than 90 things by hand). run inside this folder: python make_film.py
import json, math
W=json.load(open('../../tool/world.json',encoding='utf8'))['countries']
RED,IND,YEL='#ec3f2b','#4a2fa3','#ffd21c'     # Egypt, Sudan, the piece: never changed
P=[[33.1667,22.0],[34.0799,22.0],[34.0,21.7667],[33.5529,21.725],[33.3598,21.8625]]
L02=[[34.0799,22.0],[34.1494,22.2039],[34.4956,22.2647],[34.6053,22.2841],[34.6881,22.2988],[34.7778,22.4958],[34.8707,22.6974],[34.9479,22.8578],[35.2092,22.7844],[35.5328,23.0705],[35.5558,23.0906],[35.628,23.146]]
CO=[[35.628,23.146],[35.698,22.946],[35.913,22.74],[36.23,22.629],[36.415,22.394],[36.83,22.098],[36.871,21.997]]
T=L02+CO[1:]
def km2(r):
    return abs(sum((b[0]-a[0])*(2+math.sin(math.radians(a[1]))+math.sin(math.radians(b[1]))) for a,b in zip(r,r[1:]+r[:1]))*math.pi/180/2*6371**2)
print('piece',round(km2(P)),'triangle',round(km2(T)),'times',round(km2(T)/km2(P),1))
HOME=[33.62,21.88]; C=[35.45,22.4]
th=[]
def a(do,at,until=None,**k):
    d={'do':do,'at':at}
    if until is not None:d['until']=until
    d.update(k);th.append(d);return d
def head(foot,size,wide,tilt=0,k=1.04): return [foot[0],round(foot[1]+k*size/(1080/wide)/math.cos(math.radians(tilt))/111,3)]   # where a figure's head is: tags start there
# ---- the world in colours
others=[k for k in W if k not in('EG','SD')]
cols=['#2fa866','#f07f23','#e58fb8','#35b5a8','#a8c93a','#b9774a']
grp=[[k for i,k in enumerate(others) if (i*7+i//6)%6==g] for g in range(6)]
for g in range(6):
    a('paint',.05+.4*g,'somebody+0.2',who=grp[g],color=cols[g],how='spread',take=.6,fade=.9,alpha=.9)
a('paint',0,who='EG',color=RED,alpha=.95,take=.01)
a('paint',0,who='SD',color=IND,alpha=.95,take=.01)
for g in range(6):
    a('paint',52.3+.2*g,who=grp[g],color=cols[g],how='spread',take=.6,alpha=.9,why='the first picture again')
# ---- the piece: always outlined in yellow; its fill is who is said to own it
a('paint',0,'1899-0.2',area='piece',color=YEL,alpha=1,take=.01,why='nobody')
a('paint','two',"Egypt#2",area='piece',color=IND,alpha=1,take=.01)
def claim(s,u,c,**k): a('paint',s,u,area='piece',color=c,alpha=1,take=k.pop('take',.3),fade=.1,**k)
def tri(s,u,c,**k): a('paint',s,u,area='triangle',color=c,alpha=1,take=k.pop('take',.3),fade=.1,**k)
claim('here#2+0.35','two',RED,**{'from':[33.6,22.0]})
tri('here#3+0.2','two',IND,**{'from':[35.4,22.0]})
claim('maps','Egypt#2',RED,take=.15); tri('maps','Egypt#2',IND,take=.15)
claim('Sudan#2','this#3',RED,**{'from':[33.6,22.0]}); tri('Sudan#2','claims',IND,**{'from':[35.4,22.0]})
a('outline','dips','still-0.2',area='piece',color=YEL,width=7,take=1)
# ---- opening
a('dot',0,'somebody+0.2',place='home',color=YEL,pulse=True,size=16)
a('icon',.15,'somebody+0.2',name='question',place='home',color='#15262f',size=150,dy=-26)
a('outline','sits',"1899-0.2",area='piece',color='white',width=9,take=.7)
a('label','Egypt',"1899-0.2",text='Egypt',place=[33.62,22.4],size=100)
a('icon','Egypt','1899-0.2',name='person',place=[33.0,22.12],color=RED,size=250,take=.3)
a('label','Sudan',"1899-0.2",text='Sudan',place=[33.62,21.42],size=100)
a('icon','Sudan','1899-0.2',name='person',place=[34.25,21.25],color=IND,size=250,take=.3)
# ---- 1899
a('line','one#2',"because+0.2",points=[[25.05,22.0],[36.87,22.0]],curve='parallel',color='white',width=13,by={'1':'after desert'},head='dot')
a('title','1899','Then',text='1899',size=130)
a('label','border','drawn+0.3',text='Egypt',place=[29.3,24.6],size=84)
a('label','border','drawn+0.3',text='Sudan',place=[29.6,19.3],size=84)
a('icon','Simple','Then+0.2',name='check',place=[31.4,22.0],color='#2fa866',size=190,dy=95,take=.3)
# ---- 1902
a('title','1902',"because+0.2",text='1902',size=130)
a('line','1902','two',points=[[25.05,22.0],[33.1667,22.0]],curve='parallel',color='#15262f',width=20,by={'1':'after drawn'},head='dot')
a('line','because+0.2','says',points=[[25.05,22.0],[36.87,22.0]],curve='parallel',color='white',width=13,take=.05,fade=.1,why='the same line, now without the head')
for i,(w,p) in enumerate([('tribes',[33.45,21.9]),('living',[33.79,21.9])]): a('icon',w,'dips',name='tent',place=p,color=RED,size=125,take=.3,dy=20)
for w,p in [('tribes+0.2',[35.1,22.3]),('living+0.2',[35.75,22.3]),('there+0.1',[35.42,22.62])]: a('icon',w,'bends+0.2',name='tent',place=p,color=IND,size=150,take=.3,dy=20)
a('label','living',"dips",text='Ababda',place=[33.62,21.6],kind='small',size=62)
a('label','there',"bends+0.2",text='Bisharin',place=[35.3,23.12],kind='small',size=62)
def l02(s,u,**k): a('line',s,u,points='bent',curve='parallel',color='#15262f',width=12,**k)
a('line','dips','Egypt#2',points='dip',curve='parallel',color='#15262f',width=12,take=.95)
a('line','and#2','Egypt#2',points='bend',curve='parallel',color='#15262f',width=12,take=1.15)
# ---- the quarrel of the maps
N,Z=[33.75,22.55],[35.3,20.86]
a('icon','now','Why',name='person',place=N,color=RED,size=210,take=.3)
a('icon','now','Why',name='person',place=Z,color=IND,size=180,take=.3)
a('label','now','Why',text='Egypt',place=[34.95,23.5],size=76)
a('label','now','Why',text='Sudan',place=[34.05,21.1],size=76)
def straight(s,u,take=.05,**k): a('line',s,u,points=[[31.5,22.0],[36.87,22.0]],curve='parallel',color='white',width=k.pop('width',14),take=take,fade=.1,**k)
straight('Egypt#2','Sudan#2',take=1.3)
a('label','Egypt#2+0.1','Sudan#2',text="My map!",place=head(N,210,410),kind='tag',color=RED,size=70)
a('icon','right#2','Sudan#2',name='check',place=[35.35,22.0],color='#2fa866',size=140,take=.25,dy=50)
l02('Sudan#2',"because#2",take=1.3)
a('label','Sudan#2+0.1','Why',text="No, my map!",place=head(Z,180,410),kind='tag',color=IND,size=66)
a('icon','is#3','Why',name='check',place=[34.85,22.72],color='#2fa866',size=140,take=.25,dy=50)
# ---- why: the triangle
def block(s,u,c,take=.05): a('paint',s,u,area='triangle',color=c,raise_=14,take=take,fade=.05)
a('dim','of#2','and#3+0.3',but='triangle',amount=.5)
block('this#2',"give",IND,take=.6)
spots=[[34.62,22.12],[35.4,22.12],[36.2,22.12],[34.95,22.34],[35.75,22.34],[35.15,22.56],[35.9,22.56],[35.3,22.77],[35.42,22.93],[36.35,22.3]]
for i,p in enumerate(spots):
    a('carry',round(30.05+i*.12,2),"and#3+0.1",who='piece',to=p,color=YEL,take=.42,raise_=16+i*.15,alpha=.95,fade=.2)
a('title','ten','and#3+0.1',text='×10',size=190,color=YEL)
a('line','coast','Both',points='shore',curve='parallel',color='#6ff0ff',width=18,by={str(len(CO)-1):'Sea'})
a('icon','coast','Both',name='ship',place=[36.75,22.75],color='#f07f23',size=120,take=.3)
a('label','coast+0.3','Both',text='Red Sea',place=[36.75,23.16],kind='sea',size=64)
for i,(s,u) in enumerate([('Both','countries'),('countries','want'),('want','it#4'),('it#4',"But"),("But",'claims')]):
    block(s,u,[RED,IND][i%2]) if i!=4 else block(s,u,IND)
a('icon','Both','claims',name='person',place=[34.6,22.95],color=RED,size=250,take=.2)
a('icon','countries','claims',name='person',place=[35.6,21.4],color=IND,size=190,take=.2)
a('label','want','But+0.3',text='Mine!',place=head([34.6,22.95],250,370,34),kind='tag',color=RED,size=74)
a('label','it#4-0.1','But+0.3',text='Mine!',place=head([35.6,21.4],190,370,34),kind='tag',color=IND,size=70)
# ---- the bargain: the line that gives you the triangle leaves the piece on the other side
block('claims','give',RED,take=.2); 
a('icon','claims','So#2',name='person',place=[33.7,22.5],color=RED,size=230,take=.25)
a('line','triangle#2','So#2',points=[[36.87,22.0],[31.5,22.0]],curve='parallel',color='white',width=14,by={'1':'this#3'},head='dot')
claim('this#3','says#4',IND,take=.25)
a('paint','this#3+0.1','So#2+0.05',area='piece',color=YEL,raise_=8,take=.35,fade=.01)
a('icon','little','So#2',name='cross',place='home',color=RED,size=150,take=.25,dy=30)
# ---- the hot potato
n,s=[33.62,22.5],[33.62,21.44]; E1,S1=[32.95,22.3],[34.3,21.2]
a('icon','So#2','2014',name='person',place=E1,color=RED,size=250,take=.25)
a('icon','So#2','2014',name='person',place=S1,color=IND,size=250,take=.25)
straight('So#2','Two#2')
def fly(at,until,fr,to,take): a('carry',at,until,who='piece',to=to,color=YEL,take=take,raise_=13,alpha=1,fade=.01,**{'from':fr})
def hole(s,u,c): a('paint',s,u,area='piece',color=c,alpha=1,take=.2,fade=.1)
fly('So#2','says#3','home',n,.4)
fly('says#3',"And#4",n,s,.5)
a('label',"says#3",'And#4',text='Yours!',place=head(E1,250,255,30,1.15),kind='tag',color=RED,size=74)
hole("Sudan's",'says#4',IND)
fly('And#4','2014',s,n,.6) if False else None
fly('And#4','Sudan#3',s,[33.62,21.37],.25)
fly('Sudan#3',"In#3",[33.62,21.37],n,.55)
a('label','Sudan#3','2014',text='No, yours!',place=head(S1,250,255,30,1.1),kind='tag',color=IND,size=74)
hole("Egypt's",'In#3+0.6',RED)
fly('In#3','an',n,'home',.6); th[-1]['fade']=.4
# ---- the flag
claim('In#3+0.6','Two#2',YEL)
a('line','2014','planted',points=[[33.15,22.4],[33.45,21.92]],curve='great',dash=True,color='white',width=9,head='plane',size=150,by={'1':'even'})
a('icon','even','Nobody',name='person',place=[33.45,21.86],color='#2fa866',size=270,take=.3)
a('icon','flag','recognised',name='flag',place=[33.66,21.84],color='#2fa866',size=300,how='drop',take=.3)
a('icon','daughter','Nobody',name='person',place=[33.97,21.86],color='#e58fb8',size=190,take=.3)
a('icon','princess','recognised',name='crown',place=[33.97,21.86],color='#f6b31c',size=115,how='drop',take=.3,dy=-165)
a('label','princess','recognised+0.3',text='“North Sudan”',place=head([33.66,21.84],300,135,36,1.1),kind='tag',color='#2fa866',size=60)
a('icon','recognised','Two#2',name='cross',place=[33.45,21.84],color=RED,size=260,take=.25)
a('icon','it#5','Two#2',name='cross',place=[33.9,21.84],color=IND,size=260,take=.25)
# ---- the end
a('number','Two#2','still+0.6',to=2060,**{'from':0},after=' km²',lands='kilometres',color=YEL,size=130)
a('icon','thousand-0.05','still',name='person',place=E1,color=RED,size=250,take=.25)
a('icon','thousand+0.3','still',name='person',place=S1,color=IND,size=250,take=.25)
hole('Two#2','still+0.4','#15262f')
fly('Two#2','thousand+0.2','home',n,.4); fly('thousand+0.2','square+0.2',n,s,.45); fly('square+0.2','kilometres+0.2',s,n,.4); fly('kilometres+0.2','and#5',n,s,.45); fly('and#5','still+0.4',s,'home',.4)
claim('still+0.4',None,YEL,take=.01)
a('dot','nobody#2',place='home',color=YEL,pulse=True,size=16)
a('icon','wants',name='question',place='home',color='#15262f',size=150,dy=-26,take=.3)
for d in th:
    if 'raise_' in d:d['raise']=d.pop('raise_')
cam=[dict(at=0,look='home',wide=9000,drift=2),
 dict(at='somebody-0.75',look='home',wide=215,tilt=22,take=2.85),
 dict(at='In-0.1',look=[31.2,22.1],wide=1400,tilt=0,take=1.5),
 dict(at='because-0.3',look=[34.88,21.97],wide=428,take=1.5),
 dict(at='Why',look=[35.35,22.4],wide=380,tilt=34,take=1.2),
 dict(at='and#3',look=[35.85,22.55],wide=370,tilt=34,take=1.1),
 dict(at='But',look=[34.95,22.2],wide=460,tilt=18,take=1.3),
 dict(at='piece#2-0.15',look=[33.6,21.98],wide=255,tilt=30,take=1.0),
 dict(at='2014-0.1',look=[33.72,21.98],wide=135,tilt=36,take=1.2),
 dict(at='Two#2-0.35',look=[33.6,21.98],wide=255,tilt=25,take=1.1),
 dict(at='kilometres+0.25',look='home',wide=9000,tilt=0,take=2.6)]
json.dump({'style':'atlas','words':'../words.json','places':{'home':HOME},'shapes':{'piece':P,'triangle':T},
 'lines':{'dip':[P[0],P[4],P[3],P[2],P[1]],'bend':L02,'shore':CO,'bent':[[31.5,22.0],P[0],P[4],P[3],P[2]]+L02},'camera':cam,'things':th},open('film.json','w',encoding='utf8'),indent=1,ensure_ascii=False)
