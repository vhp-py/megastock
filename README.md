# MegaStock

Sistema web de requisição de materiais para almoxarifado. O gestor registra
a requisição para um colaborador, o almoxarifado é notificado e, ao aceitar,
o estoque é descontado automaticamente.

Feito com **Python 3.12+ e Django 6.0**, banco **SQLite**, sem Docker.
O documento de requisitos está em `PRD.pdf`.

---

## 1. Rodando em desenvolvimento (Windows)

Pré-requisito: Python 3.12 ou mais novo (`python --version`).

```bat
cd C:\Users\<voce>\Documents\megastock
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

copy .env.example .env
:: abra o .env e deixe DJANGO_DEBUG=True

python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo
python manage.py runserver
```

Acesse <http://127.0.0.1:8000>.

O comando `seed_demo` (só funciona com `DJANGO_DEBUG=True`) cria setores,
gestores, produtos e três usuários de teste, todos com a senha
`megastock123`:

| Usuário   | Perfil        | Observação                                  |
|-----------|---------------|---------------------------------------------|
| `almox`   | Almoxarifado  | aceita/recusa, cadastra produtos, notificações |
| `gestor1` | Gestor        | vinculado a Carlos Souza (Produção)         |
| `gestor2` | Gestor        | vinculado a Fernanda Lima (Manutenção)      |

> No Linux/macOS troque `.venv\Scripts\activate` por
> `source .venv/bin/activate` e `copy` por `cp`.

---

## 2. Perfis e cadastros (Django Admin)

O administrador (`is_superuser`) faz os cadastros em `/admin/`:

1. **Setores** — Organização › Setores.
2. **Usuários** — Autenticação › Usuários. Em *Grupos*, marque:
   - `Warehouse` → almoxarifado;
   - `Manager` → gestor.
3. **Gestores** — Organização › Gestores. Informe nome, setor e,
   se o gestor tiver login, o *usuário de login* (assim ele já vem
   pré-selecionado na nova requisição).
4. **Produtos** — pelo próprio sistema (menu Produtos, usuário do
   almoxarifado), pelo Admin ou por importação de planilha (seção 5).

Os grupos `Warehouse` e `Manager` são criados automaticamente pela
migração `accounts/0001_create_groups`.

| Funcionalidade                | Gestor | Almoxarifado | Admin |
|-------------------------------|:------:|:------------:|:-----:|
| Dashboard e histórico         | ✅ | ✅ | ✅ |
| Criar requisição              | ✅ | ✅ | ✅ |
| Aceitar / recusar             | ❌ | ✅ | ✅ |
| Cadastrar / editar produto    | ❌ | ✅ | ✅ |
| Notificações                  | ❌ | ✅ | ✅ |
| Exportar para Excel           | ✅ | ✅ | ✅ |
| Cadastrar gestores e setores  | ❌ | ❌ | ✅ (Admin) |

Acesso a uma tela sem permissão (mesmo digitando a URL) retorna **403**.

---

## 3. Telas e URLs

| URL                              | Tela                                  |
|----------------------------------|---------------------------------------|
| `/login/`                        | Login (usuário + senha)               |
| `/`                              | Dashboard                             |
| `/requisicoes/nova/`             | Nova requisição                       |
| `/requisicoes/<id>/`             | Detalhe (aceitar / recusar)           |
| `/historico/`                    | Histórico com filtros                 |
| `/historico/exportar/`           | Exporta o histórico filtrado (.xlsx)  |
| `/produtos/`                     | Produtos (busca, estoque baixo)       |
| `/produtos/novo/`                | Novo produto                          |
| `/produtos/<id>/editar/`         | Editar produto                        |
| `/notificacoes/`                 | Notificações do almoxarifado          |
| `/notificacoes/contador/`        | Contador JSON (polling a cada 15 s)   |
| `/admin/`                        | Django Admin                          |

Os filtros do histórico ficam na URL e podem ser compartilhados, ex.:
`/historico/?manager=3&department=2&product=7&date=2026-11-28`.

---

## 4. Produção no servidor da empresa

### 4.1 Configuração

1. Copie o projeto para o servidor (ex.: `C:\megastock` ou `/opt/megastock`).
2. Crie o venv e instale as dependências (mesmos comandos da seção 1).
3. Crie o `.env` a partir do `.env.example` com:
   - `DJANGO_DEBUG=False`
   - `DJANGO_SECRET_KEY=` uma chave gerada com:
     `python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"`
   - `DJANGO_ALLOWED_HOSTS=` nome e IP do servidor, ex.:
     `megastock.empresa.local,192.168.0.10`
   - `DJANGO_CSRF_TRUSTED_ORIGINS=` as mesmas origens com `http://`
     (ou `https://`), ex.: `http://megastock.empresa.local`
   - `DJANGO_HTTPS=True` apenas se houver certificado interno.
4. `python manage.py migrate` e `python manage.py createsuperuser`.

### 4.2 Iniciando com waitress

**Windows:** execute `scripts\iniciar_servidor.bat`. Ele aplica as
migrações, faz o `collectstatic` (arquivos servidos pelo WhiteNoise) e
sobe o waitress na porta 8000.

