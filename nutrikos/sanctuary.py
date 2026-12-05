"""Komponen tampilan Bento, kalender, dan jurnal pribadi NutriKos."""

import base64
import calendar
import random
from datetime import date, timedelta
from html import escape
from pathlib import Path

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

JOURNAL_GUIDE_VERSION = 2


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
    with st.container(key="nutrition_guide", gap="small"):
        st.html('<div class="nutrition-guide-heading">RINGKASAN &amp; PANDUAN GIZI</div>')
        for col, (slug, title, summary, description, badge_text) in zip(st.columns(3), cards):
            with col.container(key=f"guide_card_{slug}", height="stretch", gap="small"):
                st.html(f'<div class="guide-summary"><strong>{escape(title)}</strong><span>{escape(summary)}</span></div>')
                with st.popover("Lihat panduan", key=f"guide_detail_{slug}", width="stretch",
                                on_change="rerun") as popover:
                    if not popover.open:
                        continue
                    st.html(f'<div class="nutrition-guide-body">{escape(description)}'
                            f'<div class="nutrition-guide-badge">{escape(badge_text)}</div></div>')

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
    button {border:2px solid transparent;border-radius:10px;min-height:36px;width:100%;cursor:pointer;font-size:12px;color:#264653;font-weight:650;transition:transform .15s;}
    button:hover {transform:translateY(-2px);filter:brightness(.96);}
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
    if account["avatar"]:
        path = accounts.media_path(root, account, account["avatar"], "avatars")
        if path.is_file():
            encoded = base64.b64encode(path.read_bytes()).decode()
            avatar = f'<img class="avatar" src="data:image/jpeg;base64,{encoded}" alt="Foto profil" />'
    st.html(f'<div class="account-badge">{avatar}<span>{escape(account["name"])}</span></div>')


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
            submit = st.form_submit_button("Simpan momen makan", type="primary")
        if submit:
            try:
                if upload is None or not food:
                    raise ValueError("Pilih foto dan isi nama makanan terlebih dahulu.")
                accounts.add_photo(root, account, upload.getvalue(), caption, food, day)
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
    with st.container(key="hydration_widget", gap="small"):
        st.html(f'<div class="mini-title">💧 Minum Air: {glasses}/8 Gelas</div>')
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
        st.html('<div class="photo-empty"><span>📷</span><strong>Satu foto, satu cerita.</strong><p>Abadikan menu favorit dan momen kecil di meja makanmu.</p></div>')
        return
    by_id = {item["id"]: item for item in items}
    selected = st.session_state.get("selected_journal_photo_id")
    if selected not in by_id:
        selected = items[-1]["id"]
        st.session_state["selected_journal_photo_id"] = selected
    photo_card(root, account, by_id[selected])
    others = [item for item in reversed(items) if item["id"] != selected]
    if others:
        st.caption("Klik foto kecil untuk bertukar cerita.")
        with st.container(key="journal_thumbnails", height=190 if len(others) > 6 else "content", gap="small"):
            for start in range(0, len(others), 3):
                for col, item in zip(st.columns(3, gap="small"), others[start:start + 3]):
                    path = accounts.media_path(root, account, item["path"])
                    label = "📷"
                    if path.is_file():
                        encoded = base64.b64encode(path.read_bytes()).decode("ascii")
                        label = f"![Tampilkan foto makanan](data:image/jpeg;base64,{encoded})"
                    col.button(label, key=f"photo_thumb_{item['id']}", width="stretch",
                               help=f"{item['nama_makanan']} · {item['tanggal']}",
                               on_click=select_journal_photo, args=(item["id"],))


def home(data, catalog, day, info, transition, sequence, root, account, navigate):
    evaluation = evaluasi_4s5s_harian(data["riwayat_log"].get(day, []), catalog)
    total = total_asupan(data["riwayat_log"].get(day, []))
    columns = st.columns(3, gap="medium")
    with columns[0].container(key="bento_calendar", height="stretch"):
        st.html('<div class="eyebrow">01 · Catatan harian</div><div class="card-title">Kalender kesehatan</div>')
        render_calendar(data, catalog, day)
        calendar_preview(data, catalog, day, total, evaluation, navigate)
    with columns[1].container(key="bento_assistant", height="stretch"):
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
    with columns[2].container(key="bento_journal", height="stretch"):
        st.html('<div class="eyebrow">03 · Cerita di meja makan</div><div class="card-title">Jurnal momen makan terbaru</div>')
        swap_gallery(root, account)
        st.space("stretch")
        st.button("+ Simpan cerita makan", key="journal_cta", on_click=navigate, args=("Catatan Makanan",), width="stretch")
    nutrition_guide(data, catalog, day, total, evaluation)
    folders = [("Profil", "Profil & Target Gizi", "Kenali kebutuhan harianmu."),
               ("Catatan Makanan", "Catatan Makanan", "Menu, porsi, dan cerita makan."),
               ("Penyeimbang Mingguan & 4S5S", "Penyeimbang 4S5S", "Lihat keragaman menu mingguan."),
               ("Analisis & Riwayat", "Analisis & Riwayat", "Grafik, galeri, dan perjalananmu.")]
    for number, (col, (target_page, title, description)) in enumerate(zip(st.columns(4), folders), 1):
        with col.container(key=f"kartu_folder_{number}", height="stretch"):
            st.html(f'<div class="folder-number">FOLDER 0{number}</div><div class="folder-title">{title}</div><p class="muted">{description}</p>')
            st.button("Buka folder →", key=f"btn_buka_folder_{number}", on_click=navigate, args=(target_page,), width="stretch")
