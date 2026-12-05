from pathlib import Path
import json
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from shapely.geometry import shape
from shapely.ops import transform
from pyproj import Transformer
R=Path(__file__).resolve().parents[1]; Q=R/'quality';O=R/'reports';tr=Transformer.from_crs(4326,32647,always_xy=True).transform
b=json.loads((R/'data/batas_rekonstruksi.geojson').read_text())['features'];p=json.loads((Q/'audit_points.geojson').read_text())['features'];s=json.loads((Q/'sample_points.geojson').read_text())['features']; colors={'Pendidikan':'#2f6fd6','Kesehatan':'#d64545','Transportasi':'#7b4bc2','Ruang publik':'#1f9d62','Wisata & budaya':'#e08a12'}
for mode in ['persebaran','luar_batas','sampel']:
 fig,ax=plt.subplots(figsize=(8,10));
 for f in b:
  g=transform(tr,shape(f['geometry']));
  for poly in ([g] if g.geom_type=='Polygon' else [x for x in g.geoms if x.geom_type=='Polygon']):
   x,y=poly.exterior.xy;ax.fill(x,y,facecolor='#f0f2ee',edgecolor='#73838a',linewidth=.5)
 fs=s if mode=='sampel' else p
 for k in colors:
  gs=[transform(tr,shape(f['geometry'])) for f in fs if f['properties']['kategori']==k];ax.scatter([g.x for g in gs],[g.y for g in gs],s=9 if mode=='persebaran' else 15,c=colors[k] if mode!='luar_batas' else '#a8b0b2',label=k if mode!='luar_batas' else None,alpha=.8)
 if mode=='luar_batas':
  gs=[transform(tr,shape(f['geometry'])) for f in p if f['properties']['batas']=='Luar'];ax.scatter([g.x for g in gs],[g.y for g in gs],s=48,c='#b3261e',marker='x',label='Di luar batas rekonstruksi')
 ax.set_aspect('equal');ax.ticklabel_format(style='plain',useOffset=False);ax.set_xlabel('Easting (m)');ax.set_ylabel('Northing (m)');ax.set_title({'persebaran':'Persebaran 693 fasilitas publik','luar_batas':'Pemeriksaan batas administratif sementara','sampel':'50 sampel posisi (10 per kategori)'}[mode]);ax.legend(loc='upper left',fontsize=8);fig.text(.1,.035,'OSM dari proyek Tahap 1 • 21 geometri hasil rekonstruksi SHP\nCRS diasumsikan WGS 84; EPSG:32647 untuk pengukuran. Batas belum terkonfirmasi.',fontsize=8);fig.tight_layout(rect=[0,.07,1,1]);fig.savefig(O/(mode+'.png'),dpi=160);plt.close(fig)
