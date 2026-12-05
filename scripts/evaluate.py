from pathlib import Path
import json,csv,random,collections,math,struct
from shapely.geometry import shape, mapping,Polygon,Point,LineString
from shapely.ops import unary_union,transform
from shapely import make_valid
from pyproj import Transformer
import fiona
ROOT=Path(__file__).resolve().parents[1]; D=ROOT/'data'; Q=ROOT/'quality'
C=['Pendidikan','Kesehatan','Transportasi','Ruang publik','Wisata & budaya']
def cat(t):
 a=t.get('amenity');return 'Kesehatan' if a in ['hospital','clinic'] else 'Pendidikan' if a in ['school','college','university'] else 'Transportasi' if a=='bus_station' or t.get('railway')=='station' else 'Ruang publik' if t.get('leisure')=='park' or t.get('place')=='square' else 'Wisata & budaya' if t.get('tourism') else None
def writej(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8')
def fc(p,features):writej(p,{'type':'FeatureCollection','features':features})
def feat(g,p):return {'type':'Feature','geometry':mapping(g),'properties':p}
def table(p,rows,fields):
 with p.open('w',newline='',encoding='utf-8-sig') as f:w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
def recover():
 b=(D/'administrasi_asli.shp').read_bytes();o=100;out=[]
 while o<len(b):
  n,l=struct.unpack_from('>ii',b,o);t=struct.unpack_from('<i',b,o+8)[0];p,v=struct.unpack_from('<ii',b,o+44);assert t==15 and p==1 and n==len(out)+1
  xy=struct.unpack_from('<'+'d'*(2*v),b,o+52+4*p);g=Polygon(list(zip(xy[::2],xy[1::2])));out.append(feat(make_valid(g),{'record_id':n,'nama':'Tidak tersedia (DBF tidak ada)','valid_asli':g.is_valid}));base=o+8+44+4*p+16*v+16+8*v
  cand=[base,base+16+8*v,o+8+2*l];o=next(x for x in cand if x==len(b) or (x+12<=len(b) and struct.unpack_from('>i',b,x)[0]==n+1 and struct.unpack_from('<i',b,x+8)[0]==15))
 fc(D/'batas_rekonstruksi.geojson',out);return out
boundary=recover(); union=unary_union([shape(f['geometry']) for f in boundary]); raw=json.loads((ROOT/'data.geojson').read_text())['features'];counts=collections.Counter(f['properties'].get('@id') for f in raw); coords=collections.Counter(tuple(f['geometry']['coordinates']) for f in raw); results=[];features=[]
for f in raw:
 t=f['properties'];g=shape(f['geometry']);id=t.get('@id');k=cat(t);inside=union.covers(g);p={'id':id,'nama':t.get('name'),'kategori':k,'longitude':g.x,'latitude':g.y,'batas':'Dalam' if inside else 'Luar','id_ganda':counts[id]>1,'koordinat_sama':coords[tuple(f['geometry']['coordinates'])]>1,'geometri_valid':g.is_valid,'alamat_tersedia':bool(t.get('addr:full') or t.get('addr:street')),'website_tersedia':bool(t.get('website')),'telepon_tersedia':bool(t.get('phone')),'jam_tersedia':bool(t.get('opening_hours')),'tipe_posisi':t.get('@geometry','node / tidak dicatat')};results.append(p);features.append(feat(g,p))
fc(Q/'audit_points.geojson',features);fc(Q/'outside.geojson',[f for f in features if f['properties']['batas']=='Luar']);table(Q/'audit.csv',results,list(results[0]));rng=random.Random(241712051);samples=[]
for k in C:
 pool=[f for f in features if f['properties']['kategori']==k and f['properties']['batas']=='Dalam'];samples+=rng.sample(pool,min(10,len(pool)))
# redistribute shortfall, avoid duplicate samples
ids={f['properties']['id'] for f in samples};pool=[f for f in features if f['properties']['batas']=='Dalam' and f['properties']['id'] not in ids];samples+=rng.sample(pool,min(50-len(samples),len(pool)))
fc(Q/'sample_points.geojson',samples); rows=[dict(f['properties'],ref_lon='',ref_lat='',ref_source='',ref_date='',same_target='',ref_accuracy_m='',review_status='pending') for f in samples]; 
if not (Q/'position_reference_template.csv').exists():table(Q/'position_reference_template.csv',rows,list(rows[0]));
summary={'total':len(raw),'boundary_records':len(boundary),'boundary_provisional':True,'inside':sum(p['batas']=='Dalam' for p in results),'outside':sum(p['batas']=='Luar' for p in results),'categories':dict(collections.Counter(p['kategori'] for p in results)),'duplicate_id_excess':len(raw)-len(counts),'duplicate_coordinate_excess':len(raw)-len(coords),'valid_geometry':sum(p['geometri_valid'] for p in results),'completeness':{k:sum(bool(p[k]) for p in results) for k in ['nama','kategori','id','alamat_tersedia','website_tersedia','telepon_tersedia','jam_tersedia']},'sample_count':len(samples),'sample_categories':dict(collections.Counter(f['properties']['kategori'] for f in samples)),'rmse':None,'ce90':None,'oa':None,'kappa':None,'classification_sample_count':0}
writej(Q/'summary.json',summary)
# QGIS-compatible geopackage, projected layers
tr=Transformer.from_crs(4326,32647,always_xy=True).transform
p=ROOT/'qgis'/'EvaluasiMedan.gpkg';p.unlink(missing_ok=True)
for name,fs in [('batas_rekonstruksi',boundary),('fasilitas_audit',features),('luar_batas',[f for f in features if f['properties']['batas']=='Luar']),('sampel_posisi',samples)]:
 if not fs:continue
 keys=list(fs[0]['properties']);schema={'geometry':'Unknown','properties':{k:'str' for k in keys}}
 with fiona.open(p,'w',driver='GPKG',layer=name,crs='EPSG:32647',schema=schema) as dst:
  for f in fs:dst.write({'geometry':mapping(transform(tr,shape(f['geometry']))),'properties':{k:str(f['properties'].get(k,'')) for k in keys}})
print(json.dumps(summary,ensure_ascii=False,indent=2))
