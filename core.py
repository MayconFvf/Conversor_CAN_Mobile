print("### CORE.PY CORRETO CARREGOU ###")

# core.py
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

# ===== CONSTANTES =====
TIPO_DIF_ZERO = 0
TIPO_IGUAL_VALOR = 1
TIPO_HORIMETRO = 2

PWM_DEFAULT = {"S1": 16, "S2": 255, "S3": 255, "S4": 16, "S5": 255}
VALORES_PWM = [8, 16, 32, 64, 128, 255]
SAIDAS_PWM = ["S1", "S2", "S3", "S4", "S5"]

MAPA_ADAPTAVEL = {
    1: None,
    2: "Banco",
    3: "Banco",
    4: "Hidráulico",
    5: "Movimento"
}

SAIDAS = {1: "Movimento", 3: "Banco", 4: "Hidráulico"}
SAIDAS_TO_VAL = {"Movimento": 1, "Banco": 3, "Hidráulico": 4}

LOG_TXT = {0: "Dif. Zero", 1: "Igual Valor", 2: "Horímetro"}

@dataclass
class Resumo:
    id_hex: str = "-"
    bits_txt: str = "-"
    vals_txt: str = "-"
    log_txt: str = "-"
    andor_txt: str = "-"

def hex_to_dec(v: str) -> int:
    v = (v or "").strip().lower()
    if v.startswith("0x"):
        v = v[2:]
    return int(v, 16)

def completar(lista: List[int], tamanho: int = 4) -> List[int]:
    if not lista:
        return [0] * tamanho
    while len(lista) < tamanho:
        lista.append(lista[-1])
    return lista[:tamanho]

def extrair_bits_para_edicao(bits_salvos: List[int]) -> List[int]:
    bits_salvos = list(bits_salvos or [])
    if not bits_salvos:
        return []

    for tamanho in range(1, len(bits_salvos) + 1):
        prefixo = bits_salvos[:tamanho]
        if completar(prefixo.copy(), len(bits_salvos)) == bits_salvos:
            return prefixo

    return bits_salvos

def linha_saida(id_, pwm, var_bit, var_log, cmp, bits, refs, logs, vel) -> str:
    dados = [id_, pwm, var_bit, var_log, cmp, *bits, *refs, *logs, vel]
    return ",".join(map(str, dados)) + "||"

def linha_default(pwm: int, vel: int) -> str:
    return linha_saida(1, pwm, 0, 0, 0, [0,0,0,0], [0,0,0,0], [0,0,0], vel)

def substituir_pwm(linha: str, novo_pwm: int) -> str:
    partes = linha.split(",")
    partes[1] = str(novo_pwm)
    return ",".join(partes)

def calcular_pwm_final(pwm_saida: List[str], pwm_valores: List[int]) -> Dict[str, int]:
    pwm = dict(PWM_DEFAULT)
    for i in range(5):
        saida = pwm_saida[i]
        valor = pwm_valores[i]
        if saida in SAIDAS_PWM and valor in VALORES_PWM:
            pwm[saida] = valor
    return pwm

def mapeamento_completo(saidas_geradas: Dict[str, str]) -> bool:
    for nome in ["Movimento", "Banco", "Hidráulico"]:
        linha = saidas_geradas.get(nome, "")
        if not linha.strip():
            return False
    return True

def atualizar_resumo(tipo_saida: str, id_base: int, bits: List[int], valores: List[int], tipo_logica: int, var_bit: Optional[int]=None) -> Resumo:
    id_hex = f"0x{id_base:03X}"
    if tipo_logica == TIPO_HORIMETRO and var_bit is not None:
        bits_txt = f"Horímetro → Bit {var_bit}"
    else:
        bits_txt = ", ".join(map(str, bits))
    vals_txt = ", ".join(f"0x{v:02X}" for v in valores)
    return Resumo(id_hex=id_hex, bits_txt=bits_txt, vals_txt=vals_txt, log_txt=LOG_TXT[tipo_logica])

def parse_linha_para_edicao(linha: str) -> Tuple[int,int,int,int,int,List[int],List[int],List[int]]:
    """
    Retorna:
      base_id_dec, pwm, var_bit, var_log, cmp, bits(4), refs(4), logs(3)
    """
    partes = linha.replace("||", "").split(",")
    base_id = int(partes[0])
    pwm = int(partes[1])
    var_bit = int(partes[2])
    var_log = int(partes[3])
    cmp = int(partes[4])
    bits = [int(x) for x in partes[5:9]]
    refs = [int(x) for x in partes[9:13]]
    logs = [int(x) for x in partes[13:16]] if len(partes) >= 16 else [1, 1, 1]
    return base_id, pwm, var_bit, var_log, cmp, bits, refs, logs

