const $ = id => document.getElementById(id);
const num = (v, d = 0) => Number(v).toLocaleString('id-ID', {minimumFractionDigits: d, maximumFractionDigits: d});
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const short = s => s.length > 24 ? s.slice(0, 23) + '…' : s;
const getJSON = url => fetch(url).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); });

function chart(id, type, labels, datasets, x, y, extra = {}) {
  if (!window.Chart) { $(id).parentElement.textContent = 'Grafik tidak dapat dimuat. Periksa koneksi internet.'; return; }
  const axis = text => ({title: {display: true, text}, beginAtZero: true});
  const scales = {x: type === 'line' ? {title: {display: true, text: x}} : axis(x), y: axis(y), ...extra};
  new Chart($(id), {type, data: {labels, datasets}, options: {maintainAspectRatio: false, indexAxis: type === 'bar' ? 'y' : 'x', scales, plugins: {legend: {display: datasets.length > 1}}}});
}

getJSON('/api/dashboard').then(d => {
  chart('trend', 'line', d.trends.map(x => x.bulan), [
    {label: 'Transaksi', data: d.trends.map(x => x.jumlah_transaksi), borderColor: '#2563eb', backgroundColor: '#2563eb'},
    {label: 'Pendapatan (£)', data: d.trends.map(x => x.pendapatan), borderColor: '#0f1f3d', backgroundColor: '#0f1f3d', borderDash: [5, 4], yAxisID: 'y1'}
  ], 'Bulan', 'Jumlah transaksi', {y1: {position: 'right', beginAtZero: true, grid: {display: false}, title: {display: true, text: 'Pendapatan (£)'}}});
  chart('products', 'bar', d.products.map(x => short(x.produk)), [{label: 'Unit', data: d.products.map(x => x.total_kuantitas), backgroundColor: '#2563eb'}], 'Unit terjual', 'Produk');
  chart('countries', 'bar', d.countries.map(x => x.negara), [{label: 'Pendapatan (£)', data: d.countries.map(x => x.pendapatan), backgroundColor: '#0f1f3d'}], 'Pendapatan (£)', 'Negara');

  const h = d.heatmap;
  $('heatmap').innerHTML = '<thead><tr><th>Produk</th>' + h.produk.map((_, i) => `<th>${i + 1}</th>`).join('') + '</tr></thead><tbody>' +
    h.nilai.map((row, i) => `<tr><th>${i + 1}. ${esc(h.produk[i])}</th>` + row.map((v, j) => {
      if (v === null) return '<td></td>';
      const a = .15 + .85 * v / h.maks;
      return `<td title="${esc(h.produk[i])} & ${esc(h.produk[j])}" style="background:rgba(29,78,216,${a});color:${a > .5 ? '#fff' : '#14213d'}">${num(v, 1)}</td>`;
    }).join('') + '</tr>').join('') + '</tbody>';
}).catch(() => $('heatmap').innerHTML = '<tr><td>Data grafik gagal dimuat. Muat ulang halaman.</td></tr>');

let page = 1, request = 0, timer;
function loadRules() {
  const id = ++request;
  getJSON('/api/rules?' + new URLSearchParams({q: $('q').value, min_lift: $('minLift').value || 1, page})).then(d => {
    if (id !== request) return;
    page = d.page;
    $('rules').innerHTML = d.rows.map(r => `<tr><td>${esc(r.produk_a)}</td><td>${esc(r.produk_b)}</td><td>${num(r.support * 100, 2)}%</td><td>${num(r.confidence * 100, 2)}%</td><td><b>${num(r.lift, 2)}</b></td></tr>`).join('') || '<tr><td colspan="5">Tidak ada aturan yang cocok. Ubah kata kunci atau Lift minimum.</td></tr>';
    $('info').textContent = `${num(d.total)} aturan, halaman ${num(d.page)} dari ${num(d.pages)}`;
    $('prev').disabled = page <= 1;
    $('next').disabled = page >= d.pages;
  }).catch(() => $('info').textContent = 'Tabel gagal dimuat. Muat ulang halaman.');
}
for (const id of ['q', 'minLift']) $(id).addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(() => { page = 1; loadRules(); }, 300); });
$('prev').onclick = () => { page--; loadRules(); };
$('next').onclick = () => { page++; loadRules(); };
loadRules();
