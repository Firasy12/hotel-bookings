from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

st.set_page_config(
    page_title="Dashboard Analisis Pemesanan Hotel",
    page_icon="🏨",
    layout="wide",
)

MONTH_ORDER = [
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
]

HOTEL_PALETTE = {
    "City Hotel": "#2b5c8f",
    "Resort Hotel": "#e07a5f",
}


@st.cache_data
def load_and_clean_data(csv_path: str = "hotel_bookings.csv") -> pd.DataFrame:
    """Memuat dan membersihkan dataset pemesanan hotel sesuai aturan bisnis."""
    data_file = Path(__file__).resolve().parent / csv_path
    df = pd.read_csv(data_file).drop_duplicates().copy()

    # Penanganan missing values
    df["children"] = df["children"].fillna(0)
    df["country"] = df["country"].fillna("Unknown")
    df["agent"] = df["agent"].fillna(0)
    df["company"] = df["company"].fillna(0)

    # Hapus baris tidak logis dan outlier ADR
    cond_zero_guests = (df["adults"] + df["children"] + df["babies"]) == 0
    cond_negative_adr = df["adr"] < 0
    cond_extreme_adr = df["adr"] >= 1000
    df = df[~(cond_zero_guests | cond_negative_adr | cond_extreme_adr)].copy()

    # Kolom turunan dan pengurutan kronologis bulan
    df["total_nights"] = df["stays_in_weekend_nights"] + df["stays_in_week_nights"]
    df["total_guests"] = (df["adults"] + df["children"] + df["babies"]).astype(int)
    df["children"] = df["children"].astype(int)
    df["arrival_date_month"] = pd.Categorical(
        df["arrival_date_month"],
        categories=MONTH_ORDER,
        ordered=True,
    )
    return df


def plot_monthly_arrivals(df_filtered: pd.DataFrame) -> plt.Figure:
    """Membuat grafik tren kedatangan tamu aktual bulanan per jenis hotel."""
    sns.set_theme(style="whitegrid")
    not_canceled = df_filtered[df_filtered["is_canceled"] == 0]
    monthly = (
        not_canceled.groupby(["arrival_date_month", "hotel"], observed=False)
        .size()
        .unstack(fill_value=0)
    )

    fig, ax = plt.subplots(figsize=(8.2, 4.8), dpi=140)
    months = monthly.index.astype(str).tolist()
    markers = {"City Hotel": "o", "Resort Hotel": "s"}

    for hotel_name in monthly.columns:
        ax.plot(
            months,
            monthly[hotel_name],
            marker=markers.get(hotel_name, "o"),
            linewidth=2.4,
            markersize=6,
            color=HOTEL_PALETTE.get(hotel_name, "#2b5c8f"),
            label=f"{hotel_name} (Tidak Batal)",
        )

    ax.axvspan(5.6, 7.4, color="#f9e79f", alpha=0.32, label="Peak Season (Juli–Agustus)")
    ax.set_title("Tren Kedatangan Tamu Aktual Bulanan", fontsize=12.5, fontweight="bold", pad=10)
    ax.set_xlabel("Bulan Kedatangan", fontsize=10)
    ax.set_ylabel("Jumlah Pemesanan Berhasil", fontsize=10)
    plt.xticks(rotation=30, ha="right", fontsize=9)
    ax.legend(loc="upper left", fontsize=8.8, frameon=True)
    fig.tight_layout()
    return fig


def plot_cancellation_by_segment(df_filtered: pd.DataFrame) -> plt.Figure:
    """Membuat grafik tingkat pembatalan berdasarkan segmen pasar."""
    sns.set_theme(style="whitegrid")
    seg_stats = (
        df_filtered.groupby("market_segment")["is_canceled"]
        .agg(total="count", cancel_rate=lambda s: s.mean() * 100)
        .sort_values("cancel_rate", ascending=True)
        .reset_index()
    )

    fig, ax = plt.subplots(figsize=(8.2, 4.8), dpi=140)
    colors = [
        "#c0392b"
        if seg == "Online TA"
        else ("#95a5a6" if seg == "Undefined" else "#4a7c59")
        for seg in seg_stats["market_segment"]
    ]
    bars = ax.barh(
        seg_stats["market_segment"],
        seg_stats["cancel_rate"],
        color=colors,
        edgecolor="#333333",
        linewidth=0.6,
    )
    ax.set_title("Tingkat Pembatalan per Market Segment", fontsize=12.5, fontweight="bold", pad=10)
    ax.set_xlabel("Tingkat Pembatalan (%)", fontsize=10)
    ax.set_ylabel("Segmen Pasar", fontsize=10)
    ax.set_xlim(0, max(118, seg_stats["cancel_rate"].max() + 22))

    for bar, row in zip(bars, seg_stats.itertuples()):
        ax.text(
            bar.get_width() + 1.4,
            bar.get_y() + bar.get_height() / 2,
            f"{row.cancel_rate:.2f}% (n={row.total:,})",
            va="center",
            ha="left",
            fontsize=8.8,
        )

    fig.tight_layout()
    return fig


