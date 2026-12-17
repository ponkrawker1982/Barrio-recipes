"""Build the staff recipe site from a saved Google Docs read_doc JSON.
Usage: python3 build_site.py <read_doc.json> <out.html>"""
import json,sys,base64,io,re,os
from PIL import Image
src,out=sys.argv[1],sys.argv[2]
HERE=os.path.dirname(os.path.abspath(__file__))
d=json.load(open(src)); d=d.get('content',d)
body=d['tabs'][0]['documentTab']['body']['content']
PHOTOS={'Barrio Margarita':'drink','Spicy Margarita':'spicy','Mezcal Margarita':'mezcal','Spicy Mezcal Margarita':'spmez',
'Seasonal Margarita':'seas','Spicy Seasonal Margarita':'spseas','Seasonal Mezcal Margarita':'seasmez','Seasonal Spicy Mezcal Margarita':'seasspmez',
'Top Shelf Margarita':'top','Top Shelf Cadillac Margarita':'cad','Skinny Margarita':'skin','Spicy Skinny Margarita':'spskin','California Daisy':'daisy',
'Jack Skellington':'jack','Paloma':'paloma','Mezcal Paloma':'mezpal','D.T.O':'dto','Chocolate Strawberry Daiquiri':'csd','Punch Drunk Love':'pdl',
'Apple Old Fashioned':'aof','Espresso Martini':'esp','Piña Colada':'pina'}
HEAD={'Ingredients:':('Ingredients',False),'Equipment:':('Equipment',False),'Instructions:':('Instructions',None)}
recs=[];cur=None
for p in body:
  if 'paragraph' not in p: continue
  P=p['paragraph'];runs=[];img=False
  for e in P['elements']:
    if 'inlineObjectElement' in e: img=True
    tr=e.get('textRun')
    if tr:
      s=tr['textStyle'];runs.append([tr['content'].replace('\n',''),int(bool(s.get('italic')))|2*int(bool(s.get('underline')))])
  runs=[r for r in runs if r[0]]
  t=''.join(r[0] for r in runs);st=P['paragraphStyle']
  size=next((e['textRun']['textStyle'].get('fontSize',{}).get('magnitude') for e in P['elements'] if 'textRun' in e and e['textRun']['content'].strip()),None)
  if cur is None or st.get('pageBreakBefore'):
    cur={'title':t.strip(),'photo':False,'caption':'','sections':[],'note':''};recs.append(cur);capnext=False;continue
  if img: cur['photo']=True;capnext=True;continue
  if not t.strip(): continue
  if capnext: cur['caption']=t;capnext=False;continue
  if t.strip() in HEAD:
    h,o=HEAD[t.strip()];cur['sections'].append({'h':h,'ol':o,'items':[]});continue
  if size==13: cur['sections'].append({'h':t,'ol':False,'items':[],'box':True});continue
  m=re.match(r'^(•|\d+\.)\t',t)
  if m:
    n=len(m.group(0))
    while n>0:
      k=min(n,len(runs[0][0]));runs[0][0]=runs[0][0][k:];n-=k
      if not runs[0][0]: runs.pop(0)
    ordered=m.group(1)!='•'
    sec=cur['sections'][-1] if cur['sections'] else None
    if sec is None or (sec['ol'] is not None and sec['ol']!=ordered and not sec['items']==[]) :
      sec={'h':'Steps' if ordered else 'Ingredients','ol':ordered,'items':[]};cur['sections'].append(sec)
    if sec['ol'] is None: sec['ol']=ordered
    sec['items'].append(runs)
  elif not cur['sections']: cur['caption']=t
  else: cur['note']=t
for r in recs:
  r['id']=re.sub(r'[^a-z0-9]+','-',r['title'].lower().replace('ñ','n')).strip('-')
  r['img']=''
  n=PHOTOS.get(r['title'])
  if r['photo'] and n and os.path.exists(os.path.join(HERE,'photos',n+'.jpg')):
    im=Image.open(os.path.join(HERE,'photos',n+'.jpg')).convert('RGB');im.thumbnail((560,560))
    b=io.BytesIO();im.save(b,'JPEG',quality=72,optimize=True)
    r['img']='data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
  elif r['photo']: print('MISSING PHOTO',r['title'])
  del r['photo']

# ---- Spanish
import re as _re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from es_strings import ES
def _key(runs): return ''.join(('*'+a+'*' if f&1 else ('_'+a+'_' if f&2 else a)) for a,f in runs)
def _runs(txt):
  out=[]
  for m in _re.finditer(r'\*([^*]+)\*|_([^_]+)_|([^*_]+)',txt):
    if m.group(1): out.append([m.group(1),1])
    elif m.group(2): out.append([m.group(2),2])
    else: out.append([m.group(3),0])
  return out
_missing=[]
def T(x):
  if not x: return x
  if x not in ES: _missing.append(x); return x
  return ES[x]
for r in recs:
  r['es']={'title':T(r['title']),'caption':T(r['caption']),'note':T(r['note']),
    'sections':[{'h':T(s['h']),'items':[_runs(T(_key(i))) for i in s['items']]} for s in r['sections']]}
if _missing: print('MISSING SPANISH:',_missing)
t=open(os.path.join(HERE,'site_template.html')).read().replace('/*DATA*/[]',json.dumps(recs,ensure_ascii=False).replace('</','<\\/'))
open(out,'w').write(t)
for r in recs: print(r['title'],'|',bool(r['img']),'|',[(s['h'],s['ol'],len(s['items'])) for s in r['sections']],'|',r['note'][:20])
