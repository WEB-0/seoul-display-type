# Copyright (c) 2026, The Seoul Display Type Project Authors
# 글꼴 제작자 KIMKAHYEON
# SPDX-License-Identifier: OFL-1.1
"""Check every modern syllable plus mapped jamo in an OTF build."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.ttLib.sfnt import calcChecksum
import freetype as ft,uharfbuzz as hb,ots,subprocess,unicodedata,hashlib,ctypes,sys
from itertools import combinations
from hangul import JAMOS, ADV, all_blocks, po
from effects import design_component, layers, pleat

def check_spacing(style):
    # Repeated jamo layouts share the same outlines. Check each distinct pair once.
    cache = {}
    tested = set()
    transform = {'Layers': layers, 'Pleat': pleat}[style]
    for code, keys in all_blocks():
        for key in keys:
            if key not in cache:
                outline = po.Path()
                for part in transform(design_component(style, key)):
                    outline.addPath(part)
                cache[key] = outline
        for pair in combinations(keys, 2):
            if pair in tested:
                continue
            tested.add(pair)
            a, b = (cache[k] for k in pair)
            x,y,r,t = a.bounds
            X,Y,R,T = b.bounds
            if max(x,X) >= min(r,R) or max(y,Y) >= min(t,T):
                continue
            overlap = po.op(a, b, po.PathOp.INTERSECTION)
            assert abs(overlap.area) <= .1, (style, chr(code), pair, overlap.area)
    print(style, len(tested), 'jamo pairs checked', flush=True)

def shape(font,t):
    b=hb.Buffer();b.add_str(t);b.guess_segment_properties();hb.shape(font,b)
    return [x.codepoint for x in b.glyph_infos]
S=set(range(0xAC00,0xD7A4))
def check(path):
    for p in [path,path.parent.parent/'web'/(path.stem+'.woff2')]:
        r=subprocess.run([ots.OTS_SANITIZE,str(p)],capture_output=True)
        assert not r.returncode,(p,r.stderr[:300])
    f=TTFont(path,checkChecksums=2)
    style = f['name'].getDebugName(1).split()[-1]
    if style in ('Layers', 'Pleat'):
        check_spacing(style)
    for platform, encoding, language, creator in (
        (3, 1, 0x412, 'KIMKAHYEON'), (1, 3, 23, 'KIMKAHYEON'),
        (3, 1, 0x409, 'KIMKAHYEON'), (1, 0, 0, 'KIMKAHYEON')
    ):
        for key in (8, 9):
            entry = f['name'].getName(key, platform, encoding, language)
            assert entry and entry.toUnicode() == creator, (path, key, platform, language)
    assert calcChecksum(path.read_bytes())==0xB1B0AFBA
    for k in f.keys()[1:]:f[k]
    codes=f.getBestCmap()
    assert (S|set(JAMOS))<=set(codes)
    web=TTFont(path.parent.parent/'web'/(path.stem+'.woff2'))
    for tag in ('CFF ','cmap','GPOS','hmtx','name'):
        assert web.reader[tag]==f.reader[tag],(tag,path)
    assert len(codes)==11443
    face=ft.Face(str(path));font=hb.Font(hb.Face(path.read_bytes()))
    syllables=''.join(map(chr,sorted(S)))
    for i in range(0,len(syllables),168):
        t=syllables[i:i+168]
        target=[f.getGlyphID(codes[ord(z)]) for z in t]
        assert target==shape(font,t)
        assert target==shape(font,unicodedata.normalize('NFD',t))
    for j in JAMOS:
        assert shape(font,chr(j))==[f.getGlyphID(codes[j])]
    counts=[]
    for px in (32,100):
        seen={};bad=[];minLeft=500;maxRight=-500;density=[]
        face.set_pixel_sizes(0,px)
        for cp,name in codes.items():
            if cp in (32,160,0x3000,0x115f,0x1160,0x3164):continue
            gid=face.get_char_index(cp);assert gid>0 and gid==f.getGlyphID(name)
            face.load_glyph(gid,ft.FT_LOAD_RENDER|ft.FT_LOAD_NO_HINTING)
            g=face.glyph;b=g.bitmap
            assert b.width*b.rows>0,(cp,name)
            data=ctypes.string_at(b._FT_Bitmap.buffer,b.rows*b.pitch)
            assert data.strip(b'\x00'),(cp,name)
            if cp in S:
                assert f['hmtx'][name][0]==ADV
                assert abs(g.advance.x/64-ADV*px/1240)<.03
                key=(b.width,b.rows,g.bitmap_left,g.bitmap_top,hashlib.sha256(data).digest())
                if key in seen:bad.append(chr(cp)+seen[key])
                seen[key]=chr(cp)
                minLeft=min(minLeft,g.bitmap_left);maxRight=max(maxRight,g.bitmap_left+b.width)
                if px==100:density.append((round(sum(data)/(255*10000),3),chr(cp)))
                assert g.bitmap_top<=px*.84 and g.bitmap_top-b.rows>=-px*.27
        counts.append(len(seen))
        print(path.stem,px,'unique',len(seen),'duplicates',bad[:6],'extent',minLeft,maxRight, 'fill',min(density,default=''),max(density,default=''),flush=True)
        assert len(seen)==11172
    print(path.name,'OK',len(codes),'codes, NFC/NFD, jamo, OTS, WOFF2',flush=True)
if __name__=='__main__':
    for q in sys.argv[1:] or sorted((Path(__file__).resolve().parent.parent/'fonts').glob('*.otf')):check(Path(q))
