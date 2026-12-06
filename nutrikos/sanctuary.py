"""Komponen tampilan Bento, kalender, dan jurnal pribadi NutriKos."""

import base64
import calendar
import random
from datetime import date, timedelta
from html import escape
from pathlib import Path
from urllib.parse import urlencode, urlsplit

import streamlit as st

from nutrikos import accounts
from nutrikos.balance import analisis_mingguan, evaluasi_4s5s_harian, komponen_entri, peta_katalog, rentang_mingguan, tag_pola_entri
from nutrikos.core import evaluasi_kalori, total_asupan
from nutrikos.mascot import tampilkan_maskot_ceplok

COLORS = {"sehat": "#2A9D8F", "seimbang": "#E9C46A", "kurang": "#E76F51", "kosong": "#DCE2E0"}
LABELS = {"sehat": "Sehat", "seimbang": "Terlalu manis / kurang seimbang",
          "kurang": "Kurang sehat", "kosong": "Kosong"}
MONTHS = ("", "Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus",
          "September", "Oktober", "November", "Desember")

JOURNAL_GUIDE_VERSION = 4


def toggle_nutrition_guide(slug):
    """Membuka atau menutup kartu panduan gizi secara inline tanpa popover."""
    opened = set(st.session_state.get("open_guide_keys", []))
    opened.symmetric_difference_update({slug})
    st.session_state["open_guide_keys"] = sorted(opened)


def nutrition_guide(data, catalog, day, total, evaluation):
    """Ringkasan tampilan dari hasil core dan balance, tanpa rumus gizi baru."""
    target = data["profil"].get("target_harian")
    current = total["kalori_kkal"]
    if target:
        calorie_summary = f"{current:,.0f} / {target['target_kalori']:,.0f} kkal"
        calorie_badge = str(evaluasi_kalori(current, target["target_kalori"])["status"])
        weekly = analisis_mingguan(data["riwayat_log"], day, target, catalog)
        weekly_summary = f"Skor {weekly['skor_mingguan']:.0f}/100 · {weekly['hari_aktif']} hari tercatat"
        weekly_badge = weekly["fokus_besok"]
    else:
        calorie_summary = f"{current:,.0f} / — kkal"
        calorie_badge = "Lengkapi profil untuk melihat target"
        days = sum(bool(data["riwayat_log"].get(d)) for d in rentang_mingguan(day))
        weekly_summary = f"Skor —/100 · {days} hari tercatat"
        weekly_badge = "Lengkapi profil untuk melihat evaluasi"
    if not data["riwayat_log"].get(day):
        calorie_badge = "Belum ada catatan hari ini"
    pillars = evaluation["jumlah_terpenuhi"]
    cards = (
        ("calories", "Target Kalori Harian", calorie_summary,
         "Kebutuhan energi harian diperkirakan dari BMR dengan rumus Mifflin–St Jeor. "
         "Faktor aktivitas digunakan untuk menghitung TDEE, kemudian disesuaikan dengan target pada profil.",
         calorie_badge),
        ("pillars", "Pantauan 4 Sehat 5 Sempurna",
         f"{pillars}/5 pilar · {evaluation['total_serat_gram']:.1f} g serat",
         "Pantau lima pilar: Makanan Pokok, Lauk Pauk, Sayur-mayur, Buah-buahan, dan Susu. "
         f"Model aplikasi memakai acuan serat {evaluation['target_serat_gram']:g} g/hari untuk melengkapi pantauan variasi menu.",
         "5/5 pilar tercatat" if pillars == 5 else f"{pillars}/5 pilar tercatat hari ini"),
        ("weekly", "Evaluasi Mingguan", weekly_summary,
         "Catatan tujuh hari terakhir sampai tanggal aktif membantu melihat variasi menu, "
         "kelengkapan pilar, dan serat. Hasilnya digunakan untuk menentukan fokus menu penyeimbang berikutnya.",
         weekly_badge),
    )
    opened = st.session_state.setdefault("open_guide_keys", [])
    with st.container(key="nutrition_guide", gap="small"):
        st.html('<div class="nutrition-guide-heading">RINGKASAN &amp; PANDUAN GIZI</div>')
        for col, (slug, title, summary, description, badge_text) in zip(st.columns(3), cards):
            is_open = slug in opened
            btn_label = "Tutup panduan ▲" if is_open else "Lihat panduan ˅"
            with col.container(key=f"guide_card_{slug}", gap="small"):
                st.html(f'<div class="guide-summary"><strong>{escape(title)}</strong><span>{escape(summary)}</span></div>')
                st.button(btn_label, key=f"guide_toggle_{slug}", width="stretch",
                          on_click=toggle_nutrition_guide, args=(slug,))
                if is_open:
                    st.html(
                        f'<div class="nutrition-guide-inline">'
                        f'<div class="nutrition-guide-body">{escape(description)}'
                        f'<div class="nutrition-guide-badge">{escape(badge_text)}</div></div></div>'
                    )

