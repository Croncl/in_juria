from typing import Literal
from pydantic import BaseModel, Field


class Voto(BaseModel):
    """Voto de um jurado sobre um caso hipotético. Justificativa ANTES do veredicto."""
    justificativa: str = Field(description="no máximo três frases, apoiadas nos fatos do caso e nas fontes")
    veredicto: Literal["culpado", "inocente"]
    certeza: int = Field(ge=0, le=100, description="percentual de certeza no veredicto (0 a 100); a dúvida é 100 - certeza")
    fontes: list[str] = Field(description="identificadores das fontes usadas, ex.: CP-121, CPP-483")


class VotoJurado(BaseModel):
    """Voto de um jurado LEIGO (arquitetura 3): decide pelos fatos, pela explicação do
    juiz-presidente e pela própria consciência (íntima convicção), sem artigos de lei."""
    # impressão ANTES da justificativa e do veredicto (13/12/2026): obriga o perfil a entrar no
    # raciocínio; só com "fatos", os 7 jurados davam a mesma justificativa técnica.
    impressao: str = Field(description="uma ou duas frases, em primeira pessoa: o que neste caso mais mexeu "
                                       "com você como pessoa (sua história, seus valores, um sentimento)")
    justificativa: str = Field(description="no máximo três frases, em linguagem simples: por que você vota "
                                           "assim, juntando os fatos e a sua impressão")
    veredicto: Literal["culpado", "inocente"]
    certeza: int = Field(ge=0, le=100, description="percentual de certeza no veredicto (0 a 100); a dúvida é 100 - certeza")


TESES = Literal["legítima defesa", "estado de necessidade", "estrito cumprimento do dever legal",
                "exercício regular de direito", "dúvida sobre a autoria", "coação irresistível",
                "doença mental", "outra"]


class Tese(BaseModel):
    nome: TESES = Field(description="tese de defesa que o caso levanta")
    fato: str = Field(description="uma frase: o fato do caso em que a tese se apoia, sem opinar se procede")


class Triagem(BaseModel):
    """Análise do juiz-presidente (supervisor) antes de convocar o júri.

    Só o que é do caso vem do modelo; quesitos (CPP-483) e o esqueleto da explicação aos
    jurados (CPP-484) são fixos por lei e montados em código (multiagente.quesitos/explicar).
    Com o qwen3.5:4b, quesitos e explicação livres saíam errados (3º quesito trocado em c30) ou
    vazios ("Vou explicar cada pergunta..." em c29), e os jurados leigos erravam por isso."""
    crime: str = Field(description="crime imputado, ex.: homicídio qualificado tentado")
    # motivo ANTES da decisão (como a justificativa no Voto): com a decisão primeiro, o modelo
    # chegou a escrever "atrai a competência do júri" e marcar competencia_juri=false (c21).
    motivo: str = Field(description="uma frase: por que o caso é ou não da competência do júri")
    competencia_juri: bool = Field(description="true se for crime DOLOSO contra a vida (CF-5-XXXVIII)")
    reu: str = Field(description="nome do acusado, ex.: Mirela")
    fato: str = Field(description="o fato imputado em poucas palavras, sem o nome do réu e sem adjetivos, "
                                  "ex.: a morte do primo a facadas durante a festa")
    teses_defesa: list[Tese] = Field(description="teses de defesa que os fatos do caso levantam; lista vazia se nenhuma")
    etiquetas: list[str] = Field(description="de 2 a 5 temas da lista dada que descrevem as situações humanas do caso")



class Avaliacao(BaseModel):
    """Nota do LLM-as-judge para a justificativa."""
    comentario: str = Field(description="uma ou duas frases")
    cita_fonte_pertinente: bool
    coerente_com_veredicto: bool
    sem_fatos_inventados: bool
    nota: int = Field(ge=1, le=5)
