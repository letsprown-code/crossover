# ia.post · Regras para agentes de IA

Vale para qualquer IA que trabalhe nesta pasta. Siga também o [AGENTS.md da raiz](../AGENTS.md).

1. **Leia antes:** [README.md](README.md), [regras/regras-de-negocio.md](regras/regras-de-negocio.md) e [decisoes/README.md](decisoes/README.md).
2. **A pasta diz a etapa.** Rascunho vai para `discovery/`. Só a Letícia aprova o que vai para `docs/`, por pull request.
3. **Regra de negócio tem código e fonte.** Regra nova entra no fim do grupo, com o próximo número. Regra que muda não é apagada: ganha "Substituída por RN-XXX".
4. **Decisão não se apaga.** A nova diz a data e o que substitui.
5. **Sem fonte, não entra.** O que é suposição fica marcado **[validar]**.
6. **Nada de dado real.** Marcas, pessoas e posts são fictícios. Nunca grave senha, token, chave de API, CPF, CNPJ ou identificador de conta.
7. **Arquitetura:** respeite as regras de [arquitetura/README.md](arquitetura/README.md), principalmente o filtro por conta em toda consulta (ADR-002) e a regra de nunca publicar duas vezes (ADR-003).
8. **Revisão de spec:** use o SpecGuard contra `regras/`. A saída vai para `revisoes/`, com a data no nome do arquivo.