def day_status(entries, target, catalog):
    """Indikator edukatif: merah didahulukan, lalu kuning, lalu toska."""
    if not entries:
        return "kosong"
    if not target:
        return "seimbang"
    ratio = total_asupan(entries)["kalori_kkal"] / target["target_kalori"]
    evaluation = evaluasi_4s5s_harian(entries, catalog)
    count = evaluation["jumlah_terpenuhi"]
    if ratio < .70 or ratio > 1.15 or count <= 2:
        return "kurang"
    catalog_map = peta_katalog(catalog)
    risky = {"minuman_manis", "gorengan_lemak", "olahan_instan"}
    portions = sum(float(item.get("porsi", 1)) for item in entries)
    tagged = sum(float(item.get("porsi", 1)) for item in entries
                 if risky.intersection(tag_pola_entri(item, catalog_map)))
    if tagged > portions / 2 or (ratio >= .8 and evaluation["persen_serat"] < 100):
        return "seimbang"
    return "sehat" if count >= 4 and .8 <= ratio <= 1.15 else "seimbang"


_CALENDAR = st.components.v2.component(
    "nutrikos_health_calendar",
    html='<div class="calendar" role="group" aria-label="Kalender kesehatan"></div>',
    css="""
    .calendar {display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:6px;font-family:system-ui;color:#264653;}
    .weekday {text-align:center;font-size:11px;padding:8px 0;color:#64748B;}
    button {border:2px solid transparent;border-radius:10px;min-height:36px;width:100%;cursor:pointer;font-size:12px;color:#264653;font-weight:650;transition:transform 0.2s cubic-bezier(0.22,1,0.36,1),box-shadow 0.2s ease,background-color 0.2s ease,border-color 0.2s ease;}
    button:hover {transform:translateY(-2px);filter:brightness(.97);box-shadow:0 4px 10px rgba(38,70,83,.12);}
    button:active {transform:translateY(1px) scale(0.97);}
    button[aria-pressed="true"] {border-color:#264653;box-shadow:0 0 0 2px #FCFBF7 inset;}
    button:focus-visible {outline:3px solid #264653;outline-offset:1px;}
    @media(prefers-reduced-motion:reduce) {button {transition:none;}}
    """,
    js="""export default function({data,parentElement,setTriggerValue}) {
      const root=parentElement.querySelector('.calendar'); root.replaceChildren();
      for(const text of ['Sen','Sel','Rab','Kam','Jum','Sab','Min']) {
        const h=document.createElement('div');h.className='weekday';h.textContent=text;root.append(h);
      }
      for(const day of data.days) {
        if(!day.date) {root.append(document.createElement('span'));continue;}
        const b=document.createElement('button');b.type='button';b.textContent=day.number;
        b.style.background=day.color;b.style.color=day.status==='kosong'?'#64748B':'#173B3B';
        b.setAttribute('aria-label',day.date+' · '+day.label);
        b.setAttribute('aria-pressed',String(day.date===data.selected));
        b.title=day.date+' · '+day.label;b.onclick=()=>setTriggerValue('selected',day.date);root.append(b);
      }
    }""",
)


def select_calendar_day():
    selected = st.session_state.get("health_calendar", {}).get("selected")
    if selected:
        st.session_state["active_date"] = date.fromisoformat(selected)


