import json,os,sys,random,subprocess,math
from PIL import Image,ImageDraw,ImageFilter
W,H=1920,1080
d=sys.argv[1]; os.chdir(d)
a=json.load(open('align.json',encoding='utf-8'))
text=a['text']; al=a['alignment']; chars=al['characters']; st=al['character_start_times_seconds']; en=al['character_end_times_seconds']
assert ''.join(chars)==text, "alignment mismatch"
dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','voice.mp3']))
total=dur+1.5
sc=json.load(open('scenes.json',encoding='utf-8'))
idx=[text.index(k) for k,_ in sc]
starts=[0.0]+[st[i]-0.3 for i in idx[1:]]
ends=starts[1:]+[total]
# palettes (top,bottom,bokeh) per scene mood
P=[((30,34,48),(70,62,58),(255,230,190)),((20,40,80),(200,140,90),(255,220,160)),((18,28,50),(60,70,95),(180,200,255)),((12,16,28),(40,48,70),(255,120,90)),
((8,14,24),(30,50,60),(150,220,230)),((40,28,20),(90,60,35),(255,200,140)),((14,20,40),(90,80,110),(220,200,255)),((30,50,70),(170,190,200),(255,255,240)),
((60,45,35),(150,115,80),(255,230,180)),((60,110,70),(220,210,150),(255,255,210)),((50,30,20),(140,80,40),(255,190,110)),((20,40,80),(210,160,100),(255,230,170)),
((55,50,45),(170,150,120),(255,245,220)),((40,40,55),(150,140,150),(255,235,235)),((90,60,30),(220,150,70),(255,220,150)),((25,20,20),(110,80,60),(255,210,170)),
((18,18,30),(80,60,45),(255,200,120)),((40,60,110),(240,180,110),(255,240,200))]
os.makedirs('bg',exist_ok=True)
for i,(top,bot,bk) in enumerate(P):
    random.seed(i*7+3)
    im=Image.new('RGB',(W,H)); px=ImageDraw.Draw(im)
    for y in range(H):
        t=y/H; px.line([(0,y),(W,y)],fill=tuple(int(top[c]*(1-t)+bot[c]*t) for c in range(3)))
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lay)
    for _ in range(55):
        r=random.randint(20,110); x=random.randint(-50,W+50); y=random.randint(0,H)
        ld.ellipse([x-r,y-r,x+r,y+r],fill=bk+(random.randint(18,60),))
    lay=lay.filter(ImageFilter.GaussianBlur(18))
    im=Image.alpha_composite(im.convert('RGBA'),lay)
    vg=Image.new('L',(W,H),0); vd=ImageDraw.Draw(vg)
    for k in range(60):
        vd.ellipse([-W*0.25+k*8,-H*0.35+k*6,W*1.25-k*8,H*1.35-k*6],fill=int(255*k/60))
    vg=vg.filter(ImageFilter.GaussianBlur(60))
    black=Image.new('RGBA',(W,H),(0,0,0,255))
    im=Image.composite(im,black,vg).convert('RGB')
    im.save(f'bg/b{i:02d}.png')
# clips
os.makedirs('clips',exist_ok=True)
lst=open('clips/list.txt','w')
for i,(s,e) in enumerate(zip(starts,ends)):
    D=e-s; fr=int(round(D*30)); out=f'clips/c{i:02d}.mp4'
    z='1+0.08*on/%d'%fr if i%2==0 else '1.08-0.08*on/%d'%fr
    vf=f"scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={fr}:s=1920x1080:fps=30,fade=t=in:st=0:d=0.6,fade=t=out:st={max(D-0.6,0):.3f}:d=0.6,format=yuv420p"
    src=f'img/S{i+1:02d}.png' if os.path.exists(f'img/S{i+1:02d}.png') else f'bg/b{i:02d}.png'
    subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-framerate','30','-i',src,'-frames:v',str(fr),'-vf',vf,'-c:v','libx264','-preset','veryfast','-crf','20',out],check=True)
    lst.write(f"file 'c{i:02d}.mp4'\n")
lst.close()
# subtitles
def fmt(t):
    h=int(t//3600); m=int(t%3600//60); s=t%60; return f"{h}:{m:02d}:{s:05.2f}"
segs=[];cur=0;i=0;n=len(text)
buf=''
for j,ch in enumerate(text):
    if ch=='\n':
        if buf.strip(): segs.append((cur,j)); 
        buf='';cur=j+1;continue
    buf+=ch
    brk = ch in '。」' or (ch in '、' and len(buf)>=12) or (len(buf)>=22 and (text.find('。',j)-j if text.find('。',j)>=0 else 99)>6)
    if brk and not (ch=='。' and j+1<n and text[j+1]=='」'):
        segs.append((cur,j+1)); buf=''; cur=j+1
if buf.strip(): segs.append((cur,n))
m=[]
for a_,b_ in segs:
    if m and text[a_:b_].strip(' \n。、」') == '' : m[-1]=(m[-1][0],b_)
    else: m.append((a_,b_))
segs=m
ass=["[Script Info]","ScriptType: v4.00+","PlayResX: 1920","PlayResY: 1080","","[V4+ Styles]",
"Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
"Style: Default,Noto Serif CJK JP,62,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,2,0,1,4,2,2,120,120,90,1",
"","[Events]","Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
ev=[]
for a_,b_ in segs:
    t=text[a_:b_].strip()
    if not t: continue
    k=a_
    while text[k] in ' \n': k+=1
    e=b_-1
    while text[e] in ' \n': e-=1
    ev.append([st[k],en[e]+0.15,t])
for q in range(len(ev)-1): ev[q][1]=min(ev[q][1],ev[q+1][0]-0.02)
for s0,e0,t in ev: ass.append(f"Dialogue: 0,{fmt(s0)},{fmt(e0)},Default,,0,0,0,,{t}")
open('subs.ass','w',encoding='utf-8').write('\n'.join(ass)+'\n')
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','clips/list.txt','-i','voice.mp3',
 '-vf','ass=subs.ass','-c:v','libx264','-preset','medium','-crf','20','-c:a','aac','-b:a','192k','-af','apad','-t',f'{total:.2f}','-movflags','+faststart','final.mp4'],check=True)
print('done',total,len(segs))
