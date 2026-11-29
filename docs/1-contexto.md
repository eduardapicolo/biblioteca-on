# 1. Contexto

## O problema e para quem

Bibliotecas pequenas (escolares, universitárias ou de bairro) costumam controlar empréstimos em
planilhas. Isso gera dois problemas: o mesmo livro ser emprestado para duas pessoas e a multa
de atraso ser calculada na mão, de formas diferentes para cada tipo de leitor. O BibliotecaOn é
um sistema para o bibliotecário registrar empréstimos e devoluções, cobrar multa pelo perfil do
leitor (aluno, professor ou visitante) e manter uma fila de espera para livros emprestados,
avisando o próximo da fila quando o livro volta.

## Escopo

**Entra:**

- Cadastro e listagem de livros e membros (com perfil).
- Empréstimo com prazo de 14 dias e devolução, com multa por perfil.
- Reserva de livros emprestados e aviso ao primeiro da fila na devolução.
- API HTTP (FastAPI), persistência em SQLite e execução em Docker.
- Logs estruturados, métricas simples e health check.

**Fica de fora:**

- Autenticação e controle de acesso (qualquer cliente da API pode chamar tudo).
- Interface gráfica. A interação é pela API e pela documentação interativa em `/docs`.
- Envio real de e-mail e SMS. Os canais apenas registram a mensagem em log.
- Renovação de empréstimo, pagamento de multa e relatórios.

Este projeto é novo (não é o Projeto Integrador do grupo).
