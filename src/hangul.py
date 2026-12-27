# Copyright (c) 2026, The Seoul Display Type Project Authors
# 글꼴 제작자 KIMKAHYEON
# SPDX-License-Identifier: OFL-1.1
"""Original modular Hangul skeletons. Coordinates run downwards from the ink top."""
import math
import pathops as po
from fontTools.svgLib.path import parse_path

L='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
V='ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
T=' ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ'
PAIRS=dict(zip('ㄲㄳㄵㄶㄸㄺㄻㄼㄽㄾㄿㅀㅃㅄㅆㅉ','ㄱㄱ ㄱㅅ ㄴㅈ ㄴㅎ ㄷㄷ ㄹㄱ ㄹㅁ ㄹㅂ ㄹㅅ ㄹㅌ ㄹㅍ ㄹㅎ ㅂㅂ ㅂㅅ ㅅㅅ ㅈㅈ'.split()))
COMB={'ㅘ':'ㅗㅏ','ㅙ':'ㅗㅐ','ㅚ':'ㅗㅣ','ㅝ':'ㅜㅓ','ㅞ':'ㅜㅔ','ㅟ':'ㅜㅣ','ㅢ':'ㅡㅣ'}
JAMOS=dict(zip(range(0x3131,0x3164),map(chr,range(0x3131,0x3164))))
for cp,chars in [(0x1100,L),(0x1161,V),(0x11a8,T[1:])]:JAMOS.update(enumerate(chars,cp))
PUNCT='「」『』〈〉《》【】、。※…‥ㆍ〜～♡♥☆★●○■□▲△▼▽'
ADV=1164
TOP=894

def rect(x,y,w,h):
    assert w>0 and h>0,(x,y,w,h)
    p=po.Path();p.moveTo(x,y);p.lineTo(x+w,y);p.lineTo(x+w,y+h);p.lineTo(x,y+h);p.close();return p
def cubic(s):
    p=po.Path();parse_path(s,p.getPen());return p
def ellipse(x,y,w,h):
    assert w>0 and h>0
    p=po.Path();a,b=w/2,h/2;cx,cy=x+a,y+b;u,v=a*.552285,b*.552285
    p.moveTo(cx,y);p.cubicTo(cx+u,y,x+w,cy-v,x+w,cy);p.cubicTo(x+w,cy+v,cx+u,y+h,cx,y+h)
    p.cubicTo(cx-u,y+h,x,cy+v,x,cy);p.cubicTo(x,cy-v,cx-u,y,cx,y);p.close()
    return p
def hollow(x,y,w,h,t,s):
    return po.op(ellipse(x,y,w,h),ellipse(x+t,y+s,w-2*t,h-2*s),po.PathOp.DIFFERENCE)
def merge(*ps):
    p=ps[0]
    for q in ps[1:]:
        p=po.op(p,q,po.PathOp.UNION)
    return po.simplify(p,clockwise=False)
def shift(p,x,y):return p.transform(1,0,0,1,x,y)
def spread(p,f):return p.transform(-1,0,0,1,f,0)
def fork(w,h,t,s,j):
    # Bent shoulders and flared stroke ends give ㅅ, ㅈ and ㅊ a related rhythm.
    h0=h*(.035 if j else .15);b=w*.497;t=min(t,w*.32)
    l,r=b-t/2,b+t/2
    e=min(h*.36,s*.95);k=min(w*.17,t*.6)
    return cubic(f'M{l} 0 H{r} V{h0} C{r} {h*.47} {w*.765} {h-e-h*.125} {w} {h-e} L{w-k} {h} C{w*.73} {h*.94} {w*.564} {h*.756} {b} {h*.601} C{w*.426} {h*.778} {w*.295} {h*.921} {k} {h} L0 {h-e} C{w*.276} {h-e-h*.145} {l} {h*.465} {l} {h0} Z')