def render_calendar(data, catalog, selected):
    active = date.fromisoformat(selected)
    month = st.session_state.setdefault("calendar_month", active.replace(day=1))
    left, center, right = st.columns([1, 4, 1], gap="small")
    def shift(delta):
        total = month.year * 12 + month.month - 1 + delta
        year, mon = divmod(total, 12)
        if 1 <= year <= 9999:
            st.session_state["calendar_month"] = date(year, mon + 1, 1)
    left.button("‹", key="month_prev", help="Bulan sebelumnya", on_click=shift, args=(-1,))
    center.markdown(f"**{MONTHS[month.month]} {month.year}**", text_alignment="center")
    right.button("›", key="month_next", help="Bulan berikutnya", on_click=shift, args=(1,))
    days = []
    target = data["profil"].get("target_harian")
    for week in calendar.Calendar(firstweekday=0).monthdayscalendar(month.year, month.month):
        for number in week:
            if not number:
                days.append({"date": None})
                continue
            iso = date(month.year, month.month, number).isoformat()
            state = day_status(data["riwayat_log"].get(iso, []), target, catalog)
            days.append({"date": iso, "number": number, "status": state,
                         "color": COLORS[state], "label": LABELS[state]})
    _CALENDAR(data={"days": days, "selected": selected}, key="health_calendar",
              on_selected_change=select_calendar_day)
    st.html('<div class="legend">' + ''.join(
        f'<span><i style="background:{COLORS[k]}"></i>{v}</span>' for k, v in LABELS.items()) + '</div>')
    st.caption("Klik tanggal untuk memilih catatan. Indikator adalah ringkasan data, bukan diagnosis.")


def badge(root: Path, account: dict):
    avatar = f'<span class="avatar">{escape("".join(w[0] for w in account["name"].split()[:2]))}</span>'
    if account.get("avatar_path", account.get("avatar", "")):
        path = accounts.media_path(root, account, account.get("avatar_path", account.get("avatar", "")), "avatars")
        if path.is_file():
            encoded = base64.b64encode(path.read_bytes()).decode()
            avatar = f'<img class="avatar" src="data:image/jpeg;base64,{encoded}" alt="Foto profil" />'
    st.html(f'<div class="account-badge">{avatar}<span>{escape(account["name"])}</span></div>')


def profile_photo_form(root, account):
    st.subheader("Foto Profil Akun")
    with st.container(key="profile_avatar_preview"):
        badge(root, account)
    with st.form("profile_avatar_form", clear_on_submit=True):
        upload = st.file_uploader("Unggah atau ganti foto profil", type=["png", "jpg", "jpeg", "webp"],
                                  max_upload_size=8, key="profile_avatar_upload")
        save = st.form_submit_button("Simpan Foto Profil")
        remove = st.form_submit_button("??? Hapus Foto Profil", disabled=not account.get("avatar_path", account.get("avatar")))
    if save or remove:
        try:
            if save and upload is None:
                raise ValueError("Pilih foto profil terlebih dahulu.")
            updated = (accounts.remove_profile_avatar(root, account["username"]) if remove else
                       accounts.save_profile_avatar(root, account["username"], upload.getvalue(), upload.name))
        except (ValueError, OSError) as exc:
            st.error(str(exc))
        else:
            st.session_state["account"] = updated
            st.rerun()


def maps_url(location):
    parsed = urlsplit(location)
    host = (parsed.hostname or "").lower()
    if parsed.scheme in {"https", "http"} and not parsed.username and (
        host in {"maps.app.goo.gl", "maps.google.com", "maps.google.co.id"}
        or (host in {"google.com", "www.google.com", "google.co.id", "www.google.co.id"}
            and (parsed.path == "/maps" or parsed.path.startswith("/maps/")))
        or (host == "goo.gl" and parsed.path.startswith("/maps/"))
    ):
        return location
    return "https://www.google.com/maps/search/?" + urlencode({"api": 1, "query": location})


