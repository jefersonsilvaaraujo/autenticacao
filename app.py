from functools import wraps
from secrets import token_hex

from flask import Flask, g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash


app = Flask(__name__)


# ---------------------------------------------------------------------------
# "Banco de dados" em memoria
# ---------------------------------------------------------------------------
# Este dicionario simula um cadastro simples de usuarios.
# Em um projeto real, esses dados ficariam em um banco de dados.
USERS = {
    "alice": {
        "password_hash": generate_password_hash("alice123"),
        "role": "admin",
        "permissions": ["read_profile", "read_reports", "manage_users"],
        "api_key": "APIKEY-ALICE-123",
        "full_name": "Alice Administradora",
    },
    "bruno": {
        "password_hash": generate_password_hash("bruno123"),
        "role": "user",
        "permissions": ["read_profile"],
        "api_key": "APIKEY-BRUNO-456",
        "full_name": "Bruno Basico",
    },
}


# Guarda os tokens emitidos pelo endpoint de login.
# Chave: token gerado | Valor: nome do usuario autenticado
TOKENS = {}


def get_basic_credentials():
    """Le usuario e senha enviados via HTTP Basic Auth."""
    auth = request.authorization
    if not auth or not auth.username or not auth.password:
        return None, None
    return auth.username, auth.password


def validate_user_password(username, password):
    """Valida se o usuario existe e se a senha esta correta."""
    user = USERS.get(username)
    if not user:
        return None

    if not check_password_hash(user["password_hash"], password):
        return None

    return user


def get_user_from_bearer_token():
    """Obtem o usuario a partir do token enviado no cabecalho Authorization."""
    auth_header = request.headers.get("Authorization", "")

    if not auth_header.startswith("Bearer "):
        return None, None

    token = auth_header.removeprefix("Bearer ").strip()
    username = TOKENS.get(token)

    if not username:
        return None, None

    return username, USERS.get(username)


def get_user_from_api_key():
    """Procura o usuario a partir da API key enviada no cabecalho X-API-Key."""
    api_key = request.headers.get("X-API-Key")

    if not api_key:
        return None, None

    for username, user in USERS.items():
        if user["api_key"] == api_key:
            return username, user

    return None, None


def require_basic_auth(view_function):
    """Protege a rota com autenticacao basica."""

    @wraps(view_function)
    def wrapper(*args, **kwargs):
        username, password = get_basic_credentials()
        user = validate_user_password(username, password)

        if not user:
            return (
                jsonify(
                    {
                        "error": "Credenciais invalidas para Basic Auth.",
                        "tip": "Envie usuario e senha no padrao HTTP Basic.",
                    }
                ),
                401,
                {"WWW-Authenticate": 'Basic realm="Aula de Autenticacao"'},
            )

        g.current_username = username
        g.current_user = user
        return view_function(*args, **kwargs)

    return wrapper


def require_bearer_token(view_function):
    """Protege a rota com token no formato Bearer."""

    @wraps(view_function)
    def wrapper(*args, **kwargs):
        username, user = get_user_from_bearer_token()

        if not user:
            return (
                jsonify(
                    {
                        "error": "Token ausente, invalido ou expirado.",
                        "tip": "Faca login em /login e envie Authorization: Bearer <token>.",
                    }
                ),
                401,
            )

        g.current_username = username
        g.current_user = user
        return view_function(*args, **kwargs)

    return wrapper


def require_api_key(view_function):
    """Protege a rota com API key."""

    @wraps(view_function)
    def wrapper(*args, **kwargs):
        username, user = get_user_from_api_key()

        if not user:
            return (
                jsonify(
                    {
                        "error": "API key ausente ou invalida.",
                        "tip": "Envie a chave no cabecalho X-API-Key.",
                    }
                ),
                401,
            )

        g.current_username = username
        g.current_user = user
        return view_function(*args, **kwargs)

    return wrapper


def require_permission(permission_name):
    """
    Faz autorizacao por permissao.

    Autenticar responde "quem e voce?".
    Autorizar responde "o que voce pode fazer?".
    """

    def decorator(view_function):
        @wraps(view_function)
        def wrapper(*args, **kwargs):
            user = getattr(g, "current_user", None)

            if not user:
                return jsonify({"error": "Usuario nao autenticado."}), 401

            if permission_name not in user["permissions"]:
                return (
                    jsonify(
                        {
                            "error": "Acesso negado.",
                            "required_permission": permission_name,
                        }
                    ),
                    403,
                )

            return view_function(*args, **kwargs)

        return wrapper

    return decorator


