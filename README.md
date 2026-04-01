# API simples de autenticacao e controle de acesso

Projeto didatico em Python para demonstrar, de forma simples:

- autenticacao basica com HTTP Basic Auth
- login com token Bearer
- autenticacao com API key
- autorizacao por permissao
- controle de acesso ao recurso

## Objetivo da aula

Este projeto ajuda a explicar a diferenca entre:

- autenticacao: identificar quem esta fazendo a requisicao
- autorizacao: verificar o que esse usuario pode fazer
- controle de acesso: decidir se aquele usuario pode acessar aquele recurso especifico

## Requisitos

- Python 3.10 ou superior

## Como executar

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

A API iniciara em `http://127.0.0.1:5000`.

## Usuarios de exemplo

| Usuario | Senha | Papel | Permissoes | API Key |
|---|---|---|---|---|
| alice | alice123 | admin | read_profile, read_reports, manage_users | APIKEY-ALICE-123 |
| bruno | bruno123 | user | read_profile | APIKEY-BRUNO-456 |

## Mapa rapido das rotas

| Metodo | Rota | Objetivo |
|---|---|---|
| GET | / | lista rotas da API |
| GET | /public | rota publica |
| GET | /basic/protegido | exemplo com Basic Auth |
| POST | /login | gera token Bearer |
| GET | /token/perfil | usa token Bearer |
| GET | /api-key/relatorios | usa API key |
| GET | /admin/usuarios | exige token e permissao administrativa |
| GET | /usuarios/<username>/dados | exemplo de controle de acesso |

## Interface visual opcional

Foi adicionada uma pagina HTML simples para demonstracao visual do fluxo.

Como o backend foi mantido intacto, o acesso acontece pela rota estatica padrao do Flask:

```text
http://127.0.0.1:5000/static/frontend/index.html
```

Nessa pagina, o aluno pode:

- testar a rota publica
- enviar usuario e senha com Basic Auth
- fazer login e reutilizar o token Bearer
- testar API key
- observar respostas de autorizacao e controle de acesso

## 1. Rota publica

Esta rota nao exige autenticacao.

### Via navegador

Abra:

```text
http://127.0.0.1:5000/public
```

### Via curl

```bash
curl http://127.0.0.1:5000/public
```

### Via Postman

1. Abra o Postman.
2. Clique em **New**.
3. Clique em **HTTP Request**.
4. Escolha o metodo **GET**.
5. Digite a URL `http://127.0.0.1:5000/public`.
6. Clique em **Send**.

## 2. Autenticacao basica com HTTP Basic Auth

Nesta forma de autenticacao, usuario e senha sao enviados em todas as requisicoes protegidas.

Rota usada:

```http
GET /basic/protegido
```

### Via navegador

No navegador, voce pode testar digitando a URL com usuario e senha:

```text
http://alice:alice123@127.0.0.1:5000/basic/protegido
```

Observacao:

- alguns navegadores modernos podem bloquear ou limitar esse formato
- se isso acontecer, use Postman ou curl

### Via curl

```bash
curl -u alice:alice123 http://127.0.0.1:5000/basic/protegido
```

Teste tambem com outro usuario:

```bash
curl -u bruno:bruno123 http://127.0.0.1:5000/basic/protegido
```

### Via Postman

1. Abra o Postman.
2. Clique em **New**.
3. Clique em **HTTP Request**.
4. Escolha o metodo **GET**.
5. Digite a URL `http://127.0.0.1:5000/basic/protegido`.
6. Clique na aba **Authorization**.
7. No campo **Type**, selecione **Basic Auth**.
8. Em **Username**, digite `alice`.
9. Em **Password**, digite `alice123`.
10. Clique em **Send**.

O que o aluno deve observar:

- a autenticacao foi aceita
- a resposta mostra qual usuario acessou a rota
- a API identifica quem fez a requisicao

Se quiser testar erro:

1. Troque a senha por um valor incorreto.
2. Clique em **Send** novamente.
3. Observe a resposta `401 Unauthorized`.

## 3. Login simples com token Bearer

Aqui o fluxo e dividido em duas etapas:

1. o usuario envia login e senha para `/login`
2. a API devolve um token
3. esse token passa a ser enviado nas proximas requisicoes protegidas

### 3.1 Fazer login para obter o token

Rota usada:

```http
POST /login
Content-Type: application/json
```

Body:

```json
{
  "username": "alice",
  "password": "alice123"
}
```

