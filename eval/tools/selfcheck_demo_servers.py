#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Eprouve les trois serveurs de demonstration avec des corps JSON valides qui ne sont pas des objets.

`POST /api/login` avec `null` arretait expense-demo et medibook, sans authentification (#181,
2026-12-30). Leurs suites Playwright ne tournent pas en CI ; ce controle, si, et il ne demande que
Node. Il verifie les deux sens : la requete est refusee en 400 ET le serveur repond ensuite.

Run: python eval/tools/selfcheck_demo_servers.py
Exit 0 tout est conforme, 1 au moins un ecart, 2 Node absent.
"""
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HOSTILE = ("null", "[]", "42", '"texte"')
JSON_TYPE = {"Content-Type": "application/json"}
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

failures = []


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def call(base, method, path, raw=None, headers=None):
    """(statut, corps) ; statut None quand le serveur ne repond plus."""
    req = urllib.request.Request(base + path, method=method, headers=dict(JSON_TYPE, **(headers or {})),
                                 data=None if raw is None else raw.encode("utf-8"))
    try:
        with OPENER.open(req, timeout=5) as r:
            return r.status, r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8")
    except (OSError, ValueError) as e:
        return None, str(e)


def expect(label, got, want):
    if got != want:
        failures.append(label)
        print("  ECHEC : %s -- attendu %s, recu %s" % (label, want, got))


def login(base, email):
    status, body = call(base, "POST", "/api/login", json.dumps({"email": email, "password": "demo1234"}))
    expect("connexion normale de %s" % email, status, 200)
    return {"Authorization": "Bearer " + json.loads(body)["token"]} if status == 200 else {}


def inherited_names(base):
    """`__proto__` ouvrait une session sans mot de passe, `constructor` valait un jeton."""
    expect("connexion avec __proto__", call(base, "POST", "/api/login", '{"email": "__proto__"}')[0], 401)
    expect("journal d'audit avec le jeton constructor",
           call(base, "GET", "/api/audit", headers={"Authorization": "Bearer constructor"})[0], 401)


def expense(base):
    auth = login(base, "employee@demo")
    status, body = call(base, "POST", "/api/reports", "{}", auth)
    expect("expense : creation d'une note", status, 201)
    report = json.loads(body)["report"]["id"] if status == 201 else "absent"
    inherited_names(base)
    return [("POST", "/api/login", {}), ("PUT", "/api/reports/" + report, auth),
            ("POST", "/api/suggest-category", auth)]


def medibook(base):
    auth = login(base, "patient@demo")
    inherited_names(base)
    return [("POST", "/api/login", {}), ("POST", "/api/book", auth), ("POST", "/api/cancel", auth)]


def booking(base):
    expect("booking : etat initial avec une entree nulle",
           call(base, "POST", "/test/reset", '{"appointments": [null]}')[0], 204)
    valid = {"slotId": "11111111-1111-4111-8111-111111111111",
             "patientId": "22222222-2222-4222-8222-222222222222", "specialty": "general"}
    expect("booking : reservation apres cet etat",
           call(base, "POST", "/api/appointments", json.dumps(valid),
                {"Authorization": "Bearer valid-token"})[0], 201)
    return [("POST", "/api/appointments", {"Authorization": "Bearer valid-token"})]


def exercise(name, routes):
    port = free_port()
    base = "http://127.0.0.1:%d" % port
    server = subprocess.Popen([shutil.which("node"), os.path.join(ROOT, "examples", name, "app", "server.js")],
                              env=dict(os.environ, PORT=str(port)),
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            if call(base, "GET", "/health")[0] is not None:
                break
            time.sleep(0.1)
        n = 0
        for method, path, headers in routes(base):
            for raw in HOSTILE:
                expect("%s %s %s avec %s" % (name, method, path, raw),
                       call(base, method, path, raw, headers)[0], 400)
                n += 1
        expect("%s repond encore apres les corps hostiles" % name, server.poll(), None)
        print("  %s : %d corps hostiles envoyes" % (name, n))
    finally:
        server.kill()
        server.wait()


def main():
    print("selfcheck_demo_servers :")
    if not shutil.which("node"):
        print("BROKEN: node est introuvable", file=sys.stderr)
        return 2
    exercise("expense-demo", expense)
    exercise("medibook", medibook)
    exercise("booking-api-demo", booking)
    if failures:
        print("::error::%d ecart(s) sur les serveurs de demonstration." % len(failures))
        return 1
    print("  ok : chaque corps hostile est refuse en 400 et chaque serveur reste debout")
    return 0


if __name__ == "__main__":
    sys.exit(main())
