# DjangoShield

Package de sécurité défensive Django sous licence MIT, en développement.

## Plan de travail

Stack : Python, Django, DRF, Redis, pytest, GitHub Actions.
Objectif : package PyPI installable de sécurité défensive Django/DRF : rate limiting configurable, middleware/headers, logs d'authentification et d'audit, détection de connexions suspectes, inspection de permissions, contrôles configuration et endpoints sensibles, dashboard admin.
MVP : package installable, middleware de headers et check de configuration, tests et exemple Django synthétique. Matrice CI versions Django supportées. Pas de promesses de sécurité absolue.

Critère de validation du MVP — Vérifier un header sur une réponse Django et détecter une configuration invalide.

## Vérification

uv run --isolated --no-project --python 3.12 python -m unittest test_setup.py

Ce contrôle vérifie uniquement les prérequis et la documentation. Lors du premier développement, verrouiller les dépendances et ajouter le test fonctionnel décrit ci-dessus.

## Installation et utilisation

La CI teste Python 3.12 et 3.13 avec la version verrouillée de Django 5.2
et la version minimale Django 5.2.0. Installez le paquet avec
`pip install .`, puis ajoutez `djangoshield` à `INSTALLED_APPS` et
`djangoshield.middleware.SecurityHeadersMiddleware` à `MIDDLEWARE`.
Le middleware ajoute `X-Content-Type-Options: nosniff` si la réponse ne
contient pas déjà ce header. Il prend en charge les requêtes synchrones et
asynchrones. Il ne remplace pas les autres protections Django.

Le contrôle Django `djangoshield.W001` signale la désactivation de
`SECURE_CONTENT_TYPE_NOSNIFF`. Exécutez `python -m django check --settings=example.settings`
pour essayer la configuration synthétique fournie. DjangoShield ne garantit
pas à lui seul la sécurité d'une application.

Pour reproduire les tests avec les dépendances verrouillées :

```sh
uv sync --frozen
PYTHONDONTWRITEBYTECODE=1 uv run --frozen python -m unittest discover -v
```

Le contrôle `djangoshield.W002` signale l'absence du middleware de sécurité
DjangoShield et de `django.middleware.security.SecurityMiddleware`. Il ne
vérifie pas les headers ajoutés par un proxy ou un middleware personnalisé.

### Limitation de requêtes optionnelle

Ajoutez `djangoshield.ratelimit.RateLimitMiddleware` à `MIDDLEWARE` et
configurez par exemple :

```python
DJANGOSHIELD_RATE_LIMIT = {"requests": 100, "window_seconds": 60, "cache": "default"}
```

Sans ce réglage, le middleware laisse passer les requêtes. Le compteur utilise
une fenêtre fixe par adresse `REMOTE_ADDR` et renvoie HTTP 429 avec `Retry-After`
au-delà du seuil. Configurez un cache partagé dont `add` et `incr` sont
atomiques entre tous les processus ; le cache local en mémoire ne coordonne pas
plusieurs processus. Configurez les proxies de confiance pour que `REMOTE_ADDR`
représente le client : les en-têtes transférés ne sont pas utilisés. Les fenêtres
fixes permettent des pointes aux frontières et ne garantissent pas à elles seules
la protection contre les abus.

Le backend doit assurer des opérations `add` et `incr` atomiques et partager
les mêmes clés entre les processus et serveurs ; le cache de base de données
Django ne garantit pas ces incréments atomiques. Une perte ou éviction de clé
peut réinitialiser le compteur sans être détectée, donc un cache sujet à
l'éviction ne fournit pas de plafond strict. Si la clé disparaît entre `add`
et `incr`, la requête reçoit HTTP 503. Les erreurs de cache ne sont pas
ignorées. La synchronisation des horloges des serveurs est nécessaire pour
utiliser les mêmes fenêtres. Un test optionnel (`tests/check_redis_multiprocess.py`)
vérifie plusieurs processus contre un Redis dédié accessible par socket Unix ;
il nécessite le client Python `redis` et la variable
`DJANGOSHIELD_TEST_REDIS_SOCKET`. Il ne valide pas tous les backends ni les
comportements en cas de panne ou d'éviction.