def gerar_saida_individual(
    saidas_geradas: Dict[str, str],
    fab: str, modelo: str, ano: str,
    vel: int, base_id_hex: str, tipo_logica: int,
    bits_selecionados: List[int],
    refs_hex_txt: str,
    saida_nome: str,
    modo_edicao: bool,
    andor_flags: Optional[List[int]] = None,
) -> Tuple[Dict[str,str], Resumo]:
    print("CORE recebeu andor_flags:", andor_flags)
    print("CORE bits_selecionados:", bits_selecionados, "tipo_logica:", tipo_logica)


    # validações iguais às suas
    if not saida_nome:
        raise ValueError("Selecione Movimento, Banco ou Hidráulico antes de adicionar.")

    if not fab or not modelo or not ano:
        raise ValueError("Fabricante, Nome e Ano são obrigatórios.")

    base_id = hex_to_dec(base_id_hex)

    # bits
    if tipo_logica != TIPO_HORIMETRO and not bits_selecionados:
        raise ValueError("Selecione pelo menos 1 bit antes de adicionar a saída.")

    if tipo_logica == TIPO_HORIMETRO:
        bits_fixos = [0,0,0,0]
    else:
        bits_fixos = completar(list(bits_selecionados))

    # refs
    refs = completar([hex_to_dec(x) for x in (refs_hex_txt or "").split()])

    # bloqueio de saída já mapeada (só se não estiver em edição)
    if saidas_geradas.get(saida_nome, "").strip() and not modo_edicao:
        raise ValueError(
            f"A saída '{saida_nome}' já foi mapeada.\nUse EDITAR no resumo para alterar."
        )

    var_bit = var_log = cmp = 0
    if tipo_logica == TIPO_HORIMETRO:
        if not bits_selecionados:
            raise ValueError("Selecione um bit para o horímetro.")
        var_bit = bits_selecionados[0]
        var_log = 1
    elif tipo_logica == TIPO_IGUAL_VALOR:
        cmp = 1
    
    # AND/OR: 1 = OR, 0 = AND (3 últimos números)
    if andor_flags is None:
        logs = [1, 1, 1]
    else:
        logs = [(1 if int(x) == 1 else 0) for x in andor_flags[:3]]
        while len(logs) < 3:
            logs.append(1)
    print("CORE logs finais:", logs)


    # regras específicas como no seu código
    if saida_nome == "Movimento":
        linha = linha_saida(base_id, 0, var_bit, var_log, cmp, bits_fixos, refs, logs, vel)
    elif saida_nome == "Banco":
        linha = linha_saida(base_id, 0, var_bit, var_log, cmp, bits_fixos, refs, logs, vel)
    elif saida_nome == "Hidráulico":
        linha = linha_saida(base_id, 0, var_bit, var_log, cmp, bits_fixos, refs, logs, vel)
    else:
        raise ValueError("Saída inválida.")

    saidas_geradas = dict(saidas_geradas)
    saidas_geradas[saida_nome] = linha

    resumo = atualizar_resumo(
        saida_nome, base_id, bits_fixos, refs, tipo_logica,
        var_bit if tipo_logica == TIPO_HORIMETRO else None
    )
    # texto do AND/OR (só faz sentido se tiver 2+ bits e não for horímetro)
    def flag_txt(v): 
        return "OR" if v == 1 else "AND"

    if tipo_logica == TIPO_HORIMETRO:
        resumo.andor_txt = "Horímetro (não usa AND/OR)"
    else:
        qtd = len(bits_selecionados)
        if qtd <= 1:
            resumo.andor_txt = "-"
        elif qtd == 2:
            resumo.andor_txt = f"{flag_txt(logs[0])}"
        elif qtd == 3:
            resumo.andor_txt = f"{flag_txt(logs[0])}, {flag_txt(logs[1])}"
        else:
            resumo.andor_txt = f"{flag_txt(logs[0])}, {flag_txt(logs[1])}, {flag_txt(logs[2])}"

    return saidas_geradas, resumo

def gerar_string_final(
    saidas_geradas: Dict[str,str],
    fab: str, modelo: str, ano: str,
    vel: int,
    versao_normal: bool,
    pwm_saida: List[str],
    pwm_valores: List[int]
) -> Tuple[str, str]:
    pwm_final = calcular_pwm_final(pwm_saida, pwm_valores)

    def aplicar_pwm(linha: str, pwm: int) -> str:
        if not linha.strip():
            return linha_default(pwm, vel)
        partes = linha.split(",")
        partes[1] = str(pwm)
        return ",".join(partes)

    linhas: List[str] = []
    if versao_normal:
        linhas = [
            aplicar_pwm(saidas_geradas.get("Movimento",""), pwm_final["S1"]),
            linha_saida(1, pwm_final["S2"], 0,0,0, [0,0,0,0],[0,0,0,0],[0,0,0], vel),
            aplicar_pwm(saidas_geradas.get("Banco",""), pwm_final["S3"]),
            aplicar_pwm(saidas_geradas.get("Hidráulico",""), pwm_final["S4"]),
            linha_saida(1, pwm_final["S5"], 0,0,0, [0,0,0,0],[0,0,0,0],[0,0,0], vel),
        ]
        versao_txt = "NORMAL"
    else:
        for pos in range(1,6):
            destino = MAPA_ADAPTAVEL[pos]
            pwm = pwm_final[f"S{pos}"]
            if destino and saidas_geradas.get(destino, "").strip():
                linhas.append(aplicar_pwm(saidas_geradas[destino], pwm))
            else:
                linhas.append(linha_default(pwm, vel))
        versao_txt = "ADAPTÁVEL"

    texto_final = "".join(linhas)
    cabecalho = f"{fab} - {modelo} {ano}\nVersão: {versao_txt}\n"
    return versao_txt, cabecalho + texto_final