@app.get("/")
def home():
    """Pagina inicial simples para abrir no navegador."""
    return jsonify(
        {
            "message": "API de exemplo para aula de autenticacao e controle de acesso.",
            "routes": {
                "public": "/public",
                "basic_auth": "/basic/protegido",
                "login": "/login",
                "token_profile": "/token/perfil",
                "api_key_reports": "/api-key/relatorios",
                "access_control_example": "/usuarios/<username>/dados",
            },
        }
    )


@app.get("/public")
def public():
    """Rota aberta, sem autenticacao."""
    return jsonify({"message": "Conteudo publico: qualquer pessoa pode acessar."})


@app.get("/basic/protegido")
@require_basic_auth
def protected_with_basic():
    """
    Exemplo de autenticacao basica.

    O navegador ou o Postman envia usuario e senha em cada requisicao.
    """
    return jsonify(
        {
            "message": "Basic Auth funcionando.",
            "user": g.current_username,
            "role": g.current_user["role"],
        }
    )


@app.post("/login")
def login():
    """
    Login simples para gerar token.

    Requisicao esperada:
    {
        "username": "alice",
        "password": "alice123"
    }
    """
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    password = data.get("password")

    user = validate_user_password(username, password)
    if not user:
        return jsonify({"error": "Usuario ou senha invalidos."}), 401

    token = token_hex(16)
    TOKENS[token] = username

    return jsonify(
        {
            "message": "Login realizado com sucesso.",
            "token_type": "Bearer",
            "access_token": token,
            "api_key": user["api_key"],
            "user": {
                "username": username,
                "role": user["role"],
                "permissions": user["permissions"],
            },
        }
    )


@app.get("/token/perfil")
@require_bearer_token
@require_permission("read_profile")
def profile_with_token():
    """Exemplo de rota autenticada com token e autorizada por permissao."""
    return jsonify(
        {
            "message": "Voce acessou seu perfil usando token.",
            "user": g.current_username,
            "full_name": g.current_user["full_name"],
            "permissions": g.current_user["permissions"],
        }
    )


@app.get("/api-key/relatorios")
@require_api_key
@require_permission("read_reports")
def reports_with_api_key():
    """
    Exemplo de autenticacao com API key.

    API keys sao comuns em integracoes entre sistemas.
    """
    return jsonify(
        {
            "message": "Acesso liberado com API key.",
            "user": g.current_username,
            "reports": ["relatorio-financeiro", "relatorio-de-auditoria"],
        }
    )


@app.get("/admin/usuarios")
@require_bearer_token
@require_permission("manage_users")
def admin_users():
    """Somente quem tem permissao de administrar usuarios pode entrar."""
    return jsonify(
        {
            "message": "Area administrativa liberada.",
            "users": list(USERS.keys()),
        }
    )


@app.get("/usuarios/<username>/dados")
@require_bearer_token
def user_data(username):
    """
    Exemplo simples de controle de acesso.

    Regra:
    - o usuario pode ver os proprios dados
    - o admin pode ver os dados de qualquer usuario
    """
    current_user = g.current_user
    current_username = g.current_username

    if username != current_username and current_user["role"] != "admin":
        return (
            jsonify(
                {
                    "error": "Voce nao pode acessar os dados de outro usuario.",
                    "rule": "somente o proprio usuario ou um admin podem ver este recurso",
                }
            ),
            403,
        )

    target_user = USERS.get(username)
    if not target_user:
        return jsonify({"error": "Usuario nao encontrado."}), 404

    return jsonify(
        {
            "message": "Controle de acesso aplicado com sucesso.",
            "data": {
                "username": username,
                "full_name": target_user["full_name"],
                "role": target_user["role"],
            },
        }
    )


if __name__ == "__main__":
    # debug=True ajuda durante a aula, pois mostra erros de forma visivel.
    # Em producao, o ideal e desativar o modo debug.
    app.run(debug=True)
