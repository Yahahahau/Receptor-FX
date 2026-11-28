import sys,os,re,glob
root=sys.argv[1]; srcs=sys.argv[2:]
ok=True
aliases={}
for s in srcs:
    p=os.path.join(s,'funkin/modding/PolymodHandler.hx')
    if os.path.exists(p):
        for m in re.finditer(r"addImportAlias\('([^']+)'",open(p).read()): aliases.setdefault(s,set()).add(m.group(1))
def balance(text,f):
    global ok
    st=[];i=0;n=len(text);line=1
    pairs={')':'(',']':'[','}':'{'}
    while i<n:
        c=text[i]
        if c=='\n': line+=1
        if text.startswith('//',i):
            j=text.find('\n',i); i=n if j<0 else j; continue
        if text.startswith('/*',i):
            j=text.find('*/',i); line+=text[i:j].count('\n'); i=j+2; continue
        if c in '"\'':
            q=c;i+=1
            while i<n and text[i]!=q:
                if text[i]=='\\': i+=1
                if text[i]=='\n': line+=1
                i+=1
            i+=1; continue
        if c in '([{': st.append((c,line))
        elif c in ')]}':
            if not st or st[-1][0]!=pairs[c]:
                print(f'  UNBALANCED {c} at {f}:{line}'); ok=False; return
            st.pop()
        i+=1
    if st: print(f'  UNCLOSED {st[-1]} in {f}'); ok=False
for f in sorted(glob.glob(os.path.join(root,'scripts','**','*.hxc'),recursive=True)):
    t=open(f).read(); rel=os.path.relpath(f,root)
    balance(t,rel)
    imps=re.findall(r'^import ([\w.]+)\s*;',t,re.M)
    dup={x for x in imps if imps.count(x)>1}
    if dup: print('  DUP IMPORT',rel,dup); ok=False
    for imp in imps:
        for s in srcs:
            path=os.path.join(s,imp.replace('.','/')+'.hx')
            parts=imp.split('.')
            sub=os.path.join(s,'/'.join(parts[:-1])+'.hx')  # type inside module e.g. VideoCutscene.CutsceneType
            found=os.path.exists(path) or imp in aliases.get(s,set())
            if not found and (imp.startswith('flixel.') or imp.startswith('haxe.') or imp.startswith('openfl.')): found=True
            if not found:
                # module-level type: search 'enum X'/'class X' in package dir
                d=os.path.join(s,'/'.join(parts[:-1]))
                if os.path.isdir(d):
                    for hx in glob.glob(d+'/*.hx'):
                        if re.search(r'(enum|class|typedef|abstract)\s+(abstract\s+)?'+parts[-1]+r'\b',open(hx).read()): found=True;break
            if not found: print(f'  MISSING IMPORT {imp} in {rel} for {s}'); ok=False
    for bad in ['funkin.ui.transition.LoadingState','"clown")','playCutscene(event)','.set_playerVolume(']:
        if bad in t: print('  LEFTOVER',bad,rel); ok=False
    # ungated FunkinMemory calls
    lines=t.split('\n')
    for i,l in enumerate(lines):
        if re.search(r'FunkinMemory\.\w+\(',l):
            ctx='\n'.join(lines[max(0,i-8):i])
            if 'FunkinAssetCache' not in ctx: print('  UNGATED FunkinMemory',rel,i+1); ok=False
print('OK' if ok else 'PROBLEMS')
