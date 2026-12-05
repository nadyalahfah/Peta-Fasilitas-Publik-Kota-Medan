"""Use real exported Overpass Turbo GeoJSON only, never fabricate polygons."""
import json,csv,random,collections
from pathlib import Path
from shapely.geometry import shape,mapping
from shapely.ops import unary_union
R=Path(__file__).resolve().parents[1];Q=R/'quality';D=R/'data';p=D/'poligon_fasilitas.geojson'
if not p.exists():raise SystemExit('Export scripts/polygons.overpassql from overpass-turbo.eu to data/poligon_fasilitas.geojson first.')
C=['Pendidikan','Kesehatan','Transportasi','Ruang publik','Wisata & budaya']
def cat(t):
 a=t.get('amenity');return 'Kesehatan' if a in ['hospital','clinic'] else 'Pendidikan' if a in ['school','college','university'] else 'Transportasi' if a=='bus_station' or t.get('railway')=='station' else 'Ruang publik' if t.get('leisure')=='park' or t.get('place')=='square' else 'Wisata & budaya' if t.get('tourism') else None
b=unary_union([shape(f['geometry']) for f in json.loads((D/'batas_rekonstruksi.geojson').read_text())['features']]);pool=[];issues=[];seen=set()
for f in json.loads(p.read_text())['features']:
 g=shape(f['geometry']);t=f['properties'];k=cat(t);id=t.get('@id',f.get('id'))
 if g.geom_type not in ['Polygon','MultiPolygon'] or not k or not id or id in seen:continue
 seen.add(id)
 if not g.is_valid or g.is_empty:issues.append({'id':id,'issue':'invalid geometry'});continue
 if not b.covers(g.representative_point()):continue
 pool.append({'type':'Feature','geometry':mapping(g),'properties':{'id':id,'name':t.get('name',''),'predicted_category':k}})
rng=random.Random(241712051);samples=[]
for k in C:
 subset=[f for f in pool if f['properties']['predicted_category']==k];samples+=rng.sample(subset,min(20,len(subset)))
ids={f['properties']['id'] for f in samples};rest=[f for f in pool if f['properties']['id'] not in ids];samples+=rng.sample(rest,min(100-len(samples),len(rest)))
(Q/'sample_polygons.geojson').write_text(json.dumps({'type':'FeatureCollection','features':samples},ensure_ascii=False))
(Q/'polygon_issues.json').write_text(json.dumps(issues,ensure_ascii=False))
# preserve existing references on rerun
p=Q/'classification_reference_template.csv';old={r['id']:r for r in csv.DictReader(p.open(encoding='utf-8-sig'))};fields=['id','name','predicted_category','reference_category','source','reference_date','review_status']
with p.open('w',encoding='utf-8-sig',newline='') as fp:
 w=csv.DictWriter(fp,fieldnames=fields);w.writeheader()
 for f in samples:
  t=f['properties'];w.writerow(dict(t,**{k:old.get(t['id'],{}).get(k,'pending' if k=='review_status' else '') for k in fields[3:]}))
print('Poligon eligible:',len(pool),'sample:',len(samples),'invalid:',len(issues))
