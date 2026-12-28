# 画面で使う文字だけを抜き出した Web フォントを作る（オフライン用に HTML へ埋め込む）
import re,glob,base64,sys,io; from fontTools import subset, merge; import tempfile,os; from fontTools.ttLib import TTFont
use=set(chr(i) for i in range(32,127))|set(chr(i) for i in range(0x3041,0x30ff))|set('、。「」『』（）！？・ー〜…％：／×＋−→←↑↓○●◎△▲▼★☆①②③④１２３４５６７８９０々〇　')
for f in glob.glob('src/*.js')+glob.glob('src/*.html')+glob.glob('src/*.css')+glob.glob('data/*.json'): use|=set(open(f,encoding='utf8').read())
def rng(s):
    o=set()
    for p in s.replace('U+','').split(','):
        p=p.strip(); a,_,b=p.partition('-'); 
        if '?' in a: b=a.replace('?','F'); a=a.replace('?','0')
        o|=set(range(int(a,16),int(b or a,16)+1))
    return o
css=[]; tot=0; tmp=tempfile.mkdtemp()
for name,pkg,wts in(('Dela Gothic One','dela-gothic-one',['400']),('Zen Kaku Gothic New','zen-kaku-gothic-new',['500','700','900'])):
    for w in wts:
        t=open(f'node_modules/@fontsource/{pkg}/{w}.css').read(); seen=set(); parts=[]
        for m in re.finditer(r'@font-face \{(.*?)\}',t,re.S):
            b=m.group(1); u=re.search(r'url\((\./files/[^)]+\.woff2)\)',b); r=re.search(r'unicode-range:([^;]+);',b)
            if not u or not r: continue
            f=TTFont(f'node_modules/@fontsource/{pkg}/'+u.group(1)); cm=set(f.getBestCmap()); need={ord(c) for c in use}&rng(r.group(1))&cm-seen
            if not need-{0x20,0xa0,0x3000}: continue   # 空白だけの字形は壊れたフォントになるので除く
            seen|=need; o=subset.Options(); o.layout_features=[]; o.hinting=False; o.notdef_outline=False; o.drop_tables+=['GSUB','GPOS','GDEF','BASE','vhea','vmtx','VORG','STAT','gasp']; s=subset.Subsetter(o); s.populate(unicodes=need); s.subset(f); f.flavor=None; q=os.path.join(tmp,'%s%s_%d.ttf'%(name[0],w,len(parts))); f.save(q); parts.append(q)
        m=merge.Merger().merge(parts); m.flavor='woff2'; d=io.BytesIO(); m.save(d); d=d.getvalue(); tot+=len(d); lost=seen-set(m.getBestCmap()); assert not lost,lost
        css.append("@font-face{font-family:'%s';font-weight:%s;font-display:swap;src:url(data:font/woff2;base64,%s) format('woff2')}"%(name,w,base64.b64encode(d).decode()))
        print(name,w,len(seen))
open('assets/web/fonts.css','w').write('\n'.join(css)); print('fonts',tot)
