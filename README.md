# PDV Backend

Backend para PDV em Django 6, Django REST Framework e PostgreSQL.

## Estrutura

- `config/`: settings, URLs, ASGI e WSGI.
- `apps/`: apps de dominio do sistema.
- `core/`: bases tecnicas reutilizaveis.
- `common/`: utilitarios pequenos e genericos.
- `tests/`: suporte para testes compartilhados e integracao.

## Padrao dos Apps

Cada app segue o mesmo formato:

- `models.py`: entidades persistidas do dominio.
- `services.py`: regras e fluxos de negocio.
- `repositories.py`: operacoes de escrita no banco.
- `selectors.py`: consultas e leituras otimizadas.
- `serializers.py`: contratos de entrada e saida da API.
- `views.py`: camada HTTP fina.
- `urls.py`: rotas do app.
- `permissions.py`: permissoes especificas do dominio.
- `tests/`: testes por camada.

## Status Atual

A fundacao arquitetural foi criada. Ainda nao ha regras de negocio, models de dominio ou endpoints completos.

## Proximos Passos

1. Criar e ativar ambiente virtual.
2. Instalar dependencias do `pyproject.toml`.
3. Configurar PostgreSQL e variaveis de ambiente.
4. Rodar `python3 manage.py check`.
5. Iniciar implementacao por `companies` e `accounts`.
