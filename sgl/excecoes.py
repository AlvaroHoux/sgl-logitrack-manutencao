"""Exceções de domínio do Sistema de Gestão Logística (SGL)."""


class SGLError(Exception):
    """Exceção base para erros do domínio SGL."""


class ErroValidacaoPedido(SGLError):
    """Lançada quando os parâmetros de entrada do pedido ou cotação são inválidos."""


class ModalidadeInvalidaError(SGLError):
    """Lançada quando a modalidade de frete solicitada não está registrada."""


class LimiteModalidadeExcedidoError(SGLError):
    """Lançada quando peso ou distância violam os limites operacionais da modalidade."""


class TransicaoStatusInvalidaError(SGLError):
    """Lançada quando se tenta realizar uma transição de estado proibida."""


class PedidoNaoEncontradoError(SGLError):
    """Lançada quando o identificador do pedido não existe no repositório."""