def consonant(c,w,h,t,s,form):
    if c in PAIRS:
        a,b=PAIRS[c]
        gap=max(34,min(62,w*.081))
        if a=='ㅅ':gap=19 if w>500 else 14
        ratio=.5 if a==b else (.46 if a=='ㄴ' else .49)
        lw=(w-gap)*ratio;rw=w-gap-lw
        t=min(t*.90,lw*(.253 if a=='ㅂ' else .298))
        ca=consonant(a,lw,h,t,s*.94,form)
        cb=consonant(b,rw,h,t,s*.94,form)
        return merge(ca,shift(cb,w-rw,0))
    t=min(t,w*.32);s=min(s,h*.36)
    box=rect
    if c=='ㄱ' or c=='ㅋ':
        if form=='side':
            # The lower end of a vertical-vowel giyeok sweeps left.
            bend=cubic(f'M0 0 H{w} V{s*.82} C{w} {h*.60} {w*.71} {h*.88} {t*.38} {h} L0 {h-s*.97} C{w*.53} {h-s-h*.14} {w-t} {h*.455} {w-t} {s} H0 Z')
            if c=='ㅋ':return merge(bend,rect(0,h*.395,w-t*.84,s*.87))
            return bend
        g=merge(box(0,0,w,s),box(w-t,0,t,h))
        if c=='ㅋ':
            s=min(s,h*.30)
            g=merge(box(0,0,w,s),box(w-t,0,t,h),box(0,h*.485,w,s*.94))
        return g
    if c=='ㄴ':return merge(box(0,0,t,h),box(0,h-s,w,s))
    if c=='ㄷ':return merge(box(0,0,t,h),box(0,h-s,w,s),box(0,0,w,s))
    if c in 'ㄹㅌ':
        s=min(s,h*.215);mid=(h-s)/2
        return merge(box(0,0,w*.978,s),box(w*.978-t,0,t,mid+s) if c=='ㄹ' else box(0,0,t,h),box(0,mid,w*.978,s),box(0,mid,t,h-mid),box(0,h-s,w,s))
    if c=='ㅁ':
        s=min(s,h*.315)
        return merge(box(0,0,t,h),box(w-t,0,t,h),box(0,0,w,s),box(0,h-s,w,s))
    if c=='ㅂ':
        s=min(s,h*.26)
        return merge(box(0,0,t,h),box(w-t,0,t,h),box(0,h*.27,w,s),box(0,h-s,w,s))
    if c=='ㅍ':
        s=min(s,h*.31);t=min(t,w*.25);u=min((w-2*t)*.25,w*.142)
        return merge(box(0,0,w,s),box(0,h-s,w,s),box(u,0,t,h),box(w-u-t,0,t,h))
    if c=='ㅅ':return fork(w,h,t,s,False)
    if c=='ㅇ':return hollow(0,0,w,h,min(t,w*.315),min(s,h*.321))
    if c in 'ㅈㅊ':
        y=0;cap=[]
        if c=='ㅊ':
            dash=min(s*.83,h*.162)
            cap=[box(.25*w,0,.50*w,dash)];y=dash+min(49,h*.116)
        bh=min(s,(h-y)*.31)
        bar=box(w*.038,y,w*.924,bh)
        off=y+bh*.88
        legs=shift(fork(w,h-off,t,min(s,(h-off)*.317),True),0,off)
        return merge(*cap,bar,legs)
    if c=='ㅎ':
        a=min(.84*s,h*.129);bb=min(.92*s,h*.142);gap=min(51,h*.103)
        yo=a+bb+gap*2
        w2=w*.876
        return merge(box(.248*w,0,.504*w,a),box(0,a+gap,w,bb),hollow((w-w2)*.5,yo,w2,h-yo,min(t,w2*.29),min(s*.92,(h-yo)*.274)))
    raise ValueError(c)
def vowel(c,w,h,t,s,form):
    if c in 'ㅗㅛㅜㅠㅡ':
        if c=='ㅡ':return rect(0,0,w,h)
        up=c in 'ㅗㅛ';two=c in 'ㅛㅠ';s=min(s,h*.565);t=min(t,w*.23)
        a=[rect(0,h-s if up else 0,w,s)]
        for x in ([.331,.669] if two else [.50]):a.append(rect(x*w-t/2,0,t,h))
        return merge(*a)
    if c=='ㅣ':return rect(0,0,w,h)
    left=c in 'ㅓㅕㅔㅖ';two=c in 'ㅑㅒㅕㅖ';double=c in 'ㅐㅒㅔㅖ'
    if double:
        t=min(t*.90,w*(.314 if not left else .254))
    position=(w-t if not double else (w-2*t)*.493) if left else 0
    a=[rect(position,0,t,h)]
    if double:a.append(rect(w-t,0,t,h))
    s=min(s*.97,h*(.19 if two else .28))
    middle=.472 if form=='side' else .448
    if form=='joint':middle=.435
    for r in ([middle-.181,middle+.181] if two else [middle]):
        y=r*h-s/2
        if left:a.append(rect(0,y,position+t*.89,s))
        else:a.append(rect(0,y,w,s))
    return merge(*a)

