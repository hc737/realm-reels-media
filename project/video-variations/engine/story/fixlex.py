import re,sys
sys.path.insert(0,'/tmp/story'); sys.path.insert(0,'/tmp/vo')
from scripts import R
from lines import REELS
from num2words import num2words
MAN={'marcus':'m ˈ ɑ ɹ k ə s','aurelius':'ɔ ɹ ˈ i l i ə s','pixar':'p ˈ ɪ k s ɑ ɹ','kroc':'k ɹ ˈ ɑ k','kfc':'k ˌ A ɛ f s ˈ i',
"mcdonald's":'m ə k d ˈ ɑ n ᵊ l d z','overstimulated':'ˌ O v ə ɹ s t ˈ ɪ m j ə l ˌ A ɾ ᵻ d','re-plan':'ɹ ˌ i p l ˈ æ n',
're-research':'ɹ ˌ i ɹ ˈ i s ɜ ɹ ʧ','franchised':'f ɹ ˈ æ n ʧ I z d','armies':'ˈ ɑ ɹ m i z',"no's":'n ˈ O z'}
def numfix(t): return re.sub(r'\d[\d,]*', lambda m: num2words(int(m.group().replace(',',''))).replace('-',' ').replace(',',''), t)
def texts():
    out=[(s or d.replace('*','')) for r in R.values() for d,s,_ in r['lines']]
    out+=[t for _,(p,ls) in REELS.items() if ls!='GOLD' for _,t in ls]
    return [numfix(t) for t in out]
for L in ('us','gb'):
    path=f'/tmp/work/k/lexicon-{L}-en.txt'
    lex={}
    for l in open(path,encoding='utf8'):
        k,v=l.rstrip('\n').split(' ',1); lex.setdefault(k,v)
    add={}
    def morph(w):
        if w in MAN: return MAN[w]
        for suf in ("'s",'s','es'):
            if w.endswith(suf) and w[:-len(suf)] in lex:
                st=lex[w[:-len(suf)]]; last=st.split()[-1]
                if last in ('s','z','ʃ','ʒ','ʧ','ʤ'): return st+' ᵻ z'
                if last in ('p','t','k','f','θ'): return st+' s'
                return st+' z'
        for suf in ('ed','d'):
            if w.endswith(suf) and w[:-len(suf)] in lex:
                st=lex[w[:-len(suf)]]; last=st.split()[-1]
                if last in ('t','d'): return st+' ᵻ d'
                if last in ('p','k','f','θ','s','ʃ','ʧ'): return st+' t'
                return st+' d'
        return None
    miss=set()
    for t in texts():
        for w in re.findall(r"[A-Za-z][A-Za-z'\-]*",t):
            w=w.strip("'").lower()
            if w in lex or w in add: continue
            p=morph(w)
            if p: add[w]=p
            else: miss.add(w)
    with open(path,'a',encoding='utf8') as f:
        for k,v in add.items(): f.write(f'{k} {v}\n')
    print(L,'added',add if L=='us' else len(add),'missing',miss)
