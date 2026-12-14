import urllib.request,concurrent.futures,json
from html.parser import HTMLParser
from datetime import datetime,timezone
from pathlib import Path
class Parser(HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.skip=0;self.links=[]
 def handle_starttag(self,t,a):
  if t in ('script','style'):self.skip+=1
  if t=='a':self.links.extend(v for k,v in a if k=='href')
 def handle_endtag(self,t):
  if t in ('script','style'):self.skip=max(0,self.skip-1)
 def handle_data(self,d):
  if not self.skip and d.strip():self.parts.append(d.strip())
urls={'det_market':'https://agentbets.ai/odds/nfl/detroit-lions-vs-arizona-cardinals/','sf_market':'https://agentbets.ai/odds/nfl/san-francisco-49ers-vs-seattle-seahawks/','det_props_final':'https://legionreport.com/lions-vs-cardinals-player-props/','sea_props_final':'https://legionreport.com/49ers-vs-seahawks-player-props/','ari_news':'https://www.azcardinals.com/news/'}
out=Path('nfl_prediction_engine/review_artifacts/2026-10-11-det-ari-sf-sea')
def fetch(item):
 k,u=item
 try:
  with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=15) as r:s=r.read().decode('utf-8',errors='replace')
  p=Parser();p.feed(s);txt='\n'.join(p.parts)
  (out/(k+'.txt')).write_text(txt,encoding='utf-8');(out/(k+'.metadata.json')).write_text(json.dumps({'url':u,'retrieved_at':datetime.now(timezone.utc).isoformat()}))
  if k=='ari_news':return k,[x for x in p.links if any(w in x for w in ['isaiah-adams','jayden-williams','paris-johnson'])]
  if k.endswith('market'):
   i=txt.find('Caesars');return k,txt[max(0,i-500):i+1600]
  if k.startswith('det'):
   return k,[(n,txt[txt.find(n,txt.find('Player props for')):txt.find(n,txt.find('Player props for'))+400]) for n in ['Sam LaPorta','Jahmyr Gibbs']]
  i=txt.find('Jaxon Smith-Njigba',txt.find('Player props for'));return k,txt[i:i+400]
 except Exception as e:return k,str(e)
for k,r in concurrent.futures.ThreadPoolExecutor(max_workers=5).map(fetch,urls.items()):print(k,r)
