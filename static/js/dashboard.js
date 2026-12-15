fetch('/api/dashboard').then(r=>r.json()).then(d=>{
 const rev=document.getElementById('revenueChart');
 if(rev)new Chart(rev,{type:'line',data:{labels:d.trends.map(x=>x.bulan),datasets:[{label:'Pendapatan (£)',data:d.trends.map(x=>x.pendapatan),borderWidth:2,tension:.25}]},options:{responsive:true,plugins:{legend:{display:true}}}});
 const prod=document.getElementById('productChart');
 if(prod)new Chart(prod,{type:'bar',data:{labels:d.products.map(x=>x.produk.length>24?x.produk.slice(0,24)+'…':x.produk),datasets:[{label:'Kuantitas',data:d.products.map(x=>x.total_kuantitas)}]},options:{indexAxis:'y',responsive:true,plugins:{legend:{display:false}}}});
 const body=document.getElementById('topRules');
 if(body)body.innerHTML=d.rules.map(x=>`<tr><td>${x.aturan}</td><td>${Number(x.support).toFixed(4)}</td><td>${(Number(x.confidence)*100).toFixed(2)}%</td><td><b>${Number(x.lift).toFixed(2)}</b></td></tr>`).join('');
}).catch(err=>console.error('Gagal memuat data dashboard:',err));