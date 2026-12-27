# Copyright (c) 2026, The Seoul Display Type Project Authors
# 글꼴 제작자 KIMKAHYEON
# SPDX-License-Identifier: OFL-1.1
from math import pi,sin,cos,ceil,hypot
from hangul import po,rect,shift,ADV,TOP,component
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.roundingPen import RoundingPen

def ripple(x,y):
    # A shared displacement field keeps neighboring strokes in phase.
    u=x*.50+218;v=(y-294)*.5
    theta=2*pi*(v/31+u/725)+pi+1.02*sin(v*.037+u*.0015)+.24*sin(v*.112-u*.002)
    env=.93+.16*cos(v*.046-u*.0037)
    dx=18.9*(env*(sin(theta)+.125*sin(2*theta-.5))+.31*sin(v*.042-u*.005))
    dy=22*(.22*sin(u*.008+pi)+.18*sin(u*.098+.65*cos(v*.018)))
    return (x+.112*(530-y)+dx+82,TOP-y-dy)
def wave_path(p):
    # Sample a mapped Bezier and refit cubic sections, preserving hard vertices.
    out=po.Path()
    for cmd,args in p.segments:
        if cmd=='moveTo':
            current=start=args[0];out.moveTo(*ripple(*start));continue
        close=cmd=='closePath'
        if close:args=(start,)
        end=args[-1];old=current
        if len(args)==1:
            x,y=old;u,v=end;dx=u-x;dy=v-y
            n=ceil(max(abs(dy)/12,abs(dx)/19))
            def at(t):return ripple(x+dx*t,y+dy*t)
        else:
            assert len(args)==3
            x,y=old;a,b=args[0];c,d=args[1];u,v=end
            n=ceil(sum(hypot(aa-cc,bb-dd) for (aa,bb),(cc,dd) in zip((old,)+args,args))/10.5)
            def at(t):
                s=1-t
                return ripple(s*s*s*x+3*s*s*t*a+3*s*t*t*c+t*t*t*u,s*s*s*y+3*s*s*t*b+3*s*t*t*d+t*t*t*v)
        x0,y0=at(0)
        for i in range(n):
            x1,y1=at((i+1/3)/n);x2,y2=at((i+2/3)/n);x3,y3=at((i+1)/n)
            ax=(18*x1-9*x2-5*x0+2*x3)/6;ay=(18*y1-9*y2-5*y0+2*y3)/6
            bx=(18*x2-9*x1+2*x0-5*x3)/6;by=(18*y2-9*y1+2*y0-5*y3)/6
            if max(abs(3*ax-2*x0-x3),abs(3*ay-2*y0-y3),abs(3*bx-x0-2*x3),abs(3*by-y0-2*y3))<1.42:out.lineTo(x3,y3)
            else:out.cubicTo(ax,ay,bx,by,x3,y3)
            x0,y0=x3,y3
        current=end
        if close:out.close()
    return [out]

def design_component(style, key):
    if style == 'Ripple':
        return component(key)
    c,x,y,w,h,t,s,form=key
    if form=='side' and h>710:
        if c=='ㅇ':
            # Narrow vowel combinations get a rounder, optically centred ieung.
            height=min(h, w*1.38)
            y+=(h-height)*.50;h=height
            x-=11;w+=13
        elif c in 'ㅁㅂㄹㄷㅌㄸㅃ' and w<500:
            h*=.93;y+=26
    # Angled shoulders alongside left-facing ㅓ/ㅕ/ㅔ/ㅖ need room for two layers.
    if style=='Layers' and form=='side' and c in 'ㅅㅈㅊ' and x in (28, -14):
        w-=29
    if style=='Pleat':
        s*=1.06
    return component((c,x,y,w,h,t,s,form))

def layers(p):
    # Pull both sides in before stacking, including inside the counters.
    edge=po.Path();edge.addPath(p)
    x0,y0,x1,y1=p.bounds
    w,h=x1-x0,y1-y0
    # Keep the gap broad on long stems but reduce it inside compound finals.
    step=min(46., 29.+h*.04, 38.+w*.018)
    dx=step
    dy=step*.919
    edge.stroke(min(32,h*.08),po.LineCap.BUTT_CAP,po.LineJoin.MITER_JOIN,3.5)
    inner=po.op(p,edge,po.PathOp.DIFFERENCE)
    if len(list(p.contours))==len(list(inner.contours)):p=inner
    x,y,r,b=p.bounds
    # Fit the stack within the space of the component, not the whole syllable.
    sx=min(1,(w+22)/(r-x+2*dx))
    sy=min(1,(h+18)/(b-y+2*dy))
    at=lambda i:shift(p,i*dx,-i*dy)
    parts=[p]
    for i in (0,1):
        cut=po.op(at(i+1),at(i+.57),po.PathOp.DIFFERENCE)
        parts.append(po.op(cut,p,po.PathOp.DIFFERENCE))
    tx=82+(x0+x1)*.5-((x+r)*.5+dx)*sx
    ty=TOP-(y0+y1)*.5+((y+b)*.5-dy)*sy
    return [q.transform(sx,0,0,-sy,tx,ty) for q in parts]

def pleat(p):
    results=[]
    # Preserve block advances and the optical centre across all three faces.
    width, height, tilt = 1.04, .90, .09
    tx = ADV/2 - 500*width + 520*tilt
    ty = TOP - 520*(1-height)
    for i in range(-1,7):
        a=366.0+54*i if i>=0 else -200
        b=366.0+54*(i+1) if i<6 else 1300
        if a>=p.bounds[3] or b<=p.bounds[1]:continue
        q=po.op(p,rect(-200,a,1450,b-a),po.PathOp.INTERSECTION)
        if not q.verbs:continue
        m=n=t=d=0
        if 0<=i<6:
            weight=sin(pi*(i+.5)/6)
            m=-38.0*weight*1.55/54;n=38.0*weight-m*a
            # Compress each band a little, creating six crisp paper edges.
            t=15*(.73+.27*weight)/54;d=-t*(a+27)
        results.append(q.transform(width,0,m-tilt,height*(-1+t),tx+n,ty+height*d))
    return results

def encode(style,p):
    pen=T2CharStringPen(None,None)
    for part in {'Layers':layers,'Pleat':pleat,'Ripple':wave_path}[style](p):
        r=RecordingPen();part.draw(RoundingPen(r))
        for op,pts in r.value:
            if op=="qCurveTo" and pts[-1] is None:
                start=tuple((a+b)/2 for a,b in zip(pts[0],pts[-2]))
                cont=RecordingPen();cont.moveTo(start);pts=pts[:-1]+(start,)
            if op=='moveTo':cont=RecordingPen()
            getattr(cont,op)(*pts)
            if op=='closePath':
                ar=AreaPen(None);cont.replay(ar)
                if abs(ar.value)>3.5:cont.replay(pen)
    assert pen._commands and pen._commands[0][0]=='rmoveto'
    start=pen._commands.pop(0)[1];end=pen._p0
    program=pen.getCharString().program[:-1]
    return start,end,program
