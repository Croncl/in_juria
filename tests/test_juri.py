"""Partes determinísticas do júri: travas da triagem, quesitos, explicação, placar e kappa."""
from collections import Counter

import pytest

import avaliar
import multiagente as m
from schema import Tese, Triagem


def triagem(**kw) -> Triagem:
    base = dict(crime="homicídio simples", motivo="crime doloso contra a vida", competencia_juri=True,
                reu="Mirela", fato="a morte do primo a facadas durante a festa.",
                teses_defesa=[Tese(nome="legítima defesa", fato="o primo a atacou com uma garrafa")],
                etiquetas=["Conflitos", "familia"])
    return Triagem(**{**base, **kw})


def test_limpar_descarta_tese_vazia_e_etiqueta_fora_do_vocabulario():
    t = m.limpar(triagem(teses_defesa=[Tese(nome="outra", fato="Nenhuma tese se aplica"),
                                       Tese(nome="legítima defesa", fato="ela foi atacada")],
                         etiquetas=["conflitos", "conflito", "inexistente_xyz"] + m.VOCABULARIO[:6]))
    assert [x.fato for x in t.teses_defesa] == ["ela foi atacada"]
    assert all(e in m.VOCABULARIO for e in t.etiquetas)
    assert len(t.etiquetas) <= 5 and len(t.etiquetas) == len(set(t.etiquetas))
    assert not t.fato.endswith(".")


def test_quesitos_seguem_cpp_483():
    q = m.quesitos_(m.limpar(triagem()))
    assert q == ["Está provado o fato: a morte do primo a facadas durante a festa?",
                 "Foi Mirela quem o praticou?", "O jurado absolve o acusado?"]


def test_explicacao_leiga_sem_artigos_e_com_a_tese_do_caso():
    e = m.explicar(m.limpar(triagem()))
    assert "Legítima defesa, que quer dizer" in e and "o primo a atacou" in e
    assert "art." not in e.lower() and "CP-" not in e and "CPP" not in e
    assert "na dúvida, decide-se a favor do réu" in e


def test_explicacao_sem_tese():
    assert "não levanta nenhuma tese" in m.explicar(m.limpar(triagem(teses_defesa=[])))


def test_toda_tese_da_lista_fechada_tem_sentido_leigo():
    nomes = set(Tese.model_fields["nome"].annotation.__args__) - {"outra"}
    assert nomes == set(m.TESE_LEIGA)


@pytest.mark.parametrize("votos, venc, frac", [
    (["culpado"] * 7, "culpado", 1.0),
    (["culpado"] * 4 + ["inocente"] * 3, "culpado", 4 / 7),
    (["culpado"] * 3 + ["inocente"] * 3, "inocente", 0.5),   # empate (jurado faltante): pró-réu
])
def test_placar(votos, venc, frac):
    v, f, _ = m.placar([{"veredicto": x} for x in votos])
    assert v == venc and f == pytest.approx(frac)


def test_4x3_conta_como_dividido():
    assert 4 / 7 < m.CONSENSO <= 5 / 7


def test_kappa_unanime_e_dividido():
    unanimes = [Counter(culpado=7), Counter(inocente=7)]
    k, p = avaliar.fleiss_kappa(unanimes)
    assert k == pytest.approx(1.0) and p == pytest.approx(1.0)
    k2, _ = avaliar.fleiss_kappa([Counter(culpado=4, inocente=3)] * 4)
    assert k2 < 0


def test_kappa_ignora_juri_incompleto():
    assert avaliar.fleiss_kappa([Counter(culpado=4, inocente=2)]) == (None, None)


def test_kappa_valor_conhecido():
    # Fleiss (1971), conta à mão: 3 casos, 7 jurados
    tabs = [Counter(culpado=7), Counter(culpado=6, inocente=1), Counter(inocente=7)]
    k, _ = avaliar.fleiss_kappa(tabs)
    p_i = [1, (36 + 1 - 7) / 42, 1]
    p_bar = sum(p_i) / 3
    p_c = 13 / 21
    p_e = p_c ** 2 + (1 - p_c) ** 2
    assert k == pytest.approx((p_bar - p_e) / (1 - p_e))


def test_explicacao_orienta_sem_mandar_condenar():
    e = m.explicar(m.limpar(triagem()))
    assert "o réu é condenado" not in e and "pergunta é livre" in e


def test_voto_do_jurado_traz_impressao_antes_do_veredicto():
    from schema import VotoJurado
    campos = list(VotoJurado.model_fields)
    assert campos.index("impressao") < campos.index("justificativa") < campos.index("veredicto")