def component(key):
    c,x,y,w,h,t,s,form=key
    p=(vowel if c in V else consonant)(c,w,h,t,s,form)
    return shift(p,x,y)

def block(a,b,d=' '):
    rows=[]
    def part(c,x,y,w,h,t,s,m):
        rows.append((c,x,y,w,h,t,s,m))
    final=d!=' '
    deep=d in 'ㄹㄺㄻㄼㄽㄾㄿㅀㅌㅊㅎㄶ'
    side=b in 'ㅏㅐㅑㅒㅓㅔㅕㅖㅣ'
    horizontal=b in 'ㅗㅛㅜㅠㅡ'
    if final:
        hF=395 if deep else (303 if d in 'ㄱㄲㄴㄷㅅㅆㄳㄵ' else 346)
        if not side:hF-=14
        fy=1040-hF;end=fy-(61 if side else 54)
    else:end=1040
    if side:
        # Width allocated to each vowel, and the left edge of its stem.
        x,w={'ㅏ':(689,311),'ㅑ':(689,311),'ㅐ':(582,377),'ㅒ':(582,377),
             'ㅓ':(589,347),'ㅕ':(589,347),'ㅔ':(483,492),'ㅖ':(483,492),'ㅣ':(757,143)}[b]
        left=b in 'ㅓㅕㅔㅖ'
        x0=20 if b not in 'ㅣㅓㅕ' else 45
        if b in 'ㅔㅖ':x0=3
        # Some curved diagonals can extend slightly under the left-facing bar.
        gap=65 if left else 90
        w0=x-x0-gap
        if left and a in 'ㅅㅈㅊ':w0+=45
        if a in 'ㅇㅅㅈㅊㅎ':x0-=17;w0+=25
        if a in 'ㄲㄸㅃㅆㅉ':x0-=16;w0+=24
        ht=round(end*(.824 if final else .801));y0=round(end*(.085 if final else .09))
        if a in 'ㅅㅈㅊㅎ':ht+=26;y0-=18
        if a=='ㅇ':ht=round(end*.773);y0=round(end*.10)
        part(a,x0,y0,w0,ht,144 if not final else 139,135 if not final else 116,'side')
        part(b,x,0,w,end,143 if not final else 138,130 if not final else 114,'side')
        fx=105 if b!='ㅣ' else 110;fw=(956 if b in 'ㅐㅒㅔㅖ' else (903 if b=='ㅣ' else (940 if left else 873)))-fx
    else:
        combo=not horizontal
        hv,sv=COMB[b] if combo else (b,None)
        if combo:
            x,w={'ㅏ':(731,269),'ㅐ':(644,333),'ㅣ':(804,140),'ㅓ':(612,333),'ㅔ':(551,429)}[sv]
            lwidth=x-(51 if sv in 'ㅓㅔ' else 69)
            vw=x-60 if sv not in 'ㅓㅔ' else (706 if sv=='ㅓ' else 595)
            if hv=='ㅜ':vw=lwidth+35
            part(sv,x,0,w,end,137 if not final else 125,122 if not final else 106,'joint')
            fx=94;fw=(892 if sv=='ㅏ' else (942 if sv=='ㅣ' else 969))-fx
        else:lwidth=1000;vw=1000;fx=89;fw=822
        if hv=='ㅡ':
            vh=108 if final else 141
            vy=end-vh-(0 if final else (121 if not combo else 161))
        else:
            vh=(196 if final else 321) if hv in 'ㅗㅛ' else (207 if final else 362)
            if final and deep:vh-=14
            vy=end-vh-(0 if final else ((102 if hv in 'ㅗㅛ' else 12) if not combo else (138 if hv=='ㅗ' else 61)))
        vt=129 if final else 147
        if combo and final:vt=112
        part(hv,0,vy,vw,vh,vt,98 if final else 132,'horizontal')
        y0=8 if final else (78 if not combo else 89)
        y1=vy-(45 if final else 72)
        if a in 'ㅎㅊ':y0-=8
        margin=round(lwidth*(.080 if not combo else .057))
        if a in 'ㅅㅈㅊㅆㅉㅎ':margin-=25
        if a=='ㅇ':margin+=25
        part(a,margin,y0,lwidth-2*margin,y1-y0,148 if not combo else 131,104 if final else 135,'over')
    if final:
        if d in PAIRS:fx-=30;fw+=55
        if d in 'ㅇㅅㅆ':fx-=14;fw+=28
        if d=='ㅇ':fy-=5;hF+=9
        if d=='ㄴ' and side:fw+=30
        part(d,fx,fy,fw,hF,147,118 if side else 108,'foot')
    return tuple(rows)
