# Copyright (c) 2026, The Seoul Display Type Project Authors
# 글꼴 제작자 KIMKAHYEON
# SPDX-License-Identifier: OFL-1.1
"""Build CFF1 fonts with shared outlines for each contextual jamo variant."""
from hangul import *
from types import SimpleNamespace
ZERO=SimpleNamespace(defaultWidthX=0,nominalWidthX=0)
from effects import encode, design_component
from fontTools.fontBuilder import FontBuilder
from fontTools.misc.psCharStrings import T2CharString, calcSubrBias
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.misc.arrayTools import unionRect, intRect
from pathlib import Path
import sys,json,time,argparse,os

ROOT=Path(__file__).resolve().parent
CREATOR = 'KIMKAHYEON'
VERSION = '2.002'
FACES={'Ripple':'서울물결','Layers':'서울겹선','Pleat':'서울접힘'}
def build(style,out,notice=None):
    t0=time.time()
    data,kern=json.loads((ROOT/(style+'.json')).read_text())
    kor=FACES[style];family='Seoul '+style;ps='Seoul'+style+'-Regular'
    fb=FontBuilder(1240,isTTF=False)
    codes={};chars={};hmtx={};bb={}
    entries=dict(all_blocks())
    for c in PUNCT:
        if c!='…':entries[ord(c)]=((c,),)
    keys=list(dict.fromkeys(k for items in entries.values() for k in items))
    subrs=[];table={}
    for key in keys:
        path=design_component(style,key) if len(key)>1 else punctuation(key[0])
        start,end,prog=encode(style,path)
        tmp=T2CharString(private=ZERO,program=[*start,'rmoveto',*prog,'endchar'])
        bounds=intRect(tmp.calcBounds(None))
        assert bounds[0]>-55 and bounds[2]<1225 and bounds[3]<=1040 and bounds[1]>-328,(bounds,key)
        table[key]=(len(subrs),start,end,bounds)
        subrs.append(T2CharString(program=prog+['return']))
    print(style,'parts',len(table),'elapsed',round(time.time()-t0,2),flush=True)
    bias=calcSubrBias(subrs)
    for name,(cp,w,lsb,prog) in data.items():
        if cp is not None:codes[cp]=name
        chars[name]=T2CharString(private=ZERO,program=prog);hmtx[name]=(w,lsb)
        if name!='space':bb[name]=intRect(chars[name].calcBounds(None))
    codes[160]='space'
    for cp in [0x115f,0x1160,0x3164,0x3000]:
        name=codes[cp]=f'uni{cp:04X}'
        width=ADV if cp not in (0x1160,) else 0
        chars[name]=T2CharString(program=[width,'endchar']);hmtx[name]=(width,0)
    for cp,keys in sorted(entries.items()):
        name=codes[cp]=f'uni{cp:04X}'
        program=[ADV];x=y=0;b=None
        for key in keys:
            idx,(u,v),(a,z),bounds=table[key]
            program.extend([u-x,v-y,'rmoveto',idx-bias,'callgsubr'])
            x,y=a,z;b=bounds if b is None else unionRect(b,bounds)
        chars[name]=T2CharString(program=program+['endchar'])
        bb[name]=b;hmtx[name]=(ADV,b[0])
    fb.setupGlyphOrder(list(chars));fb.setupCharacterMap(codes)
    fb.setupHorizontalMetrics(hmtx)
    fb.setupHorizontalHeader(ascent=1040,descent=-328,lineGap=0,
        advanceWidthMax=max(a for a,b in hmtx.values()),minLeftSideBearing=min(a for w,a in hmtx.values()),
        minRightSideBearing=min(hmtx[k][0]-b[2] for k,b in bb.items()),xMaxExtent=max(b[2] for b in bb.values()))
    nt=dict(familyName=family,styleName='Regular',uniqueFontIdentifier=VERSION+';NONE;'+ps,fullName=family+' Regular',psName=ps,version=f'Version {VERSION}; Beta 3',typographicFamily=family,typographicSubfamily='Regular',description='Korean and Latin display type. All 11,172 modern Hangul syllables and modern jamo.')
    if notice:
        nt.update(copyright=notice+' | Designed by '+CREATOR,
                  manufacturer=CREATOR, designer=CREATOR,
                  vendorURL='https://github.com/WEB-0/seoul-display-type',licenseDescription='This Font Software is licensed under the SIL Open Font License, Version 1.1. See https://openfontlicense.org',licenseInfoURL='https://openfontlicense.org/')
    fb.setupNameTable(nt)
    localized = {1:kor,2:'Regular',4:kor,16:kor,17:'Regular',
                 10:'한글과 영문 제목용 글꼴. 현대 한글 11,172자 및 현대 한글 자모를 지원합니다.'}
    if notice:
        localized.update({0:notice+' | 제작자 '+CREATOR, 8:CREATOR, 9:CREATOR})
    for i,txt in localized.items():
        fb.font['name'].setName(txt,i,3,1,0x412)
        fb.font['name'].setName(txt,i,1,3,23)
    head=fb.font['head'];head.fontRevision=float(VERSION)
    head.created=head.modified=int(os.environ.get('SOURCE_DATE_EPOCH','1798329600'))+2082844800
    fb.font.recalcTimestamp=False
    box=None
    for b in bb.values():box=b if box is None else unionRect(box,b)
    head.xMin,head.yMin,head.xMax,head.yMax=box
    fb.setupOS2(version=4,yStrikeoutSize=62,yStrikeoutPosition=296,
      ySuperscriptXSize=806,ySuperscriptYSize=806,ySuperscriptXOffset=0,ySuperscriptYOffset=434,
      ySubscriptXSize=806,ySubscriptYSize=806,ySubscriptXOffset=0,ySubscriptYOffset=157,
      sTypoAscender=1040,sTypoDescender=-328,sTypoLineGap=0,usWinAscent=1088,usWinDescent=384,sxHeight=600,sCapHeight=820,usWeightClass=400,fsType=0,fsSelection=0xc0,achVendID='NONE',ulCodePageRange1=(1<<19)|(1<<21)|1,ulCodePageRange2=0)
    fb.setupPost(underlinePosition=-206,underlineThickness=74)
    meta=dict(FullName=family+' Regular',FamilyName=family,Weight='Regular',version=VERSION,FontBBox=list(box))
    if notice:meta['Notice']=nt['copyright']
    fb.setupCFF(ps,meta,chars,dict(defaultWidthX=0,nominalWidthX=0))
    cff=fb.font['CFF '].cff
    for part in subrs:
        part.private=cff.topDictIndex[0].Private
        part.globalSubrs=cff.GlobalSubrs
        cff.GlobalSubrs.append(part)
    fb.font.recalcBBoxes=False
    fb.setupMaxp()
    addOpenTypeFeaturesFromString(fb.font,kern)
    out=Path(out);out.mkdir(exist_ok=True,parents=True)
    path=out/(ps+'.otf')
    fb.save(path)
    print(style,'codes',len(codes),'glyphs',len(chars),box,'bytes',path.stat().st_size,'seconds',round(time.time()-t0,2),flush=True)
    if os.environ.get('WEB','1')!='0':
        web=out.parent/'web';web.mkdir(exist_ok=True,parents=True)
        fb.font.flavor='woff2';fb.save(web/(ps+'.woff2'))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--family',choices=FACES)
    ap.add_argument('--out',type=Path,default=ROOT.parent/'fonts')
    ap.add_argument('--license-file',type=Path,default=ROOT.parent/'OFL.txt')
    args=ap.parse_args()
    notice=args.license_file.read_text(encoding='utf-8').splitlines()[0]
    if not notice.startswith('Copyright'):
        ap.error('Expected the copyright notice on the first line of OFL.txt')
    for s in ([args.family] if args.family else FACES):build(s,args.out,notice)
