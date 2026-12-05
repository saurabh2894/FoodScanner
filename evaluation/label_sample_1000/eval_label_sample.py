"""Label-sample recognition run. Inputs india.tsv / other_en.tsv (tab-separated: code, product_name, countries_tags, ingredients_text) are cut from the
Open Food Facts bulk export with, for example:
  zcat off.csv.gz | tr -d '\000' | awk -F'\t' 'NR>1 && length($43)>=8 { if ($41 ~ /en:india/) print $1"\t"$11"\t"$41"\t"$43 > "india.tsv"; else if ($41 ~ /en:(united-states|united-kingdom|canada|australia|ireland|new-zealand|south-africa|singapore)/ && NR%7==0) print $1"\t"$11"\t"$41"\t"$43 > "other_en.tsv" }'
(column numbers 1, 11, 41, 43 = code, product_name, countries_tags, ingredients_text in the 2026-12-05 export). Run from the repo root with PYTHONPATH=src. Output eval_res.json is not committed (it holds label text)."""
import csv,random,re,sys,json,collections
sys.path.insert(0,'src')
from foodscan.pipeline import analyse_text
random.seed(20261205)
EN=re.compile(r'\b(sugar|salt|water|oil|flour|milk|wheat|rice|spice|flavour|flavor|starch|powder|extract|acid|vitamin|corn|soy|palm|cocoa|butter|egg)\b',re.I)
def load(fn):
    out=[];seen=set()
    for line in open(fn,encoding='utf-8',errors='replace'):
        p=line.rstrip('\n').split('\t')
        if len(p)<4: continue
        t=p[3].strip()
        if sum(c.isascii() for c in t)/len(t)<0.97 or not EN.search(t): continue
        k=t.lower()
        if k in seen: continue
        seen.add(k); out.append({'code':p[0],'name':p[1],'text':t})
    return out
res={}
for name,fn in [('india','india.tsv'),('other_en','other_en.tsv')]:
    pool=load(fn); print(name,'eligible',len(pool),file=sys.stderr)
    s=random.sample(pool,1000)
    rows=[]
    for r in s:
        try: a=analyse_text(r['text'],source="text")
        except Exception as e: rows.append({**r,'err':str(e)[:80]}); continue
        asm=a.completeness.get('assessed',{}) if isinstance(a.completeness,dict) else {}
        rows.append({**r,'group':a.group,'items':asm.get('items',0),'na':asm.get('not_assessed',0),'unassessed':list(a.unassessed),'unplaced':list(a.unplaced) if a.unplaced else [],'reason':a.reason})
    res[name]={'pool':len(pool),'rows':rows}
json.dump(res,open('eval_res.json','w'))