def individual(c):
    if c in COMB:
        h,v=COMB[c]
        return standalone_combo(h,v)
    if c in V:
        if c in 'ㅗㅛㅜㅠ':box=0,246,1000,540
        elif c=='ㅡ':box=0,446,1000,145
        elif c=='ㅣ':box=427,36,146,968
        elif c in 'ㅔㅖㅐㅒ':box=148,36,704,968
        else:box=257,36,486,968
    else:box=73,126,854,787
    return ((c,*box,152,137,'single'),)
def standalone_combo(h,v):
    x,w={'ㅏ':(723,277),'ㅐ':(608,380),'ㅣ':(781,142),'ㅓ':(564,380),'ㅔ':(506,479)}[v]
    return ((h,5,413 if h!='ㅡ' else 568,x-64,308 if h!='ㅡ' else 135,127,128,'horizontal'),(v,x,27,w,987,141,123,'joint'))
def all_blocks():
    for i in range(11172):
        yield 0xAC00+i,block(L[i//588],V[i//28%21],T[i%28])
    for cp,c in JAMOS.items():yield cp,individual(c)

def punctuation(c):
    if c in '♡♥':
        a=cubic('M500 939 C412 844 31 577 31 349 C31 64 348 15 500 227 C652 15 969 64 969 349 C969 577 588 844 500 939 Z')
        b=cubic('M500 788 C392 686 139 486 139 352 C139 152 359 158 467 364 H533 C641 158 861 152 861 352 C861 486 608 686 500 788 Z')
        return a if c=='♥' else po.op(a,b,po.PathOp.DIFFERENCE)
    if c in '★☆▲△▼▽':
        n=10 if c in '★☆' else 3
        def gon(r):
            p=po.Path()
            for i in range(n):
                a=math.pi*(i*2/n-.5)
                v=r*(.47 if n==10 and i%2 else 1)
                (p.moveTo if not i else p.lineTo)(500+v*math.cos(a),530+v*math.sin(a))
            p.close()
            return p
        a=gon(492)
        if c in '☆△▽':a=po.op(a,gon(281 if n==3 else 248),po.PathOp.DIFFERENCE)
        return a.transform(1,0,0,-1,0,1040) if c in '▽▼' else a
    if c in '○●':return ellipse(65,85,870,870) if c=='●' else hollow(65,85,870,870,118,118)
    if c in '□■':
        p=rect(82,102,836,836)
        return p if c=='■' else po.op(p,rect(204,224,592,592),po.PathOp.DIFFERENCE)
    if c in '「」『』':
        a=merge(rect(340,6,531,102),rect(340,6,103,530))
        if c in '『』':
            a=po.op(a,merge(rect(374,39,497,36),rect(374,39,36,497)),po.PathOp.DIFFERENCE)
        if c in '」』':a=a.transform(-1,0,0,-1,1000,1040)
        return a
    if c in '【】':
        a=cubic('M337 1 H740 C491 282 491 758 740 1039 H337 Z')
        return spread(a,1000) if c=='】' else a
    if c in '〈〉《》':
        a=cubic('M602 0 L708 43 L494 520 L708 997 L602 1040 L370 520 Z')
        if c in '《》':a=merge(shift(a,-138,0),shift(a,104,0))
        return spread(a,1000) if c in '〉》' else a
    if c=='、':return cubic('M103 793 L194 700 C361 802 400 856 461 948 L332 1040 C231 888 185 850 103 793 Z')
    if c=='。':return hollow(65,702,331,331,82,82)
    if c=='ㆍ':return ellipse(410,423,180,180)
    if c=='‥':return merge(ellipse(192,422,173,173),ellipse(633,422,173,173))
    if c in '〜～':return cubic('M40 503 C362 154 620 758 905 410 L967 510 C640 895 371 269 105 608 Z')
    if c=='※':
        a=cubic('M125 70 L944 893 L880 959 L59 135 Z')
        return merge(a,spread(a,1000),*[ellipse(x-76,y-76,152,152) for x,y in [(500,199),(500,833),(183,516),(817,516)]])
    raise ValueError(c)
