# SRHA — Sistema de Relatório de Horas Atividades

O docente declara as horas de atividades do semestre, o coordenador do curso aprova ou
devolve, e tudo fica numa trilha de auditoria imutável.

Next.js (App Router) + TypeScript + Prisma 7 + PostgreSQL + Auth.js v5. As regras do
projeto estão no `CLAUDE.md`; a especificação completa, em `docs/`. Para colocar no ar,
veja [Publicar em produção](#publicar-em-produção).

## Pré-requisitos

- **Node.js 20.19 ou mais novo** (22.12+ ou 24+ também servem), com o npm que vem junto
- **Docker** com o Compose (`docker compose`), para o Postgres
- `openssl`, para gerar os segredos do `.env`
- Portas livres: **5433** (Postgres) e **3000** (aplicação)

Os comandos abaixo são para bash ou zsh. No Windows, use o WSL.

## Rodar pela primeira vez

### 1. Dependências

```bash
npm ci
```

Use `npm ci`, não `npm install`: as versões do `package.json` são fixas e o
`package-lock.json` manda. O aviso `install-scripts` do npm 11 pode ser ignorado.

### 2. Banco de dados

```bash
docker compose up -d
until docker exec srha-db pg_isready -h localhost -U srha -q; do sleep 1; done
docker exec srha-db psql -U srha -c "CREATE DATABASE srha_test;"
```

O container `srha-db` sobe com o banco `srha` (desenvolvimento). O `srha_test` é dos
testes automatizados, criado uma vez só: os dados ficam no volume `srha-dados` e
continuam lá depois de um `docker compose down`.

### 3. Variáveis de ambiente

```bash
cat > .env <<EOF
DATABASE_URL="postgresql://srha:srha@localhost:5433/srha"
DIRECT_URL="postgresql://srha:srha@localhost:5433/srha"
AUTH_SECRET="$(openssl rand -base64 32)"
CHAVES_CARIMBO="1:$(openssl rand -base64 32)"
EOF

cat > .env.test <<EOF
DATABASE_URL="postgresql://srha:srha@localhost:5433/srha_test"
DIRECT_URL="postgresql://srha:srha@localhost:5433/srha_test"
AUTH_SECRET="$(openssl rand -base64 32)"
EOF
```

| Variável | Para quê |
|---|---|
| `DATABASE_URL` | Conexão da aplicação (em produção, pelo pooler) |
| `DIRECT_URL` | Conexão do `prisma migrate` (sempre direta). Em desenvolvimento, igual à de cima |
| `AUTH_SECRET` | Assina a sessão do Auth.js |
| `CHAVES_CARIMBO` | Chave do código de autenticidade do PDF. Sem ela, o PDF não é gerado |

As outras chaves do `.env.example` são a `AUTH_URL`, que em desenvolvimento fica vazia
(serve para produção atrás de proxy, veja [Publicar em produção](#publicar-em-produção)),
as do Microsoft Entra ID, opcionais (sem elas o botão da Microsoft não aparece no
`/login`), e as do seed, passadas na linha do comando (passo 4).

Nenhum `.env*` vai para o git, só os `.example`.

### 4. Prisma: client, migrations e seed

```bash
npx prisma generate     # gera o client em generated/prisma
npx prisma migrate dev  # aplica as migrations no banco srha
SECRETARIA_INICIAL_EMAIL="voce@exemplo.com" SECRETARIA_INICIAL_SENHA="escolha-uma-senha" \
  npx prisma db seed    # cria a primeira secretaria
```

O `generate` é obrigatório: no Prisma 7 o `migrate dev` não gera mais o client, e sem
ele o seed e a aplicação falham com `Cannot find module '../generated/prisma/...'`. O
`npm run build` já o roda antes do build.

O seed cria só a primeira secretaria, com o e-mail de `SECRETARIA_INICIAL_EMAIL` (e o
nome de `SECRETARIA_INICIAL_NOME`, se quiser). A `SECRETARIA_INICIAL_SENHA` vira a senha
provisória dela (8 a 128 caracteres). Sem ela ninguém entra, porque só a secretaria
define senha. As duas vão na linha do comando, e não no `.env`, porque só servem na
primeira vez. Cursos, períodos e os outros usuários a secretaria cadastra pelo sistema
(veja "Primeiro cadastro").

### 5. Subir a aplicação

```bash
npm run dev
```

Abra <http://localhost:3000>.

## Entrar no sistema

### Login por e-mail e senha

1. Entre com o e-mail e a senha passados ao seed. O sistema obriga a trocá-la
   (`/trocar-senha`).
2. Em `/admin/usuarios`, defina uma senha provisória para cada usuário que for usar.
3. Saia e entre com o e-mail e essa senha. No primeiro acesso, cada um troca a sua.
   Depois, ela pode ser alterada pelo menu da conta (`/senha`).

Cinco senhas erradas seguidas bloqueiam o acesso por senha dessa conta por 15 minutos.
Uma nova senha provisória definida pela secretaria desbloqueia.

### Primeiro cadastro

O banco começa só com a secretaria. Cadastre, como ela, nesta ordem. Cada importação
tem **Baixar modelo (CSV)** com o formato esperado.

1. `/admin/periodos`: o período letivo, com o prazo de entrega aberto hoje.
2. `/admin/cursos`: os cursos, cada um com um **código** (ex.: ENF). É pelo código que
   as planilhas acham o curso.
3. `/admin/usuarios`: docentes e coordenadores. A planilha de usuários já pode vincular
   cada pessoa, pelas colunas opcionais **Cursos como docente** (com Ano e Semestre) e
   **Cursos como coordenador**, com os códigos separados por vírgula.
4. Os vínculos que faltarem: em `/admin/vinculos`, ou na linha de cada pessoa em
   `/admin/usuarios` (botão de vínculos na linha da pessoa).

Reimportar a planilha de usuários atualiza o nome de quem já existe, e a Secretaria
também se a coluna vier na planilha. Nenhuma planilha remove vínculo: só acrescenta.

**A cada semestre**, cadastre o período novo em `/admin/periodos`. Ao salvar, abre a
renovação: os docentes do período anterior, por curso, todos marcados (só docentes e
cursos ativos). Desmarque quem saiu e confirme; depois, vincule quem entrou. Coordenação
não depende de período e continua como está. Para renovar de novo um período já criado,
use **Renovar do período anterior** em `/admin/vinculos`.

**Período encerrado não muda.** Depois do encerramento da submissão, os vínculos de
docente daquele período ficam como estão: nenhuma tela, renovação ou planilha acrescenta
ou remove. Esqueceu alguém? Estenda o encerramento em `/admin/periodos`, corrija e volte
a data. Ano e semestre de período com relatório aprovado também não mudam, porque o PDF
emitido traz o período; as datas mudam sempre.

Nenhum relatório é criado: o relatório nasce quando o docente o começa.

### Microsoft Entra ID

Sobe quando `AUTH_MICROSOFT_ENTRA_ID_ID`, `_SECRET` e `_ISSUER` estão preenchidas (as
três ou nenhuma). Isso depende do App registration da TI; veja
[Publicar em produção](#publicar-em-produção).

## Roteiro de teste manual

Cobre o fluxo inteiro. Faça em ordem. Antes, cadastre (veja "Primeiro cadastro") dois
cursos, A e B, cada um com seu coordenador; um docente vinculado aos dois; e um
coordenador que também é docente do próprio curso. Defina a senha provisória de cada um.

1. **Docente:** entre como o docente. Na home, no curso A, clique em
   **Começar relatório**, adicione itens (a linha nova aparece direto na lista; escolha
   início e fim, de meia em meia hora, e as horas saem do horário), clique em
   **Salvar rascunho** e depois em **Enviar para avaliação**. O total é recalculado
   sozinho. Dois itens no mesmo dia com horários sobrepostos são recusados.
2. **Roteamento:** entre como o coordenador de B: ele não vê o relatório do curso A.
   Entre como o coordenador de A: o relatório está na fila em `/avaliacao`.
3. **Devolução:** como coordenador de A, abra o relatório e use **Devolver para ajuste**
   (a justificativa é obrigatória).
4. **Correção e aprovação:** como o docente, corrija e reenvie. Como o coordenador de A,
   clique em **Aprovar**. A trilha de auditoria ao lado do relatório mostra os quatro
   eventos em ordem, e o relatório aprovado não pode mais ser editado.
5. **Autoaprovação:** entre como o coordenador que também é docente, faça o relatório do
   próprio curso, envie e aprove você mesmo em `/avaliacao`.
6. **PDF e autenticidade:** em `/arquivo`, baixe o PDF de um relatório aprovado. Abaixo
   do código de autenticidade, ele traz o endereço da `/validar`: o da `AUTH_URL`, ou o
   da própria aplicação quando ela está vazia. Saia, abra `/validar` (há um link no
   `/login`), anexe o PDF ou digite o código impresso nele. A tela mostra o resumo
   oficial do relatório.
7. **Secretaria:** entre como a secretaria.
   - `/acompanhamento`: situação de entrega por curso. Quem nunca abriu o relatório
     aparece como "não iniciado". Dali sai a extração CSV do período.
   - A secretaria lê qualquer relatório, inclusive a trilha, mas não edita nem avalia.
8. **Celular:** repita parte do fluxo com a tela em 360 px (modo responsivo do DevTools).

## Testes automatizados

Os testes (Jest) ficam em `lib/services/__tests__/`. Rodam contra o banco `srha_test`,
sem abrir tela nem navegador.

```bash
(set -a; . ./.env.test; set +a; npx prisma migrate deploy)   # migrations no srha_test
npm test
```

- O `next/jest` carrega o `.env.test` sozinho. O nome do banco precisa conter
  `srha_test`: o `config.test.ts` confere isso, para os testes nunca rodarem no banco
  de desenvolvimento, porque cada suíte faz `TRUNCATE` antes de cada teste.
- As suítes rodam uma de cada vez (`maxWorkers: 1`, porque compartilham o banco).
  Levam cerca de 40 segundos.
- Repita o `migrate deploy` sempre que chegar migration nova.

Rodar um arquivo só: `npx jest workflow`.

### Verificação completa

Antes de abrir PR, rode tudo:

```bash
npm run lint
npx next typegen && npx tsc --noEmit   # tipos (o typegen gera PageProps/LayoutProps)
npm test
npm run build
```

## No dia a dia

**Chegou migration nova (depois de um `git pull`):**

```bash
npx prisma migrate dev
npx prisma generate
(set -a; . ./.env.test; set +a; npx prisma migrate deploy)
```

**Alterou o `schema.prisma`:** `npx prisma migrate dev --name descricao_curta` e depois
`npx prisma generate`. Nunca use `prisma db push`, nem em desenvolvimento: toda mudança
de schema precisa de uma migration versionada.

**O prazo do período venceu:** ajuste o encerramento em `/admin/periodos`.

**Começar do zero (apaga os dois bancos):**

```bash
docker compose down -v
```

Depois repita os passos 2 e 4 de "Rodar pela primeira vez", o `migrate deploy` do banco
de testes e o primeiro cadastro.

## Problemas comuns

| Sintoma | Causa e solução |
|---|---|
| `Cannot find module '../generated/prisma/...'` | O client não foi gerado: `npx prisma generate` |
| `port is already allocated` ao subir o Docker | Algo já usa a porta 5433. Libere a porta ou troque a porta do host no `docker-compose.yml` e nas URLs do `.env` |
| `the database system is starting up` | O Postgres ainda está iniciando. Espere alguns segundos (o `until ... pg_isready` do passo 2 faz isso) |
| `config.test.ts` falha | O `.env.test` não existe ou não aponta para o `srha_test` |
| Testes falham com tabela ou coluna inexistente | Falta migration no banco de testes: rode o `migrate deploy` com o `.env.test` |
| O seed falha pedindo `SECRETARIA_INICIAL_EMAIL` | Ela é obrigatória em qualquer ambiente. Passe-a na linha do comando (passo 4) |
| Ninguém consegue entrar depois do seed | O seed rodou sem `SECRETARIA_INICIAL_SENHA` e a secretaria ficou sem senha. Rode o seed de novo com as duas variáveis |
| Esqueceu a senha da secretaria inicial | O seed não sobrescreve senha já definida. Outra secretaria pode dar uma provisória; em desenvolvimento, dá também para zerar o banco (`npx prisma migrate reset`) e rodar o seed de novo |
| O docente não consegue começar ou enviar o relatório | O prazo do período venceu ou ainda não começou. Ajuste as datas em `/admin/periodos` |
| "O período … já foi encerrado" ao vincular ou remover docente | Período encerrado não muda. Se for mesmo preciso, estenda o encerramento em `/admin/periodos` |
| O download do PDF falha | `CHAVES_CARIMBO` está vazia no `.env` |
| Login recusado com `UntrustedHost` | Falta a `AUTH_URL` (ou `AUTH_TRUST_HOST=true`) |
| O PDF traz `localhost` no endereço da validação | Atrás de proxy, falta a `AUTH_URL` com o endereço público |
| A Microsoft recusa a URI de redirecionamento | A `AUTH_URL` está vazia ou diferente do domínio cadastrado no App registration |

## Publicar em produção

O sistema roda em qualquer servidor com Node.js e qualquer PostgreSQL 16: nenhum código
conhece o provedor de hospedagem nem o de banco, e a diferença entre ambientes é só de
variável de ambiente. O manual técnico detalha a implantação (serviço, proxy, backup).

### 1. Banco

PostgreSQL 16, a mesma versão do container, com duas conexões:

- **por um pooler** (PgBouncer ou equivalente), em modo transaction, para a aplicação
  (`DATABASE_URL`). Sem pooler, o pico dos dias antes do prazo esgota as conexões do
  banco;
- **direta**, sem pooler, para o `prisma migrate` (`DIRECT_URL`), que não funciona
  através de pooler em modo transaction.

Se uma migration falhar, não a resolva apontando a `DATABASE_URL` para a conexão direta.

### 2. Migrations e seed

De uma máquina com o repositório e o `npm ci` feitos, apontando para o banco de produção
(variável passada na linha do comando vale mais que a do `.env`):

```bash
npx prisma generate
DIRECT_URL="<conexão direta>" npx prisma migrate deploy
DATABASE_URL="<conexão direta>" SECRETARIA_INICIAL_EMAIL="<e-mail institucional>" \
  SECRETARIA_INICIAL_SENHA="<senha provisória>" npx prisma db seed
```

- O `migrate deploy` aplica só as migrations que faltam. Rode-o **antes** de publicar
  toda versão que trouxer pasta nova em `prisma/migrations`. Em produção, nunca
  `migrate dev` nem `db push`.
- O seed é só da primeira vez. O e-mail é a conta institucional de quem vai
  administrar o sistema (o nome vem de `SECRETARIA_INICIAL_NOME`, se quiser): é com ela
  que o Entra ID a reconhece. Sem ele o seed falha, em vez de criar uma conta que não
  existe.
- Enquanto o Entra ID não estiver no ar, a `SECRETARIA_INICIAL_SENHA` é o único jeito
  de a secretaria entrar: vira a senha provisória dela, trocada no primeiro acesso. Não
  a guarde em lugar nenhum depois.

### 3. Aplicação

Num servidor com Node.js 20.19 ou mais novo, **a partir da raiz do repositório** (o PDF
lê as fontes e a imagem do cabeçalho de `lib/pdf/`, relativo à pasta de trabalho):

```bash
npm ci
npm run build                          # já roda o prisma generate antes do next build
npx next start -H 127.0.0.1 -p 3000    # ou npm start (porta 3000, ou a da variável PORT)
```

Na frente, um proxy reverso com HTTPS (nginx, Apache, IIS ou o balanceador da
instituição) repassando para a porta da aplicação. Mantenha o processo no ar com o
gerenciador de serviços do servidor (systemd ou equivalente).

Variáveis do serviço:

| Variável | Valor |
|---|---|
| `DATABASE_URL` | A conexão pelo pooler |
| `AUTH_SECRET` | `openssl rand -base64 32`, só deste ambiente. Trocá-la desconecta todo mundo |
| `AUTH_URL` | O endereço público, `https://<domínio do sistema>`. Atrás de proxy, o `next start` enxerga só o próprio hostname e porta (`http://localhost:3000`): sem ela, o retorno do login da Microsoft e o endereço da `/validar` impresso no PDF sairiam com esse endereço interno |
| `AUTH_TRUST_HOST` | `true`. Com a `AUTH_URL` definida é redundante; sem nenhuma das duas, o Auth.js recusa o login (`UntrustedHost`) |
| `CHAVES_CARIMBO` | `1:` seguido de `openssl rand -base64 32` (veja o passo 4) |
| `AUTH_MICROSOFT_ENTRA_ID_ID`, `_SECRET` e `_ISSUER` | Quando a TI fizer o App registration (veja o passo 5) |

A `DIRECT_URL` e as variáveis do seed não vão para o serviço: só servem nos comandos do
passo 2.

Para publicar uma versão nova: backup do banco, `npm ci`, `migrate deploy` (passo 2) se
houver migration nova, `npm run build` e reinício do serviço, nessa ordem.

### 4. Chave do carimbo

A `CHAVES_CARIMBO` assina o código de autenticidade de todo PDF de relatório aprovado.
Guarde uma cópia dela fora do servidor, junto com o backup. **Nunca remova nem altere
uma versão em uso**: os PDFs já impressos com ela passariam a dar como inválidos, e eles
valem por cinco anos.
Para trocar de chave, acrescente uma versão (`1:<atual>,2:<nova>`): a de maior número
assina os PDFs novos, e todas continuam conferindo os antigos.

### 5. Microsoft Entra ID

Até a TI da Barão fazer o App registration, o acesso é só por e-mail e senha, que
continua valendo depois: os dois logins convivem. Quando ele vier:

- o tenant é o dos funcionários (domínio `baraodemaua.br`), não o dos alunos
  (`baraodemaua.edu.br`). O `AUTH_MICROSOFT_ENTRA_ID_ISSUER` é
  `https://login.microsoftonline.com/<id do tenant>/v2.0`; `common` e `organizations`
  são recusados;
- a URI de redirecionamento a cadastrar no App registration é
  `https://<domínio do sistema>/api/auth/callback/microsoft-entra-id`;
- a `AUTH_URL` precisa ser esse mesmo domínio: é dela que sai a URI que o sistema manda
  à Microsoft;
- preencha as três variáveis juntas e reinicie a aplicação. Quem já tem cadastro entra
  pela Microsoft com o mesmo e-mail; quem não tem continua barrado.

Antes de ligar, decida se quem entra pela Microsoft pode continuar tendo senha. Hoje
pode: a secretaria consegue definir senha provisória para qualquer conta (veja
"Proteções do login por senha" no `CLAUDE.md`).
