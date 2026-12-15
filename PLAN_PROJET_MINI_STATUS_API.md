# Mini Status API — Plan v2 : de l'API au cluster Kubernetes

**Version du plan :** 15 décembre 2026
**Remplace :** `PLAN_PROJET_MINI_STATUS_API.md` (conservé pour mémoire)
**Objectif :** apprendre à **déployer une API**, avec **Docker** puis **Kubernetes**.
**Contrainte :** tout doit rester gratuit (Docker Desktop en usage personnel, dépôt GitHub public, `ghcr.io`, kind, `cloudflared`).

## 1. Ce qui change par rapport au plan de Codex

| Plan v1 | Plan v2 | Pourquoi |
|---|---|---|
| Kubernetes = extension n°4, après base de données, n8n, AWS et Terraform | Kubernetes est **au cœur du plan** (étape 4) | C'est ton objectif ; le reste n'est pas nécessaire pour l'atteindre |
| CI = lancer les tests | CI = tests **+ construction et publication de l'image** | Sans image publiée, rien à déployer ailleurs que chez toi |
| Dockerfile = « ça démarre » | Dockerfile soigné : utilisateur non-root, `.dockerignore`, configuration par variable d'environnement | Ce sont les habitudes qui comptent en vrai déploiement |
| Étape 5 = rejouer en local | Étape 5 = **déploiement accessible depuis Internet, gratuit** (tunnel vers le cluster local) | « Déployer » veut dire mettre en ligne, pas seulement lancer chez soi |
| Échéances fixes au dimanche | Étapes séquentielles, durée indicative | Le calendrier initial a glissé d'un mois ; mieux vaut un rythme tenable |

Je garde ce qui marchait : petites étapes, un critère de validation par étape, et le principe « tu écris le code, tu peux l'expliquer ».

## 2. Où tu en es (état au 15 décembre)

| Étape v1 | État | Reste à faire |
|---|---|---|
| 0 — README + dépôt | À moitié | Le dépôt est initialisé mais **aucun commit** : tout est « non suivi » |
| 1 — Deux routes | Fait | Petits nettoyages (voir 1.1) |
| 2 — Tests | Presque | 3 tests passent. Il manque la preuve qu'un test **détecte** une erreur, et un lancement fiable (voir 1.1) |
| 3 — Docker | Pas commencé | Docker n'est **pas installé** sur cette machine |
| 4 — CI | Pas commencé | — |

## 3. Le parcours

### Étape 1 — Solidifier la base (≈ 2-3 h)

À faire :

- **Premier commit.** Ajoute et commite le code, les tests, le README et le plan. `t.txt` est ton brouillon personnel : ne l'ajoute pas au commit (n'ajoute que les fichiers du projet, un par un).
- **Corriger le lancement des tests.** `pytest` seul échoue (`No module named 'main'`), alors que `python -m pytest` passe. Ce sera la même erreur en CI. Indice : cherche l'option `pythonpath` dans la section `[tool.pytest.ini_options]` de `pyproject.toml`.
- **Casser volontairement l'API.** Change un mot dans la réponse de `/health`, lance les tests, lis l'échec, puis annule. C'est ce que demandait le critère de l'ancienne étape 2.
- **Nettoyer `main.py`** : retire les lignes vides entre `@app.get(...)` et `def`, et ajoute le retour à la ligne final. Choisis une seule langue pour les messages (français ou anglais) et raccourcis le message d'accueil.
- **Compléter `pyproject.toml`** : la description est encore « Add your description here ».
- **README** : ajoute les commandes pour installer, lancer l'API et lancer les tests. Retire Kubernetes de la liste « non inclus ».

Critère de validation : `git log` montre au moins un commit, et `uv run pytest` passe depuis un terminal neuf.

### Étape 2 — Docker (≈ 1 semaine)

Prérequis : installer Docker (Docker Desktop, ou OrbStack / Colima si tu préfères une option plus légère sur Mac). Vérifie avec `docker run hello-world`.

