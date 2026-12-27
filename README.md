# DjangoShield

Projet en préparation sous licence MIT. Le MVP reste à implémenter.

## Plan de travail

Stack : Python, Django, DRF, Redis, pytest, GitHub Actions.
Objectif : package PyPI installable de sécurité défensive Django/DRF : rate limiting configurable, middleware/headers, logs d'authentification et d'audit, détection de connexions suspectes, inspection de permissions, contrôles configuration et endpoints sensibles, dashboard admin.
MVP : package installable, middleware de headers et check de configuration, tests et exemple Django synthétique. Matrice CI versions Django supportées. Pas de promesses de sécurité absolue.

Critère de validation du MVP — Vérifier un header sur une réponse Django et détecter une configuration invalide.

## Vérification

uv run --isolated --no-project --python 3.12 python -m unittest test_setup.py

Ce contrôle vérifie uniquement les prérequis et la documentation. Lors du premier développement, verrouiller les dépendances et ajouter le test fonctionnel décrit ci-dessus.
