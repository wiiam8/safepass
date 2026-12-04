# safepass

Petit outil en ligne de commande (Python) qui génère des mots de passe solides et estime la force d'un mot de passe.
Bibliothèque standard uniquement, **aucune dépendance externe**.

## Qu'est-ce que le projet ?

**safepass** fait deux choses :

- **`generate`** : génère des mots de passe aléatoires et solides.
- **`check`** : estime la force d'un mot de passe saisi (saisie masquée, jamais stocké ni affiché) et donne un niveau,
  de « très faible » à « très fort », avec une estimation en bits d'entropie.

L'idée est volontairement simple. Le but réel du projet est de montrer à quoi ressemble un dépôt qui **passe une chaîne
de sécurité CI/CD complète** avec SecureFlow.

## Utilisation

```bash
python -m safepass generate -l 20 -n 3   # trois mots de passe de 20 caractères
python -m safepass generate --no-symbols # lettres et chiffres uniquement
python -m safepass check                 # évalue un mot de passe (saisie masquée)
python -m unittest discover -s tests     # lance les tests
```

Avec Docker :

```bash
docker build -t safepass .
docker run --rm safepass generate -l 20
```

## Structure du dépôt

| Élément | Rôle |
|---|---|
| `safepass/` | le code de l'outil (génération, estimation de la force, interface en ligne de commande) |
| `tests/` | 10 tests unitaires : longueur, classes de caractères, unicité, erreurs |
| `Dockerfile` | empaquette l'outil dans une image sécurisée |
| `.github/workflows/secureflow.yml` | à chaque push : tests, puis scanners de sécurité, puis envoi des rapports à SecureFlow qui rend une décision |
| `scripts/` | le client CI de SecureFlow, qui lance les scanners et applique la décision |

## Pourquoi le résultat est un PASS

SecureFlow rend **PASS** seulement s'il n'y a **aucune alerte High ou Medium** (ni Critical).
Le code a été écrit pour que chaque scanner ne trouve rien de grave :

| Scanner | Ce qu'il cherche | Pourquoi c'est propre |
|---|---|---|
| **Bandit / Semgrep** | failles dans le code (`eval`, `shell=True`, MD5, injection SQL…) | rien de tout cela ; l'aléa vient de `secrets` (générateur cryptographique) et non de `random` |
| **Gitleaks** | secrets dans le code et dans l'historique Git | aucun secret dans le dépôt ; `.env` est ignoré par Git |
| **pip-audit** | dépendances vulnérables | zéro dépendance, donc rien à auditer |
| **IaC SecureFlow** | erreurs dans le Dockerfile et le workflow | image à version fixée, utilisateur non-root, `HEALTHCHECK`, `.dockerignore`, permissions minimales sur GitHub |

La sécurité est réelle et n'a pas été contournée : le code est sûr, il n'est pas masqué.
La seule exclusion, `--exclude scripts`, écarte le client SecureFlow lui-même, comme dans le dépôt de démonstration
`demo-target`.

## Le principe du « fail-closed »

Si un rapport manque, si le jeton est faux ou si l'API est injoignable, SecureFlow répond **ERROR**, jamais PASS.
Un PASS signifie donc que les scanners ont réellement tourné et n'ont rien trouvé de bloquant.

## Configuration de la CI

Dans le dépôt GitHub, ajouter deux secrets (*Settings → Secrets and variables → Actions*) :

- `SECUREFLOW_URL` : l'adresse publique de l'instance SecureFlow, sans `/` final.
- `SECUREFLOW_TOKEN` : le jeton généré dans SecureFlow (*projet → Settings → Generate token*).

## Pour aller plus loin

Le dépôt volontairement vulnérable `demo-target` de SecureFlow donne un **BLOCK** ; une fois corrigé, il donne un
**PASS**. La comparaison montre bien le rôle de la porte de sécurité.
