"""Testes unitários para mascaramento de dados LGPD (Ticket #3)."""

from sgl.lgpd import mascarar_cpf, mascarar_email


def test_mascarar_cpf_formatado_e_somente_digitos():
    assert mascarar_cpf("123.456.789-00") == "***.456.789-**"
    assert mascarar_cpf("12345678900") == "***.456.789-**"


def test_mascarar_cpf_invalido():
    assert mascarar_cpf("123") == "***.***.***-**"
    assert mascarar_cpf("") == "***.***.***-**"


def test_mascarar_email_padrao_curto_e_invalido():
    assert mascarar_email("maria.silva@logitrack.com") == "ma***@logitrack.com"
    assert mascarar_email("jo@empresa.com") == "j***@empresa.com"
    assert mascarar_email("a@empresa.com") == "a***@empresa.com"
    assert mascarar_email("email_invalido") == "***@***"
    assert mascarar_email("@dominio.com") == "***@***"