### Via navegador

O navegador, sozinho, nao envia JSON em uma requisicao `POST` pela barra de enderecos.
Para testar no navegador, use o console do desenvolvedor:

1. Abra `http://127.0.0.1:5000/` no navegador.
2. Pressione `F12` para abrir as ferramentas do desenvolvedor.
3. Abra a aba **Console**.
4. Cole este codigo:

```javascript
fetch("http://127.0.0.1:5000/login", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    username: "alice",
    password: "alice123"
  })
})
  .then(response => response.json())
  .then(data => console.log(data));
```

5. Pressione `Enter`.
6. Observe no console o `access_token` retornado.

### Via curl

No Windows PowerShell:

```bash
curl -X POST http://127.0.0.1:5000/login ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"alice\",\"password\":\"alice123\"}"
```

### Via Postman

1. Abra o Postman.
2. Clique em **New**.
3. Clique em **HTTP Request**.
4. Escolha o metodo **POST**.
5. Digite a URL `http://127.0.0.1:5000/login`.
6. Clique na aba **Body**.
7. Selecione a opcao **raw**.
8. No seletor de tipo, a direita, escolha **JSON**.
9. Cole este conteudo:

```json
{
  "username": "alice",
  "password": "alice123"
}
```

10. Clique em **Send**.
11. Copie o valor retornado em `access_token`.

O que o aluno deve observar:

- a autenticacao acontece no endpoint de login
- o servidor gera um token
- esse token representa uma sessao autenticada

### 3.2 Usar o token Bearer

Rota usada:

```http
GET /token/perfil
Authorization: Bearer <token>
```

### Via navegador

Como essa rota exige o cabecalho `Authorization`, o jeito mais simples no navegador e usar o console:

1. Abra `http://127.0.0.1:5000/`.
2. Pressione `F12`.
3. Abra a aba **Console**.
4. Cole o codigo abaixo, trocando `SEU_TOKEN` pelo token real:

```javascript
fetch("http://127.0.0.1:5000/token/perfil", {
  headers: {
    "Authorization": "Bearer SEU_TOKEN"
  }
})
  .then(response => response.json())
  .then(data => console.log(data));
```

5. Pressione `Enter`.
6. Observe a resposta com os dados do perfil.

### Via curl

```bash
curl http://127.0.0.1:5000/token/perfil ^
  -H "Authorization: Bearer SEU_TOKEN"
```

### Via Postman

1. Abra uma nova requisicao no Postman.
2. Escolha o metodo **GET**.
3. Digite a URL `http://127.0.0.1:5000/token/perfil`.
4. Clique na aba **Authorization**.
5. No campo **Type**, selecione **Bearer Token**.
6. No campo **Token**, cole o valor retornado no login.
7. Clique em **Send**.

O que o aluno deve observar:

- agora a API nao pede mais usuario e senha nessa rota
- o token e suficiente para autenticar o usuario
- a permissao `read_profile` tambem e verificada antes de liberar o acesso

## 4. Autenticacao com API key

Essa abordagem e comum em integracoes entre sistemas.
O cliente envia uma chave fixa no cabecalho da requisicao.

Rota usada:

```http
GET /api-key/relatorios
X-API-Key: APIKEY-ALICE-123
```

Importante:

- `alice` consegue acessar essa rota porque possui a permissao `read_reports`
- `bruno` possui API key valida, mas nao possui essa permissao
- por isso `bruno` recebe `403 Forbidden`

### Via navegador

Como essa rota exige o cabecalho `X-API-Key`, use o console do navegador:

1. Abra `http://127.0.0.1:5000/`.
2. Pressione `F12`.
3. Abra a aba **Console**.
4. Cole:

```javascript
fetch("http://127.0.0.1:5000/api-key/relatorios", {
  headers: {
    "X-API-Key": "APIKEY-ALICE-123"
  }
})
  .then(response => response.json())
  .then(data => console.log(data));
```

5. Pressione `Enter`.
6. Veja os relatorios retornados.

Para demonstrar autorizacao negada, troque a chave para `APIKEY-BRUNO-456`.

### Via curl

```bash
curl http://127.0.0.1:5000/api-key/relatorios ^
  -H "X-API-Key: APIKEY-ALICE-123"
```

Teste de acesso negado:

```bash
curl http://127.0.0.1:5000/api-key/relatorios ^
  -H "X-API-Key: APIKEY-BRUNO-456"
```

### Via Postman

