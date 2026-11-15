# Tarefa — Compreendendo o polimorfismo

O relatório completo está em [`relatorio.md`](relatorio.md).
As evidências da execução estão em [`evidencias/`](evidencias/).

## Implementação

A atividade foi implementada em Python usando uma classe abstrata `Notification` como contrato. O método abstrato `send(message)` é implementado por `EmailNotification`, `SMSNotification` e `PushNotification`. A função `notifyUser(notification, message)` recebe qualquer uma dessas classes e chama o mesmo método.

## Como executar

Na raiz do repositório:

```bash
python3 tarefas/polimorfismo/notificacoes.py
```

Saída esperada:

```text
E-mail: Sua atividade foi atualizada.
SMS: Sua atividade foi atualizada.
Notificação push: Sua atividade foi atualizada.
```

## Reflexão

1. **O que permite que `notifyUser` funcione com diferentes tipos?**

   As três classes concretas herdam de `Notification` e implementam o método `send` com a mesma assinatura. Por isso, `notifyUser` pode receber qualquer uma delas e usar o contrato comum.

2. **O que aconteceria se cada notificação tivesse um nome de método diferente em vez de `send`?**

   A função não poderia chamar uma operação comum. Seria necessário verificar o tipo recebido e chamar um método diferente para cada classe, ou criar adaptadores para padronizar a interface. Isso aumentaria o acoplamento e dificultaria incluir novos canais.

3. **Onde ocorre o polimorfismo neste exemplo?**

   O polimorfismo ocorre quando `notifyUser` chama `notification.send(message)`: a mesma chamada executa a implementação definida pela classe concreta do objeto recebido. A função permanece igual enquanto o comportamento varia entre e-mail, SMS e push.
