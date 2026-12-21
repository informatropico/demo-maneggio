"""Task 2: regole della Prenotazione nel dominio (R5-R12)."""

from dataclasses import replace
from datetime import date, datetime

import pytest

from maneggio.domain.passeggiata.calendario import FUSO_ORARIO, Passeggiata, Turno
from maneggio.domain.passeggiata.prenotazione import (
    DatiOspite,
    DatiPartecipante,
    Motivo,
    RichiestaPrenotazione,
    valida_richiesta,
)

ADESSO = datetime(2026, 12, 21, 10, 0, tzinfo=FUSO_ORARIO)
SABATO_9_ORE_9 = Passeggiata(date(2027, 1, 9), Turno.NOVE)

LAURA = DatiOspite(
    nome="Laura",
    cognome="Bianchi",
    data_nascita=date(1985, 3, 12),
    telefono="333 1234567",
    email="laura.bianchi@example.com",
)
MARCO = DatiPartecipante("Marco", "Bianchi", date(1983, 7, 4))
SOFIA = DatiPartecipante("Sofia", "Bianchi", date(2017, 5, 22))


def richiesta(**modifiche: object) -> RichiestaPrenotazione:
    base = RichiestaPrenotazione(
        passeggiata=SABATO_9_ORE_9,
        ospite=LAURA,
        altri_partecipanti=(MARCO, SOFIA),
        informativa_accettata=True,
    )
    return replace(base, **modifiche)  # type: ignore[arg-type]


def motivi(r: RichiestaPrenotazione, *, annullata: bool = False) -> set[Motivo]:
    return {e.motivo for e in valida_richiesta(r, adesso=ADESSO, annullata=annullata)}


def test_prenotazione_valida_esempio_c1() -> None:
    r = richiesta()

    assert valida_richiesta(r, adesso=ADESSO, annullata=False) == []
    assert len(r.partecipanti) == 3


def test_l_ospite_e_sempre_il_primo_partecipante_r8() -> None:
    primo = richiesta().partecipanti[0]

    assert primo == DatiPartecipante("Laura", "Bianchi", date(1985, 3, 12))


def test_email_mancante_esempio_c3() -> None:
    errori = valida_richiesta(
        richiesta(ospite=replace(LAURA, email="  ")), adesso=ADESSO, annullata=False
    )

    assert [(e.motivo, e.campo) for e in errori] == [(Motivo.DATO_MANCANTE, "ospite.email")]


def test_telefono_mancante_r7() -> None:
    assert motivi(richiesta(ospite=replace(LAURA, telefono=""))) == {Motivo.DATO_MANCANTE}


def test_email_non_valida_r7() -> None:
    assert motivi(richiesta(ospite=replace(LAURA, email="laura.example.com"))) == {
        Motivo.EMAIL_NON_VALIDA
    }


def test_nome_o_cognome_mancante_indica_il_partecipante_r7() -> None:
    errori = valida_richiesta(
        richiesta(altri_partecipanti=(replace(MARCO, cognome=""),)),
        adesso=ADESSO,
        annullata=False,
    )

    assert [(e.motivo, e.campo) for e in errori] == [
        (Motivo.DATO_MANCANTE, "partecipanti.1.cognome")
    ]


def test_data_di_nascita_nel_futuro_r7() -> None:
    errori = valida_richiesta(
        richiesta(altri_partecipanti=(replace(MARCO, data_nascita=date(2030, 1, 1)),)),
        adesso=ADESSO,
        annullata=False,
    )

    assert [(e.motivo, e.campo) for e in errori] == [
        (Motivo.DATA_NASCITA_FUTURA, "partecipanti.1.data_nascita")
    ]


def test_massimo_8_partecipanti_esempio_c4() -> None:
    otto_altri = tuple(DatiPartecipante(f"P{i}", "Rossi", date(1990, 1, 1)) for i in range(8))

    assert motivi(richiesta(altri_partecipanti=otto_altri)) == {Motivo.TROPPI_PARTECIPANTI}
    assert motivi(richiesta(altri_partecipanti=otto_altri[:7])) == set()


def test_solo_l_ospite_basta_r9() -> None:
    assert motivi(richiesta(altri_partecipanti=())) == set()


def test_informativa_non_accettata_esempio_c5() -> None:
    assert motivi(richiesta(informativa_accettata=False)) == {Motivo.INFORMATIVA_NON_ACCETTATA}


def test_passeggiata_annullata_esempio_b1() -> None:
    assert motivi(richiesta(), annullata=True) == {Motivo.PASSEGGIATA_ANNULLATA}


def test_passeggiata_gia_iniziata_esempio_b2() -> None:
    domenica_3_ore_9 = Passeggiata(date(2027, 1, 3), Turno.NOVE)
    alle_9_20 = datetime(2027, 1, 3, 9, 20, tzinfo=FUSO_ORARIO)

    errori = valida_richiesta(
        richiesta(passeggiata=domenica_3_ore_9), adesso=alle_9_20, annullata=False
    )

    assert {e.motivo for e in errori} == {Motivo.PASSEGGIATA_INIZIATA}


def test_prenotabile_fino_all_inizio_esempio_b3() -> None:
    domenica_3_ore_9 = Passeggiata(date(2027, 1, 3), Turno.NOVE)
    alle_8_55 = datetime(2027, 1, 3, 8, 55, tzinfo=FUSO_ORARIO)

    assert (
        valida_richiesta(richiesta(passeggiata=domenica_3_ore_9), adesso=alle_8_55, annullata=False)
        == []
    )


def test_oltre_8_settimane_esempio_b4() -> None:
    sabato_20_febbraio = Passeggiata(date(2027, 2, 20), Turno.NOVE)

    assert motivi(richiesta(passeggiata=sabato_20_febbraio)) == {Motivo.FUORI_FINESTRA}


def test_giorno_non_in_calendario() -> None:
    venerdi = Passeggiata(date(2027, 1, 8), Turno.NOVE)

    assert motivi(richiesta(passeggiata=venerdi)) == {Motivo.NON_IN_CALENDARIO}


def test_piu_errori_insieme_vengono_riportati_tutti() -> None:
    r = richiesta(ospite=replace(LAURA, email=""), informativa_accettata=False)

    assert motivi(r) == {Motivo.DATO_MANCANTE, Motivo.INFORMATIVA_NON_ACCETTATA}


@pytest.mark.parametrize(
    ("ospite", "campo"),
    [(replace(LAURA, nome=""), "nome"), (replace(LAURA, cognome=""), "cognome")],
)
def test_dati_dell_ospite_obbligatori(ospite: DatiOspite, campo: str) -> None:
    errori = valida_richiesta(richiesta(ospite=ospite), adesso=ADESSO, annullata=False)

    assert [(e.motivo, e.campo) for e in errori] == [(Motivo.DATO_MANCANTE, f"ospite.{campo}")]


def test_data_di_nascita_mancante_r7() -> None:
    errori = valida_richiesta(
        richiesta(altri_partecipanti=(replace(MARCO, data_nascita=None),)),
        adesso=ADESSO,
        annullata=False,
    )

    assert [(e.motivo, e.campo) for e in errori] == [
        (Motivo.DATO_MANCANTE, "partecipanti.1.data_nascita")
    ]
