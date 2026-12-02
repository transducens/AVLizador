"""Etiquetador: Apertium per defecte, spaCy amb AVLIZADOR_ETIQUETADOR=spacy
(30/11/2026, vore `rules/apertium.py`)."""

import pytest

from avlizador.traductor_cat_val.rules import apertium, marca_noms_propis, pos_tagger, tokenize

FRASE = "Les informacions ofertes a través d'aquest mitjà tenen caràcter il·lustratiu."


def _ofertes():
    toks = tokenize(FRASE)
    marca_noms_propis(toks)
    pos_tagger.etiqueta(toks)
    return next((t.pos, t.verb_form) for t in toks if t.surface == "ofertes")


@pytest.mark.skipif(not apertium.disponible(), reason="sense Apertium")
def test_apertium_per_defecte(monkeypatch):
    monkeypatch.delenv("AVLIZADOR_ETIQUETADOR", raising=False)
    assert _ofertes() == ("ADJ", "Part")  # spaCy no hi veu el participi


def test_spacy_amb_variable(monkeypatch):
    monkeypatch.setenv("AVLIZADOR_ETIQUETADOR", "spacy")
    assert _ofertes() == ("ADJ", "")


@pytest.mark.skipif(not apertium.disponible(), reason="sense Apertium")
def test_fitxers_compilats_illegibles(monkeypatch, tmp_path):
    """Si les eines no llegixen els fitxers compilats (02/12/2026: van en el
    repositori, i unes eines d'una altra versió poden no llegir-los), no es
    pot trencar la traducció: Apertium no està disponible i etiqueta spaCy."""
    for nom in apertium.FITXERS:
        (tmp_path / nom).write_bytes(b"\x00no es un fitxer d'Apertium\n" * 50)
    monkeypatch.setenv("AVLIZADOR_APERTIUM_DIR", str(tmp_path))
    monkeypatch.delenv("AVLIZADOR_ETIQUETADOR", raising=False)
    monkeypatch.setattr(apertium, "_CARREGAT", False)
    monkeypatch.setattr(apertium, "_CADENES", None)
    monkeypatch.setattr(pos_tagger, "_AVIS_SENSE_APERTIUM", False)
    assert not apertium.disponible()
    with pytest.warns(UserWarning, match="Apertium"):
        assert _ofertes() == ("ADJ", "")  # el resultat d'spaCy


def test_copia_del_paquet_al_dia():
    """Els fitxers compilats del paquet (`data/apertium/`) són els
    d'`apertium/apertium-cat/` (02/12/2026; els copia `scripts/sync_data.py`)."""
    from pathlib import Path

    font = Path(__file__).resolve().parents[1] / "apertium" / "apertium-cat"
    if not font.is_dir():
        pytest.skip("sense el repositori (paquet instal·lat)")
    for nom in apertium.FITXERS:
        assert (apertium.DIR_PAQUET / nom).read_bytes() == (font / nom).read_bytes(), nom
