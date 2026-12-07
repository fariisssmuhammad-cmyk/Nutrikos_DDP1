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
from importlib import import_module, reload

_mascot = import_module("nutrikos.mascot")
if getattr(_mascot, "CONTEXT_MOOD_VERSION", None) != 2:
    _mascot = reload(_mascot)
tampilkan_maskot_ceplok = _mascot.tampilkan_maskot_ceplok
contextual_mascot_info = _mascot.contextual_mascot_info

COLORS = {"sehat": "#2A9D8F", "seimbang": "#E9C46A", "kurang": "#E76F51", "kosong": "#DCE2E0"}
LABELS = {"sehat": "Sehat", "seimbang": "Terlalu manis / kurang seimbang",
          "kurang": "Kurang sehat", "kosong": "Kosong"}
MONTHS = ("", "Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus",
          "September", "Oktober", "November", "Desember")

JOURNAL_GUIDE_VERSION = 10

FOLDER_SPECS = {
    "Profil": {
        "number": 1,
        "slug": "profil",
        "stage": "folder01",
        "code": "FOLDER 01",
        "title": "Profil & Target Gizi",
        "tab_label": "FOLDER 01 · Profil & Target Gizi",
        "description": "Kenali kebutuhan harianmu.",
        "color": "#2A9D8F",
    },
    "Catatan Makanan": {
        "number": 2,
        "slug": "catatan",
        "stage": "folder02",
        "code": "FOLDER 02",
        "title": "Catatan Makanan",
        "tab_label": "FOLDER 02 · Catatan Makanan",
        "description": "Menu, porsi, dan cerita makan.",
        "color": "#E76F51",
    },
    "Penyeimbang Gizi": {
        "number": 3,
        "slug": "mingguan",
        "stage": "folder03",
        "code": "FOLDER 03",
        "title": "Penyeimbang Gizi",
        "tab_label": "FOLDER 03 · Penyeimbang Gizi",
        "description": "Lihat keragaman menu mingguan.",
        "color": "#8AB17D",
    },
    "Analisis & Riwayat": {
        "number": 4,
        "slug": "analisis",
        "stage": "folder04",
        "code": "FOLDER 04",
        "title": "Analisis & Riwayat",
        "tab_label": "FOLDER 04 · Analisis & Riwayat",
        "description": "Grafik, galeri, dan perjalananmu.",
        "color": "#F4A261",
    },
}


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
        ("pillars", "Pantauan Isi Piringku",
         f"{pillars}/4 komponen · {evaluation['total_serat_gram']:.1f} g serat",
         "Pedoman Gizi Seimbang Kemenkes membagi Isi Piringku menjadi empat komponen: Makanan Pokok, Lauk-Pauk, Sayuran, dan Buah-buahan. Susu termasuk Lauk-Pauk sebagai sumber protein. "
         f"Model aplikasi memakai acuan serat {evaluation['target_serat_gram']:g} g/hari untuk melengkapi pantauan variasi menu.",
         "4/4 komponen tercatat" if pillars == 4 else f"{pillars}/4 komponen tercatat hari ini"),
        ("weekly", "Evaluasi Mingguan", weekly_summary,
         "Catatan tujuh hari terakhir sampai tanggal aktif membantu melihat variasi menu, "
         "kelengkapan komponen, dan serat. Hasilnya digunakan untuk menentukan fokus menu penyeimbang berikutnya.",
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


def render_calendar(data, catalog, selected, catatan_gabungan=None):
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
    if catatan_gabungan is None:
        from nutrikos.meal_builder_integration import gabungkan
        catatan_gabungan = gabungkan(data["riwayat_log"], catalog, [])
    warna = {"tercatat": "#A8C5D5", "kosong": "#DCE2E0"}
    label = {"tercatat": "Ada catatan", "kosong": "Belum tercatat"}
    for week in calendar.Calendar(firstweekday=0).monthdayscalendar(month.year, month.month):
        for number in week:
            if not number:
                days.append({"date": None})
                continue
            iso = date(month.year, month.month, number).isoformat()
            state = "tercatat" if iso in catatan_gabungan else "kosong"
            days.append({"date": iso, "number": number, "status": state,
                         "color": warna[state], "label": label[state]})
    _CALENDAR(data={"days": days, "selected": selected}, key="health_calendar",
              on_selected_change=select_calendar_day)
    st.html('<div class="legend">' + ''.join(
        f'<span><i style="background:{warna[k]}"></i>{v}</span>' for k, v in label.items()) + '</div>')
    st.caption("Warna menunjukkan ada atau belum adanya catatan, bukan kualitas makanan.")


def badge(root: Path, account: dict):
    avatar = f'<span class="avatar">{escape("".join(w[0] for w in account["name"].split()[:2]))}</span>'
    if account.get("avatar_path", account.get("avatar", "")):
        path = accounts.media_path(root, account, account.get("avatar_path", account.get("avatar", "")), "avatars")
        if path.is_file():
            encoded = base64.b64encode(path.read_bytes()).decode()
            avatar = f'<img class="avatar" src="data:image/jpeg;base64,{encoded}" alt="Foto profil" />'
    st.html(f'<div class="account-badge">{avatar}<span>{escape(account["name"])}</span></div>')


def profile_photo_form(root, account):
    with st.container(key="profile_identity_card"):
        st.subheader("Identitas & Foto Profil Akun")
        with st.container(key="profile_avatar_preview"):
            badge(root, account)
        with st.form("profile_avatar_form", clear_on_submit=True):
            upload = st.file_uploader("Unggah atau ganti foto profil", type=["png", "jpg", "jpeg", "webp"],
                                      max_upload_size=8, key="profile_avatar_upload")
            save = st.form_submit_button("💾 Simpan Foto Profil")
            remove = st.form_submit_button("🗑️ Hapus Foto Profil", disabled=not account.get("avatar_path", account.get("avatar")))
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
    cleaned = (location or "").strip()
    parsed = urlsplit(cleaned)
    host = (parsed.hostname or "").lower()
    if parsed.scheme in {"https", "http"} and not parsed.username and (
        host in {"maps.app.goo.gl", "maps.google.com", "maps.google.co.id"}
        or (host in {"google.com", "www.google.com", "google.co.id", "www.google.co.id"}
            and (parsed.path == "/maps" or parsed.path.startswith("/maps/")))
        or (host == "goo.gl" and parsed.path.startswith("/maps/"))
    ):
        return cleaned
    return "https://www.google.com/maps/search/?" + urlencode({"api": 1, "query": cleaned})


_COZY_MINIMAP_SVG = (
    '<svg width="100%" height="100%" viewBox="0 0 320 122" preserveAspectRatio="xMidYMid slice" '
    'xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Ilustrasi peta kuliner cozy">'
    '<rect width="320" height="122" fill="#E3E8DF"/>'
    '<rect x="8" y="8" width="96" height="44" rx="10" fill="#DCE3D6"/>'
    '<rect x="120" y="6" width="108" height="42" rx="10" fill="#DCE3D6"/>'
    '<rect x="12" y="68" width="90" height="46" rx="10" fill="#DCE3D6"/>'
    '<rect x="214" y="68" width="96" height="46" rx="10" fill="#DCE3D6"/>'
    '<path d="M246 -8 C226 30 272 62 238 130" fill="none" stroke="#D3E3E4" stroke-width="22" stroke-linecap="round"/>'
    '<path d="M-8 98 Q62 80 132 128" fill="none" stroke="#D3E3E4" stroke-width="13" stroke-linecap="round"/>'
    '<path d="M-6 59 Q110 53 326 61" fill="none" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round"/>'
    '<path d="M110 -6 L122 128" fill="none" stroke="#FFFFFF" stroke-width="9" stroke-linecap="round"/>'
    '<path d="M204 -6 L192 128" fill="none" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round"/>'
    '<path d="M28 59 Q96 56 160 63 T288 58" fill="none" stroke="#D4BE6A" stroke-width="3" stroke-dasharray="6 4" stroke-linecap="round"/>'
    '<circle cx="28" cy="59" r="3.5" fill="#D4BE6A"/>'
    '<circle cx="32" cy="26" r="8.5" fill="#A5B899"/>'
    '<circle cx="48" cy="33" r="6" fill="#9BB4B2"/>'
    '<circle cx="74" cy="92" r="7.5" fill="#A5B899"/>'
    '<circle cx="278" cy="26" r="9" fill="#9BB4B2"/>'
    '<circle cx="292" cy="35" r="6" fill="#A5B899"/>'
    '<circle cx="268" cy="92" r="8" fill="#A5B899"/>'
    '<circle cx="284" cy="98" r="5.5" fill="#9BB4B2"/>'
    '<ellipse cx="160" cy="79" rx="13" ry="5" fill="#264653" opacity="0.16"/>'
    '<circle cx="160" cy="79" r="6" fill="#BA6C56" opacity="0.22"/>'
    '<path d="M160 78 C155 70 144 58 144 47 A16 16 0 1 1 176 47 C176 58 165 70 160 78 Z" fill="#BA6C56" stroke="#FAF8F3" stroke-width="2"/>'
    '<circle cx="160" cy="47" r="5.8" fill="#FFFFFF"/>'
    '</svg>'
)


def _resolve_location_source(item, root, account):
    direct = (item or {}).get("location", "").strip()
    if direct:
        return item, direct
    for entry in reversed(accounts.journal(root, account)):
        candidate = entry.get("location", "").strip()
        if candidate:
            return entry, candidate
    return None, ""


def location_card(item, root, account, navigate=None):
    st.markdown(
        '<div class="eyebrow">04 · JEJAK KULINER —</div><div class="card-title">📍 Lokasi tempat makan</div>',
        unsafe_allow_html=True,
    )
    source_item, location = _resolve_location_source(item, root, account)
    pill_style = (
        "width:100%;box-sizing:border-box;border-radius:999px;border:1.5px solid #C8D6CF;"
        "background:#FAF8F3;color:#264653;font-weight:700;padding:9px 14px;display:flex;"
        "align-items:center;justify-content:center;gap:6px;text-decoration:none;"
    )
    if location:
        food_title = escape((source_item or {}).get("nama_makanan", "Cerita makan"))
        info_html = (
            f'<div class="cozy-minimap-title" style="font-weight:700;color:#264653;">📍 {escape(location)}</div>'
            f'<div class="cozy-minimap-sub" style="margin-top:4px;font-size:0.78rem;color:#52666A;">Tercatat pada momen: {food_title}</div>'
        )
        url = maps_url(location)
        cta_html = (
            f'<a class="cozy-maps-pill" style="{pill_style}" href="{escape(url, quote=True)}" '
            f'target="_blank" rel="noopener noreferrer">🗺️ Lihat di Google Maps</a>'
        )
    else:
        info_html = (
            '<div class="cozy-minimap-title" style="font-weight:700;color:#264653;">Belum ada lokasi tempat makan.</div>'
            '<div class="cozy-minimap-sub" style="margin-top:4px;font-size:0.78rem;color:#52666A;">'
            'Tambahkan nama warung, kantin, atau kafe saat menyimpan cerita makan.</div>'
        )
        cta_html = (
            f'<span class="cozy-maps-pill cozy-maps-pill-disabled" style="{pill_style}opacity:0.68;" '
            f'aria-disabled="true">🗺️ Lihat di Google Maps</span>'
        )
    card_html = (
        '<div class="cozy-minimap-card" style="border-radius:16px;border:1px solid #DFDCD2;overflow:hidden;background:#F8F6F0;margin:8px 0 12px;">'
        f'<div class="cozy-minimap-canvas" style="height:122px;position:relative;background:#E3E8DF;overflow:hidden;">{_COZY_MINIMAP_SVG}'
        '<span class="cozy-minimap-badge" style="position:absolute;top:10px;right:10px;background:#FAF8F3;border-radius:999px;'
        'padding:4px 10px;font-weight:700;font-size:0.75rem;color:#264653;box-shadow:0 2px 6px rgba(0,0,0,0.06);">🧭 Peta Kuliner</span></div>'
        f'<div class="cozy-minimap-info" style="padding:12px 14px;background:#F8F6F0;">{info_html}</div>'
        '</div>'
        f'{cta_html}'
    )
    st.markdown(card_html, unsafe_allow_html=True)
    if not item:
        if navigate is not None:
            st.button("+ Isi / Ubah Lokasi", key="location_open_empty", width="stretch",
                      on_click=navigate, args=("Catatan Makanan",))
        else:
            st.caption("Simpan foto cerita makan terlebih dahulu untuk menautkan lokasi.")
        return
    photo_id = item["id"]
    edit_key = f"location_edit_{photo_id}"
    current_item_loc = item.get("location", "").strip()
    if st.button("+ Isi / Ubah Lokasi", key=f"location_open_{photo_id}", width="stretch"):
        st.session_state[edit_key] = not st.session_state.get(edit_key, False)
    if st.session_state.get(edit_key):
        with st.form(f"location_form_{photo_id}"):
            value = st.text_input(
                f"Lokasi / Nama Tempat Makan ({item.get('nama_makanan', 'momen aktif')})",
                value=current_item_loc,
                placeholder="Contoh: Kantin Fasilkom UI, Depok",
                max_chars=300,
                key=f"location_value_{photo_id}",
            )
            save = st.form_submit_button("Simpan Lokasi", type="primary", width="stretch")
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
                            "Komponen Isi Piringku": ", ".join(sorted(komponen_entri(entry, mapping))) or "—",
                            "Kalori": round(entry["kalori_kkal"], 1)})
    count = len(days)
    return {"days": count, "portions": sum(v["portions"] for v in favorites.values()),
            "calories": sum(total_asupan(e)["kalori_kkal"] for e in logs.values()) / count if count else 0,
            "pillars": sum(evaluasi_4s5s_harian(e, catalog)["jumlah_terpenuhi"] for e in logs.values()) / count if count else 0,
            "streak": best, "favorites": sorted(favorites.items(), key=lambda pair: (-pair[1]["count"], pair[0]))[:5],
            "history": history, "level": 1 + sum(count >= threshold for threshold in (7, 30, 90))}


