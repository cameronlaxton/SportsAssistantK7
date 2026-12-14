import urllib.request,json,re,concurrent.futures
from pathlib import Path
from datetime import datetime,timezone
from html.parser import HTMLParser
class P(HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.skip=0
 def handle_starttag(self,t,a):
  if t in ('script','style'):self.skip+=1
 def handle_endtag(self,t):
  if t in ('script','style'):self.skip=max(0,self.skip-1)
 def handle_data(self,d):
  if not self.skip and d.strip():self.parts.append(d.strip())
urls={'sea_props':'https://legionreport.com/49ers-vs-seahawks-player-props/','det_actives':'https://www.detroitlions.com/news/inactives-lions-at-cardinals-williams-branch-mays','ari_actives':'https://www.azcardinals.com/news/marvin-harrison-jr-lands-on-inactives-list-against-lions','weather':'https://www.footballdb.com/games/weather.html'}
out=Path('nfl_prediction_engine/review_artifacts/2026-10-11-det-ari-sf-sea')
def fetch(pair):
 key,url=pair
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=20) as r:raw=r.read().decode('utf-8',errors='replace')
  p=P();p.feed(raw);txt='\n'.join(p.parts);(out/(key+'.txt')).write_text(txt,encoding='utf-8');(out/(key+'.metadata.json')).write_text(json.dumps({'url':url,'retrieved_at':datetime.now(timezone.utc).isoformat()}));
  if key=='sea_props':start=txt.find('Player props for');return key,txt[start:start+18000]
  start=txt.find('Oct 11, 2026');return key,txt[start:start+7000] if start>=0 else txt[:2000]
 except Exception as e:return key,str(e)
for key,result in concurrent.futures.ThreadPoolExecutor(max_workers=4).map(fetch,urls.items()):print(key,result)
