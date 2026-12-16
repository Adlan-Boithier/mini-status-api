# Mini Status API

## But du service
Créer un petit service web qui présente une information simple et indique s'il répond. Le rendre ensuite transportable pour qu'il puisse fonctionner de la même manière sur une autre machine.

## Qui pourrait vérifier son état ?
Pendant le développement, je peux vérifier son état moi-même depuis le navigateur ou le terminal.

Dans un vrai projet, Kubernetes peut automatiser cette vérification, mais c'est l'application qui doit fournir un point de contrôle (par exemple une route `/health`). Kubernetes est configuré pour l'interroger et réagir au résultat : une vérification de disponibilité peut empêcher l'envoi de nouvelles demandes, et une vérification de fonctionnement peut demander le redémarrage d'un conteneur bloqué. Kubernetes ne crée donc pas la vérification à la place de l'application.

Pour la première version de ce projet, nous vérifierons la route nous-mêmes, puis nous utiliserons Kubernetes pour automatiser cette vérification.

## Comportement attendu
Le service fournit deux réponses : une page d'accueil qui explique ce qu'il fait et une route de santé qui indique s'il répond. La première version ne va pas chercher de données auprès d'un service externe.

## Installation & Prérequis
Il faut avoir `git` et `uv` installés.

Récupérer le projet puis entrer dans son dossier :
```
git clone <adresse-du-dépôt>
cd <dossier-du-dépôt>
```

`uv sync` installe les versions de dépendances listées dans `uv.lock` et crée le `.venv` s'il n'existe pas :
```
uv sync
```

## Lancer l'API
uv run fastapi dev main.py permet de lancer l'api à l'adresse http://127.0.0.1:8000
```
uv run fastapi dev main.py
```
La documentation interactive sera présente à http://127.0.0.1:8000/docs

## Lancer les tests
Cette commande lance tous les tests du dossier `tests/` :
```
uv run pytest
```

## Tests
Grâce à pytest, on peut créer des tests comme : 
```
from fastapi.testclient import TestClient
from main import app


client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}
```
Ces tests servent à regarder si l'application renvoie bien ce qu'elle est censée renvoyer.

## Demande et réponse
Une demande cherche à trouver une information, par exemple "GET /health" cherche à connaître la santé de l'appli. Le "200" et le JSON associé sont la réponse. 

## Non inclus dans la 1re version
La base de données, les comptes utilisateurs, la récupération de données depuis une API externe, n8n, AWS sont gardés pour d'éventuelles extensions. La première version se concentre sur le service, ses tests, Docker, Kubernetes et les vérifications automatiques.

## Notre mini-projet dans le cycle complet d'un projet

Les deux parcours ci-dessous sont côte à côte : à gauche, les grandes étapes qu'on retrouve généralement dans un projet logiciel complet ; à droite, le chemin réduit de notre Mini Status API.

```mermaid
%%{init: {"themeVariables": {"fontSize": "17px"}, "flowchart": {"nodeSpacing": 40, "rankSpacing": 50}}}%%
flowchart LR
    subgraph complet["CYCLE COMPLET D'UN PROJET LOGICIEL"]
        direction TB
        A["1. Besoin<br/>Quel problème résoudre ?"] --> B["2. Découverte<br/>Utilisateurs, besoins et attentes"]
        B --> C["3. Cadrage et priorités<br/>EN COURS dans notre projet"]
        C --> D["4. Architecture<br/>Sécurité, données et choix techniques"]
        D --> E["5. Construction<br/>Application et infrastructure"]
        E --> F["6. Vérification<br/>Tests, qualité et sécurité"]
        F --> G["7. Préparation d'une version<br/>Emballage et publication"]
        G --> H["8. Déploiement<br/>Préproduction puis production"]
        H --> I["9. Exploitation<br/>Surveillance, journaux et alertes"]
        I --> J["10. Incidents et retours<br/>Assistance, correction, retour arrière"]
        J --> K["11. Évolution ou fin de vie"]
        K -. "nouvelles demandes" .-> B
    end

    subgraph mini["NOTRE MINI STATUS API — PREMIÈRE VERSION"]
        direction TB
        M1["1. Cadrage du mini-projet<br/>EN COURS — README"] --> M2["2. Créer les deux routes"]
        M2 --> M3["3. Écrire et lancer les tests"]
        M3 --> M4["4. Construire et lancer avec Docker"]
        M4 --> M5["5. Automatiser les tests avec CI"]
        M5 --> M5K["6. Faire tourner le service dans Kubernetes (local)"]
        M5K --> M6["7. Vérifier le service<br/>État, journaux et démonstration"]
    end

    classDef current fill:#fff2cc,stroke:#d6a100,stroke-width:3px,color:#222,font-size:17px
    classDef included fill:#d9ead3,stroke:#38761d,color:#222,font-size:17px
    classDef partial fill:#e4d7f5,stroke:#674ea7,color:#222,font-size:17px
    class C,M1 current
    class E,G,M2,M3,M4,M5,M5K included
    class F,H,I,M6 partial
```

**Comment lire le schéma :** le jaune indique l'étape où nous sommes maintenant : définir le but et les limites. Le vert montre les phases que notre première version va pratiquer directement. Le violet indique des phases que nous ne verrons qu'en version réduite : nos tests couvriront les réponses principales, le service tournera seulement en local, et nous regarderons son état et ses journaux sans gérer un vrai service en production.

Notre projet est un exercice pédagogique : le besoin est volontairement simple et nous ne faisons pas d'étude auprès de vrais utilisateurs. Après le cadrage actuel, nous allons construire l'API, la tester, l'emballer avec Docker, automatiser les tests et la faire tourner localement. Cela nous fait parcourir une petite tranche du cycle complet.

La première version s'arrête avant un vrai déploiement en préproduction ou en production. Faire tourner le conteneur sur notre machine nous apprend à préparer et lancer le service, mais ne remplace pas la mise en production. AWS, la surveillance en continu, les alertes et la gestion d'incidents restent des étapes ultérieures. La documentation, la sécurité et la gestion des versions accompagnent plusieurs étapes du cycle plutôt que de n'intervenir qu'une seule fois.