def location_card(item, root, account):
    st.html('<div class="eyebrow">04 · Jejak kuliner</div><div class="card-title">Lokasi tempat makan</div>')
    st.html('''<div class="cozy-map"><span>Peta Kuliner</span>
      <svg viewBox="0 0 360 140" role="img" aria-label="Ilustrasi peta kuliner, bukan peta lokasi sebenarnya">
      <rect width="360" height="140" fill="#EAE6DA"/>
      <path d="M0 30 Q100 90 180 25 T360 60 V0 H0Z" fill="#DCE7DC"/>
      <path d="M280 0 Q220 60 300 140" fill="none" stroke="#2A9D8F" stroke-width="26" opacity=".4"/>
      <path d="M0 90L360 50M90 0L130 140M180 0L210 140" stroke="#FCFBF7" stroke-width="13"/>
      <g fill="#8AB17D"><circle cx="35" cy="30" r="13"/><circle cx="320" cy="105" r="15"/><circle cx="60" cy="120" r="10"/></g>
      <g fill="#E9C46A"><rect x="140" y="22" width="25" height="20" rx="4"/><rect x="145" y="105" width="32" height="22" rx="4"/></g>
      <path d="M180 97S158 73 158 59a22 22 0 1 1 44 0c0 14-22 38-22 38" fill="#E76F51"/>
      <circle cx="180" cy="59" r="8" fill="#FCFBF7"/></svg></div>''')
    location = (item or {}).get("location", "")
    if location:
        url = maps_url(location)
        st.html(f'<div class="meal-location">📍 {escape(location)}</div>'
                f'<a class="maps-link" href="{escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">🗺️ Lihat di Google Maps</a>')
    else:
        st.caption("Di mana kamu menikmati menu ini? Tambahkan tempat untuk melengkapi ceritamu.")
    if not item:
        st.caption("Simpan foto cerita makan terlebih dahulu untuk menautkan lokasi.")
        return
    photo_id = item["id"]
    edit_key = f"location_edit_{photo_id}"
    if st.button("✏️ Ubah Lokasi" if location else "+ Tambah Lokasi Tempat Makan", key=f"location_open_{photo_id}"):
        st.session_state[edit_key] = True
    if st.session_state.get(edit_key):
        with st.form(f"location_form_{photo_id}"):
            value = st.text_input("Nama tempat, alamat, atau link Google Maps", value=location,
                                  max_chars=300, key=f"location_value_{photo_id}")
            save = st.form_submit_button("Simpan Lokasi")
        if save:
            try:
                accounts.update_photo_location(root, account, photo_id, value)
            except (ValueError, OSError) as exc:
                st.error(str(exc))
            else:
                st.session_state[edit_key] = False
                st.rerun()


def journey_statistics(data, catalog):
    """Ringkasan snapshot; level hanya berdasarkan hari mencatat, bukan berat/kalori."""
    logs = {day: entries for day, entries in data["riwayat_log"].items() if entries}
    days = sorted(date.fromisoformat(day) for day in logs)
    best = streak = 0
    previous = None
    for day in days:
        streak = streak + 1 if previous and (day - previous).days == 1 else 1
        best = max(best, streak)
        previous = day
    favorites, history = {}, []
    mapping = peta_katalog(catalog)
    for day, entries in sorted(logs.items(), reverse=True):
        for entry in entries:
            name, portions = entry["nama_makanan"], entry["porsi"]
            favorite = favorites.setdefault(name, {"count": 0, "portions": 0, "calories": 0})
            favorite["count"] += 1
            favorite["portions"] += portions
            favorite["calories"] += entry["kalori_kkal"]
            history.append({"Tanggal": day, "Nama Makanan": name,
                            "Komponen 4S5S": ", ".join(sorted(komponen_entri(entry, mapping))) or "—",
                            "Kalori": round(entry["kalori_kkal"], 1)})
    count = len(days)
    return {"days": count, "portions": sum(v["portions"] for v in favorites.values()),
            "calories": sum(total_asupan(e)["kalori_kkal"] for e in logs.values()) / count if count else 0,
            "pillars": sum(evaluasi_4s5s_harian(e, catalog)["jumlah_terpenuhi"] for e in logs.values()) / count if count else 0,
            "streak": best, "favorites": sorted(favorites.items(), key=lambda pair: (-pair[1]["count"], pair[0]))[:5],
            "history": history, "level": 1 + sum(count >= threshold for threshold in (7, 30, 90))}