1. Abra uma nova requisicao no Postman.
2. Escolha o metodo **GET**.
3. Digite a URL `http://127.0.0.1:5000/api-key/relatorios`.
4. Clique na aba **Headers**.
5. Na coluna **Key**, digite `X-API-Key`.
6. Na coluna **Value**, digite `APIKEY-ALICE-123`.
7. Clique em **Send**.

O que o aluno deve observar:

- a API key autentica quem esta chamando a rota
- depois da autenticacao, a API ainda verifica permissao
- ter uma credencial valida nao significa ter acesso a todos os recursos

## 5. Autorizacao e controle de acesso

Esta parte da aula mostra que nao basta estar autenticado.
O sistema tambem precisa decidir se aquele usuario pode acessar aquele recurso.

### 5.1 Rota administrativa

Rota usada:

```http
GET /admin/usuarios
Authorization: Bearer <token>
```

Regra:

- apenas quem tem a permissao `manage_users` pode acessar
- `alice` pode acessar
- `bruno` nao pode acessar

### Via navegador

Use o console do navegador:

```javascript
fetch("http://127.0.0.1:5000/admin/usuarios", {
  headers: {
    "Authorization": "Bearer SEU_TOKEN"
  }
})
  .then(response => response.json())
  .then(data => console.log(data));
```

### Via curl

```bash
curl http://127.0.0.1:5000/admin/usuarios ^
  -H "Authorization: Bearer SEU_TOKEN"
```

### Via Postman

1. Crie uma requisicao `GET`.
2. Use a URL `http://127.0.0.1:5000/admin/usuarios`.
3. Na aba **Authorization**, escolha **Bearer Token**.
4. Cole um token obtido em `/login`.
5. Clique em **Send**.
6. Teste uma vez com token de `alice`.
7. Teste outra vez com token de `bruno`.

O que o aluno deve observar:

- `alice` recebe sucesso
- `bruno` recebe `403 Forbidden`
- isso e autorizacao por permissao

### 5.2 Controle de acesso ao recurso

Rota usada:

```http
GET /usuarios/<username>/dados
Authorization: Bearer <token>
```

Regra:

- o usuario pode acessar os proprios dados
- o admin pode acessar dados de qualquer usuario
- um usuario comum nao pode acessar dados de outro usuario

### Via navegador

Exemplo: acessar os dados de `bruno` com o token de `alice`:

```javascript
fetch("http://127.0.0.1:5000/usuarios/bruno/dados", {
  headers: {
    "Authorization": "Bearer SEU_TOKEN"
  }
})
  .then(response => response.json())
  .then(data => console.log(data));
```

### Via curl

Com token de admin:

```bash
curl http://127.0.0.1:5000/usuarios/bruno/dados ^
  -H "Authorization: Bearer TOKEN_DA_ALICE"
```

Com token de usuario comum tentando acessar outro usuario:

```bash
curl http://127.0.0.1:5000/usuarios/alice/dados ^
  -H "Authorization: Bearer TOKEN_DO_BRUNO"
```

### Via Postman

1. Crie uma requisicao `GET`.
2. Digite a URL `http://127.0.0.1:5000/usuarios/bruno/dados`.
3. Abra a aba **Authorization**.
4. Escolha **Bearer Token**.
5. Cole um token valido.
6. Clique em **Send**.

Sugestao de experimento em sala:

1. Gere um token para `alice`.
2. Acesse `/usuarios/bruno/dados`.
3. Observe que funciona.
4. Gere um token para `bruno`.
5. Tente acessar `/usuarios/alice/dados`.
6. Observe o erro `403 Forbidden`.

O que o aluno deve observar:

- duas pessoas autenticadas podem ter resultados diferentes
- o sistema analisa quem esta pedindo e qual recurso esta sendo pedido
- isso caracteriza controle de acesso

## Resumo conceitual para os alunos

- `/basic/protegido`: mostra autenticacao basica
- `/login` + `/token/perfil`: mostra login e uso de token
- `/api-key/relatorios`: mostra autenticacao com API key e autorizacao
- `/admin/usuarios`: mostra autorizacao por permissao
- `/usuarios/<username>/dados`: mostra controle de acesso por dono do recurso ou admin

## Observacoes importantes

- este projeto foi feito para ensino e simplificacao do fluxo
- os dados ficam em memoria e desaparecem quando a API e reiniciada
- em projetos reais, use banco de dados, expiracao de token, HTTPS, auditoria e secrets fora do codigo
