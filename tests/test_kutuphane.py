"""Unit tests for ``Kutuphane_Yonetim_sistemi_Son``.

The application module owns mutable module-level state (``kutuphane`` and
``aktif_kullanici``).  Every test that touches that state resets it in a
fixture so tests remain independent and order-insensitive.
"""
from __future__ import annotations

import importlib
import io
from contextlib import redirect_stdout
from unittest.mock import patch

import pytest

import Kutuphane_Yonetim_sistemi_Son as kys


@pytest.fixture(autouse=True)
def _reset_module_state():
    """Reset the module-level library and active user between tests."""
    original_library = list(kys.kutuphane)
    original_user = kys.aktif_kullanici

    kys.kutuphane.clear()
    kys.aktif_kullanici = kys.PremiumKullanici("Test Kullanicisi")

    yield

    kys.kutuphane.clear()
    kys.kutuphane.extend(original_library)
    kys.aktif_kullanici = original_user


# ---------------------------------------------------------------------------
# Kitap
# ---------------------------------------------------------------------------
class TestKitap:
    def test_init_defaults_to_available(self):
        kitap = kys.Kitap("Suç ve Ceza", "Dostoyevski", 1866)

        assert kitap.kitap_adi == "Suç ve Ceza"
        assert kitap.yazar == "Dostoyevski"
        assert kitap.yil == 1866
        assert kitap.musait is True

    def test_str_available(self):
        kitap = kys.Kitap("Simyacı", "Coelho", 1988)

        assert str(kitap) == "Simyacı - Coelho (1988) [Müsait]"

    def test_str_when_borrowed(self):
        kitap = kys.Kitap("Simyacı", "Coelho", 1988)
        kitap.musait = False

        assert str(kitap) == "Simyacı - Coelho (1988) [Ödünç Verildi]"

    def test_repr_matches_str(self):
        kitap = kys.Kitap("Beyaz Diş", "London", 1906)

        assert repr(kitap) == str(kitap)


# ---------------------------------------------------------------------------
# Kullanici / PremiumKullanici
# ---------------------------------------------------------------------------
class TestKullanici:
    def test_init(self):
        user = kys.Kullanici("Ada")

        assert user.isim == "Ada"
        assert user.alinan_kitaplar == []

    def test_odunc_al_available_book(self, capsys):
        user = kys.Kullanici("Ada")
        kitap = kys.Kitap("1984", "Orwell", 1949)

        user.odunc_al(kitap)

        captured = capsys.readouterr().out
        assert kitap in user.alinan_kitaplar
        assert kitap.musait is False
        assert "1984" in captured and "alındı" in captured

    def test_odunc_al_unavailable_book(self, capsys):
        user = kys.Kullanici("Ada")
        kitap = kys.Kitap("1984", "Orwell", 1949)
        kitap.musait = False

        user.odunc_al(kitap)

        captured = capsys.readouterr().out
        assert user.alinan_kitaplar == []
        assert kitap.musait is False
        assert "müsait değil" in captured.lower()


class TestPremiumKullanici:
    def test_is_subclass_of_kullanici(self):
        assert issubclass(kys.PremiumKullanici, kys.Kullanici)

    def test_odunc_al_delegates_to_super_when_under_limit(self):
        user = kys.PremiumKullanici("Gökçe")
        kitap = kys.Kitap("Sefiller", "Hugo", 1862)

        user.odunc_al(kitap)

        assert kitap in user.alinan_kitaplar
        assert kitap.musait is False

    def test_odunc_al_blocks_when_limit_reached(self, capsys):
        user = kys.PremiumKullanici("Gökçe")
        # Simulate an already-full premium account.
        user.alinan_kitaplar = [
            kys.Kitap(f"Kitap {i}", "Yazar", 2000 + i) for i in range(5)
        ]
        new_kitap = kys.Kitap("Fazlalık", "Yazar", 2020)

        user.odunc_al(new_kitap)

        captured = capsys.readouterr().out
        assert new_kitap not in user.alinan_kitaplar
        assert new_kitap.musait is True
        assert "Premium limit" in captured


# ---------------------------------------------------------------------------
# Module level helper functions
# ---------------------------------------------------------------------------
class TestKitapEkle:
    def test_appends_to_library(self, capsys):
        assert kys.kutuphane == []

        kys.kitap_ekle("Kürk Mantolu Madonna", "Sabahattin Ali", 1943)

        assert len(kys.kutuphane) == 1
        added = kys.kutuphane[0]
        assert isinstance(added, kys.Kitap)
        assert added.kitap_adi == "Kürk Mantolu Madonna"
        assert added.yazar == "Sabahattin Ali"
        assert added.yil == 1943
        assert added.musait is True
        assert "eklendi" in capsys.readouterr().out


class TestListele:
    def test_prints_every_book(self, capsys):
        kys.kutuphane.extend(
            [
                kys.Kitap("A", "Yazar1", 1990),
                kys.Kitap("B", "Yazar2", 2005),
            ]
        )

        kys.listele()

        output = capsys.readouterr().out
        assert "A - Yazar1 (1990) [Müsait]" in output
        assert "B - Yazar2 (2005) [Müsait]" in output

    def test_empty_library_produces_no_output(self, capsys):
        kys.listele()

        assert capsys.readouterr().out == ""