def profile_statistics(root, account, data, catalog):
    stats = journey_statistics(data, catalog)
    st.subheader("Kartu Warga Kos & Statistik Perjalanan Gizi")
    titles = ["Pendatang Kos", "Peracik Menu Hemat", "Penjelajah Ragam Menu", "Pencerita Kuliner Kos"]
    with st.container(key="journey_banner"):
        badge(root, account)
        st.html(f'<strong>Lv. {stats["level"]} · {titles[stats["level"] - 1]}</strong>')
        st.caption("Level tumbuh dari hari mencatat: 1–6, 7–29, 30–89, lalu 90+ hari. Bukan penilaian kesehatan.")
        st.caption("Target gizi aktif mengikuti profil yang tersimpan di kalkulator di atas.")
    metrics = [("📅 Total Hari Tercatat", f'{stats["days"]} hari'),
               ("🍽️ Total Menu Dimakan", f'{stats["portions"]:g} porsi'),
               ("🔥 Rata-rata Kalori Harian", f'{stats["calories"]:,.0f} kkal/hari'),
               ("🥗 Rata-rata 4S5S", f'{stats["pillars"]:.1f} / 5 pilar'),
               ("⚡ Streak Catat Terbaik", f'{stats["streak"]} hari'),
               ("📸 Momen Foto Kuliner", f'{len(accounts.journal(root, account))} foto')]
    for start in (0, 3):
        for col, (label, value) in zip(st.columns(3), metrics[start:start+3]):
            with col.container(border=True):
                st.metric(label, value)
    st.caption("Rata-rata dihitung dari hari yang memiliki catatan. Frekuensi favorit = jumlah entri; kalori/porsi = rata-rata tertimbang porsi tercatat.")
    st.markdown("**Top 5 Makanan Paling Sering Dimakan**")
    if stats["favorites"]:
        st.dataframe([{"Makanan": name, "Frekuensi": f'{values["count"]}x',
                       "Kalori per porsi": round(values["calories"] / values["portions"], 1)}
                      for name, values in stats["favorites"]], hide_index=True, width="stretch")
    else:
        st.caption("Catatan makanan pertamamu akan muncul di sini.")
    with st.expander("Riwayat Makanan yang Pernah Dimakan"):
        if stats["history"]:
            st.dataframe(stats["history"], hide_index=True, width="stretch")
        else:
            st.caption("Belum ada riwayat makanan.")


def photo_card(root: Path, account: dict, item: dict):
    path = accounts.media_path(root, account, item["path"])
    if path.is_file():
        encoded = base64.b64encode(path.read_bytes()).decode()
        st.html(f'<img class="journal-photo" src="data:image/jpeg;base64,{encoded}" alt="{escape(item["nama_makanan"], quote=True)}" />')
    else:
        st.caption("Berkas foto tidak ditemukan; cerita tetap tersimpan.")
    st.html(f'<div class="journal-caption"><strong>{escape(item["nama_makanan"])}</strong><br>{escape(item["caption"])}</div>')
    st.caption(item["tanggal"])


def photo_form(root, account, data, day):
    with st.expander("Jurnal Foto & Cerita Makan", expanded=False):
        st.caption("Opsional · JPG, PNG, WebP · maksimal 8 MB. Foto langsung disimpan untuk akun ini.")
        with st.form("meal_journal", clear_on_submit=True):
            upload = st.file_uploader("Foto makanan", type=["jpg", "jpeg", "png", "webp"], key="meal_upload", max_upload_size=8)
            names = list(dict.fromkeys(e["nama_makanan"] for e in data["riwayat_log"].get(day, [])))
            food = st.selectbox("Nama makanan terkait", names, index=None, accept_new_options=True,
                                placeholder="Pilih atau ketik nama makanan", key="photo_food")
            caption = st.text_area("Caption", max_chars=1000,
                                   placeholder="Makanan ini enak banget, rasanya manis aku sukaa!!")
            location = st.text_input("Lokasi / Nama Tempat Makan", max_chars=300,
                                     placeholder="Kantin Fasilkom UI, Depok", key="photo_location")
            submit = st.form_submit_button("Simpan momen makan", type="primary")
        if submit:
            try:
                if upload is None or not food:
                    raise ValueError("Pilih foto dan isi nama makanan terlebih dahulu.")
                accounts.add_photo(root, account, upload.getvalue(), caption, food, day, location)
            except (ValueError, OSError) as exc:
                st.error(str(exc))
            else:
                st.success("Momen makan tersimpan di jurnal pribadimu.")


