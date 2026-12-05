# Run using QGIS Python Console: exec(open(r'C:/.../scripts/create_qgis_project.py', encoding='utf-8').read())
# When running in console, replace ROOT below with absolute project directory if __file__ unavailable.
from pathlib import Path
from qgis.core import QgsProject,QgsVectorLayer,QgsCoordinateReferenceSystem,QgsMarkerSymbol,QgsFillSymbol,QgsCategorizedSymbolRenderer,QgsRendererCategory
from qgis.PyQt.QtGui import QColor
try: ROOT=Path(__file__).resolve().parents[1]
except NameError: ROOT=Path.home()/'Downloads'/'Medan_Tahap2'
assert (ROOT/'qgis'/'EvaluasiMedan.gpkg').exists(), 'Adjust ROOT to extracted project folder.'
p=QgsProject.instance();p.clear();p.setCrs(QgsCoordinateReferenceSystem('EPSG:32647'))
colors={'Pendidikan':'#2f6fd6','Kesehatan':'#d64545','Transportasi':'#7b4bc2','Ruang publik':'#1f9d62','Wisata & budaya':'#e08a12'}
for key,label in [('batas_rekonstruksi','Batas rekonstruksi (sementara)'),('fasilitas_audit','Fasilitas publik'),('luar_batas','Titik luar batas'),('sampel_posisi','50 sampel posisi')]:
 l=QgsVectorLayer(str(ROOT/'qgis'/'EvaluasiMedan.gpkg')+'|layername='+key,label,'ogr');assert l.isValid(),key
 if key=='batas_rekonstruksi':l.renderer().setSymbol(QgsFillSymbol.createSimple({'color':'245,245,245,20','outline_color':'#727e84','outline_width':'0.3'}))
 elif key=='fasilitas_audit':l.setRenderer(QgsCategorizedSymbolRenderer('kategori',[QgsRendererCategory(k,QgsMarkerSymbol.createSimple({'color':v,'size':'2','outline_style':'no'}),k) for k,v in colors.items()]))
 else:l.renderer().setSymbol(QgsMarkerSymbol.createSimple({'color':'#d64545' if key=='luar_batas' else '#ffffff','outline_color':'#202020','size':'3'}))
 p.addMapLayer(l)
 if key=='batas_rekonstruksi':p.viewSettings().setDefaultViewExtent(l.extent()) if False else None; extent=l.extent()
for filename,label in [('residual_lines.geojson','Residual kandidat'),('sample_polygons.geojson','Sampel poligon')]:
 f=ROOT/'quality'/filename
 if f.exists():
  l=QgsVectorLayer(str(f),label,'ogr');
  if l.isValid():p.addMapLayer(l)
iface.mapCanvas().setExtent(extent);iface.mapCanvas().refresh();p.setFileName(str(ROOT/'qgis'/'EvaluasiMedan.qgz'));p.write()
