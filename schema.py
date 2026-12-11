from typing import Literal
from pydantic import BaseModel, Field


class Voto(BaseModel):
    """Voto de um jurado sobre um caso hipotético. Justificativa ANTES do veredicto."""
    justificativa: str = Field(description="no máximo três frases, apoiadas nos fatos do caso e nas fontes")
    veredicto: Literal["culpado", "inocente"]
    certeza: int = Field(ge=0, le=100, description="percentual de certeza no veredicto (0 a 100); a dúvida é 100 - certeza")
    fontes: list[str] = Field(description="identificadores das fontes usadas, ex.: CP-121, CPP-483")


class Triagem(BaseModel):
    """Análise do juiz-presidente (supervisor) antes de convocar o júri."""
    crime: str = Field(description="crime imputado, ex.: homicídio qualificado tentado")
    # motivo ANTES da decisão (como a justificativa no Voto): com a decisão primeiro, o modelo
    # chegou a escrever "atrai a competência do júri" e marcar competencia_juri=false (c21).
    motivo: str = Field(description="uma frase: por que o caso é ou não da competência do júri")
    competencia_juri: bool = Field(description="true se for crime DOLOSO contra a vida (CF-5-XXXVIII)")
    quesitos: list[str] = Field(description="perguntas aos jurados na ordem do CPP-483: materialidade, autoria, absolvição")


class Avaliacao(BaseModel):
    """Nota do LLM-as-judge para a justificativa."""
    comentario: str = Field(description="uma ou duas frases")
    cita_fonte_pertinente: bool
    coerente_com_veredicto: bool
    sem_fatos_inventados: bool
    nota: int = Field(ge=1, le=5)
