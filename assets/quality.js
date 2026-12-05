'use strict';
const el = id => document.getElementById(id);
const get = async url => { const r = await fetch(url); if (!r.ok) throw new Error(url); return r.json(); };
const safe = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt = (v, digits=0) => Number(v).toLocaleString('id-ID',{minimumFractionDigits:digits,maximumFractionDigits:digits});
const pct = (n,total) => total ? fmt(n/total*100,2)+'%' : '—';
const metric = (v, digits=2, suffix='') => v == null ? '—' : fmt(v,digits)+suffix;
const labels = {nama:'Nama fasilitas',kategori:'Kategori',id:'ID fasilitas',alamat_tersedia:'Alamat',website_tersedia:'Website',telepon_tersedia:'Nomor telepon',jam_tersedia:'Jam operasional'};
function renderSummary(s){
  el('metrics').innerHTML = [[s.total,'Fasilitas diperiksa','Dataset utama'],[s.inside,'Dalam batas',pct(s.inside,s.total)+' dari seluruh titik'],[s.outside,'Di luar batas','Perlu peninjauan'],[s.sample_count,'Sampel posisi',s.verified_position_count+' referensi terverifikasi']].map(([n,l,d],i)=>`<div class="metric"><strong class="${i===2?'alert':''}">${fmt(n)}</strong><span>${l}</span><small>${d}</small></div>`).join('');
  el('cats').innerHTML=Object.entries(s.categories).sort((a,b)=>b[1]-a[1]).map(([k,v])=>`<div class="cat"><div class="cat-label"><span>${safe(k)}</span><strong>${fmt(v)}</strong></div><div class="track"><b style="width:${s.total?100*v/s.total:0}%"></b></div></div>`).join('');
  el('finding').textContent=`${s.outside} titik berada di luar batas sementara (${pct(s.outside,s.total)}). Terdapat ${s.duplicate_id_excess} ID berulang, ${s.duplicate_coordinate_excess} koordinat berulang, dan ${s.valid_geometry} geometri titik valid. Koordinat berulang tidak otomatis menunjukkan duplikasi fasilitas.`;
  el('attrs').innerHTML=Object.entries(s.completeness).map(([k,v])=>`<tr><td>${safe(labels[k]||k)}</td><td>${fmt(v)} / ${fmt(s.total)}</td><td><div class="attrbar"><div class="track"><b style="width:${s.total?100*v/s.total:0}%"></b></div><span>${pct(v,s.total)}</span></div></td></tr>`).join('');
  const c=s.classification_metrics||{}, p=s.verified_position_metrics||{};
  const rows=[['Referensi posisi terverifikasi',`${s.verified_position_count} / ${s.sample_count}`],['Poligon klasifikasi terverifikasi',`${c.n ?? 0} / 100`],['RMSE horizontal',metric(s.rmse,2,' m')],['CE90',metric(s.ce90,2,' m')],['Overall Accuracy (sampel)',metric(s.oa==null?null:s.oa*100,2,'%')],['Cohen’s Kappa',metric(s.kappa,3)]];
  el('external').innerHTML='<dl class="metric-list">'+rows.map(([k,v])=>`<dt>${safe(k)}</dt><dd>${safe(v)}</dd>`).join('')+'</dl>';
  if(c.n>0 && Array.isArray(c.categories)){
    el('external').insertAdjacentHTML('beforeend','<div class="table-scroll"><table><thead><tr><th>Kategori</th><th>PA</th><th>UA</th></tr></thead><tbody>'+c.categories.map((k,i)=>`<tr><td>${safe(k)}</td><td>${metric(c.pa?.[i]==null?null:c.pa[i]*100,2,'%')}</td><td>${metric(c.ua?.[i]==null?null:c.ua[i]*100,2,'%')}</td></tr>`).join('')+'</tbody></table></div>');
  }
  const v=s.candidate_position_comparison;
  el('candidate').innerHTML=v?`<strong>Pembandingan awal</strong><p>${fmt(v.n)} kandidat koordinat, dengan selisih RMS ${metric(v.rmse_2d,2,' m')}. Angka ini hanya menunjukkan perbedaan antar sumber, bukan akurasi final.</p>`:'<p>Belum tersedia kandidat pembanding posisi.</p>';
  el('exampleComplete').textContent=`Contoh atribut alamat: ${s.completeness.alamat_tersedia} / ${s.total} × 100% = ${pct(s.completeness.alamat_tersedia,s.total)}.`;
  el('exampleBoundary').textContent=`Hasil sementara: ${s.inside} / ${s.total} × 100% = ${pct(s.inside,s.total)}.`;
}
async function renderMap(){
  if(typeof L==='undefined') throw new Error('Leaflet tidak dapat dimuat. Periksa koneksi internet.');
  const map=L.map('map',{preferCanvas:true}).setView([3.60,98.67],11);
  const osm=L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{attribution:'© OpenStreetMap contributors',maxZoom:19}).addTo(map);
  const satellite=L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',{attribution:'Tiles © Esri',maxZoom:19});
  const [b,p,a,r]=await Promise.all(['data/batas_rekonstruksi.geojson','quality/audit_points.geojson','quality/sample_points.geojson','quality/residual_lines.geojson'].map(get));
  const pop=(f,l)=>{const q=f.properties||{};l.bindPopup('<strong>'+safe(q.nama||q.record_id||q.id||'Batas wilayah')+'</strong><br>'+safe(q.kategori||'')+(q.batas?'<br>Status batas: '+safe(q.batas):'')+(q.error_m!=null?'<br>Selisih kandidat: '+safe(q.error_m)+' m':''));};
  const boundary=L.geoJSON(b,{style:{color:'#52665d',weight:1.3,fillColor:'#9db1a0',fillOpacity:.08},onEachFeature:pop}).addTo(map);
  const marker=(f,ll)=>L.circleMarker(ll,{radius:f.properties.batas==='Luar'?6:3.5,color:f.properties.batas==='Luar'?'#a74337':'#39786c',fillOpacity:.85,weight:1});
  const points=L.geoJSON(p,{pointToLayer:marker,onEachFeature:pop}).addTo(map);
  const outside=L.geoJSON(p,{filter:f=>f.properties.batas==='Luar',pointToLayer:marker,onEachFeature:pop});
  const samples=L.geoJSON(a,{pointToLayer:(f,ll)=>L.circleMarker(ll,{radius:6,color:'#303a36',fillColor:'#fff',fillOpacity:1,weight:1.4}),onEachFeature:pop});
  const residual=L.geoJSON(r,{style:{color:'#7454a0',weight:3},onEachFeature:pop}).addTo(map);
  L.control.layers({'OpenStreetMap':osm,'Esri Satelit':satellite},{'Batas sementara':boundary,'Selisih kandidat':residual}).addTo(map); L.control.scale({imperial:false}).addTo(map); if(boundary.getBounds().isValid()) map.fitBounds(boundary.getBounds());
  const selectMode=out=>{if(out){map.removeLayer(points);outside.addTo(map);}else{map.removeLayer(outside);points.addTo(map);}el('showAll').setAttribute('aria-pressed',String(!out));el('showOutside').setAttribute('aria-pressed',String(out));};
  el('showAll').onclick=()=>selectMode(false);el('showOutside').onclick=()=>selectMode(true);
  el('toggleSamples').onclick=()=>{const active=map.hasLayer(samples);if(active)map.removeLayer(samples);else samples.addTo(map);el('toggleSamples').setAttribute('aria-pressed',String(!active));};
  outside.eachLayer(layer=>{const li=document.createElement('li'), btn=document.createElement('button');btn.type='button';btn.textContent=layer.feature.properties.nama||layer.feature.properties.id;btn.onclick=()=>{selectMode(true);el('peta').scrollIntoView({behavior:'smooth'});map.setView(layer.getLatLng(),16);layer.openPopup();};li.append(btn);el('outsideList').append(li);});
}
get('quality/summary.json').then(renderSummary).catch(e=>{el('metrics').textContent='Ringkasan tidak dapat dimuat. Jalankan website melalui server lokal.';console.error(e);});
renderMap().catch(e=>{el('mapStatus').textContent='Peta tidak dapat dimuat: '+e.message;console.error(e);});
