#!/usr/bin/env python3
"""Les réglages du centre, lus dans ~/.config/yah-control-center/config.toml (modèle : config.exemple.toml).

En Python : `import reglages` puis `reglages.lire("serveur.ssh")`. Depuis un script shell :
`reglages.py serveur.ssh`. Une clé absente ou invalide arrête le programme en disant laquelle : rien
n'est deviné."""
import json
import os
import re
import sys
import tomllib

FICHIER = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"),
                       "yah-control-center", "config.toml")
# Le jeton part à cette adresse : chiffrée, sauf vers ce poste (même règle que le client yah).
URL = r"(https://[A-Za-z0-9.-]+|http://(localhost|127\.0\.0\.1))(:[0-9]{1,5})?(/[A-Za-z0-9._~/-]*)?"
YAH = os.path.expanduser("~/.config/yah/client.json")  # écrit par le client yah : url, token, machine
NOM = r"[A-Za-z0-9_-]{1,40}"
# Ces valeurs entrent dans des commandes shell : rien qui puisse y être interprété. Pas de tiret en tête
# (ssh le lirait comme une option).
OUI_NON = "oui ou non"  # true ou false dans le fichier ; « oui » ou vide pour un script shell
SECONDES = "un nombre de secondes, de 0 à 60"
CLES = {
    "serveur.machine": (NOM, True),
    "serveur.ssh": (r"[A-Za-z0-9_][A-Za-z0-9_.@-]*", True),
    "commandes.claude": (r"[A-Za-z0-9_~/][A-Za-z0-9_./-]*", True),
    "commandes.sessions": (r"[~/][A-Za-z0-9_./-]*", True),
    "commandes.relancer": (r"[~/][A-Za-z0-9_./-]*", False),
    "presse_papiers.lu_par_le_serveur": (OUI_NON, False),
    "presse_papiers.ecrit_par_le_serveur": (OUI_NON, False),
    "liste.lue_apres": (SECONDES, False),
}


def arret(texte):
    sys.exit(f"yah-control-center : {texte}")


def charger():
    try:
        with open(FICHIER, "rb") as f:
            d = tomllib.load(f)
    except FileNotFoundError:
        arret(f"{FICHIER} absent ; copie config.exemple.toml et règle-le")
    except (OSError, ValueError) as e:
        arret(f"{FICHIER} illisible : {e}")
    valeurs = {}
    for section, contenu in d.items():
        if not isinstance(contenu, dict):
            arret(f"{FICHIER} : réglage inconnu « {section} »")
        valeurs.update((f"{section}.{k}", v) for k, v in contenu.items())
    for cle in valeurs:
        if cle not in CLES:
            arret(f"{FICHIER} : réglage inconnu « {cle} »")
    for cle, (forme, requis) in CLES.items():
        v = valeurs.get(cle)
        if v is None:
            if requis:
                arret(f"{FICHIER} : il manque « {cle} »")
        elif forme is OUI_NON:
            if not isinstance(v, bool):
                arret(f"{FICHIER} : « {cle} » attend true ou false")
        elif forme is SECONDES:
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= 60:
                arret(f"{FICHIER} : « {cle} » attend {SECONDES}")
        elif not isinstance(v, str) or not re.fullmatch(forme, v):
            arret(f"{FICHIER} : « {cle} » invalide")
    return valeurs


def lire(cle):
    """La valeur, ou None pour un réglage facultatif absent."""
    if cle not in CLES:
        raise KeyError(cle)
    return charger().get(cle)


def client_yah():
    """{url, token, machine} du client yah de ce poste, et {accessId, accessSecret} derrière Cloudflare Access."""
    try:
        with open(YAH) as f:
            mode = os.fstat(f.fileno()).st_mode
            d = json.load(f)
    except (OSError, ValueError) as e:
        arret(f"client yah illisible : {e}")
    if mode & 0o077:
        arret(f"{YAH} porte un jeton et doit être lisible de son seul propriétaire : chmod 600 {YAH}")
    if not re.fullmatch(URL, str(d.get("url") or "")):
        arret(f"url invalide dans {YAH} : https attendu (http seulement vers localhost)")
    # Cloudflare Access devant yah : facultatif, mais ses deux valeurs vont ensemble.
    acces = [d.get(k) for k in ("accessId", "accessSecret")]
    if any(v is not None for v in acces) and not all(isinstance(v, str) and v for v in acces):
        arret(f"accessId et accessSecret vont ensemble dans {YAH}")
    if not isinstance(d.get("token"), str) or not d["token"]:
        arret(f"token absent de {YAH}")
    if not re.fullmatch(NOM, str(d.get("machine") or "")):
        arret(f"nom de machine illisible dans {YAH}")
    return d


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in {*CLES, "ici"}:
        arret("usage : reglages.py " + "|".join([*CLES, "ici"]))
    valeur = client_yah()["machine"] if sys.argv[1] == "ici" else lire(sys.argv[1])
    print("oui" if valeur is True else "" if valeur is None or valeur is False else valeur)
