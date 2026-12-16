# Piloto de comunicação e entrega — Lista de tarefas local

Objetivo: comprovar que agentes Maestri distintos constroem, executam e revisam um produto original, sem depender do líder fazer tudo. Trilha: site. Use projeto separado, dados sintéticos, sem backend remoto, login ou publicação. O site deve ser utilizável no navegador.

## Contrato de teste
- R-01: adicionar uma tarefa de texto não vazio; lista mostra item.
- R-02: texto vazio não cria tarefa.
- R-03: remover tarefa individual.
- R-04: após recarregar, a lista persiste localmente (localStorage).
- R-05: fluxo funciona no viewport de 390×844, sem overflow horizontal.
- R-06: entrada tem rótulo acessível e ações de adicionar/remover são botões; integração de teste usa data-testid abaixo.

Para o teste reutilizável, use data-testid="task-input" na entrada, "task-add" no botão, "task-item" em cada item e "task-remove" no botão de remover dentro dele. Não construa o app apenas para satisfazer seletor: o comportamento deve ser real.

## Divisão
- Maestro: contrato, tarefas, cotas, canvas e registros. Não escreve o app.
- Builder: implementa app local, instruções e build.
- QA/Revisor: conta/terminal independente, roda testes próprios, registra evidência separada, aponta problemas.
- Maestro: integra relatório com nomes reais, mensagens de delegação/resposta e execução dos gates.

## Aceite
Prove comunicação, checkout, arquivos produzidos pelo builder, teste de navegador, revisão por outro agente, execução dos fluxos, e artefatos de evidência no projeto privado. Aprovação só após testes obrigatórios. Não use prints fictícios.
