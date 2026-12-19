// Kural motoru + ML P95 tahminleme (mcp_server/engine.py ile aynı kurallar). Tarayıcı ve Node testinde kullanılır.
const Engine = (() => {
  const HOLD = 15, WINDOW = 60, AUTO_CLOSE = 240, ALLOWED_LEADS = [30, 60];
  const ms = s => Date.parse(s + ':00Z');
  const iso = n => new Date(n).toISOString().slice(0, 16);
  const hhmm = s => s.slice(11, 16);
  const slot = h => (h >= 8 && h < 12 ? 'sabah' : h >= 12 && h < 17 ? 'ogle' : 'aksam');
  let MODEL = {};
  const cafe = (s, id) => s.cafes.find(c => c.cafe_id === id);
  const table = (s, c, t) => s.tables.find(x => x.cafe_id === c && x.table_id === t);
  const tablesOf = (s, c) => s.tables.filter(x => x.cafe_id === c);
  const color = t => t.status === 'occupied' ? 'kirmizi' : t.status === 'upcoming' ? 'sari' : t.reservable ? 'mavi' : 'yesil';
  const quant = (s, t) => {
    const dt = new Date(ms(t.session.check_in));
    const sl = slot(dt.getUTCHours());
    const we = (dt.getUTCDay() === 0 || dt.getUTCDay() === 6) ? 1 : 0;
    const ex = (s && s.is_exam_week === false) ? 0 : 1;
    const k = `${t.cafe_id}|${sl}|${t.has_socket ? 1 : 0}|${we}|${ex}`;
    if (MODEL[k]) return MODEL[k];
    const bk = `${t.cafe_id}|${sl}|${t.has_socket ? 1 : 0}`;
    return MODEL[bk] || [60, 100, 140, 180, 210];
  };
  const elapsed = (s, t) => Math.floor((ms(s.demo_now) - ms(t.session.check_in)) / 60000);
  const limit = () => AUTO_CLOSE;
  const remaining = (s, t) => {
    const e = elapsed(s, t), q = quant(s, t);
    if (q.length >= 39) {
      const l = q.filter(v => v > e);
      return l.length ? Math.max(5, l[Math.floor(l.length / 2)] - e) : 5;
    }
    for (let i = 1; i < q.length; i++) if (q[i] > e) return Math.max(5, q[i] - e);
    return 5;
  };
  function stats(s, id) {
    const ts = tablesOf(s, id);
    const occ = ts.filter(t => t.status === 'occupied').length;
    const n = k => ts.filter(t => color(t) === k).length;
    const ratio = occ / ts.length, stopped = ratio > s.rules.stop_occupancy;
    return { total: ts.length, occupied: occ, upcoming: n('sari'), freeWalkin: n('yesil'), freeRes: n('mavi'),
      quota: cafe(s, id).reservation_quota, quotaUsed: ts.filter(t => t.reservable && t.status !== 'free').length,
      occupancy: ratio, stopped, open: stopped ? 0 : n('mavi') };
  }
  function sweep(s) {
    const closed = [];
    for (const t of s.tables) {
      if (t.status === 'upcoming' && ms(s.demo_now) > ms(t.reservation.time) + HOLD * 60000) {
        closed.push({ cafe_id: t.cafe_id, table_id: t.table_id, reason: 'noshow', reservation_id: t.reservation.reservation_id });
        Object.assign(t, { status: 'free', reservation: null });
      } else if (t.status === 'occupied') {
        const e = elapsed(s, t), lim = limit(s, t);
        if (e > lim || hhmm(s.demo_now) >= cafe(s, t.cafe_id).close) {
          closed.push({ cafe_id: t.cafe_id, table_id: t.table_id, reason: 'timeout', elapsed: e, limit: lim, session_id: t.session.session_id });
          Object.assign(t, { status: 'free', session: null });
        }
      }
    }
    return closed;
  }
  function advance(s, min) {
    const day = s.demo_now.slice(0, 11);
    let next = iso(ms(s.demo_now) + min * 60000);
    if (next.slice(0, 11) !== day || hhmm(next) > '23:00') next = day + '23:00';
    s.demo_now = next; return sweep(s);
  }
  function reserve(s, cid, tid, time, name) {
    const t = table(s, cid, tid), st = stats(s, cid);
    if (st.stopped) throw Error("Doluluk %85'i geçti; bu kafede yeni randevu alınmıyor.");
    if (!t.reservable) throw Error('Bu masa walk-in müşterilere ayrılmış.');
    if (t.status !== 'free') throw Error('Masa şu anda boş değil.');
    const at = s.demo_now.slice(0, 11) + time, lead = Math.round((ms(at) - ms(s.demo_now)) / 60000);
    if (!ALLOWED_LEADS.includes(lead)) throw Error('Randevu yalnızca 30 dk veya 1 saat sonrası için oluşturulabilir.');
    if (time >= cafe(s, cid).close) throw Error('Kafe o saatte kapalı.');
    const id = `R-${cid}-${tid}-${time.replace(':', '')}`;
    Object.assign(t, { status: 'upcoming', reservation: { reservation_id: id, time: at, name } });
    return id;
  }
  function checkIn(s, cid, tid, party, rid) {
    const t = table(s, cid, tid);
    if (t.status === 'occupied') throw Error('Masa dolu.');
    if (t.status === 'upcoming' && t.reservation.reservation_id !== rid) {
      const rem = Math.round((ms(t.reservation.time) - ms(s.demo_now)) / 60000);
      const rel = hhmm(iso(ms(t.reservation.time) + HOLD * 60000));
      if (rem > 0) throw Error(`Bu masa ${hhmm(t.reservation.time)} randevusu için ayrıldı (randevuya ${rem} dk kaldı). ${rel} saatine kadar gelinmezse serbest kalır.`);
      throw Error(`Bu masa ${hhmm(t.reservation.time)} randevusu için 15 dk bekleme süresinde tutuluyor (${rel} saatinde serbest kalır).`);
    }
    const id = `S-${cid}-${tid}-${hhmm(s.demo_now).replace(':', '')}`;
    Object.assign(t, { status: 'occupied', reservation: null, session: { session_id: id, party: 1, check_in: s.demo_now } });
    return id;
  }
  function checkOut(s, cid, tid) {
    const t = table(s, cid, tid);
    if (t.status !== 'occupied') throw Error('Masada aktif oturum yok.');
    Object.assign(t, { status: 'free', session: null });
  }
  function extendSession(s, cid, tid) {
    const t = table(s, cid, tid);
    if (t.status !== 'occupied' || !t.session) throw Error('Masada uzatılacak aktif oturum yok.');
    t.session.check_in = s.demo_now;
    t.session.extended = (t.session.extended || 0) + 1;
    return { session_id: t.session.session_id, limit: AUTO_CLOSE, check_in: s.demo_now };
  }
  const ORDER = { 'Fiber': 2, 'Standart': 1, 'Kısıtlı': 0 };
  function match(s, q) {
    const out = [];
    for (const c of s.cafes) {
      if (q.district && c.district !== q.district) continue;
      if (q.neighborhood && c.neighborhood !== q.neighborhood) continue;
      if (q.noise && c.noise !== q.noise) continue;
      if (q.fiber && c.internet !== 'Fiber') continue;
      const st = stats(s, c.cafe_id);
      if (q.mode !== 'simdi' && st.stopped) continue;
      const ok = tablesOf(s, c.cafe_id).filter(t =>
        (q.mode === 'simdi' ? ['yesil', 'mavi'] : ['mavi']).includes(color(t)) &&
        (!q.socket || t.has_socket) &&
        (!q.area || t.is_indoor === (q.area === 'kapali')));
      if (!ok.length) continue;
      const k = t => (q.mode === 'simdi' && color(t) !== 'yesil' ? 'b' : 'a') + t.table_id;
      ok.sort((a, b) => k(a) < k(b) ? -1 : 1);
      out.push({ cafe: c, table: ok[0], others: ok.length - 1, st });
    }
    out.sort((a, b) => (ORDER[b.cafe.internet] || 0) - (ORDER[a.cafe.internet] || 0) ||
      b.cafe.internet_mbps_synthetic - a.cafe.internet_mbps_synthetic || a.st.occupancy - b.st.occupancy);
    return out;
  }
  function parse(text) {
    const n = text.replace(/İ/g, 'i').replace(/I/g, 'ı').toLocaleLowerCase('tr');
    const w = n.split(/[^a-zçğıöşü0-9:]+/).filter(Boolean);
    const has = (...p) => w.some(x => p.some(k => x.startsWith(k)));
    const q = { mode: 'randevu' };
    if (has('konyaaltı', 'konyaalti', 'akdeniz')) q.district = 'Konyaaltı';
    else if (has('muratpaşa', 'muratpasa')) q.district = 'Muratpaşa';
    else if (has('kepez')) q.district = 'Kepez';
    else if (has('döşemealtı', 'dosemealti', 'bilim')) q.district = 'Döşemealtı';
    const hoods = {
      lara: 'Lara', fener: 'Fener', şirinyalı: 'Şirinyalı', sirinyali: 'Şirinyalı',
      kaleiçi: 'Kaleiçi', kaleici: 'Kaleiçi', bahçeli: 'Bahçelievler', meltem: 'Meltem',
      liman: 'Liman', gürsu: 'Gürsu', gursu: 'Gürsu', kültür: 'Kültür', kultur: 'Kültür',
      pınarbaşı: 'Pınarbaşı', uncalı: 'Uncalı', uncali: 'Uncalı',
      dokuma: 'Dokuma', varsak: 'Varsak', gülveren: 'Gülveren',
      çıplaklı: 'Çıplaklı', yeniköy: 'Yeniköy', yenikoy: 'Yeniköy', altınkale: 'Altınkale'
    };
    if (q.district !== 'Kepez') {
      for (const [k, v] of Object.entries(hoods)) if (has(k)) { q.neighborhood = v; break; }
    } else if (has('dokuma')) q.neighborhood = 'Dokuma';
    else if (has('varsak')) q.neighborhood = 'Varsak';
    else if (has('gülveren')) q.neighborhood = 'Gülveren';
    if (has('sessiz', 'sakin', 'kütüphane', 'ders', 'odak', 'derin')) q.noise = 'Sessiz';
    else if (has('hafif', 'müzik', 'lofi', 'lo-fi', 'orta')) q.noise = 'Orta';
    if (has('priz', 'şarj', 'laptop', 'bilgisayar') && !/priz (gerekmiyor|şart değil|önemli değil)/.test(n)) q.socket = true;
    if (has('kapalı', 'içeri', 'içerde')) q.area = 'kapali';
    else if (has('teras', 'bahçede', 'avlu', 'balkon', 'veranda', 'dışarı', 'açıkta') || /açık (alan|hava)/.test(n)) q.area = 'acik';
    if (has('fiber') || /hızlı (internet|wifi|wi-fi)/.test(n)) q.fiber = true;
    if (has('şimdi', 'hemen', 'yoldayım')) q.mode = 'simdi';
    const h = n.match(/\b([01]?\d|2[0-3])[:.]([0-5]\d)\b/); if (h) q.time = h[1].padStart(2, '0') + ':' + h[2];
    return q;
  }
  return { setModel: m => (MODEL = m), cafe, table, tablesOf, color, stats, sweep, advance, reserve, checkIn, checkOut, extendSession, match, parse, remaining, elapsed, limit, ms, iso, hhmm };
})();
if (typeof module !== 'undefined') module.exports = Engine;
