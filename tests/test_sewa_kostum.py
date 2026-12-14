
"""Unit testing untuk modul penyewaan kostum."""

from unittest.mock import patch

import pytest
import requests

from src.sewa_kostum import (
    hitung_denda_keterlambatan,
    cek_ketersediaan_gudang,
)


# 1. Pengujian fungsi hitung denda

def test_denda_tidak_terlambat():
    assert hitung_denda_keterlambatan(0, 10000) == 0


@pytest.mark.parametrize(
    "hari, tarif, hasil",
    [
        (1, 10000, 10000),
        (2, 10000, 20000),
        (3, 10000, 30000),
        (4, 10000, 65000),
        (5, 10000, 75000),
        (10, 5000, 75000),
    ],
)
def test_denda_berdasarkan_hari(hari, tarif, hasil):
    assert hitung_denda_keterlambatan(hari, tarif) == hasil


@pytest.mark.parametrize("hari", [-1, -10, -365])
def test_denda_menolak_hari_negatif(hari):
    with pytest.raises(ValueError):
        hitung_denda_keterlambatan(hari, 10000)


@pytest.mark.parametrize("tarif", [-1, -10000])
def test_denda_menolak_tarif_negatif(tarif):
    with pytest.raises(ValueError):
        hitung_denda_keterlambatan(2, tarif)


@pytest.mark.parametrize("hari", [366, 500, 1000])
def test_denda_melebihi_batas(hari):
    with pytest.raises(ValueError):
        hitung_denda_keterlambatan(hari, 10000)


@pytest.mark.parametrize(
    "hari, tarif",
    [
        (True, 10000),
        (False, 10000),
        ("2", 10000),
        (2.5, 10000),
        (2, True),
        (2, "10000"),
        (2, 10000.5),
    ],
)
def test_denda_menolak_tipe_data_salah(hari, tarif):
    with pytest.raises(TypeError):
        hitung_denda_keterlambatan(hari, tarif)


# 2. Pengujian ketersediaan gudang

@patch("src.sewa_kostum.requests.get")
def test_gudang_kostum_tersedia(mock_get):
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = {
        "tersedia": True
    }

    hasil = cek_ketersediaan_gudang("KST-001")

    assert hasil is True
    mock_get.assert_called_once_with(
        "https://api.inventaris-malang.id/stok/KST-001",
        timeout=3,
    )


@patch("src.sewa_kostum.requests.get")
def test_gudang_kostum_tidak_tersedia(mock_get):
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = {
        "tersedia": False
    }

    assert cek_ketersediaan_gudang("KST-002") is False


@patch("src.sewa_kostum.requests.get")
def test_gudang_status_code_gagal(mock_get):
    mock_get.return_value.status_code = 404

    assert cek_ketersediaan_gudang("KST-003") is False


@patch("src.sewa_kostum.requests.get")
def test_gudang_gangguan_jaringan(mock_get):
    mock_get.side_effect = requests.Timeout("Koneksi habis waktu")

    assert cek_ketersediaan_gudang("KST-004") is False


@patch("src.sewa_kostum.requests.get")
def test_gudang_json_tidak_valid(mock_get):
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = {"stok": 10}

    assert cek_ketersediaan_gudang("KST-005") is False


# 3. Pengujian keamanan input

@pytest.mark.parametrize(
    "kode",
    [
        "",
        "AB",
        "A" * 21,
        "   ",
        "../../admin",
        "KST/001",
        "KST 001",
        "KST_001",
    ],
)
def test_kode_kostum_tidak_valid(kode):
    with pytest.raises(ValueError):
        cek_ketersediaan_gudang(kode)


@pytest.mark.parametrize(
    "kode",
    [123, None, ["KST-001"], True],
)
def test_kode_kostum_tipe_salah(kode):
    with pytest.raises(TypeError):
        cek_ketersediaan_gudang(kode)


@patch("src.sewa_kostum.requests.get")
def test_kode_kostum_dengan_spasi(mock_get):
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = {
        "tersedia": True
    }

    assert cek_ketersediaan_gudang(" KST-006 ") is True

    mock_get.assert_called_once_with(
        "https://api.inventaris-malang.id/stok/KST-006",
        timeout=3,
    )