class TestMusaitOlanlar:
    def test_only_available_books_printed(self, capsys):
        available = kys.Kitap("Var", "Yazar", 2010)
        borrowed = kys.Kitap("Yok", "Yazar", 2011)
        borrowed.musait = False
        kys.kutuphane.extend([available, borrowed])

        kys.musait_olanlar()

        output = capsys.readouterr().out.strip()
        assert "Var" in output
        assert "Yok" not in output


class TestYeniKitaplar:
    def test_filters_by_year_threshold(self, capsys):
        eski = kys.Kitap("Eski", "Yazar", 1950)
        sinirda = kys.Kitap("Sınır", "Yazar", 2000)
        yeni = kys.Kitap("Yeni", "Yazar", 2021)
        kys.kutuphane.extend([eski, sinirda, yeni])

        kys.yeni_kitaplar(2000)

        output = capsys.readouterr().out
        assert "Eski" not in output
        assert "Sınır" in output
        assert "Yeni" in output


class TestKitapIsimleriniAl:
    def test_maps_to_names_only(self, capsys):
        kys.kutuphane.extend(
            [
                kys.Kitap("Alpha", "Yazar", 2000),
                kys.Kitap("Beta", "Yazar", 2001),
            ]
        )

        kys.kitap_isimlerini_al()

        output = capsys.readouterr().out.strip()
        assert "Alpha" in output and "Beta" in output
        # The mapped result should be a plain list of names, not Kitap reprs.
        assert "Müsait" not in output


# ---------------------------------------------------------------------------
# ana_menu – exercised by feeding scripted inputs through ``builtins.input``.
# ---------------------------------------------------------------------------
def _run_menu(inputs):
    """Run ``ana_menu`` with a scripted sequence of user inputs."""
    it = iter(inputs)
    buf = io.StringIO()
    with patch("builtins.input", lambda *_args, **_kwargs: next(it)):
        with redirect_stdout(buf):
            kys.ana_menu()
    return buf.getvalue()


class TestAnaMenu:
    def test_option_7_exits_immediately(self):
        output = _run_menu(["7"])

        assert "KÜTÜPHANE YÖNETİM SİSTEMİ" in output

    def test_option_1_adds_book(self):
        _run_menu(["1", "Dune", "Herbert", "1965", "7"])

        assert len(kys.kutuphane) == 1
        assert kys.kutuphane[0].kitap_adi == "Dune"
        assert kys.kutuphane[0].yil == 1965

    def test_option_2_lists_books(self):
        kys.kutuphane.append(kys.Kitap("Listelenen", "Yazar", 2010))

        output = _run_menu(["2", "7"])

        assert "Listelenen" in output

    def test_option_3_shows_available_books(self):
        a = kys.Kitap("Var", "Yazar", 2010)
        b = kys.Kitap("Yok", "Yazar", 2011)
        b.musait = False
        kys.kutuphane.extend([a, b])

        output = _run_menu(["3", "7"])

        assert "Var" in output
        assert "Yok" not in output

    def test_option_4_filters_post_2000(self):
        kys.kutuphane.extend(
            [
                kys.Kitap("Eski", "Yazar", 1980),
                kys.Kitap("Yeni", "Yazar", 2010),
            ]
        )

        output = _run_menu(["4", "7"])

        assert "Yeni" in output
        assert "Eski" not in output

    def test_option_5_prints_names(self):
        kys.kutuphane.append(kys.Kitap("Sadece İsim", "Yazar", 2015))

        output = _run_menu(["5", "7"])

        assert "Sadece İsim" in output

    def test_option_6_borrows_matching_book(self):
        target = kys.Kitap("Aranan", "Yazar", 2015)
        other = kys.Kitap("Baska", "Yazar", 2016)
        kys.kutuphane.extend([other, target])

        _run_menu(["6", "Aranan", "7"])

        assert target.musait is False
        assert target in kys.aktif_kullanici.alinan_kitaplar
        assert other.musait is True

    def test_option_6_with_no_match_is_noop(self):
        kitap = kys.Kitap("Baska", "Yazar", 2016)
        kys.kutuphane.append(kitap)

        _run_menu(["6", "Olmayan", "7"])

        assert kitap.musait is True
        assert kys.aktif_kullanici.alinan_kitaplar == []

    def test_invalid_selection_loops_until_exit(self):
        # A non-matching selection should be silently ignored, then "7" exits.
        output = _run_menu(["99", "7"])

        # Menu header should appear at least twice (initial + after invalid choice).
        assert output.count("KÜTÜPHANE YÖNETİM SİSTEMİ") >= 2


def test_module_reimport_does_not_start_menu():
    """Importing the module must not trigger the interactive menu."""
    # If the ``if __name__ == "__main__"`` guard is missing, reloading the
    # module would block on ``input`` and fail the test.  We assert that the
    # reload completes cleanly and exposes the expected public names.
    reloaded = importlib.reload(kys)

    assert hasattr(reloaded, "Kitap")
    assert hasattr(reloaded, "Kullanici")
    assert hasattr(reloaded, "PremiumKullanici")
    assert hasattr(reloaded, "ana_menu")