Ressource : [Parcours Docker pour débutants](https://docs.docker.com/learn/paths/get-started-with-docker-containers/)

À faire :

- Écrire un `Dockerfile` qui installe les dépendances **depuis `uv.lock`** (versions identiques à celles de ton poste) et démarre l'API avec `uvicorn`.
- Écrire un `.dockerignore` (au minimum `.venv`, `.git`, `__pycache__`, `.pytest_cache`) et constater l'effet sur le temps de construction.
- Construire l'image, lancer un conteneur avec un port publié, appeler `/` et `/health` depuis le navigateur.
- Consulter les journaux, arrêter, relancer, supprimer le conteneur.
- Faire tourner le processus avec un **utilisateur non-root**.
- Lire le port dans une variable d'environnement (`PORT`, valeur par défaut 8000) et le changer sans toucher au code.
- Optionnel : un `compose.yaml` pour lancer l'API avec une seule commande.

À savoir expliquer :

- l'image et le conteneur ;
- pourquoi l'API doit écouter sur `0.0.0.0` dans un conteneur ;
- pourquoi on copie d'abord les fichiers de dépendances, puis le code (le cache des couches).

Critère de validation : sur une machine sans Python configuré, `docker build` puis `docker run` suffisent pour obtenir les deux réponses.

### Étape 3 — GitHub Actions : tests, puis image (≈ 1 semaine)

Ressource : [Démarrage rapide de GitHub Actions](https://docs.github.com/en/actions/get-started/quickstart)

À faire :

- Publier le dépôt sur GitHub.
- Premier workflow : lancer les tests à chaque `push` et chaque pull request.
- Provoquer un échec, retrouver la ligne coupable dans les journaux du workflow, réparer.
- Deuxième job : construire l'image Docker.
- Troisième job : publier l'image sur **GitHub Container Registry** (`ghcr.io`), uniquement sur la branche principale, avec un tag lié au commit.
- Ajouter un badge de statut dans le README.

À savoir expliquer : pourquoi le job de publication ne doit s'exécuter que si les tests sont passés (`needs`).

Critère de validation : après un push sur `main`, tu peux faire `docker pull` de ton image depuis un autre dossier, ou depuis une autre machine.

### Étape 4 — Kubernetes en local (≈ 2 semaines)

Prérequis : `kubectl` et un cluster local. Je recommande **kind** (cluster dans Docker, proche d'un vrai cluster). **minikube** et le Kubernetes intégré à Docker Desktop conviennent aussi.

Ressource : [Kubernetes Basics](https://kubernetes.io/docs/tutorials/kubernetes-basics/)

C'est ici que tu apprendras le plus, donc je découpe en paliers. Chaque palier a un manifeste YAML que tu écris toi-même, dans un dossier `k8s/`.

| Palier | Tu fais | Tu observes |
|---|---|---|
| 4a — Pod | Charger ton image dans le cluster (`kind load docker-image`) et lancer un Pod | `kubectl get pods`, `describe`, `logs` |
| 4b — Deployment | Passer à un Deployment avec **3 réplicas** | Supprime un Pod : Kubernetes le recrée |
| 4c — Service | Exposer les Pods via un Service, puis `kubectl port-forward` | Les requêtes se répartissent entre les Pods |
| 4d — Sondes | Brancher `/health` comme `readinessProbe` et `livenessProbe` | Casse volontairement l'API dans un Pod et regarde la réaction |
| 4e — Configuration | Passer le port ou un message via un ConfigMap et une variable d'environnement | Changer la config sans reconstruire l'image |
| 4f — Mise à jour | Modifier le message d'accueil, publier une v2, faire un **rolling update** | Aucune coupure ; puis `kubectl rollout undo` |
| 4g — Ressources | Ajouter `requests` et `limits` | Ce qui se passe quand on les dépasse |

Optionnel : un Ingress, ou Kustomize pour éviter de dupliquer les YAML.

À savoir expliquer :

- Pod, Deployment, Service : qui crée quoi ;
- la différence entre *readiness* et *liveness*. Dans ton README, tu as déjà compris l'idée ;
- pourquoi le Pod est jetable et ne se répare pas lui-même.

Critère de validation : tu mets à jour l'API de v1 à v2 pendant qu'une boucle de requêtes tourne, sans erreur, puis tu reviens en arrière.

### Étape 5 — Un déploiement accessible depuis Internet, gratuit (≈ 1 semaine)

Règle : **aucun service payant**, aucune carte bancaire. Un cluster managé est donc exclu, tout comme un VPS.

Chemin principal : exposer ton cluster local avec un tunnel gratuit.

- Garder l'API dans le cluster kind de l'étape 4, avec l'image publiée à l'étape 3.
- Installer `cloudflared` et lancer un « quick tunnel » vers ton Service : tu obtiens une URL publique temporaire, sans compte.
- Appeler `/health` depuis ton téléphone, en 4G.
- Comprendre ce que ce déploiement a de temporaire : il s'arrête quand ton ordinateur s'éteint.

Variante : un hébergeur de conteneurs avec offre gratuite (par exemple Render). Les conditions changent souvent et certains demandent une carte, donc **lis les conditions avant de t'inscrire**. Dans ce cas, tu n'utilises pas Kubernetes, mais tu retrouves la même image.

Critère de validation : tu montres l'URL publique qui répond, et tu expliques ce qui la relie à ton conteneur.

Note : la livraison automatique depuis GitHub Actions n'est pas possible vers ton ordinateur. Elle devient une extension si tu choisis la variante hébergeur.

### Étape 6 — Présenter et rejouer (≈ 2-3 h)

- Clone le dépôt dans un dossier neuf et suis seulement le README.
- Prépare une démonstration de trois minutes : modification → push → tests → image → déploiement → réponse à jour.

## 4. Extensions (une à la fois, après l'étape 6)

Dans l'ordre que je recommande :

1. **Journaux et métriques** : journaux structurés, route `/metrics`, Prometheus et Grafana sur le cluster local. C'est la suite naturelle des sondes.
2. **Terraform** : à reporter. Il n'a de sens qu'avec un cloud, souvent payant.
3. **Base de données** : un deuxième service dans le cluster, avec un volume persistant. C'est là que Kubernetes devient difficile.
4. **Helm** : empaqueter tes manifestes.
5. **Jenkins, Consul, n8n** : à reprendre seulement si tu en as besoin, ce sont des sujets à part.

## 5. Règles de travail

1. Tu essaies d'abord. Si tu bloques, tu donnes ce que tu as tenté, le message d'erreur exact, et ce que tu en comprends.
2. Je réponds par un indice avant de donner la solution.
3. Une étape est validée quand tu montres le résultat **et** que tu l'expliques avec tes mots.
4. Un commit par palier : l'historique Git devient ton journal de bord.
