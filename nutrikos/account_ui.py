"""Gerbang akun lokal dan header sesi; tidak mengubah fungsi gizi."""

from datetime import datetime, timedelta, timezone
from html import escape
from importlib import import_module

import streamlit as st

accounts = import_module("nutrikos.accounts")
sanctuary = import_module("nutrikos.sanctuary")
from nutrikos.balance import buat_contoh_mingguan, evaluasi_4s5s_harian
from nutrikos.storage import simpan_pengguna

DEMO_IDENTITY_VERSION = 1


def enter(root, account):
    try:
        token = accounts.create_session_token(root, account)
    except (ValueError, OSError) as exc:
        st.error(f"Sesi login belum dapat disimpan: {exc}")
        return
    for key in list(st.session_state):
        del st.session_state[key]
    st.session_state["account"] = account
    st.session_state["session_token"] = token
    st.rerun()


def gate(root, catalog, sample_profile):
    if "account" in st.session_state:
        current = st.session_state["account"]
        if current.get("demo") and "faris" in current["name"].casefold():
            st.session_state["account"] = accounts.demo_account(root)
        return st.session_state["account"]
    _, middle, _ = st.columns([1, 2, 1])
    with middle.container(key="auth_card"):
        st.html('<div class="eyebrow">ASISTEN GIZI ANAK KOS</div><h1>🍳 NutriKos</h1><p class="muted">Ruang tenang untuk mencatat menu dan cerita makanmu.</p>')
        login, signup = st.tabs(["Masuk (Login)", "Buat Akun Baru"])
        with login:
            with st.form("login_form"):
                username = st.text_input("Username", key="login_username", max_chars=32)
                password = st.text_input("Password", type="password", key="login_password", max_chars=256)
                submit = st.form_submit_button("Masuk", type="primary", width="stretch")
            if submit:
                try:
                    account = accounts.authenticate(root, username, password)
                except (ValueError, OSError) as exc:
                    st.error(str(exc))
                else:
                    if account:
                        enter(root, account)
                    else:
                        st.error("Username atau password tidak sesuai.")
        with signup:
            with st.form("signup_form"):
                name = st.text_input("Nama Lengkap", key="signup_name", max_chars=80)
                username_new = st.text_input("Username", key="signup_username", max_chars=32)
                password_new = st.text_input("Password", type="password", key="signup_password", help="Minimal 8 karakter.", max_chars=256)
                avatar = st.file_uploader("Foto Profil (opsional)", type=["jpg", "jpeg", "png", "webp"], max_upload_size=8)
                create = st.form_submit_button("Buat akun", type="primary", width="stretch")
            if create:
                try:
                    account = accounts.register(root, name, username_new, password_new,
                                                avatar.getvalue() if avatar else None)
                except (ValueError, OSError) as exc:
                    st.error(str(exc))
                else:
                    enter(root, account)
        st.caption("Ingin menjelajah dulu? Akun demo berisi profil dan catatan contoh fiktif.")
        if st.button("⚡ Masuk Cepat (Akun Demo: NUTLOR)", key="demo_login", type="primary", width="stretch"):
            try:
                account = accounts.demo_account(root)
                path = accounts.account_dir(root, account) / "nutrition.json"
                if not path.exists():
                    profile = sample_profile()
                    profile["nama"] = "NUTLOR"
                    today = datetime.now(timezone(timedelta(hours=7))).date().isoformat()
                    data = {"profil": profile, "riwayat_log": buat_contoh_mingguan(today, catalog)}
                    simpan_pengguna(data, path, "")
            except (ValueError, OSError) as exc:
                st.error(str(exc))
            else:
                enter(root, account)
        st.caption("Akun demo dapat dibuka siapa saja di instalasi ini. Gunakan akun baru untuk catatan pribadi.")
    st.stop()


def header(root, account, data, day, catalog, navigate):
    with st.container(key="top_header"):
        greeting, status, action, identity = st.columns([3.5, 2, 1.4, 2.1], vertical_alignment="center")
        with greeting:
            st.html(f'<div class="eyebrow">JURNAL NUTRISI & ISI PIRINGKU (KEMENKES)</div><div class="greeting">Selamat Datang Kembali, {escape(account["name"])}!</div>')
        with status:
            count = evaluasi_4s5s_harian(data["riwayat_log"].get(day, []), catalog)["jumlah_terpenuhi"]
            st.html(f'<span class="status-pill">{day} · WIB</span><span class="status-pill">Isi Piringku • {count}/4</span>')
        action.button("+ Catat Makan", key="header_log", type="primary", on_click=navigate, args=("Catatan Makanan",), width="stretch")
        with identity:
            sanctuary.badge(root, account)
            if st.button("Keluar / Ganti Akun", key="logout", width="stretch"):
                try:
                    if st.session_state.get("dirty"):
                        st.session_state["versi"] = simpan_pengguna(
                            data, accounts.account_dir(root, account) / "nutrition.json", st.session_state["versi"])
                        st.session_state["dirty"] = False
                    accounts.revoke_session_token(root, st.session_state.get("session_token", ""))
                except (ValueError, OSError) as exc:
                    st.error(f"Belum dapat keluar: {exc}")
                else:
                    st.query_params.clear()
                    for key in list(st.session_state):
                        del st.session_state[key]
                    st.rerun()
