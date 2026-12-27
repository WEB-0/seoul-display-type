# Copyright (c) 2026, The Seoul Display Type Project Authors
# 글꼴 제작자 KIMKAHYEON
# SPDX-License-Identifier: OFL-1.1
from math import pi,sin,cos,ceil,hypot
from hangul import po,rect,shift,TOP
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
def layers(p):
    # Pull both sides in before stacking, including inside the counters.
    edge=po.Path();edge.addPath(p)
    edge.stroke(18,po.LineCap.BUTT_CAP,po.LineJoin.MITER_JOIN,3.5)
    inner=po.op(p,edge,po.PathOp.DIFFERENCE)
    if len(list(p.contours))==len(list(inner.contours)):p=inner
    at=lambda i:shift(p,i*16.9,-i*15.8)
    parts=[p]
    for i in (0,1):
        cut=po.op(at(i+1),at(i+.565),po.PathOp.DIFFERENCE)
        parts.append(po.op(cut,p,po.PathOp.DIFFERENCE))
    return [q.transform(1,0,0,-1,65,TOP-16) for q in parts]
def pleat(p):
    results=[]
    for i in range(-1,7):
        a=416+54*i if i>=0 else -200
        b=416+54*(i+1) if i<6 else 1300
        if a>=p.bounds[3] or b<=p.bounds[1]:continue
        q=po.op(p,rect(-200,a,1450,b-a),po.PathOp.INTERSECTION)
        if not q.verbs:continue
        m=n=t=d=0
        if 0<=i<6:
            weight=sin(pi*(i+.5)/6)
            m=-36*weight*1.55/54;n=36*weight-m*a
            # Compress each band a little, creating six crisp paper edges.
            t=10.6*(.73+.27*weight)/54;d=-t*(a+27)
        results.append(q.transform(1,0,m-.128,-1+t,82+.128*530+n,TOP+d))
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
