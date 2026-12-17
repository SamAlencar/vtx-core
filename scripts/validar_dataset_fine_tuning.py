#!/usr/bin/env python3
"""Validador fail-closed do registro pedido -> ação no IFC (VTX-162).

Contrato em knowledge/engenharia/ia/dataset-fine-tuning.md. Um registro só
entra no dataset futuro se passar inteiro: esquema exato (sem campo extra),
consentimento explícito vigente (ou sintético sem titular), anonimização
aplicada, nenhum identificador pessoal detectável e retenção dentro do
teto. Erros devolvem só caminho e código, nunca o valor recusado.

Uso: python scripts/validar_dataset_fine_tuning.py arquivo.json
O arquivo pode conter um registro (objeto) ou vários (lista de objetos).
Saída 0 = válido; 1 = recusado; 2 = uso/arquivo inválido.
"""

import json
import re
import sys
from datetime import date, datetime

VERSAO_ESQUEMA = 1
RETENCAO_MAXIMA_DIAS = 731

CAMPOS_RAIZ = {
    "versao_esquema",
    "id_registro",
    "origem",
    "pedido",
    "contexto_ifc",
    "acao",
    "resultado",
    "consentimento",
    "anonimizacao",
    "metadados",
}
ORIGENS = {"sintetico", "consentido"}
CANAIS = {"chat", "api", "sintetico"}
ESQUEMAS_IFC = {"IFC2X3", "IFC4", "IFC4X3"}
DISCIPLINAS = {
    "arquitetura",
    "estrutura",
    "hidrossanitario",
    "eletrica",
    "mecanica",
    "coordenacao",
    "outra",
}
TIPOS_ACAO = {"funcao_dominio", "correcao_humana"}
ESTADOS_RESULTADO = {"aceito", "corrigido", "rejeitado", "erro"}
VALIDACOES_IFC = {"aprovado", "reprovado", "nao_executado"}
ESTADOS_CONSENTIMENTO = {
    "concedido",
    "sintetico_sem_titular",
    "revogado",
    "ausente",
}
ROTULOS = {"ouro", "prata", "descartar"}

# Chave com nome de identificador pessoal nunca entra, em nenhum nível de
# parametros/propriedades: o dataset guarda pedido, contexto e ação, não
# quem pediu nem de quem é o projeto.
CHAVES_PROIBIDAS = {
    "nome",
    "nome_cliente",
    "cliente",
    "email",
    "e_mail",
    "cpf",
    "cnpj",
    "rg",
    "telefone",
    "celular",
    "endereco",
    "usuario",
    "usuario_id",
    "conta",
    "conta_id",
    "projeto_nome",
    "empresa",
    "responsavel",
    "autor",
    "global_id",
    "guid",
    "senha",
    "token",
    "chave",
    "segredo",
}