def gallery(root, account):
    st.subheader("Galeri cerita makan")
    items = accounts.journal(root, account)
    if not items:
        st.caption("Belum ada foto. Simpan momen pertamamu melalui Catatan Makanan.")
    for start in range(0, len(items), 3):
        for col, item in zip(st.columns(3), list(reversed(items))[start:start + 3]):
            with col.container(border=True):
                photo_card(root, account, item)


def month_consistency(data, catalog, month):
    """Streak hingga catatan terakhir bulan tampil, serta jumlah tanggal hijau."""
    recorded = sorted(date.fromisoformat(d) for d, entries in data["riwayat_log"].items()
                      if entries and d.startswith(month.strftime("%Y-%m")))
    streak = 0
    if recorded:
        cursor = recorded[-1]
        recorded_set = set(recorded)
        while cursor in recorded_set:
            streak += 1
            cursor -= timedelta(days=1)
    target = data["profil"].get("target_harian")
    healthy = sum(day_status(data["riwayat_log"][d.isoformat()], target, catalog) == "sehat"
                  for d in recorded)
    return streak, healthy


def calendar_preview(data, catalog, day, total, evaluation, navigate):
    entries = data["riwayat_log"].get(day, [])
    with st.container(key="calendar_preview", gap="small"):
        st.html('<div class="mini-title">Intip Catatan Tanggal Terpilih</div>')
        st.caption(day)
        st.html(f'<div class="preview-totals">{total["kalori_kkal"]:,.0f} kkal'
                f'<span>{evaluation["jumlah_terpenuhi"]}/5 pilar</span></div>')
        if entries:
            names = list(dict.fromkeys(item["nama_makanan"] for item in entries))
            st.html('<ul class="preview-menu">' + ''.join(f'<li>{escape(name)}</li>' for name in names[:3]) + '</ul>')
            if len(names) > 3:
                st.caption(f"+{len(names) - 3} menu lainnya")
        else:
            st.caption("Belum ada makanan tercatat pada tanggal ini.")
            st.button("+ Catat di Tanggal Ini", key="preview_add_meal", width="stretch",
                      on_click=navigate, args=("Catatan Makanan",))
    month = st.session_state["calendar_month"]
    streak, healthy = month_consistency(data, catalog, month)
    left, right = st.columns(2, gap="small")
    left.html(f'<div class="consistency-box"><span>🔥 Streak Catat</span><strong>{streak} hari</strong></div>')
    right.html(f'<div class="consistency-box"><span>🌿 Hari Sehat</span><strong>{healthy} hari</strong></div>')
    st.caption("Streak dihitung hingga catatan terakhir pada bulan yang tampil.")


def update_hydration(day, reset=False):
    counts = st.session_state.setdefault("hydration_by_date", {})
    counts[day] = 0 if reset else min(8, counts.get(day, 0) + 1)
    # Bersihkan pesan interaksi agar apresiasi hidrasi langsung terlihat.
    st.session_state.setdefault("ceplok_messages", {}).pop(day, None)


def ceplok_quick_message(day, catalog, missing, menu=False):
    if menu and catalog:
        candidates = [item for item in catalog if set(komponen_entri(item)).intersection(missing)]
        chosen = random.choice(candidates or catalog)
        text = f"Ide menu kos: {chosen['nama_makanan']}. "
        text += "Menu ini membantu melengkapi pilar yang belum tercatat." if candidates else "Yuk, variasikan menu harianmu!"
    else:
        text = random.choice([
            "Pelan-pelan saja, satu kebiasaan baik hari ini tetap berarti. Semangat, anak kos!",
            "Sempatkan istirahat di sela tugas, dan nikmati waktu makanmu ya!",
            "Menu sederhana juga bisa beragam: coba tambahkan sayur atau buah yang kamu suka.",
            "Si Ceplok menemanimu! Catat menu saat sempat, tanpa harus sempurna setiap hari.",
        ])
    st.session_state.setdefault("ceplok_messages", {})[day] = text