Para rodar como **serviço do Windows** (inicia com o servidor e reinicia
sozinho), use o [NSSM](https://nssm.cc/):

```bat
nssm install MegaStock "C:\megastock\scripts\iniciar_servidor.bat"
nssm set MegaStock AppDirectory C:\megastock
nssm start MegaStock
```

**Linux:** use `scripts/megastock.service` (systemd). Comentários no
arquivo explicam a instalação. O gunicorn também funciona
(`gunicorn config.wsgi:application -b 0.0.0.0:8000 -w 3`).

Libere a porta 8000 no firewall da rede interna.

### 4.3 Backup diário

```bat
python manage.py backup_db
python manage.py backup_db --dest "\\servidor\backups\megastock"
```

Usa a API de backup do SQLite (seguro com o sistema em uso), confere a
integridade da cópia e remove backups com mais de 30 dias
(`MEGASTOCK_BACKUP_KEEP_DAYS`). Agende `scripts\backup.bat` no
**Agendador de Tarefas** do Windows (diariamente, fora do horário de
uso). Guarde os backups em **outro disco ou pasta de rede** e teste a
restauração de tempos em tempos: basta parar o serviço, copiar o backup
por cima do `db.sqlite3` e iniciar de novo.

---

## 5. Carga inicial de produtos (Excel)

```bat
python manage.py import_products produtos.xlsx --dry-run
python manage.py import_products produtos.xlsx
python manage.py import_products produtos.xlsx --update
```

A primeira linha da planilha deve ter os cabeçalhos: `codigo`, `nome`,
`unidade`, `quantidade`, `estoque_minimo` (acentos e maiúsculas são
ignorados; só `nome` é obrigatório). Unidades aceitas: `un`, `cx`, `pct`,
`par`, `rl`, `fd`, `kg`, `g`, `m`, `l`, `gl`. Com `--update`, produtos com o
mesmo código (ou mesmo nome, quando não há código) são atualizados; colunas
ausentes e células vazias mantêm o valor atual. Use
`--dry-run` para conferir sem gravar.

---

## 6. Estrutura e regras de código

```
megastock/
├── config/          settings, urls, wsgi, leitor do .env
├── core/            TimeStampedModel, dashboard, mixins de permissão,
│                    template tags, comandos backup_db e seed_demo
├── accounts/        login/logout, grupos (migração), helpers de papel
├── organization/    Department, Manager
├── inventory/       Product, CRUD, comando import_products
├── requisitions/    Requisition, RequisitionItem, formset, services.py,
│                    exports.py, signals.py
├── notifications/   Notification, contador JSON, marcar como lida
├── templates/       base.html, partials/ e telas de cada app
├── static/          css/ (tokens, base, components), js/, fonts/, img/
├── scripts/         iniciar_servidor.bat, backup.bat, megastock.service
└── backups/         cópias do banco (fora do controle de versão)
```

- Código em inglês, interface em português (pt-BR), PEP 8, aspas simples.
- Toda model herda de `TimeStampedModel` (`created_at`, `updated_at`).
- Regras de negócio de aprovar/recusar ficam em `requisitions/services.py`;
  as views só chamam o serviço.
- Signals em `requisitions/signals.py`, registrados em `apps.py`.
- Class Based Views e recursos nativos (forms, formsets, messages,
  paginação, admin, `LoginRequiredMiddleware`).

### Como a baixa de estoque é protegida

- A aprovação roda dentro de `transaction.atomic()`.
- O status muda com um `UPDATE ... WHERE status='pending'`: dois cliques
  ou duas abas nunca aprovam a mesma requisição duas vezes.
- Se **qualquer** item não tiver saldo, nada é descontado e a mensagem
  mostra quais itens faltaram.
- O desconto usa `F('quantity') - qtd` com `quantity >= qtd`, então o
  saldo nunca fica negativo.
- SQLite configurado com `transaction_mode='IMMEDIATE'` e `WAL`.

---

## 7. Checklist de validação manual (PRD 14.1)

- [ ] Login com username funciona; e-mail não é aceito como login
- [ ] Gestor não acessa telas do almoxarifado (URL direta retorna 403)
- [ ] Criar requisição com 1 e com vários itens
- [ ] Produto repetido na mesma requisição é bloqueado
- [ ] Setor diferente do setor do gestor é bloqueado
- [ ] Notificação aparece em até ~15 s para o almoxarifado e não para gestor
- [ ] Aceitar desconta o estoque corretamente
- [ ] Aceitar com saldo insuficiente não desconta nada
- [ ] Recusar exige motivo e não mexe no estoque
- [ ] Requisição decidida não pode ser decidida novamente (dois cliques/duas abas)
- [ ] Filtros (gestor, setor, produto, dia) funcionam isolados e combinados
- [ ] Excel exportado reflete os filtros e abre sem erro
- [ ] Tema claro/escuro persiste após recarregar
- [ ] Toda a interface está em português

---

## 8. Pendências do PRD (seção 15.2)

1. **Cores e fonte da marca:** o azul e o verde estão com valores
   provisórios em `static/css/tokens.css` (`--brand-blue`,
   `--brand-green`). Troque pelos hexadecimais oficiais. Coloque o arquivo
   `Megalaser.woff2` em `static/fonts/` (veja o `LEIA-ME.txt` da pasta).
2. **Sistema operacional do servidor:** os scripts cobrem Windows
   (waitress + NSSM) e Linux (systemd).
3. Decisões adotadas conforme o PRD: cada gestor pode ter seu login;
   o almoxarifado também pode criar requisições; vários itens por
   requisição; aprovação tudo ou nada.