PADROES_IDENTIFICADOR = (
    ("email", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")),
    ("cpf_formatado", re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")),
    ("cnpj_formatado", re.compile(r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b")),
    ("telefone", re.compile(r"\(\d{2}\)\s?9?\d{4}-\d{4}\b")),
    ("url", re.compile(r"https?://", re.IGNORECASE)),
)
RE_ID = re.compile(r"^[a-z0-9][a-z0-9-]{7,63}$")
RE_CHAVE = re.compile(r"^[a-z][a-z0-9_]*$")
RE_FUNCAO = re.compile(r"^[a-z][a-z0-9_]*$")
RE_TIPO_IFC = re.compile(r"^Ifc[A-Za-z]+$")
RE_REF_ANONIMA = re.compile(r"^elem-\d{4}$")
RE_VERSAO = re.compile(r"^\d+\.\d+\.\d+$")


def _data(valor):
    if not isinstance(valor, str):
        return None
    try:
        return date.fromisoformat(valor)
    except ValueError:
        return None


def _instante(valor):
    if not isinstance(valor, str):
        return None
    try:
        return datetime.fromisoformat(valor.replace("Z", "+00:00"))
    except ValueError:
        return None


def _texto(valor, minimo, maximo):
    return (
        isinstance(valor, str)
        and minimo <= len(valor.strip()) <= maximo
        and valor == valor.strip()
    )


def _campos_exatos(objeto, esperados, caminho, erros):
    if not isinstance(objeto, dict):
        erros.append(f"{caminho}:tipo_invalido")
        return False
    for campo in sorted(set(objeto) - esperados):
        erros.append(f"{caminho}.{campo}:campo_fora_do_esquema")
    for campo in sorted(esperados - set(objeto)):
        erros.append(f"{caminho}.{campo}:campo_ausente")
    return set(objeto) == esperados


def _varrer_texto(valor, caminho, erros):
    for nome, padrao in PADROES_IDENTIFICADOR:
        if padrao.search(valor):
            erros.append(f"{caminho}:identificador_pessoal_{nome}")


def _varrer_livre(valor, caminho, erros, profundidade=0):
    """Parametros/propriedades: JSON raso, chave limpa, sem identificador."""
    if profundidade > 4:
        erros.append(f"{caminho}:profundidade_excedida")
        return
    if isinstance(valor, dict):
        for chave, item in valor.items():
            if not isinstance(chave, str) or not RE_CHAVE.match(chave):
                erros.append(f"{caminho}:chave_fora_do_esquema")
                continue
            if chave in CHAVES_PROIBIDAS:
                erros.append(f"{caminho}.{chave}:chave_identificadora_proibida")
            _varrer_livre(item, f"{caminho}.{chave}", erros, profundidade + 1)
    elif isinstance(valor, list):
        if len(valor) > 100:
            erros.append(f"{caminho}:lista_excedida")
        for indice, item in enumerate(valor):
            _varrer_livre(item, f"{caminho}[{indice}]", erros, profundidade + 1)
    elif isinstance(valor, str):
        if len(valor) > 500:
            erros.append(f"{caminho}:texto_excedido")
        _varrer_texto(valor, caminho, erros)
    elif isinstance(valor, bool) or valor is None:
        return
    elif isinstance(valor, (int, float)):
        return
    else:
        erros.append(f"{caminho}:tipo_invalido")


def validar_registro(registro):
    """Devolve a lista de erros (caminho:código); vazia = registro válido."""
    erros = []
    if not _campos_exatos(registro, CAMPOS_RAIZ, "registro", erros):
        return erros

    if registro["versao_esquema"] != VERSAO_ESQUEMA or isinstance(
        registro["versao_esquema"], bool
    ):
        erros.append("registro.versao_esquema:versao_nao_suportada")
    if not isinstance(registro["id_registro"], str) or not RE_ID.match(
        registro["id_registro"]
    ):
        erros.append("registro.id_registro:formato_invalido")
    origem = registro["origem"]
    if origem not in ORIGENS:
        erros.append("registro.origem:valor_fora_do_esquema")

    pedido = registro["pedido"]
    if _campos_exatos(pedido, {"texto", "idioma", "canal"}, "pedido", erros):
        if not _texto(pedido["texto"], 1, 2000):
            erros.append("pedido.texto:texto_invalido")
        else:
            _varrer_texto(pedido["texto"], "pedido.texto", erros)
        if pedido["idioma"] != "pt-BR":
            erros.append("pedido.idioma:valor_fora_do_esquema")
        if pedido["canal"] not in CANAIS:
            erros.append("pedido.canal:valor_fora_do_esquema")

    contexto = registro["contexto_ifc"]
    campos_contexto = {"esquema_ifc", "disciplina", "unidades", "elementos"}
    if _campos_exatos(contexto, campos_contexto, "contexto_ifc", erros):
        if contexto["esquema_ifc"] not in ESQUEMAS_IFC:
            erros.append("contexto_ifc.esquema_ifc:valor_fora_do_esquema")
        if contexto["disciplina"] not in DISCIPLINAS:
            erros.append("contexto_ifc.disciplina:valor_fora_do_esquema")
        if contexto["unidades"] != "mm":
            erros.append("contexto_ifc.unidades:valor_fora_do_esquema")
        elementos = contexto["elementos"]
        if not isinstance(elementos, list) or len(elementos) > 50:
            erros.append("contexto_ifc.elementos:tipo_invalido")
        else:
            refs = set()
            for indice, elemento in enumerate(elementos):
                caminho = f"contexto_ifc.elementos[{indice}]"
                campos = {"tipo", "ref_anonima", "propriedades"}
                if not _campos_exatos(elemento, campos, caminho, erros):
                    continue
                if not isinstance(elemento["tipo"], str) or not RE_TIPO_IFC.match(
                    elemento["tipo"]
                ):
                    erros.append(f"{caminho}.tipo:formato_invalido")
                ref = elemento["ref_anonima"]
                if not isinstance(ref, str) or not RE_REF_ANONIMA.match(ref):
                    erros.append(f"{caminho}.ref_anonima:formato_invalido")
                elif ref in refs:
                    erros.append(f"{caminho}.ref_anonima:duplicada")
                refs.add(ref)
                if not isinstance(elemento["propriedades"], dict):
                    erros.append(f"{caminho}.propriedades:tipo_invalido")
                else:
                    _varrer_livre(
                        elemento["propriedades"], f"{caminho}.propriedades", erros
                    )

    acao = registro["acao"]
    campos_acao = {"tipo", "funcao", "versao_esquema_funcao", "parametros"}
    if _campos_exatos(acao, campos_acao, "acao", erros):
        if acao["tipo"] not in TIPOS_ACAO:
            erros.append("acao.tipo:valor_fora_do_esquema")
        if not isinstance(acao["funcao"], str) or not RE_FUNCAO.match(
            acao["funcao"]
        ):
            erros.append("acao.funcao:formato_invalido")
        if not isinstance(acao["versao_esquema_funcao"], str) or not RE_VERSAO.match(
            acao["versao_esquema_funcao"]
        ):
            erros.append("acao.versao_esquema_funcao:formato_invalido")
        if not isinstance(acao["parametros"], dict):
            erros.append("acao.parametros:tipo_invalido")
        else:
            _varrer_livre(acao["parametros"], "acao.parametros", erros)

    resultado = registro["resultado"]
    campos_resultado = {"estado", "validacao_ifc", "correcao"}
    if _campos_exatos(resultado, campos_resultado, "resultado", erros):
        if resultado["estado"] not in ESTADOS_RESULTADO:
            erros.append("resultado.estado:valor_fora_do_esquema")
        if resultado["validacao_ifc"] not in VALIDACOES_IFC:
            erros.append("resultado.validacao_ifc:valor_fora_do_esquema")
        correcao = resultado["correcao"]
        if resultado["estado"] == "corrigido":
            if not _texto(correcao, 1, 1000):
                erros.append("resultado.correcao:obrigatoria_quando_corrigido")
            else:
                _varrer_texto(correcao, "resultado.correcao", erros)
        elif correcao is not None:
            erros.append("resultado.correcao:somente_quando_corrigido")

    consentimento = registro["consentimento"]
    campos_consentimento = {
        "estado",
        "versao_termo",
        "registrado_em",
        "escopo",
        "opt_out_disponivel",
    }
    if _campos_exatos(
        consentimento, campos_consentimento, "consentimento", erros
    ):
        estado = consentimento["estado"]
        if estado not in ESTADOS_CONSENTIMENTO:
            erros.append("consentimento.estado:valor_fora_do_esquema")
        if consentimento["opt_out_disponivel"] is not True:
            erros.append("consentimento.opt_out_disponivel:opt_out_obrigatorio")
        escopo = consentimento["escopo"]
        if (
            not isinstance(escopo, list)
            or not escopo
            or len(set(escopo)) != len(escopo)
            or not set(escopo) <= {"fine_tuning", "avaliacao"}
        ):
            erros.append("consentimento.escopo:escopo_invalido")
        elif "fine_tuning" not in escopo:
            erros.append("consentimento.escopo:sem_fine_tuning")
        if origem == "consentido":
            if estado != "concedido":
                erros.append("consentimento.estado:sem_consentimento_vigente")
            if not _texto(consentimento["versao_termo"], 1, 40):
                erros.append("consentimento.versao_termo:obrigatoria")
            if _data(consentimento["registrado_em"]) is None:
                erros.append("consentimento.registrado_em:data_invalida")
        elif origem == "sintetico":
            if estado != "sintetico_sem_titular":
                erros.append("consentimento.estado:sintetico_sem_titular_exigido")
            if consentimento["versao_termo"] is not None:
                erros.append("consentimento.versao_termo:sintetico_sem_termo")
            if consentimento["registrado_em"] is not None:
                erros.append("consentimento.registrado_em:sintetico_sem_data")
            if not str(registro["id_registro"]).startswith("sintetico-"):
                erros.append("registro.id_registro:sintetico_exige_prefixo")
            if isinstance(pedido, dict) and pedido.get("canal") != "sintetico":
                erros.append("pedido.canal:sintetico_exige_canal_sintetico")

    anonimizacao = registro["anonimizacao"]
    campos_anonimizacao = {"aplicada", "metodo", "verificado_em"}
    if _campos_exatos(anonimizacao, campos_anonimizacao, "anonimizacao", erros):
        if anonimizacao["aplicada"] is not True:
            erros.append("anonimizacao.aplicada:anonimizacao_obrigatoria")
        if anonimizacao["metodo"] != "remocao_e_pseudonimizacao_v1":
            erros.append("anonimizacao.metodo:valor_fora_do_esquema")
        if _data(anonimizacao["verificado_em"]) is None:
            erros.append("anonimizacao.verificado_em:data_invalida")

    metadados = registro["metadados"]
    campos_metadados = {
        "criado_em",
        "modelo",
        "versao_prompt",
        "retencao_ate",
        "qualidade",
    }
    if _campos_exatos(metadados, campos_metadados, "metadados", erros):
        criado = _instante(metadados["criado_em"])
        if criado is None:
            erros.append("metadados.criado_em:instante_invalido")
        modelo = metadados["modelo"]
        if modelo is not None and not _texto(modelo, 1, 80):
            erros.append("metadados.modelo:texto_invalido")
        elif isinstance(modelo, str):
            _varrer_texto(modelo, "metadados.modelo", erros)
        if not _texto(metadados["versao_prompt"], 1, 40):
            erros.append("metadados.versao_prompt:texto_invalido")
        retencao = _data(metadados["retencao_ate"])
        if retencao is None:
            erros.append("metadados.retencao_ate:data_invalida")
        elif criado is not None:
            dias = (retencao - criado.date()).days
            if dias < 0 or dias > RETENCAO_MAXIMA_DIAS:
                erros.append("metadados.retencao_ate:fora_do_teto_de_retencao")
        qualidade = metadados["qualidade"]
        campos_qualidade = {"revisado_por_humano", "rotulo"}
        if _campos_exatos(qualidade, campos_qualidade, "metadados.qualidade", erros):
            if not isinstance(qualidade["revisado_por_humano"], bool):
                erros.append("metadados.qualidade.revisado_por_humano:tipo_invalido")
            if qualidade["rotulo"] not in ROTULOS:
                erros.append("metadados.qualidade.rotulo:valor_fora_do_esquema")
            if qualidade["rotulo"] == "ouro":
                if qualidade["revisado_por_humano"] is not True:
                    erros.append("metadados.qualidade.rotulo:ouro_exige_revisao_humana")
                if isinstance(resultado, dict) and (
                    resultado.get("estado") not in {"aceito", "corrigido"}
                    or resultado.get("validacao_ifc") != "aprovado"
                ):
                    erros.append(
                        "metadados.qualidade.rotulo:ouro_exige_resultado_validado"
                    )
            if isinstance(resultado, dict) and resultado.get("estado") in {
                "rejeitado",
                "erro",
            }:
                if qualidade["rotulo"] != "descartar":
                    erros.append(
                        "metadados.qualidade.rotulo:rejeitado_ou_erro_e_descartar"
                    )

    return erros


def main(argv):
    if len(argv) != 2:
        print("uso: validar_dataset_fine_tuning.py arquivo.json", file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as arquivo:
            conteudo = json.load(arquivo)
    except (OSError, ValueError):
        print("arquivo_invalido", file=sys.stderr)
        return 2
    registros = conteudo if isinstance(conteudo, list) else [conteudo]
    if not registros:
        print("lista_vazia")
        return 1
    recusados = 0
    for indice, registro in enumerate(registros):
        erros = validar_registro(registro)
        if erros:
            recusados += 1
            for erro in erros:
                print(f"registro[{indice}] {erro}")
    if recusados:
        print(f"recusados: {recusados} de {len(registros)}")
        return 1
    print(f"validos: {len(registros)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
