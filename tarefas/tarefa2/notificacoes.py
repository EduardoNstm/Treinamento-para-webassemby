"""Exemplo de polimorfismo com diferentes tipos de notificação."""

from abc import ABC, abstractmethod


class Notification(ABC):
    """Contrato comum para todos os canais de notificação."""

    @abstractmethod
    def send(self, message: str) -> None:
        """Envia ou apresenta a mensagem pelo canal específico."""
        raise NotImplementedError


class EmailNotification(Notification):
    def send(self, message: str) -> None:
        print(f"E-mail: {message}")


class SMSNotification(Notification):
    def send(self, message: str) -> None:
        print(f"SMS: {message}")


class PushNotification(Notification):
    def send(self, message: str) -> None:
        print(f"Notificação push: {message}")


def notifyUser(notification: Notification, message: str) -> None:
    """Solicita o envio sem precisar conhecer o canal concreto."""
    notification.send(message)


def main() -> None:
    canais: list[Notification] = [
        EmailNotification(),
        SMSNotification(),
        PushNotification(),
    ]
    mensagem = "Sua atividade foi atualizada."

    for canal in canais:
        notifyUser(canal, mensagem)


if __name__ == "__main__":
    main()
