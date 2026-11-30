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
