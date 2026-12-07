"""Pembuat grafik Plotly yang tidak bergantung pada Streamlit."""

from typing import Any

import plotly.graph_objects as go

from nutrikos.balance import evaluasi_4s5s_harian
from nutrikos.core import TARGET_SERAT_HARIAN, energi_makro
from nutrikos.validation import KOMPONEN_ISI_PIRINGKU


def grafik_makro(total: dict[str, float]) -> go.Figure:
    """Membuat diagram donat kontribusi energi makro menggunakan faktor 4/4/9."""
    energi = energi_makro(total)
    gambar = go.Figure(go.Pie(
        labels=list(energi),
        values=list(energi.values()),
        hole=0.55,
        marker_colors=["#2A9D8F", "#8AB17D", "#E9C46A"],
        textinfo="label+percent",
        hovertemplate="%{label}: %{value:.1f} kkal<extra></extra>",
    ))
    gambar.update_layout(
        title="Proporsi energi dari makronutrisi",
        height=380,
        margin=dict(t=60, b=20, l=20, r=20),
    )
    return gambar


def grafik_target(total: dict[str, float], target: dict[str, float]) -> go.Figure:
    """Membandingkan gram makro; kalori ditampilkan terpisah agar satuan tidak bercampur."""
    gambar = go.Figure()
    label = ["Karbohidrat", "Protein", "Lemak"]
    gambar.add_bar(
        name="Target model",
        x=label,
        y=[target["target_karbo_g"], target["target_protein_g"], target["target_lemak_g"]],
        marker_color="#DCE4DE",
    )
    gambar.add_bar(
        name="Asupan tercatat",
        x=label,
        y=[total["karbo_gram"], total["protein_gram"], total["lemak_gram"]],
        marker_color="#8AB17D",
    )
    gambar.update_layout(
        title="Makro vs target profil saat ini",
        barmode="group",
        yaxis_title="Gram",
        height=380,
        margin=dict(t=60, b=20, l=30, r=20),
    )
    return gambar


def grafik_4s5s_mingguan(hari_4s5s: dict[str, int], hari_aktif: int) -> go.Figure:
    """Membuat grafik batang horizontal cakupan 4 komponen Isi Piringku selama 7 hari."""
    batas_acuan = max(hari_aktif, 1)
    komponen = list(KOMPONEN_ISI_PIRINGKU)
    nilai = [hari_4s5s.get(k, 0) for k in komponen]
    warna = [
        "#8AB17D" if hari_4s5s.get(k, 0) >= max(1, (batas_acuan + 1) // 2) else "#E76F51"
        for k in komponen
    ]
    gambar = go.Figure(go.Bar(
        x=nilai,
        y=komponen,
        orientation="h",
        marker_color=warna,
        text=[f"{n}/{batas_acuan} hari" for n in nilai],
        textposition="auto",
        hovertemplate="%{y}: %{x} hari tercatat<extra></extra>",
    ))
    gambar.update_layout(
        title="Keterpenuhan komponen Isi Piringku (7 hari terakhir)",
        xaxis=dict(title="Jumlah hari terpenuhi", range=[0, max(7, batas_acuan)]),
        height=340,
        margin=dict(t=55, b=30, l=20, r=20),
    )
    return gambar


def grafik_serat_mingguan(
    riwayat_log: dict[str, list[dict[str, Any]]],
    daftar_tanggal: list[str],
    katalog: list[dict[str, Any]],
) -> go.Figure:
    """Membuat grafik tren serat harian 7 hari terakhir terhadap acuan 25 gram/hari."""
    serat_per_hari: list[float] = []
    for tgl in daftar_tanggal:
        eval_hari = evaluasi_4s5s_harian(riwayat_log.get(tgl, []), katalog)
        serat_per_hari.append(eval_hari["total_serat_gram"])
    warna = ["#8AB17D" if nilai >= 0.75 * TARGET_SERAT_HARIAN else "#E9C46A" for nilai in serat_per_hari]
    gambar = go.Figure()
    gambar.add_bar(
        name="Serat tercatat",
        x=daftar_tanggal,
        y=serat_per_hari,
        marker_color=warna,
        hovertemplate="%{x}: %{y:.1f} g serat<extra></extra>",
    )
    gambar.add_hline(
        y=TARGET_SERAT_HARIAN,
        line_dash="dash",
        line_color="#264653",
        annotation_text=f"Target serat ({TARGET_SERAT_HARIAN:.0f} g)",
        annotation_position="top left",
    )
    gambar.update_layout(
        title="Asupan serat harian 7 hari terakhir",
        yaxis_title="Gram serat",
        height=340,
        margin=dict(t=55, b=30, l=30, r=20),
    )
    return gambar
