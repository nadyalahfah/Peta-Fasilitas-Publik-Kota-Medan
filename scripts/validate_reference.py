from pathlib import Path
import csv,json,math,statistics
from pyproj import Transformer
ROOT=Path(__file__).resolve().parents[1]; Q=ROOT/'quality'; C=['Pendidikan','Kesehatan','Transportasi','Ruang publik','Wisata & budaya']
tr=Transformer.from_crs(4326,32647,always_xy=True)
def read(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(p,rs,fields):
 with p.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rs)
rows=read(Q/'position_reference_template.csv'); residual=[]; verified=[]; lines=[]
for r in rows:
 if not all(r.get(k) for k in ('ref_lon','ref_lat','ref_source')):continue
 x,y=tr.transform(float(r['longitude']),float(r['latitude']));u,v=tr.transform(float(r['ref_lon']),float(r['ref_lat']));dx,dy=u-x,v-y
 valid=r['review_status']=='verified' and r['same_target']=='yes' and bool(r['ref_accuracy_m']) and bool(r['ref_date'])
 if valid:valid=0<float(r['ref_accuracy_m'])<float('inf')
 a=dict(r,dx_m=dx,dy_m=dy,error_m=math.hypot(dx,dy),eligible=valid);residual.append(a)
 if valid:verified.append(a)
 lines.append({'type':'Feature','geometry':{'type':'LineString','coordinates':[[float(r['longitude']),float(r['latitude'])],[float(r['ref_lon']),float(r['ref_lat'])]]},'properties':{'id':r['id'],'nama':r['nama'],'error_m':round(a['error_m'],2),'eligible':valid}})
write(Q/'position_residuals.csv',residual,list(rows[0])+['dx_m','dy_m','error_m','eligible']);(Q/'residual_lines.geojson').write_text(json.dumps({'type':'FeatureCollection','features':lines},ensure_ascii=False))
def metrics(rs):
 if not rs:return None
 n=len(rs);rx=math.sqrt(sum(r['dx_m']**2 for r in rs)/n);ry=math.sqrt(sum(r['dy_m']**2 for r in rs)/n);r2=math.hypot(rx,ry);errors=sorted(r['error_m'] for r in rs);return {'n':n,'rmse_x':rx,'rmse_y':ry,'rmse_2d':r2,'p90_empirical':errors[math.ceil(.9*n)-1],'mean_dx':statistics.mean(r['dx_m'] for r in rs),'mean_dy':statistics.mean(r['dy_m'] for r in rs)}
cls=read(Q/'classification_reference_template.csv');matrix=[[0]*5 for _ in C];seen=set()
for r in cls:
 if r['review_status']!='verified' or not r['source'] or not r['reference_date'] or r['id'] in seen or r['reference_category'] not in C or r['predicted_category'] not in C:continue
 seen.add(r['id']);matrix[C.index(r['reference_category'])][C.index(r['predicted_category'])]+=1
n=sum(map(sum,matrix)); po=sum(matrix[i][i] for i in range(5))/n if n else None; rt=list(map(sum,matrix));ct=[sum(row[i] for row in matrix) for i in range(5)];pe=sum(a*b for a,b in zip(rt,ct))/n**2 if n else None
cm={'n':n,'categories':C,'matrix':matrix,'oa_sample':po,'pa':[matrix[i][i]/rt[i] if rt[i] else None for i in range(5)],'ua':[matrix[i][i]/ct[i] if ct[i] else None for i in range(5)],'kappa':(po-pe)/(1-pe) if n and pe<1 else None}
s=json.loads((Q/'summary.json').read_text());s.update({'candidate_position_comparison':metrics(residual),'verified_position_count':len(verified),'verified_position_metrics':metrics(verified),'rmse':metrics(verified)['rmse_2d'] if len(verified)>=50 else None,'ce90':None,'classification_metrics':cm,'classification_sample_count':len(cls),'oa':po if n>=100 else None,'kappa':cm['kappa'] if n>=100 else None});(Q/'summary.json').write_text(json.dumps(s,ensure_ascii=False,indent=2));print(json.dumps({'candidate':s['candidate_position_comparison'],'eligible':len(verified),'classification':cm},ensure_ascii=False,indent=2))
