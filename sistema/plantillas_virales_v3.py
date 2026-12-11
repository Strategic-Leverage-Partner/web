# Plantillas virales estilo CapCut v3 (11-dic-2026): MUSICA DISTINTA EN CADA VIDEO + tema "slp" alineado al MANUAL DE IDENTIDAD SLP
# SLP (manual 3.1): Amarillo #D39114 (C12 M40 Y100 K5), Morado #1E1F49 (C100 M100 Y32 K38), Verde #1F5948 (C90 M40 Y72 K32), Celeste #4C92B8 (C71 M25 Y14 K7).
# Tipografia manual: Myriad Pro (sustituto libre: Source Sans 3). Sin glitch, sin neon, sin triangulo dorado decorativo.
# Uso: render(escenas, salida, tema, plantilla, musica=None) -> dict con la firma musical usada.
# musica: texto unico por pieza (p. ej. 'personal-2026-12-11-10:00'). Si se omite se deriva del nombre de salida + textos.
# Antes de renderizar pasa evitar=[firmas usadas en los ultimos 14 dias] para no repetir progresion+ritmo+instrumento.
import sys, subprocess, math, wave, hashlib, json, numpy as np
sys.path.insert(0,'.')
from PIL import Image, ImageDraw, ImageFont, ImageChops
F="/usr/share/fonts/truetype/google-fonts/ofl/"; ANTON=F+"anton/Anton-Regular.ttf"; INTERB="/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
W,H,FPS=1080,1920,30
BPM=124  # se reemplaza en cada render por el tempo elegido
TEMAS={
 "personal":dict(bg=[(11,26,46),(20,20,20),(42,48,56),(43,30,22)],acc=(124,198,232),acc_t=(11,20,35),txt=(255,255,255),sub=(201,206,212),firma="@jonathan.f.duran.3"),
 "skyline":dict(bg=[(29,29,27),(45,40,32)],acc=(255,201,97),acc_t=(29,29,27),txt=(239,238,234),sub=(239,238,234),firma="WhatsApp +593 96 300 2600"),
 "trivida":dict(bg=[(11,61,145),(21,101,192)],acc=(255,183,77),acc_t=(11,40,90),txt=(255,255,255),sub=(230,236,245),firma="WhatsApp +593 99 541 0650"),
 "slp":dict(bg=[(30,31,73)],bg2=(31,89,72),acc=(211,145,20),acc_t=(30,31,73),txt=(255,255,255),sub=(214,230,240),cel=(76,146,184),franja=[(211,145,20),(30,31,73),(31,89,72),(76,146,184)],fbig=("SS3","Black"),fmid=("SS3","Bold"),fsmall=("SS3","SemiBold"),singlitch=True,logo="SLP_logo_negativo.png",firma="WhatsApp +593 99 572 8488 · strategicleverage.partners"),
}
SS3="/usr/share/fonts/truetype/google-fonts/ofl/sourcesans3/SourceSans3[wght].ttf"
def font(p,s,var=None):
    f=ImageFont.truetype(p,s)
    if var:
        try: f.set_variation_by_name(var)
        except Exception:
            try: f.set_variation_by_name(var.encode())
            except Exception: pass
    f._var=var; return f
def tfont(th,kind,s):
    k={"big":"fbig","hl":"fbig","mid":"fmid"}.get(kind,"fsmall")
    if k in th: p,v=th[k]; return font(SS3 if p=="SS3" else p,s,v)
    return font(ANTON,s) if kind in("big","hl") else font(INTERB,s)
def wrap(d,t,f,mw):
    out=[];cur=""
    for w in t.split():
        x=(cur+" "+w).strip()
        if d.textlength(x,font=f)<=mw: cur=x
        else: out.append(cur); cur=w
    if cur: out.append(cur)
    return out
def ease_back(t):  # rebote tipo CapCut
    t=min(max(t,0),1); c=1.70158; return 1+(c+1)*(t-1)**3+c*(t-1)**2
def bg(th,i):
    c1=th["bg"][i%len(th["bg"])]; c2=th.get("bg2") or tuple(min(255,int(v*1.35)+6) for v in c1)
    g=Image.new("RGB",(1,H))
    for y in range(H): k=y/H; g.putpixel((0,y),tuple(int(c1[j]*(1-k)+c2[j]*k) for j in range(3)))
    g=g.resize((W,H)); d=ImageDraw.Draw(g,"RGBA")
    for x in range(0,W,120): d.line([(x,0),(x,H)],fill=(255,255,255,6))
    return g