def home_mascot_info(info, day):
    result = dict(info)
    glasses = st.session_state.get("hydration_by_date", {}).get(day, 0)
    message = st.session_state.get("ceplok_messages", {}).get(day)
    if message or glasses >= 8:
        result.update(state="happy", label_status="Si Ceplok Menyemangati")
        result["pesan_utama"] = message or "Hebat, kamu sudah mencatat 8 gelas air hari ini! Terima kasih sudah merawat diri."
        result["daftar_tips"] = [result["pesan_utama"]]
    return result


def assistant_widgets(data, catalog, day, total, evaluation):
    glasses = st.session_state.get("hydration_by_date", {}).get(day, 0)
    hydration_pct = min(100.0, glasses / 8 * 100.0)
    with st.container(key="hydration_widget", gap="small"):
        st.html(
            f'<div class="hydration-head">'
            f'<div class="mini-title" style="margin-bottom:0">💧 Minum Air: {glasses}/8 Gelas</div>'
            f'<span class="hydration-pct">{hydration_pct:.0f}%</span>'
            f'</div>'
            f'<div class="hydration-track" role="progressbar" aria-label="Progres hidrasi harian" '
            f'aria-valuenow="{hydration_pct:.0f}" aria-valuemin="0" aria-valuemax="100">'
            f'<div class="hydration-fill" style="width:{hydration_pct:.1f}%"></div></div>'
        )
        plus, reset = st.columns([2, 1], gap="small")
        plus.button("+1 Gelas", key="hydration_add", width="stretch", disabled=glasses >= 8,
                    on_click=update_hydration, args=(day,))
        reset.button("Reset", key="hydration_reset", width="stretch",
                     on_click=update_hydration, args=(day, True))
    menu, greet = st.columns(2, gap="small")
    menu.button("🎲 Ide Menu Kos", key="ceplok_menu", width="stretch",
                on_click=ceplok_quick_message, args=(day, catalog, evaluation["belum_terpenuhi"], True))
    greet.button("💬 Sapa Si Ceplok", key="ceplok_greet", width="stretch",
                 on_click=ceplok_quick_message, args=(day, catalog, evaluation["belum_terpenuhi"]))
    target = data["profil"].get("target_harian")
    calorie_ok = bool(target and evaluasi_kalori(total["kalori_kkal"], target["target_kalori"])["warna"] == "success")
    with st.container(key="nutrition_missions", gap=None):
        st.html('<div class="mini-title">Misi Gizi Hari Ini</div>' + ''.join(
            f'<div class="mission-row"><span class="{"mission-done" if done else "mission-pending"}">'
            f'{"✓" if done else "○"}</span>{label}</div>'
            for done, label in (
                (calorie_ok, "Kalori dalam rentang target harian"),
                (evaluation["jumlah_terpenuhi"] == 5, "Lengkap 5 pilar 4 Sehat 5 Sempurna"),
                (evaluation["total_serat_gram"] >= evaluation["target_serat_gram"], "Serat harian ≥ 25 g"),
            )))


def select_journal_photo(photo_id):
    # Callback tombol memicu rerun Streamlit otomatis setelah mengganti pilihan.
    st.session_state["selected_journal_photo_id"] = photo_id


def swap_gallery(root, account):
    items = accounts.journal(root, account)
    if not items:
        st.session_state.pop("selected_journal_photo_id", None)
        st.html(
            '<div class="gallery-strip-header">'
            '<span class="gallery-strip-hint">Jurnal foto makan</span>'
            '<span class="gallery-count-badge">0 momen</span>'
            '</div>'
            '<div class="photo-empty"><span>📷</span><strong>Satu foto, satu cerita.</strong>'
            '<p>Abadikan menu favorit dan momen kecil di meja makanmu.</p></div>'
        )
        return
    by_id = {item["id"]: item for item in items}
    selected = st.session_state.get("selected_journal_photo_id")
    if selected not in by_id:
        selected = items[-1]["id"]
        st.session_state["selected_journal_photo_id"] = selected
    with st.container(key=f"featured_photo_{selected}", gap=None):
        photo_card(root, account, by_id[selected])
    others = [item for item in reversed(items) if item["id"] != selected]
    hint_text = "Klik foto kecil untuk bertukar cerita." if others else "Tambah momen lagi untuk mengisi deretan galeri."
    st.html(
        f'<div class="gallery-strip-header">'
        f'<span class="gallery-strip-hint">{hint_text}</span>'
        f'<span class="gallery-count-badge">📸 {len(items)} momen</span>'
        f'</div>'
    )
    with st.container(key="journal_thumbnails", horizontal=True, horizontal_alignment="left", gap="small", wrap=False):
        for item in others:
            path = accounts.media_path(root, account, item["path"])
            label = "??"
            if path.is_file():
                encoded = base64.b64encode(path.read_bytes()).decode("ascii")
                label = f"![Tampilkan foto makanan](data:image/jpeg;base64,{encoded})"
            st.button(label, key=f"photo_thumb_{item['id']}", width=68,
                      help=f"{item['nama_makanan']} ? {item['tanggal']}",
                      on_click=select_journal_photo, args=(item["id"],))
    return by_id[selected]



