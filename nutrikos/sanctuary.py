"""Komponen tampilan Bento, kalender, dan jurnal pribadi NutriKos."""

import base64
import calendar
from datetime import date
from html import escape
from pathlib import Path

import streamlit as st

from nutrikos import accounts
from nutrikos.balance import evaluasi_4s5s_harian, peta_katalog, tag_pola_entri
from nutrikos.core import total_asupan
from nutrikos.mascot import tampilkan_maskot_ceplok

COLORS = {"sehat": "#2A9D8F", "seimbang": "#E9C46A", "kurang": "#E76F51", "kosong": "#DCE2E0"}
LABELS = {"sehat": "Sehat", "seimbang": "Terlalu manis / kurang seimbang",
          "kurang": "Kurang sehat", "kosong": "Kosong"}
MONTHS = ("", "Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus",
          "September", "Oktober", "November", "Desember")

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


def home(data, catalog, day, info, transition, sequence, root, account, navigate):
    evaluation = evaluasi_4s5s_harian(data["riwayat_log"].get(day, []), catalog)
    total = total_asupan(data["riwayat_log"].get(day, []))
    columns = st.columns(3, gap="medium")
    with columns[0].container(key="bento_calendar", height="stretch"):
        st.html('<div class="eyebrow">01 · Catatan harian</div><div class="card-title">Kalender kesehatan</div>')
        render_calendar(data, catalog, day)
    with columns[1].container(key="bento_assistant", height="stretch"):
        st.html('<div class="eyebrow">02 · Teman dapurmu</div><div class="card-title">Si Ceplok & progres harian</div>')
        tampilkan_maskot_ceplok(info, mode="hero", transisi=transition, urutan_transisi=sequence)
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
    with columns[2].container(key="bento_journal", height="stretch"):
        st.html('<div class="eyebrow">03 · Cerita di meja makan</div><div class="card-title">Jurnal momen makan terbaru</div>')
        items = accounts.journal(root, account)
        if items:
            photo_card(root, account, items[-1])
        else:
            st.html('<div class="photo-empty"><span>📷</span><strong>Satu foto, satu cerita.</strong><p>Abadikan menu favorit dan momen kecil di meja makanmu.</p></div>')
        st.button("+ Simpan cerita makan", key="journal_cta", on_click=navigate, args=("Catatan Makanan",), width="stretch")
    folders = [("Profil", "Profil & Target Gizi", "Kenali kebutuhan harianmu."),
               ("Catatan Makanan", "Catatan Makanan", "Menu, porsi, dan cerita makan."),
               ("Penyeimbang Mingguan & 4S5S", "Penyeimbang 4S5S", "Lihat keragaman menu mingguan."),
               ("Analisis & Riwayat", "Analisis & Riwayat", "Grafik, galeri, dan perjalananmu.")]
    for number, (col, (target_page, title, description)) in enumerate(zip(st.columns(4), folders), 1):
        with col.container(key=f"kartu_folder_{number}", height="stretch"):
            st.html(f'<div class="folder-number">FOLDER 0{number}</div><div class="folder-title">{title}</div><p class="muted">{description}</p>')
            st.button("Buka folder →", key=f"btn_buka_folder_{number}", on_click=navigate, args=(target_page,), width="stretch")