_LOGOS={}
def logo(th):
    import os
    p=th.get("logo")
    if not p: return None
    if p not in _LOGOS:
        for c in (p, os.path.join(os.path.dirname(os.path.abspath(__file__)),p)):
            if os.path.exists(c):
                L=Image.open(c).convert("RGBA"); w=400; _LOGOS[p]=L.resize((w,int(L.height*w/L.width))); break
        else: _LOGOS[p]=None
    return _LOGOS[p]
def draw_text(im,th,sc,t,mode):
    L=logo(th)
    if L is not None: im.paste(L,((W-L.width)//2,215),L)
    d=ImageDraw.Draw(im,"RGBA"); words=[]
    blocks=[]
    for txt,kind in sc["lines"]:
        f=tfont(th,kind,120 if kind in("big","hl") else (62 if kind=="mid" else 44))
        sz=f.size
        while max(d.textlength(w,font=f) for w in txt.split())>880 and sz>36: sz-=6; f=tfont(th,kind,sz)
        blocks.append((wrap(d,txt,f,880),kind,f))
    hh=sum(int(f.getbbox("Ay")[3]*1.2)*len(ls)+24 for ls,k,f in blocks)
    y=max(420 if th.get("logo") else 320,int((H-hh)/2)-120); n_words=sum(len(l.split()) for ls,_,_ in blocks for l in ls); wi=0
    for ls,kind,f in blocks:
        asc=f.getbbox("Ay")[3]
        for ln in ls:
            tw=d.textlength(ln,font=f); x0=(W-tw)/2
            if mode=="WORDPOP" and kind!="hl":
                cx=x0
                for w in ln.split():
                    a=ease_back((t*1.6-wi/max(n_words,1))*4); wi+=1
                    if a<=0: break
                    ww=d.textlength(w,font=f); s=max(0.01,a)
                    tile=Image.new("RGBA",(int(ww)+40,asc+40),(0,0,0,0)); td=ImageDraw.Draw(tile)
                    if kind=="hl": td.rounded_rectangle([4,6,ww+36,asc+34],radius=12,fill=th["acc"]+(255,)); td.text((20,14),w,font=f,fill=th["acc_t"])
                    else: td.text((20,14),w,font=f,fill=th["txt"],stroke_width=3,stroke_fill=(0,0,0))
                    tw2,th2=max(1,int(tile.width*s)),max(1,int(tile.height*s)); tile=tile.resize((tw2,th2))
                    im.paste(tile,(int(cx+ww/2-tw2/2),int(y+asc/2-th2/2)),tile); cx+=ww+d.textlength(" ",font=f)
            else:
                a=ease_back(t*5); s=0.6+0.4*min(a,1.15)
                tile=Image.new("RGBA",(int(tw)+60,asc+44),(0,0,0,0)); td=ImageDraw.Draw(tile)
                if kind=="hl": td.rounded_rectangle([6,6,tw+54,asc+38],radius=14,fill=th["acc"]+(255,)); td.text((30,14),ln,font=f,fill=th["acc_t"])
                else: td.text((30,14),ln,font=f,fill=th["txt"] if kind!="small" else th["sub"],stroke_width=3 if kind!="small" else 0,stroke_fill=(0,0,0))
                tile=tile.resize((max(1,int(tile.width*s)),max(1,int(tile.height*s))))
                im.paste(tile,(int(W/2-tile.width/2),int(y+asc/2-tile.height/2)),tile)
            y+=int(asc*1.2)
        y+=24
    ft=tfont(th,"small",30) if "fsmall" in th else font(INTERB,30); s=th["firma"]; d.text(((W-d.textlength(s,font=ft))/2,1540),s,font=ft,fill=th["sub"]+(230,))
    if th.get("franja"):  # franja institucional de 4 colores (manual SLP 3.1), dentro de zona segura
        x=W/2-4*70/2
        for c in th["franja"]: d.polygon([(x+12,1588),(x+70,1588),(x+58,1600),(x,1600)],fill=c+(255,)); x+=70
def zoom(im,k):
    cw,ch=int(W/k),int(H/k); return im.crop(((W-cw)//2,(H-ch)//2,(W-cw)//2+cw,(H-ch)//2+ch)).resize((W,H))
def glitch(im,amt):
    r,g,b=im.split(); o=int(18*amt)
    r=ImageChops.offset(r,o,0); b=ImageChops.offset(b,-o,0); out=Image.merge("RGB",(r,g,b))
    d=ImageDraw.Draw(out,"RGBA")
    for i in range(int(6*amt)): yy=np.random.randint(0,H); d.rectangle([0,yy,W,yy+np.random.randint(4,30)],fill=(255,255,255,int(40*amt)))
    return out
def render(scenes,out,tema="personal",plantilla="PUNCH",sec=2.0,musica=None,evitar=()):
    global BPM
    if musica is None: musica=out.split("/")[-1]+"|"+"|".join(t for s in scenes for t,_ in s["lines"])
    firma=elegir_musica(musica,tema,evitar); BPM=firma["bpm"]
    th=TEMAS[tema]; n=int(sec*FPS); beat=60/BPM; frames=[]; cuts=[]
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",out+"_v.mp4"],stdin=subprocess.PIPE)
    prev=None
    for si,sc in enumerate(scenes):
        mode=sc.get("plantilla",plantilla); base=bg(th,si); cuts.append(si*sec)
        for f in range(n):
            t=f/n; tt=si*sec+t*sec
            im=base.copy(); draw_text(im,th,sc,t,mode)
            ph=(tt%beat)/beat
            if mode in("PUNCH","WORDPOP"): im=zoom(im,1.0+0.06*math.exp(-ph*6))
            if mode=="GLITCH" and f<5 and not th.get("singlitch"): im=glitch(im,1-f/5)
            if mode=="GLITCH" and th.get("singlitch"): im=zoom(im,1.0+0.04*math.exp(-ph*6))
            if mode=="WHIP" and f<6 and prev is not None:
                k=f/6; off=int(W*(1-k)); bl=Image.new("RGB",(W,H)); bl.paste(prev.crop((W-off,0,W,H)) if off>0 else prev,(0,0)); bl.paste(im.crop((0,0,W-off,H)),(off,0)); im=bl
            if f<3: im=Image.blend(im,Image.new("RGB",(W,H),th["sub"]),0.25*(1-f/3))
            d=ImageDraw.Draw(im); d.rectangle([0,0,int(W*(si*n+f+1)/(n*len(scenes))),7],fill=th["acc"])
            p.stdin.write(im.tobytes())
            if f==n-1: prev=im
    p.stdin.close(); p.wait(); dur=n*len(scenes)/FPS
    audio(dur,cuts,out+"_m.wav",[s.get("plantilla",plantilla) for s in scenes],firma)
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",out+"_v.mp4","-i",out+"_m.wav","-af",f"afade=t=out:st={dur-0.6:.2f}:d=0.6,loudnorm=I=-14:TP=-1.5:LRA=7","-c:v","libx264","-preset","slow","-crf","26","-c:a","aac","-b:a","160k","-ar","48000","-shortest","-movflags","+faststart",out+".mp4"],check=True)
    firma=dict(firma,dur=dur); json.dump(firma,open(out+"_musica.json","w"),ensure_ascii=False); print("MUSICA:",firma["id"]); return firma
def audio_v1(dur,cuts,outp,modes,sr=44100):
    t=np.arange(int(sr*dur))/sr; y=np.zeros_like(t); beat=60/BPM; rng=np.random.default_rng(7)
    ch=[[220,277.18,329.63],[196,246.94,293.66],[174.61,220,261.63],[196,246.94,293.66]]
    for i in range(int(dur/beat)+1):
        s=int(i*beat*sr); L=int(0.32*sr)
        if s>=len(t): break
        tt=np.arange(min(L,len(t)-s))/sr; f=48+90*np.exp(-tt*28)
        y[s:s+len(tt)]+=0.7*np.exp(-tt*9)*np.sin(2*np.pi*np.cumsum(f)/sr)
        h=int((i+0.5)*beat*sr)
        if h+2000<len(t): y[h:h+2000]+=0.07*rng.standard_normal(2000)*np.exp(-np.arange(2000)/sr*90)
        bar=ch[(i//4)%4]; e=min(len(t),s+int(beat*sr)); tb=np.arange(e-s)/sr
        for fq in bar: y[s:e]+=0.035*np.exp(-tb*3)*np.sign(np.sin(2*np.pi*fq*tb))
        y[s:e]+=0.1*np.sin(2*np.pi*bar[0]/2*tb)
    for c,m in zip(cuts,modes):  # SFX por corte
        s=int(max(0,c-0.12)*sr); L=int(0.35*sr); tt=np.arange(min(L,len(t)-s))/sr
        if m in("WHIP","PUNCH"): y[s:s+len(tt)]+=0.35*rng.standard_normal(len(tt))*np.sin(np.pi*tt/0.35)**2*(0.5+0.5*np.sin(2*np.pi*8*tt))
        elif m=="GLITCH": y[s:s+len(tt)]+=0.3*np.sign(np.sin(2*np.pi*(900-1800*tt)*tt))*np.exp(-tt*10)
        else: y[s:s+len(tt)]+=0.4*np.sin(2*np.pi*(600+900*np.exp(-tt*40))*tt)*np.exp(-tt*30)
    y=np.tanh(y*1.4); y/=np.abs(y).max()+1e-9
    w=wave.open(outp,"w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((y*0.9*32767).astype(np.int16).tobytes()); w.close()

# ---------------- MOTOR MUSICAL v2 ----------------
NOTA={"C":0,"C#":1,"D":2,"Eb":3,"E":4,"F":5,"F#":6,"G":7,"Ab":8,"A":9,"Bb":10,"B":11}
PROG={  # grados (semitonos desde la tonica) de triadas; m = menor
 "epica":[(0,"m"),(8,""),(3,""),(10,"")],          # i-VI-III-VII
 "ejecutiva":[(0,""),(7,""),(9,"m"),(5,"")],        # I-V-vi-IV
 "reflexiva":[(9,"m"),(5,""),(0,""),(7,"")],        # vi-IV-I-V
 "tension":[(0,"m"),(10,""),(8,""),(7,"")],          # i-VII-VI-V
 "noble":[(0,""),(5,""),(9,"m"),(7,"")],            # I-IV-vi-V
 "nocturna":[(0,"m"),(5,"m"),(10,""),(3,"")],       # i-iv-VII-III
 "ascenso":[(5,""),(7,""),(9,"m"),(0,"")],           # IV-V-vi-I
 "cine":[(0,"m"),(3,""),(10,""),(5,"m")],           # i-III-VII-iv
}
RITMO=["four_floor","half_time","trap","broken","march"]
INSTR=["pad","pluck","keys","brass","strings_stab"]
BPMS=[96,104,110,116,120,124,128,132,138]
TONO_POR_TEMA={  # moods permitidos por marca (nunca triste en marca personal)
 "personal":["epica","ejecutiva","noble","ascenso","cine","tension"],
 "skyline":["ejecutiva","noble","ascenso","epica"],
 "trivida":["reflexiva","noble","ascenso","ejecutiva"],
 "slp":["ejecutiva","noble","cine","nocturna"],  # sobrio, corporativo, autoridad financiera
}
RITMO_TEMA={"slp":["four_floor","half_time","broken"]}  # SLP: nada de trap ni marcha
INSTR_TEMA={"slp":["pad","keys","pluck","strings_stab"]}  # SLP: sin metales estridentes
def elegir_musica(clave,tema="personal",evitar=()):
    h=int(hashlib.sha256(clave.encode()).hexdigest(),16); evitar=set(evitar)
    for intento in range(200):
        r=np.random.default_rng((h+intento*7919)%(2**63))
        prog=r.choice(TONO_POR_TEMA.get(tema,list(PROG))); ritmo=r.choice(RITMO_TEMA.get(tema,RITMO)); instr=r.choice(INSTR_TEMA.get(tema,INSTR))
        bpm=int(r.choice(BPMS)); tonica=r.choice(list(NOTA)); arpegio=bool(r.random()<0.6); sub=bool(r.random()<0.7)
        fid=f"{prog}-{ritmo}-{instr}-{bpm}-{tonica}"
        base=f"{prog}-{ritmo}-{instr}"
        if fid not in evitar and base not in {e.rsplit('-',2)[0] for e in evitar}: break
    return dict(id=fid,base=base,prog=prog,ritmo=ritmo,instr=instr,bpm=bpm,tonica=tonica,arpegio=arpegio,sub=sub,semilla=int(h%(2**31)))
def _hz(semi): return 110.0*2**(semi/12)
def _voz(instr,f,tb):
    w=2*np.pi*f*tb
    if instr=="pad": return (np.sin(w)+0.5*np.sin(2*w+0.3)+0.3*np.sin(w*1.003))*np.minimum(1,tb*4)
    if instr=="pluck": return np.sign(np.sin(w))*np.exp(-tb*7)*0.8+np.sin(2*w)*np.exp(-tb*10)*0.4
    if instr=="keys": return (np.sin(w)+0.4*np.sin(2*w)+0.2*np.sin(3*w))*np.exp(-tb*3.5)
    if instr=="brass": return np.tanh(3*np.sin(w)+np.sin(2*w))*np.minimum(1,tb*12)*np.exp(-tb*1.2)
    return (2*((f*tb)%1)-1)*np.exp(-tb*9)  # strings_stab (sierra corta)
def audio(dur,cuts,outp,modes,firma=None,sr=44100):
    if firma is None: firma=elegir_musica(outp)
    t=np.arange(int(sr*dur))/sr; y=np.zeros_like(t); bpm=firma["bpm"]; beat=60/bpm
    rng=np.random.default_rng(firma["semilla"]); k=NOTA[firma["tonica"]]
    acordes=[[k+g,k+g+(3 if q=="m" else 4),k+g+7] for g,q in PROG[firma["prog"]]]
    def kick(s,amp=0.7):
        L=int(0.32*sr); tt=np.arange(min(L,len(t)-s))/sr
        if len(tt)>0: y[s:s+len(tt)]+=amp*np.exp(-tt*9)*np.sin(2*np.pi*np.cumsum(48+90*np.exp(-tt*28))/sr)
    def snare(s,amp=0.25):
        L=int(0.18*sr); tt=np.arange(min(L,len(t)-s))/sr
        if len(tt)>0: y[s:s+len(tt)]+=amp*rng.standard_normal(len(tt))*np.exp(-tt*22)+0.1*np.sin(2*np.pi*190*tt)*np.exp(-tt*30)
    def hat(s,amp=0.06):
        L=1800
        if s+L<len(t): y[s:s+L]+=amp*rng.standard_normal(L)*np.exp(-np.arange(L)/sr*90)
    nb=int(dur/beat)+1; R=firma["ritmo"]
    for i in range(nb):
        s=int(i*beat*sr)
        if s>=len(t): break
        if R=="four_floor": kick(s); hat(int((i+0.5)*beat*sr))
        elif R=="half_time":
            if i%4==0: kick(s,0.8)
            if i%4==2: snare(s,0.3)
            hat(int((i+0.5)*beat*sr),0.05)
        elif R=="trap":
            if i%4 in(0,) or (i%8==3): kick(s,0.8)
            if i%4==2: snare(s,0.3)
            for q in range(4 if i%2 else 2): hat(int((i+q/(4 if i%2 else 2))*beat*sr),0.045)
        elif R=="broken":
            if i%4 in(0,3): kick(s)
            if i%4==2: snare(s)
            if i%2: hat(int((i+0.75)*beat*sr))
        else:  # march
            kick(s,0.55)
            if i%2: snare(s,0.2); snare(int((i+0.5)*beat*sr),0.12)
        bar=acordes[(i//4)%4]; e=min(len(t),s+int(beat*sr)); tb=np.arange(e-s)/sr
        for n in bar: y[s:e]+=0.03*_voz(firma["instr"],_hz(n),tb)
        if firma["sub"]: y[s:e]+=0.1*np.sin(2*np.pi*_hz(bar[0]-12)*tb)
        if firma["arpegio"]:
            for q in range(2):
                s2=int((i+q/2)*beat*sr); e2=min(len(t),s2+int(beat*sr/2))
                if s2<e2: tb2=np.arange(e2-s2)/sr; y[s2:e2]+=0.025*np.sin(2*np.pi*_hz(bar[(i*2+q)%3]+12)*tb2)*np.exp(-tb2*8)
    for c,m in zip(cuts,modes):  # SFX por corte, con variacion por semilla
        s=int(max(0,c-0.12)*sr); L=int(0.35*sr); tt=np.arange(min(L,len(t)-s))/sr; v=0.7+0.6*rng.random()
        if m in("WHIP","PUNCH"): y[s:s+len(tt)]+=0.3*rng.standard_normal(len(tt))*np.sin(np.pi*tt/0.35)**2*(0.5+0.5*np.sin(2*np.pi*8*v*tt))
        elif m=="GLITCH": y[s:s+len(tt)]+=0.28*np.sign(np.sin(2*np.pi*(900*v-1800*tt)*tt))*np.exp(-tt*10)
        else: y[s:s+len(tt)]+=0.35*np.sin(2*np.pi*(600*v+900*np.exp(-tt*40))*tt)*np.exp(-tt*30)
    y=np.tanh(y*1.4); y/=np.abs(y).max()+1e-9
    w=wave.open(outp,"w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((y*0.9*32767).astype(np.int16).tobytes()); w.close()
