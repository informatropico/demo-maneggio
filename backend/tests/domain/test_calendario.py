"""Task 1: calendario delle Passeggiate (R1, R2, R13, N3, N4)."""

from datetime import date, datetime

from maneggio.domain.passeggiata.calendario import (
    CAPIENZA,
    FINESTRA_GIORNI,
    FUSO_ORARIO,
    Passeggiata,
    Turno,
    calendario,
    oggi_in_italia,
)

LUNEDI_21_DICEMBRE = date(2026, 12, 21)


def test_capienza_e_finestra() -> None:
    assert CAPIENZA == 8
    assert FINESTRA_GIORNI == 56


def test_ogni_sabato_e_domenica_ci_sono_2_passeggiate_una_per_turno() -> None:
    passeggiate = calendario(LUNEDI_21_DICEMBRE)

    assert all(p.data.weekday() in (5, 6) for p in passeggiate)
    sabato_9 = [p for p in passeggiate if p.data == date(2027, 1, 9)]
    assert sabato_9 == [
        Passeggiata(date(2027, 1, 9), Turno.NOVE),
        Passeggiata(date(2027, 1, 9), Turno.UNDICI),
    ]


def test_turni_e_orari() -> None:
    assert Turno.NOVE.etichetta == "9:00–10:30"
    assert Turno.UNDICI.etichetta == "11:00–12:30"


def test_finestra_di_8_settimane_esempio_a3() -> None:
    passeggiate = calendario(LUNEDI_21_DICEMBRE)

    assert passeggiate[0] == Passeggiata(date(2026, 12, 26), Turno.NOVE)
    assert passeggiate[-1] == Passeggiata(date(2027, 2, 14), Turno.UNDICI)
    assert len(passeggiate) == 32
    assert all(p.data != date(2027, 2, 20) for p in passeggiate)


def test_le_festivita_compaiono_nella_slice_1_esempio_a4() -> None:
    santo_stefano = date(2026, 12, 26)

    assert any(p.data == santo_stefano for p in calendario(LUNEDI_21_DICEMBRE))


def test_oggi_compreso_nella_finestra() -> None:
    sabato = date(2027, 1, 2)

    assert calendario(sabato)[0] == Passeggiata(sabato, Turno.NOVE)
    assert Passeggiata(sabato, Turno.NOVE).e_nella_finestra(sabato)


def test_fuori_finestra_esempio_b4() -> None:
    assert not Passeggiata(date(2027, 2, 20), Turno.NOVE).e_nella_finestra(LUNEDI_21_DICEMBRE)
    assert Passeggiata(date(2027, 2, 14), Turno.UNDICI).e_nella_finestra(LUNEDI_21_DICEMBRE)
    assert not Passeggiata(date(2026, 12, 20), Turno.NOVE).e_nella_finestra(LUNEDI_21_DICEMBRE)


def test_solo_sabato_e_domenica_sono_in_calendario() -> None:
    assert Passeggiata(date(2027, 1, 9), Turno.NOVE).e_in_calendario()
    assert not Passeggiata(date(2027, 1, 8), Turno.NOVE).e_in_calendario()


def test_gia_iniziata_esempi_b2_b3() -> None:
    passeggiata = Passeggiata(date(2027, 1, 3), Turno.NOVE)

    assert passeggiata.e_iniziata(datetime(2027, 1, 3, 9, 20, tzinfo=FUSO_ORARIO))
    assert passeggiata.e_iniziata(datetime(2027, 1, 3, 9, 0, tzinfo=FUSO_ORARIO))
    assert not passeggiata.e_iniziata(datetime(2027, 1, 3, 8, 55, tzinfo=FUSO_ORARIO))


def test_inizio_in_ora_italiana_anche_con_ora_legale_n3() -> None:
    inverno = Passeggiata(date(2027, 1, 9), Turno.NOVE).inizio
    estate = Passeggiata(date(2027, 3, 28), Turno.NOVE).inizio

    assert inverno.isoformat() == "2027-01-09T09:00:00+01:00"
    assert estate.isoformat() == "2027-03-28T09:00:00+02:00"


def test_gia_iniziata_confrontando_istanti_in_utc_n3() -> None:
    passeggiata = Passeggiata(date(2027, 3, 28), Turno.NOVE)

    assert passeggiata.e_iniziata(datetime.fromisoformat("2027-03-28T07:00:00+00:00"))
    assert not passeggiata.e_iniziata(datetime.fromisoformat("2027-03-28T06:59:00+00:00"))


def test_oggi_e_il_giorno_italiano_n4() -> None:
    # 23:30 UTC del 20 dicembre è già il 21 dicembre in Italia.
    adesso = datetime.fromisoformat("2026-12-20T23:30:00+00:00")

    assert oggi_in_italia(adesso) == LUNEDI_21_DICEMBRE
    assert calendario(oggi_in_italia(adesso))[-1].data == date(2027, 2, 14)
