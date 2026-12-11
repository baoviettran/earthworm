"""One-time Logto hardening for a self-hosted earthworm, run on the server from deploy/.

    python3 logto_setup.py setup          # after `docker compose up -d logto`
    python3 logto_setup.py add-user <username> [display name]

Talks to Logto on 127.0.0.1 and sends the public Host header, so it works before
the reverse proxy is in place. Secrets go to ./.env and ./accounts.txt (mode 600),
never to stdout.
"""
import base64
import json
import os
import pathlib
import secrets
import string
import sys
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ENV_FILE = HERE / ".env"
ACCOUNTS_FILE = HERE / "accounts.txt"
# Seeded by logto_db_init_data.zip; its secret is published in upstream's apps/api/.env.example.
SEEDED_M2M_ID = "aq0f6indu0vn2mvomtfrb"
MANAGEMENT_RESOURCE = "https://default.logto.app/api"
M2M_NAME = "earthworm-api"


def read_env():
    env = {}
    for line in ENV_FILE.read_text().splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    return env


def write_env(updates):
    lines = ENV_FILE.read_text().splitlines()
    seen = set()
    for i, line in enumerate(lines):
        k = line.split("=", 1)[0].strip()
        if k in updates:
            lines[i] = f"{k}={updates[k]}"
            seen.add(k)
    lines += [f"{k}={v}" for k, v in updates.items() if k not in seen]
    ENV_FILE.write_text("\n".join(lines) + "\n")
    os.chmod(ENV_FILE, 0o600)


class Logto:
    def __init__(self, env):
        self.base = f"http://127.0.0.1:{env.get('LOGTO_PORT') or '3010'}"
        self.headers = {"Host": env["AUTH_DOMAIN"], "X-Forwarded-Proto": "https"}
        self.token = None

    def _send(self, method, path, body=None, headers=None, form=False):
        data = None
        h = dict(self.headers, **(headers or {}))
        if body is not None:
            if form:
                data = urllib.parse.urlencode(body).encode()
                h["Content-Type"] = "application/x-www-form-urlencoded"
            else:
                data = json.dumps(body).encode()
                h["Content-Type"] = "application/json"
        if self.token and not form:
            h["Authorization"] = f"Bearer {self.token}"
        req = urllib.request.Request(self.base + path, data=data, headers=h, method=method)
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                raw = r.read()
        except urllib.error.HTTPError as e:
            raise SystemExit(f"{method} {path} -> {e.code}: {e.read()[:300]!r}")
        try:
            return json.loads(raw) if raw else None
        except ValueError:
            return None

    def login(self, client_id, client_secret):
        basic = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()
        res = self._send("POST", "/oidc/token",
                         {"grant_type": "client_credentials", "resource": MANAGEMENT_RESOURCE, "scope": "all"},
                         headers={"Authorization": f"Basic {basic}"}, form=True)
        self.token = res["access_token"]

    def get(self, p):
        return self._send("GET", p)

    def post(self, p, b):
        return self._send("POST", p, b)

    def patch(self, p, b):
        return self._send("PATCH", p, b)

    def delete(self, p):
        return self._send("DELETE", p)


def connect(env):
    lt = Logto(env)
    if env.get("LOGTO_M2M_ID") and env.get("LOGTO_M2M_SECRET"):
        lt.login(env["LOGTO_M2M_ID"], env["LOGTO_M2M_SECRET"])
    else:
        lt.login(SEEDED_M2M_ID, env["SEEDED_M2M_SECRET"])
    return lt


def setup():
    env = read_env()
    app_url = f"https://{env['APP_DOMAIN']}"
    lt = connect(env)

    if not env.get("LOGTO_M2M_ID"):
        # Apps left by an interrupted earlier run: their secrets were never saved.
        for a in lt.get("/api/applications?page_size=100"):
            if a["name"] == M2M_NAME:
                lt.delete(f"/api/applications/{a['id']}")
        roles = lt.get(f"/api/applications/{SEEDED_M2M_ID}/roles")
        app = lt.post("/api/applications", {"name": M2M_NAME, "type": "MachineToMachine",
                                            "description": "Earthworm backend (replaces seeded app)"})
        write_env({"LOGTO_M2M_ID": app["id"], "LOGTO_M2M_SECRET": app["secret"]})
        lt.post(f"/api/applications/{app['id']}/roles", {"roleIds": [r["id"] for r in roles]})
        lt.login(app["id"], app["secret"])
        write_env({"SEEDED_M2M_SECRET": ""})
        print(f"created M2M app {app['id']} with {len(roles)} role(s)")

    if any(a["id"] == SEEDED_M2M_ID for a in lt.get("/api/applications?page_size=100")):
        lt.delete(f"/api/applications/{SEEDED_M2M_ID}")
        print("deleted seeded M2M app")

    spa_id = env["LOGTO_APP_ID"]
    lt.patch(f"/api/applications/{spa_id}", {
        "name": "Earthworm",
        "oidcClientMetadata": {"redirectUris": [f"{app_url}/callback"],
                               "postLogoutRedirectUris": [f"{app_url}/"]},
        "customClientMetadata": {"corsAllowedOrigins": [app_url]},
    })
    print(f"SPA app {spa_id}: redirect URIs set to {app_url}")

    resources = [r["indicator"] for r in lt.get("/api/resources?page_size=100")]
    if env["BACKEND_ENDPOINT"] not in resources:
        raise SystemExit(f"API resource {env['BACKEND_ENDPOINT']} missing in Logto; found {resources}")

    lt.patch("/api/sign-in-exp", {
        "signInMode": "SignIn",
        "signUp": {"identifiers": ["username"], "password": True, "verify": False},
        "signIn": {"methods": [{"identifier": "username", "password": True,
                                "verificationCode": False, "isPasswordPrimary": True}]},
        "socialSignInConnectorTargets": [],
        "branding": {"logoUrl": f"{app_url}/logo.png", "darkLogoUrl": f"{app_url}/logo.png"},
        "color": {"primaryColor": "#9333EA", "isDarkModeEnabled": False, "darkPrimaryColor": "#A855F7"},
    })
    print("sign-in: username + password only, self sign-up disabled, Earthworm branding")

    users = lt.get("/api/users?page_size=100")
    print(f"existing users: {len(users)}" + (f" ({', '.join(u.get('username') or u['id'] for u in users)})" if users else ""))


def add_user(username, name=None):
    env = read_env()
    lt = connect(env)
    alphabet = string.ascii_letters + string.digits
    password = "".join(secrets.choice(alphabet) for _ in range(14))
    user = lt.post("/api/users", {"username": username, "password": password, "name": name or username})
    with open(ACCOUNTS_FILE, "a") as f:
        f.write(f"{username}\t{password}\n")
    os.chmod(ACCOUNTS_FILE, 0o600)
    print(f"created user {username} ({user['id']}); password saved to {ACCOUNTS_FILE}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["setup"]:
        setup()
    elif sys.argv[1:2] == ["add-user"] and len(sys.argv) >= 3:
        add_user(sys.argv[2], " ".join(sys.argv[3:]) or None)
    else:
        raise SystemExit(__doc__)
