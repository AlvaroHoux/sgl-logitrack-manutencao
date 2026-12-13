"""Abstrações e implementações padrão de auditoria e notificação (DIP)."""

from abc import ABC, abstractmethod
from datetime import datetime


class LoggerAuditoria(ABC):
    """Interface de registro de eventos de auditoria sem acoplamento global."""

    @abstractmethod
    def registrar(self, nivel: str, mensagem: str) -> None:
        """Registra uma mensagem de auditoria associada a um nível (INFO/ERRO/STATUS)."""

    @abstractmethod
    def obter_logs(self) -> list[str]:
        """Retorna cópia da lista de registros gravados."""


class LoggerAuditoriaMemoria(LoggerAuditoria):
    """Implementação em memória isolada por instância para logs de auditoria."""

    def __init__(self) -> None:
        self._logs: list[str] = []

    def registrar(self, nivel: str, mensagem: str) -> None:
        timestamp = datetime.now().isoformat(timespec="seconds")
        self._logs.append(f"[{nivel.upper()}] {timestamp} - {mensagem}")

    def obter_logs(self) -> list[str]:
        return list(self._logs)


class NotificadorCliente(ABC):
    """Interface de notificação de eventos ao cliente."""

    @abstractmethod
    def notificar_pedido_criado(self, email: str, id_pedido: str) -> None:
        """Envia confirmação de criação de pedido para o cliente."""


class NotificadorEmailConsole(NotificadorCliente):
    """Notificador simples em saída padrão para ambientes CLI e desenvolvimento."""

    def notificar_pedido_criado(self, email: str, id_pedido: str) -> None:
        print(f"Enviando e-mail para {email}: Seu pedido {id_pedido} foi registrado!")
