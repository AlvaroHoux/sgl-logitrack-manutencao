"""Utilitários de conformidade com a LGPD para mascaramento de dados pessoais."""

import re


def mascarar_cpf(cpf: str) -> str:
    """Mascara um CPF mantendo apenas os 6 dígitos centrais (ex.: ***.456.789-**)."""
    digitos = re.sub(r"\D", "", cpf or "")
    if len(digitos) != 11:
        return "***.***.***-**"
    return f"***.{digitos[3:6]}.{digitos[6:9]}-**"


def mascarar_email(email: str) -> str:
    """Mascara um endereço de e-mail preservando até 2 caracteres do usuário."""
    usuario, _, dominio = (email or "").strip().partition("@")
    if not all((usuario, dominio)):
        return "***@***"
    tamanho_prefixo = 1 if len(usuario) <= 2 else 2
    return f"{usuario[:tamanho_prefixo]}***@{dominio}"
