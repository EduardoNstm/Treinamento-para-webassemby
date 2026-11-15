# JALA UNIVERSITY

## SOFTWARE ENGINEERING

### LINGUAGEM DE PROGRAMAÇÃO

**EDUARDO NASCIMENTO DO MONTE**

**TAREFA 2 — COMPREENDENDO O POLIMORFISMO**


---

## Sumário

1. Objetivo e metodologia
2. Modelagem e implementação
3. Resultado da execução
4. Análise do polimorfismo
5. Reflexão
6. Conclusão

---

# Compreendendo o polimorfismo

## 1. Objetivo e metodologia

O objetivo desta atividade foi demonstrar como diferentes objetos podem responder à mesma operação de maneiras próprias. Para isso, implementei em Python um modelo simples de notificações com três canais: e-mail, SMS e notificação push.

As notificações não se conectam a serviços externos. Cada implementação de `send(message)` apenas imprime no console o canal utilizado e a mensagem recebida, conforme permitido pelo enunciado. A execução utiliza o mesmo texto para os três objetos, permitindo comparar os comportamentos sem alterar a função responsável por solicitar o envio.

## 2. Modelagem e implementação

| Elemento | Responsabilidade |
|---|---|
| `Notification` | Classe abstrata que define o método comum `send(message)`. |
| `EmailNotification` | Implementa `send` e apresenta a mensagem identificada como e-mail. |
| `SMSNotification` | Implementa `send` e apresenta a mensagem identificada como SMS. |
| `PushNotification` | Implementa `send` e apresenta a mensagem identificada como notificação push. |
| `notifyUser(notification, message)` | Recebe uma notificação e chama seu método `send`, sem conhecer os detalhes do canal. |

A classe abstrata foi criada com `ABC` e `@abstractmethod`. Esse contrato exige que cada subclasse concreta forneça sua própria implementação de `send`. Assim, todas as classes concretas podem ser usadas pela função `notifyUser` por meio da mesma operação.

O fluxo principal cria uma lista tipada com uma instância de cada canal e percorre essa lista. Para cada objeto, chama `notifyUser(canal, mensagem)`. A função não contém condicionais para verificar se recebeu e-mail, SMS ou push; ela depende apenas do contrato comum.

O código-fonte completo está em [`notificacoes.py`](notificacoes.py).

## 3. Resultado da execução

O programa foi executado com a mensagem `Sua atividade foi atualizada.`. Cada classe apresentou a mesma mensagem com a identificação do seu canal:

```text
E-mail: Sua atividade foi atualizada.
SMS: Sua atividade foi atualizada.
Notificação push: Sua atividade foi atualizada.
```

### Evidência da execução

![Saída real do programa de notificações](evidencias/saida-execucao.svg)

Saída de console salva em [`evidencias/saida-execucao.txt`](evidencias/saida-execucao.txt).

Para repetir a execução na raiz do repositório:

```bash
python3 tarefas/polimorfismo/notificacoes.py
```

## 4. Análise do polimorfismo

O polimorfismo acontece quando a mesma chamada de método produz comportamentos diferentes conforme o tipo concreto do objeto. Neste exemplo, a instrução `notification.send(message)` é única dentro de `notifyUser`, mas cada classe executa sua própria versão de `send`.

Esse formato reduz o acoplamento entre a função que solicita o envio e os detalhes de cada canal. Para adicionar outro tipo de notificação, como uma notificação em aplicativo, seria possível criar uma nova subclasse de `Notification` e implementar `send`, sem modificar `notifyUser`.

## 5. Reflexão

**1. O que permite que `notifyUser` funcione com diferentes tipos?**

As classes concretas seguem o contrato definido por `Notification`: todas disponibilizam o método `send(message)`. A função recebe uma notificação por esse contrato e chama o método comum; o objeto recebido determina qual implementação será executada.

**2. O que aconteceria se cada notificação tivesse um nome de método diferente em vez de `send`?**

A função não teria uma operação única para chamar. Seria necessário verificar o tipo do objeto e escolher entre nomes diferentes, ou adaptar cada classe para oferecer uma interface comum. Isso aumentaria as dependências entre `notifyUser` e as classes concretas e exigiria alterar a função ao incluir um novo canal.

**3. Onde ocorre o polimorfismo neste exemplo?**

Ocorre na chamada `notification.send(message)` dentro de `notifyUser`. A chamada é a mesma para os três objetos; a implementação escolhida em tempo de execução varia entre e-mail, SMS e push.

## 6. Conclusão

A atividade demonstrou que uma classe base pode estabelecer um contrato comum para objetos com implementações diferentes. A função `notifyUser` não precisa conhecer a classe concreta recebida, o que permite reutilizar a mesma lógica para vários canais e facilita a extensão do programa.

Neste exemplo, o polimorfismo tornou a chamada de envio independente do canal. A solução também mostrou a importância de manter a mesma assinatura de método entre as classes: esse padrão torna o comportamento mais previsível e reduz alterações necessárias quando um novo tipo de notificação é adicionado.

## Arquivos da atividade

- [`notificacoes.py`](notificacoes.py): implementação das classes e da função de envio.
- [`README.md`](README.md): instruções de execução e respostas resumidas às perguntas.
- [`evidencias/`](evidencias/): registro textual e imagem da execução.
