
"""Modul penyewaan kostum tari tradisional."""

import requests


PENALTI_TETAP = 25000
BATAS_MAKSIMAL_HARI = 365


def hitung_denda_keterlambatan(
    hari_terlambat: int,
    tarif_harian: int
) -> int:
    """Menghitung denda keterlambatan pengembalian kostum."""

    if isinstance(hari_terlambat, bool) or not isinstance(
        hari_terlambat, int
    ):
        raise TypeError("Hari terlambat harus berupa integer.")

    if isinstance(tarif_harian, bool) or not isinstance(
        tarif_harian, int
    ):
        raise TypeError("Tarif harian harus berupa integer.")

    if hari_terlambat < 0:
        raise ValueError("Hari terlambat tidak boleh negatif.")

    if tarif_harian < 0:
        raise ValueError("Tarif harian tidak boleh negatif.")

    if hari_terlambat > BATAS_MAKSIMAL_HARI:
        raise ValueError("Keterlambatan maksimal 365 hari.")

    if hari_terlambat == 0:
        return 0

    denda = hari_terlambat * tarif_harian

    if hari_terlambat > 3:
        denda += PENALTI_TETAP

    return denda


def cek_ketersediaan_gudang(kode_kostum: str) -> bool:
    """Memeriksa ketersediaan kostum melalui API inventaris."""

    if not isinstance(kode_kostum, str):
        raise TypeError("Kode kostum harus berupa teks.")

    kode_bersih = kode_kostum.strip()

    if not (3 <= len(kode_bersih) <= 20):
        raise ValueError(
            "Kode kostum harus terdiri dari 3 hingga 20 karakter."
        )

    if not kode_bersih.replace("-", "").isalnum():
        raise ValueError(
            "Kode kostum hanya boleh berisi huruf, angka, dan tanda hubung."
        )

    url = (
        "https://api.inventaris-malang.id/stok/"
        f"{kode_bersih}"
    )

    try:
        respon = requests.get(url, timeout=3)

        if respon.status_code != 200:
            return False

        data = respon.json()

        return (
            isinstance(data, dict)
            and data.get("tersedia") is True
        )

    except (requests.RequestException, ValueError):
        return False