def profile_statistics(root, account, data, catalog):
    stats = journey_statistics(data, catalog)
    with st.container(key="profile_journey_card"):
        st.subheader("🎮 Kartu Warga Kos & Statistik Perjalanan Gizi")
        titles = ["Pendatang Kos", "Peracik Menu Hemat", "Penjelajah Ragam Menu", "Pencerita Kuliner Kos"]
        with st.container(key="journey_banner"):
            badge(root, account)
            st.html(f'<strong>Lv. {stats["level"]} · {titles[stats["level"] - 1]}</strong>')
            st.caption("Level tumbuh dari hari mencatat: 1–6, 7–29, 30–89, lalu 90+ hari. Bukan penilaian kesehatan.")
            st.caption("Tujuan model aktif: " + str(data["profil"].get("tujuan", "Belum diatur")))
        metrics = [("📅 Total Hari Tercatat", f'{stats["days"]} hari'),
                   ("🍽️ Total Menu Dimakan", f'{stats["portions"]:g} porsi'),
                   ("🔥 Rata-rata Kalori Harian", f'{stats["calories"]:,.0f} kkal/hari'),
                   ("🥗 Rata-rata Kelengkapan", f'{stats["pillars"]:.1f} / 4 komponen'),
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
    loc = item.get("location", "").strip()
    st.caption(f"{item['tanggal']} · 📍 {loc}" if loc else item["tanggal"])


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
            location = st.text_input("Lokasi / Nama Tempat Makan (opsional)", max_chars=300,
                                     placeholder="Contoh: Kantin Fasilkom UI, Depok", key="photo_location")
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


def calendar_preview(data, catalog, day, total, evaluation, navigate, catatan_gabungan=None):
    if catatan_gabungan is None:
        from nutrikos.meal_builder_integration import gabungkan
        catatan_gabungan = gabungkan(data["riwayat_log"], catalog, [])
    with st.container(key="calendar_preview", gap="small"):
        st.html('<div class="mini-title">Intip Catatan Tanggal Terpilih</div>')
        st.caption(day)
<<<<<<< HEAD
        st.html(f'<div class="preview-totals">{total["kalori_kkal"]:,.0f} kkal'
                f'<span>{evaluation["jumlah_terpenuhi"]}/4 komponen</span></div>')
        if entries:
            names = list(dict.fromkeys(item["nama_makanan"] for item in entries))
=======
        baris = catatan_gabungan.get(day, {})
        names = baris.get("nama", [])
        if names:
>>>>>>> 2f20af02cf332591fead6010a947208c42e33985
            st.html('<ul class="preview-menu">' + ''.join(f'<li>{escape(name)}</li>' for name in names[:3]) + '</ul>')
            if len(names) > 3:
                st.caption(f"+{len(names) - 3} makanan / minuman lainnya")
            st.caption("Menu lama dan Meal Builder")
        else:
            st.caption("Belum ada catatan pada tanggal ini.")
        st.button("Buka Catatan Makanan", key="preview_add_meal", width="stretch",
                  on_click=navigate, args=("Catatan Makanan",))


def update_hydration(day, reset=False):
    counts = st.session_state.setdefault("hydration_by_date", {})
    counts[day] = 0 if reset else min(8, counts.get(day, 0) + 1)
    # Bersihkan pesan interaksi agar apresiasi hidrasi langsung terlihat.
    st.session_state.setdefault("ceplok_messages", {}).pop(day, None)


def drink_with_ceplok(day):
    update_hydration(day)
    st.session_state.setdefault("ceplok_messages", {})[day] = "Ah, segar! Terima kasih sudah menemani Si Ceplok mengambil jeda minum."
    counts = st.session_state.setdefault("ceplok_poke_counts", {})
    counts[day] = counts.get(day, 0) + 1


def current_streak(data, day):
    cursor = date.fromisoformat(day)
    count = 0
    while data["riwayat_log"].get(cursor.isoformat()):
        count += 1
        cursor -= timedelta(days=1)
    return count


def ceplok_quick_message(day, catalog, missing, menu=False):
    if menu and catalog:
        candidates = [item for item in catalog if set(komponen_entri(item)).intersection(missing)]
        chosen = random.choice(candidates or catalog)
        text = f"Ide menu kos: {chosen['nama_makanan']}. "
        text += "Menu ini membantu melengkapi komponen yang belum tercatat." if candidates else "Yuk, variasikan menu harianmu!"
    else:
        text = random.choice([
            "Pelan-pelan saja, satu kebiasaan baik hari ini tetap berarti. Semangat, anak kos!",
            "Sempatkan istirahat di sela tugas, dan nikmati waktu makanmu ya!",
            "Menu sederhana juga bisa beragam: coba tambahkan sayur atau buah yang kamu suka.",
            "Si Ceplok menemanimu! Catat menu saat sempat, tanpa harus sempurna setiap hari.",
        ])
    st.session_state.setdefault("ceplok_messages", {})[day] = text
    counts = st.session_state.setdefault("ceplok_poke_counts", {})
    counts[day] = counts.get(day, 0) + 1


def home_mascot_info(info, day, meals=(), calories=0, target=None, pillars=0,
                     streak_days=0, current_hour=None, current_minute=None):
    result = dict(info)
    glasses = st.session_state.get("hydration_by_date", {}).get(day, 0)
    message = st.session_state.get("ceplok_messages", {}).get(day)
    result = contextual_mascot_info(result, meals, glasses, calories, target, pillars,
                                    streak_days, current_hour, current_minute)
    if message or (glasses >= 8 and result["state"] not in _mascot.CONTEXT_MOODS):
        result["poke"] = bool(message)
        result["poke_seq"] = st.session_state.get("ceplok_poke_counts", {}).get(day, 0)
        if result["state"] not in _mascot.CONTEXT_MOODS:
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
                (evaluation["jumlah_terpenuhi"] == 4, "Lengkap 4 komponen Isi Piringku"),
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
            label = "📷"
            if path.is_file():
                encoded = base64.b64encode(path.read_bytes()).decode("ascii")
                label = f"![Tampilkan foto makanan](data:image/jpeg;base64,{encoded})"
            st.button(label, key=f"photo_thumb_{item['id']}", width=68,
                      help=f"{item['nama_makanan']} · {item['tanggal']}",
                      on_click=select_journal_photo, args=(item["id"],))
    return by_id[selected]



def home(data, catalog, day, info, transition, sequence, root, account, navigate,
         catatan_gabungan=None, jurnal_builder=None, jurnal_tersedia=True):
    evaluation = evaluasi_4s5s_harian(data["riwayat_log"].get(day, []), catalog)
    total = total_asupan(data["riwayat_log"].get(day, []))
    catatan_gabungan = catatan_gabungan or {}
    columns = st.columns(3, gap="medium")
    left_stack = columns[0].container(key="home_left_stack", height="stretch", gap="medium")
    right_stack = columns[2].container(key="home_right_stack", height="stretch", gap="medium")
    with left_stack.container(key="bento_calendar"):
        st.html('<div class="eyebrow">01 · Catatan harian</div><div class="card-title">Kalender kesehatan</div>')
        render_calendar(data, catalog, day, catatan_gabungan)
        if not jurnal_tersedia:
            st.caption("Kalender hanya menampilkan catatan lama karena jurnal belum dapat dibaca.")
    # Isi slot lokasi setelah galeri menentukan foto aktif, tanpa membaca jurnal dua kali.
    location_slot = left_stack.container(key="bento_location", height="stretch")
    with columns[1].container(key="bento_assistant", height="stretch"):
<<<<<<< HEAD
        st.html('<div class="eyebrow">02 · Teman dapurmu</div><div class="card-title">Si Ceplok & progres harian</div>')
        streak = current_streak(data, day)
        mascot_info = home_mascot_info(info, day, data["riwayat_log"].get(day, []), total["kalori_kkal"],
                                       data["profil"].get("target_harian", {}).get("target_kalori"),
                                       evaluation["jumlah_terpenuhi"], streak)
        tampilkan_maskot_ceplok(mascot_info, mode="hero", transisi=transition,
                                urutan_transisi=sequence, pillars=evaluation["jumlah_terpenuhi"], streak_days=streak)
        glasses = st.session_state.get("hydration_by_date", {}).get(day, 0)
        if mascot_info["state"] in {"kepedasan", "haus"} and glasses < 8:
            st.button("💧 Minum Air Penawar (+1 Gelas)", key="ceplok_quick_water", width="stretch",
                      on_click=drink_with_ceplok, args=(day,))
        elif mascot_info["state"] == "hungry" or (data["profil"].get("target_harian") and
              total["kalori_kkal"] < data["profil"]["target_harian"]["target_kalori"]):
            st.button("🍚 Tambah Menu Cepat", key="ceplok_quick_food", width="stretch",
                      on_click=navigate, args=("Catatan Makanan",))
        target = data["profil"].get("target_harian", {}).get("target_kalori", 0)
        for label, current, maximum, color, unit in (
            ("Kalori", total["kalori_kkal"], target, "#F4A261", "kkal"),
            ("Serat", evaluation["total_serat_gram"], evaluation["target_serat_gram"], "#8AB17D", "g"),
            ("Kelengkapan Isi Piringku", evaluation["jumlah_terpenuhi"], 4, "#2A9D8F", "komponen"),
        ):
            percent = min(100, current / maximum * 100) if maximum else 0
            st.html(f'<div class="progress-label"><span>{label}</span><span>{current:,.0f} / {maximum:,.0f} {unit}</span></div>'
                    f'<div class="progress-track" role="progressbar" aria-label="{label}" aria-valuenow="{percent:.0f}" aria-valuemin="0" aria-valuemax="100">'
                    f'<div class="progress-fill" style="width:{percent}%;background:{color}"></div></div>')
        if not target:
            st.caption("Lengkapi profil untuk menampilkan target harian.")
        assistant_widgets(data, catalog, day, total, evaluation)
=======
        st.html('<div class="eyebrow">02 · Teman dapurmu</div><div class="card-title">Si Ceplok & teman jurnal</div>')
        tampilkan_maskot_ceplok(info, mode="hero", transisi=transition, urutan_transisi=sequence)
        journal_assistant_widgets(day, catalog)
>>>>>>> 2f20af02cf332591fead6010a947208c42e33985
    with right_stack.container(key="bento_journal"):
        st.html('<div class="eyebrow">03 · Cerita di meja makan</div><div class="card-title">Jurnal momen makan terbaru</div>')
        selected_photo = swap_gallery(root, account)
        st.button("+ Simpan cerita makan", key="journal_cta", on_click=navigate, args=("Catatan Makanan",), width="stretch")
    with right_stack.container(key="bento_calendar_preview", height="stretch"):
        calendar_preview(data, catalog, day, total, evaluation, navigate, catatan_gabungan)
    with location_slot:
        location_card(selected_photo, root, account, navigate)
<<<<<<< HEAD
    nutrition_guide(data, catalog, day, total, evaluation)
    with st.container(key="home_folder_row"):
        for col, (target_page, spec) in zip(st.columns(4), FOLDER_SPECS.items()):
            number = spec["number"]
            color = spec["color"]
            with col.container(key=f"kartu_folder_{number}", height="stretch"):
                st.markdown(
                    f'<div class="folder-card-copy">'
                    f'<div class="folder-number" style="color:{color};font-weight:750;">{escape(spec["code"])}</div>'
                    f'<div class="folder-title">{escape(spec["title"])}</div>'
                    f'<p class="muted folder-desc">{escape(spec["description"])}</p>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
                st.button("Buka folder →", key=f"btn_buka_folder_{number}", on_click=navigate, args=(target_page,), width="stretch")
=======
    folders = [("Profil", "Profil & Target Gizi", "Kenali kebutuhan harianmu."),
               ("Catatan Makanan", "Catatan Makanan", "Menu, porsi, dan cerita makan."),
               ("Penyeimbang Mingguan & 4S5S", "Variasi Pangan Mingguan", "Lihat kelompok pangan dalam jurnal tujuh hari."),
               ("Analisis & Riwayat", "Analisis & Riwayat", "Grafik, galeri, dan perjalananmu.")]
    for number, (col, (target_page, title, description)) in enumerate(zip(st.columns(4), folders), 1):
        with col.container(key=f"kartu_folder_{number}", height="stretch"):
            st.html(f'<div class="folder-number">FOLDER 0{number}</div><div class="folder-title">{title}</div><p class="muted">{description}</p>')
            st.button("Buka folder →", key=f"btn_buka_folder_{number}", on_click=navigate, args=(target_page,), width="stretch")


def journal_assistant_widgets(day, catalog):
    """Pertahankan akses hidrasi dan ide menu tanpa penilaian asupan."""
    glasses = st.session_state.get("hydration_by_date", {}).get(day, 0)
    with st.container(key="hydration_widget", gap="small"):
        st.caption(f"Catatan minum: {glasses} gelas")
        plus, reset = st.columns([2, 1], gap="small")
        plus.button("+1 Gelas", key="hydration_add", on_click=update_hydration, args=(day,), width="stretch")
        reset.button("Reset", key="hydration_reset", on_click=update_hydration, args=(day, True), width="stretch")
    menu, greet = st.columns(2, gap="small")
    menu.button("🎲 Ide Menu Kos", key="ceplok_journal_menu", width="stretch")
    greet.button("💬 Sapa Si Ceplok", key="ceplok_journal_greet", width="stretch")
    if st.session_state.get("ceplok_journal_menu") and catalog:
        st.text("Ide menu: " + random.choice(catalog)["nama_makanan"])
    if st.session_state.get("ceplok_journal_greet"):
        st.caption("Halo! Semoga harimu menyenangkan.")


def profile_journal_statistics(root, account, gabungan, tersedia=True):
    """Statistik perjalanan, khusus profil; bukan ringkasan mingguan."""
    from nutrikos.meal_builder_integration import perjalanan_jurnal
    stats = perjalanan_jurnal(gabungan)
    st.subheader("Kartu Warga Kos & Perjalanan Jurnal")
    with st.container(key="journey_banner"):
        badge(root, account)
        cols = st.columns(2)
        cols[0].metric("Tanggal dengan catatan", stats["hari"])
        cols[1].metric("Momen foto kuliner", len(accounts.journal(root, account)))
        st.caption("Catatan pertama: " + (stats["awal"] or "Belum ada"))
        st.caption("Catatan terbaru: " + (stats["akhir"] or "Belum ada"))
        if not tersedia:
            st.caption("Sebagian jurnal belum bisa dibaca; informasi sementara.")


def render_weekly_journal(gabungan, tanggal, tersedia=True):
    """Matriks kelompok pangan pada tujuh tanggal, tanpa skor atau target."""
    from nutrikos.meal_builder_integration import matriks_mingguan
    hari, rows = matriks_mingguan(gabungan, tanggal)
    st.header("Variasi pangan mingguan")
    with st.container(border=True):
        st.subheader("Kelompok pangan yang tercatat")
        st.caption(f"{hari[0]} sampai {hari[-1]} · ✓ tercatat; — tidak tercatat. Bukan ukuran kecukupan.")
        st.dataframe(rows, hide_index=True, width="stretch")
        if not tersedia:
            st.caption("Sebagian jurnal belum dapat dibaca.")
    with st.container(border=True):
        st.subheader("Cerita menu minggu ini")
        for d in reversed(hari):
            names = gabungan.get(d, {}).get("nama", [])
            if names:
                st.caption(d)
                st.text(" · ".join(names))
        if not any(gabungan.get(d, {}).get("nama") for d in hari):
            st.caption("Belum ada catatan dalam rentang ini.")
        st.caption("Catatan menggambarkan makanan yang ditulis, bukan seluruh konsumsi.")


def render_history_journal(gabungan, tanggal, tersedia=True):
    """Eksplorasi riwayat melalui rentang tanggal, pencarian, dan grafik nama pangan."""
    import pandas as pd
    from nutrikos.meal_builder_integration import filter_riwayat, frekuensi_nama, detail_riwayat
    st.header("Analisis & riwayat jurnal")
    if not tersedia:
        st.caption("Sebagian jurnal belum bisa dibaca; hasil sementara.")
    if not gabungan:
        st.caption("Belum ada catatan pangan untuk ditampilkan.")
        return
    days = sorted(date.fromisoformat(d) for d in gabungan)
    active = date.fromisoformat(tanggal)
    minimum, maximum = min(days[0], active), max(days[-1], active)
    with st.container(border=True):
        st.subheader("Filter riwayat")
        period = st.date_input("Rentang tanggal", value=(days[0], days[-1]),
                               min_value=minimum, max_value=maximum, key="journal_history_range")
        query = st.text_input("Cari nama makanan", placeholder="Contoh: nasi, telur", key="journal_history_query")
        sumber = st.selectbox("Metode pencatatan", ["Semua", "Meal Builder", "Katalog", "Manual"],
                              key="journal_history_source")
        if not isinstance(period, (tuple, list)) or len(period) != 2:
            st.caption("Pilih tanggal awal dan akhir.")
            return
        rows = filter_riwayat(gabungan, period[0].isoformat(), period[1].isoformat(), query, sumber)
    if not rows:
        st.caption("Tidak ada catatan yang cocok dengan filter.")
        return
    with st.container(border=True):
        st.subheader("Nama pangan dalam hasil pencarian")
        graph = pd.DataFrame([{"Tanggal": r["Tanggal"], "Nama pangan tercatat": len(r["nama"])} for r in reversed(rows)])
        st.bar_chart(graph, x="Tanggal", y="Nama pangan tercatat", color="#729DBB")
        st.caption("Jumlah nama berbeda per tanggal dalam hasil filter; bukan porsi atau jumlah konsumsi.")
        st.subheader("Nama yang muncul di beberapa tanggal")
        st.dataframe(frekuensi_nama(rows), hide_index=True, width="stretch")
    with st.container(border=True):
        st.subheader("Riwayat sesuai filter")
        st.dataframe(detail_riwayat(rows), hide_index=True, width="stretch")
        st.caption("Komposisi gizi gabungan belum tersedia.")
>>>>>>> 2f20af02cf332591fead6010a947208c42e33985