def main() -> None:
    df_clean = load_and_clean_data()

    st.title("🏨 Dashboard Analisis Data Pemesanan Hotel")
    st.markdown(
        "Eksplorasi interaktif pola pemesanan, pembatalan, musim puncak, dan tarif kamar (`ADR`) "
        "berdasarkan dataset `hotel_bookings.csv` yang telah dibersihkan."
    )

    # Sidebar Filter
    st.sidebar.header("Filter Data")
    hotel_options = ["City Hotel", "Resort Hotel"]
    selected_hotels = st.sidebar.multiselect(
        "Jenis Hotel",
        options=hotel_options,
        default=hotel_options,
        help="Pilih satu atau kedua jenis hotel untuk memfilter seluruh metrik dan grafik.",
    )

    if not selected_hotels:
        st.warning("Pilih minimal satu jenis hotel pada sidebar untuk menampilkan dashboard.")
        st.stop()

    df_filtered = df_clean[df_clean["hotel"].isin(selected_hotels)]
    not_canceled = df_filtered[df_filtered["is_canceled"] == 0]

    st.sidebar.markdown("---")
    st.sidebar.metric("Baris Terfilter", f"{len(df_filtered):,}")
    st.sidebar.caption(f"Total dataset bersih: {len(df_clean):,} baris")

    # KPI Metrics
    total_bookings = len(df_filtered)
    cancel_rate = df_filtered["is_canceled"].mean() * 100
    avg_adr_success = not_canceled["adr"].mean() if len(not_canceled) > 0 else 0.0
    avg_lead_time = df_filtered["lead_time"].mean()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Pemesanan Bersih", f"{total_bookings:,}")
    col2.metric("Tingkat Pembatalan (%)", f"{cancel_rate:.2f}%")
    col3.metric("Rata-rata ADR (Pesanan Berhasil)", f"{avg_adr_success:.2f}")
    col4.metric("Rata-rata Lead Time", f"{avg_lead_time:.2f} hari")

    st.markdown("---")

    # Visualisasi Utama
    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        fig_monthly = plot_monthly_arrivals(df_filtered)
        st.pyplot(fig_monthly)
        plt.close(fig_monthly)

    with chart_col2:
        fig_segment = plot_cancellation_by_segment(df_filtered)
        st.pyplot(fig_segment)
        plt.close(fig_segment)

    # Ringkasan Insight Utama
    st.markdown("---")
    st.subheader("📌 Ringkasan Insight Utama")
    st.markdown(
        """
- **Risiko Pembatalan Berdasarkan Hotel & Segmen Pasar:** Secara keseluruhan, dataset bersih (**87.228** pemesanan) memiliki tingkat pembatalan **27,52%**. **City Hotel** mencatat rasio pembatalan lebih tinggi (**30,10%**) dibandingkan **Resort Hotel** (**23,48%**). Di antara segmen pasar bervolume besar, **Online TA** merupakan penyumbang risiko batal tertinggi sebesar **35,38%** (51.553 pesanan), sedangkan **Corporate** (**12,12%**) dan **Direct** (**14,75%**) jauh lebih stabil.
- **Musim Puncak (*Peak Season*):** Kedatangan tamu aktual pada kedua tipe hotel memuncak pada bulan **Agustus** (City Hotel: **4.467** tamu; Resort Hotel: **3.153** tamu) dan **Juli** (City Hotel: **3.834** tamu; Resort Hotel: **3.013** tamu), serta mencapai titik terendah pada bulan **Januari**.
- **Perbandingan Tarif Kamar (`ADR`) Pesanan Berhasil:** Rata-rata ADR pesanan tidak batal adalah **102,22** (median **94,89**). **City Hotel** memiliki tarif lebih tinggi dan relatif stabil (rata-rata **108,64**, median **102,41**), sedangkan **Resort Hotel** memiliki rata-rata lebih rendah (**93,00**, median **74,25**) namun sebaran harga jauh lebih lebar mengikuti musim liburan.
- **Konsentrasi Geografis & Anomali Deposit:** Lima negara penyumbang pemesanan terbesar adalah **PRT (31,36%)**, **GBR (11,95%)**, **FRA (10,11%)**, **ESP (8,30%)**, dan **DEU (6,17%)**. Selain itu, pesanan berlabel **Non Refund** menunjukkan anomali tingkat pembatalan sebesar **94,70%** (982 dari 1.037 pesanan batal), yang mayoritas berasal dari segmen *Groups* dan *Offline TA/TO* dengan *lead time* sangat panjang (rata-rata **211,47 hari**).
"""
    )


if __name__ == "__main__":
    main()