def home(data, catalog, day, info, transition, sequence, root, account, navigate):
    evaluation = evaluasi_4s5s_harian(data["riwayat_log"].get(day, []), catalog)
    total = total_asupan(data["riwayat_log"].get(day, []))
    columns = st.columns(3, gap="medium")
    with columns[0].container(key="bento_calendar"):
        st.html('<div class="eyebrow">01 · Catatan harian</div><div class="card-title">Kalender kesehatan</div>')
        render_calendar(data, catalog, day)
    with columns[0].container(key="bento_calendar_preview"):
        calendar_preview(data, catalog, day, total, evaluation, navigate)
    with columns[1].container(key="bento_assistant"):
        st.html('<div class="eyebrow">02 · Teman dapurmu</div><div class="card-title">Si Ceplok & progres harian</div>')
        tampilkan_maskot_ceplok(home_mascot_info(info, day), mode="hero", transisi=transition, urutan_transisi=sequence)
        target = data["profil"].get("target_harian", {}).get("target_kalori", 0)
        for label, current, maximum, color, unit in (
            ("Kalori", total["kalori_kkal"], target, "#F4A261", "kkal"),
            ("Serat", evaluation["total_serat_gram"], evaluation["target_serat_gram"], "#8AB17D", "g"),
            ("Kelengkapan 4S5S", evaluation["jumlah_terpenuhi"], 5, "#2A9D8F", "komponen"),
        ):
            percent = min(100, current / maximum * 100) if maximum else 0
            st.html(f'<div class="progress-label"><span>{label}</span><span>{current:,.0f} / {maximum:,.0f} {unit}</span></div>'
                    f'<div class="progress-track" role="progressbar" aria-label="{label}" aria-valuenow="{percent:.0f}" aria-valuemin="0" aria-valuemax="100">'
                    f'<div class="progress-fill" style="width:{percent}%;background:{color}"></div></div>')
        if not target:
            st.caption("Lengkapi profil untuk menampilkan target harian.")
        assistant_widgets(data, catalog, day, total, evaluation)
    with columns[2].container(key="bento_journal"):
        st.html('<div class="eyebrow">03 · Cerita di meja makan</div><div class="card-title">Jurnal momen makan terbaru</div>')
        selected_photo = swap_gallery(root, account)
        st.button("+ Simpan cerita makan", key="journal_cta", on_click=navigate, args=("Catatan Makanan",), width="stretch")
    with columns[2].container(key="bento_location"):
        location_card(selected_photo, root, account)
    nutrition_guide(data, catalog, day, total, evaluation)
    folders = [("Profil", "Profil & Target Gizi", "Kenali kebutuhan harianmu."),
               ("Catatan Makanan", "Catatan Makanan", "Menu, porsi, dan cerita makan."),
               ("Penyeimbang Mingguan & 4S5S", "Penyeimbang 4S5S", "Lihat keragaman menu mingguan."),
               ("Analisis & Riwayat", "Analisis & Riwayat", "Grafik, galeri, dan perjalananmu.")]
    for number, (col, (target_page, title, description)) in enumerate(zip(st.columns(4), folders), 1):
        with col.container(key=f"kartu_folder_{number}", height="stretch"):
            st.html(f'<div class="folder-number">FOLDER 0{number}</div><div class="folder-title">{title}</div><p class="muted">{description}</p>')
            st.button("Buka folder →", key=f"btn_buka_folder_{number}", on_click=navigate, args=(target_page,), width="stretch")
