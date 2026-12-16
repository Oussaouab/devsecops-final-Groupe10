# DevSecOps final · Groupe 10

Ce dépôt constitue la **combinaison et l’intégration finale des Workshops 2 à 6** du module **DevSecOps** (Master DevOps & Cloud Computing, Université Abdelmalek Essaâdi, Faculté Polydisciplinaire de Larache). Il rassemble en un seul dépôt **Vulnado corrigée**, le pipeline GitHub Actions global unifiant les contrôles **SAST, SCA, sécurité des conteneurs et DAST**, la démonstration de supervision **Wazuh** en laboratoire, ainsi que l’intégralité de la documentation et des captures des cinq workshops réalisés par le Groupe 10.

## Sommaire

- [Pipeline GitHub Actions](#pipeline-github-actions)
- [Résultats vérifiés](#résultats-vérifiés)
- [Dependabot et Wazuh](#dependabot-et-wazuh)
- [Comparaison avant/après dans la CI](#comparaison-avantaprès-dans-la-ci)
- [Workshop 2 — Analyse SAST avec SonarQube et Semgrep](#workshop-2--analyse-sast-avec-sonarqube-et-semgrep)
- [Workshop 3 — Sécurisation des dépendances Maven avec Dependabot et OWASP Dependency-Check](#workshop-3--sécurisation-des-dépendances-maven-avec-dependabot-et-owasp-dependency-check)
- [Workshop 4 — OWASP ZAP : Détection automatique des vulnérabilités web](#owasp-zap--détection-automatique-des-vulnérabilités-web)
- [Workshop 5 — Sécurisation des images Docker avec Trivy](#workshop-5--sécurisation-des-images-docker-avec-trivy)
- [Workshop 6 — Supervision et détection avec Wazuh](#workshop-6--supervision-et-détection-avec-wazuh)

---

## Pipeline GitHub Actions

**BUILD/TEST → SAST → SCA → DOCKER/TRIVY → DAST/ZAP → VERDICT**

| Étape | Contrôle |
|---|---|
| BUILD/TEST | Maven 3.9.13 sous Java 8 compile et teste Vulnado. Le build fournit le JAR et les classes analysées par SonarQube. |
| SAST | SonarQube éphémère sur le runner et Semgrep avec règles verrouillées. Le Quality Gate indique ses conditions réellement évaluées. |
| SCA | OWASP Dependency-Check sous Java 21, cache NVD, rapports HTML et JSON, blocage à partir de CVSS 7. |
| DOCKER/TRIVY | Le JAR vérifié produit une seule image Vulnado. Trivy contrôle les vulnérabilités, les mauvaises configurations et les secrets. Tout constat HIGH ou CRITICAL est bloquant. |
| DAST/ZAP | ZAP recharge la même image après vérification de son identité. Les Baseline passifs du client et de l’API s’exécutent sur un réseau Docker interne avec PostgreSQL et le site auxiliaire, sans port publié. |
| VERDICT | Le verdict agrège les rapports et distingue constats bloquants, erreurs techniques et contrôles incomplets. ZAP peut publier ses rapports même après un blocage Trivy. |

Le [workflow](.github/workflows/devsecops.yml) se déclenche sur les pushes vers `devsecops-integration` et `main`, et sur les pull requests vers `main`. Le lancement manuel est configuré et disponible lorsque le workflow est présent sur la branche par défaut.

## Résultats vérifiés

Le [run de validation nº 49892741450](https://github.com/Oussaouab/devsecops-final-Groupe10/actions/runs/49892741450) a exécuté les six jobs dans l’ordre et publié **huit artefacts**. Le verdict global est **FAILURE**.

| Contrôle | Résultat observé |
|---|---|
| Maven et Docker | PASS. Six tests réussis et identité de l’image vérifiée après transfert au runner ZAP. |
| SonarQube | INCOMPLETE. Analyse exécutée, Quality Gate `OK` avec zéro condition évaluée. |
| Semgrep | SECURITY_FAIL. Deux faux positifs sur des références à un étage Docker local épinglé par digest. |
| Dependency-Check | SECURITY_FAIL. Le seuil CVSS ≥ 7 a été franchi. |
| Trivy | SECURITY_FAIL. 12 HIGH et 2 CRITICAL. |
| ZAP | WARN. Le client a produit des avertissements. Le Baseline de l’API a terminé sans alerte dans son périmètre passif. |

[Artefacts, constats et corrections restantes](docs/preuves/run-final.md) · [Comparatifs historiques avant/après](docs/preuves/README.md) · [Traçabilité des trois dépôts sources](docs/provenance.md)

## Dependabot et Wazuh

[Dependabot](.github/dependabot.yml) est configuré pour proposer des mises à jour Maven quotidiennes à la racine, avec un maximum de cinq PR de versions ouvertes. GitHub lira ce fichier sur `main` après livraison. L’état des alertes et mises à jour de sécurité du dépôt privé reste à confirmer dans les paramètres GitHub.

**Wazuh a validé la supervision de la cible Ubuntu du Workshop 6.** L’agent `001` collecte les journaux SSH et sudo et remonte l’inventaire de cette cible. **La collecte des journaux Vulnado n’est pas intégrée.** Les preuves Wazuh se rapportent au laboratoire. [Périmètre et preuves Wazuh](docs/wazuh/README.md)

## Comparaison avant/après dans la CI

Le workflow reconstitue les références historiques pour SonarQube et Semgrep, analyse les deux POM W3 avec Dependency-Check et compare l’image de référence avant W5 à l’image livrée avec Trivy. Le tableau du job VERDICT et l’artefact `avant-apres` proviennent des rapports de cette même exécution. [Références et corrections reprises](comparaison/README.md)

---

## Workshop 2 — Analyse SAST avec SonarQube et Semgrep

**Module :** DevSecOps\
**Groupe :** Groupe10\
**Application :** Vulnado\
**Date de réalisation :** 1er décembre 2026\
**Dépôt de remise :** [Oussaouab/workshop2-Groupe10](https://github.com/Oussaouab/workshop2-Groupe10) (privé)

### 1. Synthèse du travail réalisé

Ce workshop met en pratique l'analyse statique de sécurité (SAST) sur une application volontairement vulnérable. Nous avons préparé et compilé Vulnado, déployé SonarQube avec Docker, intégré son analyse dans GitHub Actions, puis réalisé une analyse complémentaire avec Semgrep. Les résultats ont été comparés avant de corriger les problèmes identifiés et de vérifier à nouveau la compilation, le fonctionnement et les résultats des deux scanners.

| Indicateur principal | Avant correction | Après correction |
|---|---:|---:|
| Problèmes actifs uniques — SonarQube | 34 | **0** |
| Problèmes à impact de sécurité — SonarQube | 23 | **0** |
| Alertes — Semgrep | 17 | **0** |
| Alertes de sécurité — Semgrep | 13 | **0** |
| Tests Maven réussis | 1 | **6** |
| Pipeline GitHub Actions | Success | **Success** |
| Quality Gate SonarQube local | OK | ERROR — couverture du nouveau code |

La réduction de 100 % concerne les alertes recensées dans le périmètre et avec les règles utilisés. Elle ne constitue pas une certification de sécurité complète. Le Quality Gate local final reste en échec, faute de rapport de couverture importé ; cette réserve est explicitée dans la section 10.

### 2. Objectifs et périmètre

Les objectifs de l'énoncé sont :

- Travailler sur un projet contenant des vulnérabilités intentionnelles, notamment des injections et du XSS.
- Configurer et exécuter SonarQube via Docker, puis intégrer l'analyse dans un pipeline CI.
- Utiliser Semgrep pour rechercher des patterns de sécurité complémentaires.
- Comparer les détections, limites et cas d'usage des deux outils.
- Corriger les problèmes identifiés et vérifier les résultats après remédiation.
- Fournir un dépôt GitHub nommé `workshop2-Groupe10`, un projet compilable, un workflow fonctionnel et un rapport accompagné de captures authentiques.

Le périmètre est l'analyse statique et la remédiation. Aucun exercice d'exploitation offensive ni reverse shell n'a été exécuté. L'analyse des dépendances historiques (SCA) est réservée au Workshop 3 ; les outils des workshops suivants n'ont pas été installés pour cette réalisation.

### 3. Application, environnement et architecture

#### 3.1. Application de référence

Vulnado est une application pédagogique Java/Spring Boot comprenant une API REST, un client web, une base PostgreSQL et un site interne de démonstration. Elle présente notamment des risques d'injection SQL, de XSS, de SSRF et d'exécution de commandes. La copie utilisée provient du [dépôt amont](https://github.com/asecurityguru/devsecops-gitlab-dast-with-owasp-zap-repo), l'ancien dépôt ScaleSec étant signalé indisponible lors de la préparation.

L'historique Git et l'attribution du projet d'origine ont été préservés. Le tag `vulnado-baseline` pointe vers le commit original `b1b8d8fd457b17db50c03f0f327838a2588fa6ab`. Le commit `e82ec2230d3aa5666383ce819cd1ba2804c6544d` représente l'état vulnérable adapté et utilisé pour les analyses de référence.

#### 3.2. Environnement technique

| Composant | Configuration ou version observée |
|---|---|
| Hôte | Windows 11 Professionnel ; Intel Core i7-1165G7 ; 24 Go de RAM |
| Laboratoire | `Lab-DevSecOps`, WSL2, Ubuntu 24.04.5 LTS |
| Ressources WSL2 | Limite globale : 12 Go de RAM, 6 processeurs logiques, 4 Go de swap |
| Docker | Docker Desktop 4.99.0 ; Engine 29.9.3 ; Compose v5.7.0 |
| Application | Java 8 ; Spring Boot 2.1.2.RELEASE |
| Compilation | Maven 3.9.13 ; Temurin 8u482 |
| Exécution Java (phase C) | Temurin 8u514 |
| Services applicatifs | PostgreSQL 16.16 ; NGINX 1.30.8 (versions constatées en phase C) |
| SonarQube | Community Build 26.11.0.134175 |
| Scanner SonarQube | SonarScanner CLI 8.5.0.16571 ; JVM Temurin 21.0.13 |
| Semgrep | Community Edition 1.187.0, exécutée dans Docker |
| CI | GitHub Actions, runner hébergé `ubuntu-24.04` |
| Travail de développement | Visual Studio Code connecté à WSL2 ; OpenAI Codex |

Le laboratoire avait été installé et validé auparavant. L'audit initial a confirmé l'utilisateur Linux `devsecops`, l'intégration Docker, un dépôt Git propre, l'absence de ressources Docker applicatives existantes et environ 10 Gio de mémoire WSL disponible. L'espace libre physique Windows relevé était de 288,88 Gio. Les autres distributions universitaires étaient arrêtées ; aucun changement global WSL2 n'a été nécessaire. Les travaux ont été limités au répertoire `~/lab-devsecops/workshops/workshop-02` et aux ressources dédiées.

#### 3.3. Architecture locale et CI

```mermaid
flowchart TD
    B[Navigateur Windows] -->|127.0.0.1:1337| C[Client NGINX]
    B -->|127.0.0.1:8080| A[API Vulnado Java 8]
    A --> D[(PostgreSQL Vulnado)]
    A --> I[Site interne NGINX]
    S[Sources du projet] --> SC[Compilation et SonarScanner]
    SC --> Q[SonarQube local :9000]
    Q --> QD[(PostgreSQL SonarQube)]
    S --> SG[Semgrep CE via Docker]
    S --> G[Dépôt GitHub privé]
    G --> CI[GitHub Actions : compilation et SAST]
    CI --> T[SonarQube temporaire via Docker]
    CI --> M[Semgrep CE via Docker]
    T --> V[Validation finale des deux jobs]
    M --> V
    T --> R[Artefacts de preuve]
    M --> R
```

Les deux projets Compose, `workshop-02` et `workshop-02-sonarqube`, disposent de réseaux distincts. Les seuls ports publiés sont ceux du client, de l'API et de SonarQube, liés à `127.0.0.1`. Les bases de données et le site interne ne sont pas publiés sur l'hôte. L'instance SonarQube de la CI est indépendante de l'installation locale ; aucun tunnel ni runner auto-hébergé n'est nécessaire.

![Six conteneurs actifs dans Docker Desktop](docs/screenshots/w2/before/02-docker-containers.webp)

*Capture 2 — Les quatre services applicatifs et les deux services SonarQube actifs dans Docker Desktop. Consommation mémoire des conteneurs affichée : 3,17 Go.*

### 4. Préparation, compilation et validation initiale

#### 4.1. Adaptations de compatibilité

L'audit a identifié un Dockerfile ancien (`openjdk:8`, installation non déterministe de Java et Maven, sélection interactive de `javac`), une compilation effectuée au démarrage, des images non versionnées, un démarrage de l'API sans garantie de disponibilité PostgreSQL et des ports publiés sur toutes les interfaces.

Les adaptations initiales ont conservé Java 8, le POM, Spring Boot et les sources métier :

| Fichiers | Adaptation réalisée |
|---|---|
| `Dockerfile` | Build multi-stage : `maven:3.9.13-eclipse-temurin-8-noble` pour compiler et tester ; `eclipse-temurin:8-jre-noble` pour exécuter le JAR. Installation initiale de `cowsay` et vérification de son chemin. |
| `.gitignore`, `.dockerignore` | Exclusion de `target/`, des métadonnées locales VS Code et des fichiers superflus ou sensibles ; contexte Maven limité au POM et aux sources. |
| `docker-compose.yml` | Projet nommé explicitement, PostgreSQL `16-bookworm`, healthcheck TCP avec `pg_isready`, dépendance `service_healthy`, retrait de `version` et `links`, publications locales uniquement. |
| `client/Dockerfile`, `internal_site/Dockerfile` | NGINX `1.30-alpine` et copie ciblée des ressources web nécessaires. |
| `client/index.html`, `client/login.html` | Passage du script Handlebars 4.1.0 à HTTPS, sans mise à jour de bibliothèque à ce stade. |

Les huit fichiers de préparation (six suivis modifiés et deux nouveaux fichiers d'exclusion) ont été contrôlés avec Git et `docker compose config --quiet`. Le code métier et les dépendances ont été conservés pour établir une référence SAST comparable. Ces choix correspondent à l'état initial adapté ; les durcissements de la section 9 ont ensuite fait évoluer les Dockerfiles et le client.

#### 4.2. Compilation et tests initiaux

Le build Docker a exécuté `mvn -B clean package` avec les tests activés. Les dix fichiers Java de production et le fichier de test ont été compilés. Le JAR Spring Boot `vulnado-0.0.1-SNAPSHOT.jar` a été généré, puis copié sous `/app/vulnado.jar` dans l'image d'exécution. Son intégrité, son manifeste, le bytecode Java 8 et le pilote PostgreSQL 42.2.5 ont été vérifiés. Le JAR mesurait 17 980 162 octets lors du build local initial.

| Contrôle | Résultat initial |
|---|---|
| Build Maven local | `BUILD SUCCESS` — 46,005 s |
| Build Maven CI (compilation et préparation des dépendances) | `BUILD SUCCESS` — 25,962 s |
| Tests | 1 exécuté, 0 échec, 0 erreur, 0 ignoré |
| Construction Docker | 3 images applicatives construites |
| Démarrage | 4 services actifs ; PostgreSQL `healthy` |

![Journal Maven du pipeline initial](docs/screenshots/w2/before/03-maven-build-success.webp)

*Capture 3 — Compilation réussie dans GitHub Actions, test Maven passé et génération du JAR.*

#### 4.3. Validation fonctionnelle initiale

Les tests locaux ont confirmé la connexion JDBC, l'initialisation des tables, la résolution DNS interne, le démarrage de Spring Boot et de NGINX, les réponses HTTP 200 du client, de l'API, de l'authentification et du site interne. La création et la relecture d'un commentaire de démonstration ont également réussi. Le relevé SQL a confirmé cinq utilisateurs et trois commentaires ; les quatre conteneurs avaient zéro redémarrage et environ 319 Mio de mémoire consommée au relevé.

![Vulnado avant remédiation](docs/screenshots/w2/before/01-vulnado-application.webp)

*Capture 1 — Interface Vulnado avant correction, avec le commentaire de validation de la phase initiale visible.*

### 5. Analyse SAST avec SonarQube

#### 5.1. Déploiement et méthode

SonarQube Community Build a été déployé avec Docker Compose et un PostgreSQL dédié (`postgres:16.16-bookworm`). Quatre volumes dédiés conservent les données de la base, les données SonarQube, les extensions et les journaux. Les prérequis Elasticsearch ont été contrôlés : `vm.max_map_count=1048576` en local, limites de fichiers et de processus compatibles. Aucun paramètre global WSL2 n'a été changé.

L'interface locale répond sur `http://127.0.0.1:9000`. Le projet privé SonarQube porte le nom **Workshop 2 - Vulnado** et la clé `workshop-02-vulnado`. Le mot de passe administrateur initial a été remplacé et un jeton d'analyse limité au projet a été créé. Les secrets sont conservés hors du dépôt, avec des permissions restrictives.

Les fichiers `sonarqube/compose.yml`, `sonarqube/scan.sh`, `sonarqube/api.py` et `sonarqube/sonar-project.properties` permettent le déploiement, l'analyse et l'export des preuves. Le scanner utilise les classes et dépendances fraîchement compilées dans une copie temporaire, le JDK 8 pour résoudre les types et les résultats Surefire. Sa propre JVM est Java 21. Les anciennes classes générées automatiquement par VS Code ne servent pas de référence.

Les deux scans initiaux ont indexé 25 fichiers (739 lignes de code). Le périmètre inclut les sources Java et tests, HTML, JavaScript, CSS, POM, Dockerfiles, Compose, configuration Spring et YAML GitLab CI. Les images, fichiers générés et supports d'exercice sont exclus. Les profils et le Quality Gate standards ont été conservés.

La première analyse a rencontré un avertissement d'écriture du modèle Spring sur montage en lecture seule et un HTTP 400 lors de l'export des hotspots. L'utilisation d'une copie temporaire inscriptible et la correction du paramètre API ont permis de compléter les exports. Les deux analyses ont ensuite été comparées avec des inventaires identiques. Un avertissement de *blame* Git sur les fichiers adaptés a été conservé dans les preuves.

#### 5.2. Résultats avant correction

| Catégorie MQR | Nombre | Répartition |
|---|---:|---|
| Sécurité | 23 | 1 haute, 5 moyennes, 17 faibles |
| Fiabilité | 11 | 4 hautes, 7 moyennes |
| Maintenabilité | 2 | 2 faibles |
| Security Hotspots | 0 | Aucun |

Les catégories MQR se recoupent : l'API retourne **34 problèmes uniques**, également classés en 23 `VULNERABILITY`, 10 `BUG` et 1 `CODE_SMELL`. Il ne faut pas additionner les catégories pour obtenir un nombre de problèmes distincts.

Les deux analyses ont été traitées avec le statut `SUCCESS`. Le Quality Gate `Sonar way` était `OK` : aucune condition évaluée à la première analyse, puis `new_violations=0` à la seconde. Les problèmes existants restaient néanmoins ouverts.

![Tableau de bord SonarQube initial](docs/screenshots/w2/before/04-sonarqube-dashboard.webp)

*Capture 4 — État initial Overall Code : 23 problèmes de sécurité (D), 11 de fiabilité (D), 2 de maintenabilité (A) et Quality Gate Passed.*

![Premières alertes de sécurité SonarQube](docs/screenshots/w2/before/05a-sonarqube-security-issues.webp)

*Capture 5a — Alertes de hachage faible, de CORS, de requête SQL dynamique et d'exécution Docker avec root.*

![Autres alertes de sécurité SonarQube](docs/screenshots/w2/before/05b-sonarqube-security-issues.webp)

*Capture 5b — Alertes complémentaires relatives aux conteneurs, à l'intégrité des ressources web, aux traces de débogage et aux méthodes HTTP.*

![Détail de la règle SonarQube java:S4790](docs/screenshots/w2/before/06-sonarqube-vulnerability-detail.webp)

*Capture 6 — Alerte de sévérité High concernant MD5 dans `Postgres.java`, ligne 67, règle `java:S4790`.*

Exemples d'autres règles effectivement signalées : `java:S2077` (SQL dynamique dans `User.java:49`), `java:S5122` (CORS dans `CommentsController.java` et `LoginController.java`), `java:S1143` (retours depuis des blocs `finally`), `java:S4036` (résolution de commande via PATH), `java:S3752` (méthodes HTTP), `Web:S5725` et `docker:S6471` (intégrité web et privilèges Docker).

### 6. Intégration dans GitHub Actions

#### 6.1. Organisation du dépôt et du pipeline

Le dépôt de remise est privé et nommé `workshop2-Groupe10`. Une clé SSH dédiée au laboratoire et une session GitHub CLI isolée ont été configurées. Le blocage initial d'authentification CLI a été résolu via l'autorisation dans le navigateur, puis contrôlé avec `gh auth status`. Le remote `origin` conserve le dépôt amont ; `submission` désigne le dépôt de remise. La publication a préservé l'historique, le tag initial et les mentions de licence.

Le workflow initial [`.github/workflows/sonarqube.yml`](https://github.com/Oussaouab/workshop2-Groupe10/blob/7a73f62b0c55d2d9a66384b16817971b5917d010/.github/workflows/sonarqube.yml), contrôlé avec `actionlint 1.7.12`, effectuait les opérations suivantes pour SonarQube :

1. Récupération du code et du tag de référence.
2. Contrôle des ressources du runner et récupération des images d'analyse.
3. Démarrage d'une instance temporaire de SonarQube et de PostgreSQL, puis initialisation du projet.
4. Compilation Java 8, tests Maven, scan et attente du traitement serveur.
5. Contrôle du Quality Gate.
6. Conservation des journaux et exports comme artefacts, puis nettoyage des seules ressources du run.

Les actions officielles sont épinglées par SHA, les permissions sont limitées à `contents: read`, le délai du job est de 20 minutes et les artefacts sont conservés sept jours. Le workflow ne déploie pas l'application vulnérable. Le runner hébergé évite d'exposer le SonarQube local et ne dépend pas du poste de travail. Le quota et la limitation des dépenses ont été confirmés avant publication.

#### 6.2. Première exécution réelle

[Pipeline initial nº 46717430772](https://github.com/Oussaouab/workshop2-Groupe10/actions/runs/46717430772) — commit `e82ec223`.

| Contrôle | Résultat |
|---|---|
| Statut | Success, dès le premier essai |
| Durée | Job : 3 min 53 s ; exécution totale : 3 min 57 s |
| Prérequis du runner | `vm.max_map_count=524288` ; 9,1 Gio de disque libre après récupération des images |
| Compilation / tests | BUILD SUCCESS ; 1 test réussi |
| SonarScanner / traitement | EXECUTION SUCCESS / SUCCESS |
| Quality Gate | OK, zéro condition évaluée sur l'instance neuve |
| Résultats | 34 problèmes uniques, 23 à impact sécurité, identiques au scan local |
| Artefact | [sonarqube-sast-46717430772-1](https://github.com/Oussaouab/workshop2-Groupe10/actions/runs/46717430772/artifacts/15525226644) |

Les manifestes des fichiers analysés ont le même SHA-256 en local et en CI, et les inventaires concordent par règle, fichier, ligne, catégorie et sévérité. Une copie locale des preuves CI a été conservée avant l'expiration de l'artefact annoncée au 8 décembre 2026.

![Première exécution GitHub Actions et artefact](docs/screenshots/w2/before/07-08-github-actions-success-artifacts.webp)

*Captures 7–8 — Pipeline initial réussi, commit de référence et artefact d'analyse disponible.*

### 7. Analyse SAST avec Semgrep

Semgrep Community Edition 1.187.0 a été exécuté via l'image officielle `semgrep/semgrep:1.187.0` épinglée par digest, sur une copie en lecture seule du commit `e82ec223`, avec réseau et télémétrie désactivés pendant le scan. La limite du conteneur était de 2 CPU et 2 Gio de mémoire. Aucun compte Semgrep Cloud ni installation native n'a été nécessaire.

La sélection de 42 règles officielles (dont 8 en mode *taint*) est fixée au commit `a5ad1714f00c9f7fde980cab0ea1d6dc6d414fd2` du catalogue Semgrep. Le fichier `semgrep/rules.lock` conserve les chemins et empreintes des règles ; les scripts `semgrep/scan.sh` et `semgrep/report.py` assurent l'exécution et la restitution des résultats. Une empreinte mal transcrite a été corrigée à partir du catalogue officiel avant l'analyse.

Sur 25 fichiers soumis, 22 ont effectivement été analysés. Aucune règle sélectionnée ne s'appliquait à `client/css/main.css`, `pom.xml` et `src/main/resources/application.properties`, bien que SonarQube ait indexé ces fichiers. Deux diagnostics `PartialParsing` dans le template Handlebars de `client/index.html` (lignes 69 et 73) ont été conservés. Le mode strict a retourné le code 3 ; la relance tenant compte de ces diagnostics documentés a retourné 0 avec les mêmes 17 résultats. Le script reste en échec pour tout autre diagnostic inattendu.

#### 7.1. Résultats initiaux

| Sévérité Semgrep | Sécurité | Bonnes pratiques | Total |
|---|---:|---:|---:|
| ERROR | 3 | 0 | 3 |
| WARNING | 10 | 0 | 10 |
| INFO | 0 | 4 | 4 |
| **Total** | **13** | **4** | **17** |

| Règle (nom court) | Sévérité | Localisation | Risque associé |
|---|---|---|---|
| `missing-user` | ERROR | `Dockerfile:18` | Privilèges excessifs, CWE-250 |
| `missing-integrity` | WARNING | `client/index.html:57,60` ; `client/login.html:40,43` | Intégrité des ressources, CWE-353 |
| `jquery-insecure-method` | WARNING | `client/js/index.js:31` | XSS, CWE-79 |
| `unrestricted-request-mapping` | WARNING | `CowController.java:11` ; `LinksController.java:15,19` | Méthodes HTTP trop larges ; revue du risque CSRF (CWE-352) |
| `command-injection-process-builder` | ERROR | `Cowsay.java:11` | Injection de commandes, CWE-78 |
| `use-of-md5` | WARNING | `Postgres.java:67` | Hachage faible, CWE-328 |
| `formatted-sql-string`, `jdbc-sqli` | ERROR, WARNING | `User.java:49` | Injection SQL, CWE-89 |

Les deux alertes SQL concernent la même requête. Les quatre alertes INFO concernent des images de base non épinglées par digest. La règle SSRF sélectionnée n'a remonté aucune alerte.

![Résultats Semgrep avant correction](docs/screenshots/w2/before/09-semgrep-before-correction.webp)

*Capture 9 — Scan Semgrep initial : 42 règles, 22 fichiers effectivement analysés et 17 alertes ; environ 99,5 % des lignes traitées par le parseur.*

### 8. Comparaison des deux outils

| Problème ou famille | SonarQube | Semgrep | Interprétation |
|---|---|---|---|
| SQL dynamique | `java:S2077` | `formatted-sql-string`, `jdbc-sqli` | Même requête dans `User.java` ; les alertes se recoupent. |
| MD5 | `java:S4790` | `use-of-md5` | Même algorithme faible pour les mots de passe, sévérités non directement comparables. |
| Processus externe | `java:S4036` | `command-injection-process-builder` | Deux aspects d'un même appel : résolution via PATH et injection de commandes. |
| Méthodes HTTP | `java:S3752` | `unrestricted-request-mapping` | Même absence de méthodes explicites ; le risque CSRF exige une revue du contexte. |
| Intégrité web | `Web:S5725` | `missing-integrity` | Recoupement sur Handlebars ; Semgrep signale aussi les scripts jQuery. |
| Privilèges Docker | `docker:S6471` | `missing-user` | Recoupement sur l'image Java ; SonarQube signale également les deux images NGINX. |
| CORS, traces, `finally`, HTML/CSS | Signalés | Pas de signalement équivalent dans l'inventaire initial | Apport des contrôles qualité et sécurité SonarQube. |
| Rendu jQuery et images sans digest | Pas d'alerte équivalente relevée | Signalés | Apport des règles ciblées Semgrep. |
| SSRF dans `LinkLister` | Non signalé | Non signalé | Risque identifié par revue manuelle du code, puis corrigé. |

SonarQube offre un suivi centralisé, des métriques, l'historique des corrections et une analyse intégrée à la compilation. Semgrep fournit des contrôles ciblés, rapides et reproductibles sur les sources, avec des règles épinglées. SonarQube Community Build limite notamment l'analyse approfondie des injections ; Semgrep CE présente des limites de flux inter-fichiers et de couverture liées aux règles choisies. Les écarts de nombre d'alertes ne démontrent donc pas la supériorité absolue d'un outil.

Les deux scanners sont complémentaires : suivi de la qualité et de la remédiation pour SonarQube, recherche ciblée de patterns et contrôle rapide pour Semgrep. La revue du code reste indispensable pour interpréter les alertes, évaluer le contexte et identifier des risques non remontés.

### 9. Corrections apportées

Les rapports initiaux ont été conservés avant remédiation. Le commit adapté `e82ec223` et le tag original demeurent accessibles. La phase de correction a concerné 28 fichiers selon l'inventaire de validation, sans mise à jour du POM ni modification du workflow SonarQube. Les versions Java et Spring Boot ont été conservées.

| Risque ou défaut | Correction effectivement réalisée |
|---|---|
| Injection SQL | Requêtes JDBC paramétrées (`PreparedStatement`, `setString`), fermeture automatique des ressources. |
| Hachage MD5 des mots de passe | PBKDF2-HMAC-SHA256, sel aléatoire, 600 000 itérations ; désactivation des anciens hachages. |
| Authentification et autorisation | JWT à durée d'une heure et clé générée au démarrage ; auteur déduit du jeton et suppression limitée au propriétaire. |
| XSS et ressources tierces | Rendu des commentaires par `textContent`, retrait des scripts CDN, maintien du contrôle d'intégrité de la feuille Bootstrap. |
| Injection de commandes | Remplacement de l'appel à `cowsay` par une production du résultat en Java. |
| SSRF, identifié par revue de code | Destination interne fixe, redirections interdites, délai et taille de réponse bornés. |
| CORS et méthodes HTTP | Origines locales autorisées explicitement ; méthodes HTTP déclarées. |
| Privilèges Docker et reproductibilité | Images de base épinglées par digest ; exécution Java et NGINX sous UID 1000 et 101, zéro capacité effective et `NoNewPrivs=1` vérifiés. |
| Fiabilité et maintenabilité | Retrait des traces brutes et des retours dans `finally` ; correction des défauts HTML d'accessibilité et de surcharge CSS. |

Le premier démarrage NGINX durci a échoué sur `/run/nginx.pid`. Le déplacement du PID vers `/tmp` a résolu ce problème. PostgreSQL est resté démarré pendant la migration ; l'empreinte des commentaires conservés correspond à la sauvegarde préalable. Quatre anciens comptes de démonstration ont été désactivés et le compte `rick` a reçu un nouveau mot de passe local, non publié.

![Correction SQL dans User.java](docs/screenshots/w2/after/10-sql-injection-correction.webp)

*Capture 10 — Exemple de remédiation dans `User.java` : utilisation d'un PreparedStatement et de `setString` pour dissocier les données de la requête SQL. La fin de la requête est hors cadre.*

### 10. Résultats après correction

#### 10.1. SonarQube et Semgrep

| Indicateur | Avant | Après | Réduction |
|---|---:|---:|---:|
| SonarQube — problèmes actifs uniques | 34 | 0 | 100 % |
| SonarQube — sécurité | 23 | 0 | 100 % |
| SonarQube — fiabilité | 11 | 0 | 100 % |
| SonarQube — maintenabilité | 2 | 0 | 100 % |
| SonarQube — Security Hotspots | 0 | 0 | — |
| Semgrep — alertes totales | 17 | 0 | 100 % |
| Semgrep — sécurité | 13 | 0 | 100 % |
| Semgrep — bonnes pratiques | 4 | 0 | 100 % |
| Semgrep — diagnostics de parsing | 2 | 0 | 100 % |

La réduction est calculée par `(avant - après) / avant × 100` pour les indicateurs initialement non nuls. Les 34 problèmes SonarQube initiaux sont marqués `FIXED`. Les profils SonarQube, les versions des scanners et les 42 règles Semgrep ont été conservés. Deux classes Java supplémentaires portent le périmètre à 27 fichiers indexés et 758 lignes de code côté SonarQube, et 24 fichiers effectivement analysés sur 27 soumis côté Semgrep. Les trois fichiers non couverts par les règles Semgrep restent les mêmes.

![SonarQube après correction](docs/screenshots/w2/after/11-sonarqube-after-correction.webp)

*Capture 11 — Zéro problème ouvert dans les trois catégories MQR, notes A ; le Quality Gate local demeure Failed en raison de la couverture du nouveau code.*

![Semgrep après correction](docs/screenshots/w2/after/12-semgrep-after-correction.webp)

*Capture 12 — 42 règles exécutées, 24 fichiers analysés, zéro alerte et environ 100 % des lignes traitées par le parseur.*

#### 10.2. Interprétation du Quality Gate

| Contrôle | Avant | Après |
|---|---|---|
| Quality Gate local | OK | ERROR |
| Violations nouvelles après remédiation | — | 0 |
| Couverture du nouveau code après remédiation | — | 0 % rapporté, seuil 80 % |
| Quality Gate CI sur instance temporaire | OK | OK |

L'échec du Quality Gate local est lié à `new_coverage` : aucun rapport JaCoCo de couverture n'a été importé. Le fait que six tests passent ne permet pas, à lui seul, de mesurer la couverture réelle. Le Quality Gate n'a pas été désactivé ni modifié pour contourner cette condition. En CI, l'instance temporaire sans historique ne renvoie aucune condition évaluée lors de sa première analyse ; le statut OK ne signifie donc pas que le seuil de 80 % a été atteint. Les inventaires de problèmes actifs locaux et CI concordent sur les mêmes empreintes de sources.

### 11. Tests de régression et validation finale

La compilation Java 8/Maven 3.9.13 a réussi après remédiation. Les cinq tests supplémentaires portent le total à **6 réussis, 0 échec, 0 erreur et 0 ignoré**, en local et en CI. Les images concernées ont été reconstruites et les services nécessaires redémarrés.

Les tests HTTP contrôlés de la phase G ont fourni les résultats suivants :

| Vérification | Résultat observé |
|---|---|
| Client et API | HTTP 200 |
| Ancien mot de passe | HTTP 401 — refusé |
| Authentification corrigée | HTTP 200 |
| Création de commentaire | HTTP 201 |
| Suppression par son auteur | HTTP 204 |
| Suppression d'un commentaire tiers | HTTP 404 — refusée |
| CORS, origine locale autorisée | HTTP 200 |
| CORS, origine externe de test | HTTP 403 |
| Accès aux liens internes | HTTP 200 |
| Destination non autorisée | HTTP 400 |
| Méthode non permise | HTTP 405 |

![Interface Vulnado après remédiation](docs/screenshots/w2/after/14-vulnado-after-correction.webp)

*Capture 14 — Interface de Vulnado après correction, avec le formulaire de commentaire. Cette capture ne montre pas de commentaire publié ; les résultats HTTP ci-dessus constituent les preuves complémentaires des tests fonctionnels.*

Lors du contrôle manuel dans le navigateur après remédiation, un message de lecture des commentaires a d'abord été observé. Après reconnexion/actualisation demandée, il n'apparaît plus dans la dernière capture acceptée. La création et la lecture via le navigateur ne sont pas démontrées par cette dernière image ; les tests HTTP consignés restent la preuve technique disponible. Aucune cause certaine de ce premier message n'a été établie.

#### 11.1. Pipeline après correction

[Pipeline final nº 46728056575](https://github.com/Oussaouab/workshop2-Groupe10/actions/runs/46728056575) — commit `253adf6`.

| Contrôle | Résultat |
|---|---|
| Statut | Success, dès la première exécution |
| Durée | Job : 3 min 56 s ; exécution totale : 4 min 01 s |
| Compilation et tests | BUILD SUCCESS ; 6 tests réussis |
| Analyse SonarQube | Traitée ; aucun problème actif dans le périmètre analysé |
| Quality Gate CI | OK sur instance neuve, sans condition évaluée |
| Artefact | [sonarqube-sast-46728056575-1](https://github.com/Oussaouab/workshop2-Groupe10/actions/runs/46728056575/artifacts/15530313858) |

![Pipeline GitHub Actions après correction](docs/screenshots/w2/after/13-github-actions-after-correction.webp)

*Capture 13 — Exécution CI réussie sur le commit de remédiation, avec l'artefact SonarQube disponible.*

#### 11.2. Intégration complémentaire de Semgrep dans la CI — 16 décembre 2026

Les deux exécutions historiques ci-dessus intégraient SonarQube ; Semgrep avait initialement été exécuté en local. Le commit [`2d9fb8c`](https://github.com/Oussaouab/workshop2-Groupe10/commit/2d9fb8cfa3831830a9953666f294d765bb5ceb59) complète le même workflow : les jobs SonarQube (compilation Maven et tests inclus) et Semgrep sont exécutés en parallèle sur les runners GitHub hébergés. Le job `validation` attend leurs résultats avec `needs: [sonar, semgrep]` et échoue si l'un des deux jobs ne réussit pas.

Le job Semgrep réutilise `semgrep/scan.sh`, l'image officielle épinglée par digest et les 42 règles verrouillées de l'analyse locale. Il vérifie que le commit analysé correspond au commit du run, puis bloque la validation en cas d'alerte, d'avertissement de parsing ou d'erreur. Les preuves JSON, SARIF, TSV, les journaux et les empreintes sont publiés en artefact, y compris lorsqu'un contrôle échoue (si des fichiers de preuve sont disponibles).

| Mesure du premier scan Semgrep en CI | Résultat observé |
|---|---|
| Version | 1.187.0 |
| Règles exécutées | 42 |
| Fichiers effectivement analysés | 24 sur 27 |
| Alertes | 0 |
| Avertissements de parsing / erreurs | 0 / 0 |
| Contrôle bloquant Semgrep | OK |

- [Exécution GitHub Actions des deux analyses SAST](https://github.com/Oussaouab/workshop2-Groupe10/actions/runs/49876541804)
- [Artefact Semgrep du run 49876541804](https://github.com/Oussaouab/workshop2-Groupe10/actions/runs/49876541804/artifacts/17036582482) (rétention : 7 jours).

Les captures historiques sont conservées sans modification. Ces nouveaux résultats ne remplacent pas les mesures locales avant/après, et les limites de couverture ainsi que la réserve concernant le Quality Gate SonarQube demeurent applicables.

### 12. Reproduction et traçabilité

#### 12.1. Références Git

| Référence | Rôle |
|---|---|
| `vulnado-baseline` / `b1b8d8fd457b17db50c03f0f327838a2588fa6ab` | Application originale avant adaptation |
| `59d14df` | Enregistrement de la référence vulnérable adaptée |
| `343d11d` | Intégration CI SonarQube isolée |
| `e82ec2230d3aa5666383ce819cd1ba2804c6544d` | État vulnérable adapté ; scans initiaux et premier pipeline |
| `9615528` | Configuration et référence Semgrep |
| `253adf6` | Remédiation et validation finale du code |

À la clôture de la phase G, l'arborescence Git était propre, `git diff --check` réussi et `submission/main` correspondait à `253adf6`. Le remote amont est conservé. Les contrôles de recherche de secrets sur les fichiers publiés et les preuves CI n'ont pas trouvé les secrets recherchés. Les rapports bruts et les informations d'authentification sont maintenus hors de Git.

#### 12.2. Organisation des fichiers utiles

| Emplacement relatif | Rôle |
|---|---|
| `src/`, `client/`, `internal_site/` | Sources et services de l'application |
| `pom.xml`, `Dockerfile`, `docker-compose.yml` | Compilation Maven et environnement applicatif |
| `sonarqube/compose.yml` | Déploiement SonarQube et base dédiée |
| `sonarqube/scan.sh`, `sonarqube/api.py`, `sonarqube/sonar-project.properties` | Compilation, analyse et restitution des preuves SonarQube |
| `sonarqube/baseline.json` | Référence et empreintes des résultats initiaux |
| `semgrep/scan.sh`, `semgrep/report.py`, `semgrep/rules.lock` | Analyse Semgrep et verrouillage des règles |
| `semgrep/baseline.json` | Référence Semgrep initiale |
| `.github/workflows/sonarqube.yml` | Pipeline CI SonarQube et Semgrep ; validation commune |
| `docs/screenshots/before/`, `docs/screenshots/after/` | Captures authentiques de ce rapport |
| `LICENSE`, `LICENSE-APACHE-2.0` | Licence et attribution préservées |

#### 12.3. Contrôles reproductibles

Dans le laboratoire déjà configuré, depuis la racine du dépôt :

```bash
# Contrôler la configuration et les services applicatifs existants
# Ces commandes ne reconstruisent pas et ne redémarrent pas les services.
docker compose config --quiet
docker compose ps --all

# Vérifier les références Git
git rev-parse vulnado-baseline
git log -1 --oneline
git status --short --branch
```

Pour reproduire le scan Semgrep initial, la commande documentée et utilisée pendant la préparation est :

```bash
bash semgrep/scan.sh e82ec223
```

Pour analyser l'état corrigé, le même script et les mêmes règles épinglées sont utilisés avec la référence `253adf6`. L'analyse SonarQube repose sur `sonarqube/scan.sh` et la configuration `sonarqube/sonar-project.properties` ; les paramètres de connexion et d'authentification doivent être configurés localement sans publier les secrets. Le [workflow CI](https://github.com/Oussaouab/workshop2-Groupe10/blob/7a73f62b0c55d2d9a66384b16817971b5917d010/.github/workflows/sonarqube.yml) contient la procédure exécutable de démarrage de l'instance temporaire, de compilation et de scan. L'instance locale existante peut être consultée sur `http://127.0.0.1:9000`. Le client local est accessible sur `http://127.0.0.1:1337`.

Ces indications décrivent l'environnement et les scripts effectivement réalisés ; elles ne constituent pas une nouvelle procédure d'installation sur une machine vierge. L'état original vulnérable n'a pas vocation à être exposé publiquement.

#### 12.4. Inventaire des preuves techniques conservées localement

Les chemins ci-dessous sont relatifs à la racine du laboratoire `workshop-02`. Les dossiers de rapports bruts sont ignorés par Git ; ils ne sont donc pas présentés comme des liens publics du dépôt.

| Preuve | Emplacement local |
|---|---|
| SonarQube initial | `sonarqube/results/20261201T180223Z-h0As0G/` |
| SonarQube initial, confirmation | `sonarqube/results/20261201T180441Z-VX4s1y/` |
| SonarQube CI initial | `sonarqube/results/ci-46717430772/` |
| Semgrep initial | `semgrep/results/20261201T185541Z-2y8Bjy/` |
| SonarQube après correction | `sonarqube/results/20261201T193143Z-EpMJb1/` |
| Semgrep après correction | `semgrep/results/20261201T193143Z-CtSWKH/` |
| Correspondance des alertes | `semgrep/results/phase-g-validation/correspondance-initiale.tsv` |
| Comparaison avant/après | `semgrep/results/phase-g-validation/comparison.json` |
| Tests fonctionnels | `semgrep/results/phase-g-validation/functional.log` |
| Inventaire des fichiers concernés | `semgrep/results/phase-g-validation/files-changed.txt` |
| SonarQube CI final | `sonarqube/results/ci-46728056575/` |

Les preuves comprennent les journaux Maven et scanner, les exports JSON des problèmes, métriques et Quality Gates, les rapports Semgrep JSON et SARIF, les inventaires TSV et les empreintes de sources. Les artefacts CI sont téléchargeables tant que GitHub les conserve ; les copies locales ont été sauvegardées pour la traçabilité. Les 14 captures intégrées à ce rapport couvrent les 14 preuves prévues : la preuve de la liste SonarQube est répartie sur deux images, tandis que le résumé CI initial et son artefact figurent sur une image commune.

### 13. Limites et bilan de conformité

Les outils SAST ne couvrent pas tous les risques. SonarQube Community Build ne fournit pas toutes les capacités de détection approfondie des injections ; l'analyse SCA a été ignorée. Semgrep CE a une analyse de flux limitée et ne couvre pas les fichiers sans règle applicable. Les versions anciennes des dépendances Java demeurent en dehors de cette validation. Aucune analyse dynamique ni campagne d'exploitation n'a été réalisée. Le Quality Gate local reste en échec sur la couverture ; aucun rapport JaCoCo n'a été importé.

| Exigence du Workshop 2 | État et preuve |
|---|---|
| Application volontairement vulnérable | Référence originale et commit adapté conservés |
| Dépôt nommé `workshop2-Groupe10` | Dépôt privé créé et code publié |
| Projet compilable | Builds locaux et CI réussis ; 6 tests finaux réussis |
| SonarQube via Docker | Instance locale déployée et analyses réelles traitées |
| Pipeline CI | Deux exécutions historiques SonarQube réussies ; intégration complémentaire Semgrep, job réussi et artefact publié (section 11.2) |
| Analyse Semgrep | Analyses initiale et finale exécutées avec 42 règles |
| Comparaison des outils | Recoupements, différences, limites et cas d'usage documentés |
| Correction des problèmes identifiés | 34 problèmes SonarQube et 17 alertes Semgrep initiaux résolus dans le périmètre analysé |
| Rapport et captures | Présent rapport et 14 captures authentiques, avant et après correction |

Le dépôt étant privé, l'accès à l'enseignant doit être accordé selon les modalités de remise du module. La publication du présent rapport doit être contrôlée dans GitHub séparément de la publication du code déjà validée.

### 14. Conclusion

Ce Workshop 2 a permis de mettre en œuvre un processus DevSecOps complet d'analyse statique, depuis la compilation d'une application volontairement vulnérable jusqu'à la remédiation et à la vérification en CI. SonarQube et Semgrep ont fourni des résultats complémentaires : 34 problèmes uniques et 17 alertes initiales respectivement, ramenés à zéro dans le périmètre analysé après correction. Les six tests Maven et le pipeline final réussis confirment la validation technique réalisée. La couverture de tests non importée et les limites des éditions communautaires restent explicitement documentées. Les résultats montrent l'intérêt d'associer plusieurs outils SAST, des tests et la revue humaine, sans confondre absence d'alerte et absence de risque.

### 15. Références et attribution

- Application d'origine : Vulnado, attribution ScaleSec ; copie récupérée depuis [asecurityguru/devsecops-gitlab-dast-with-owasp-zap-repo](https://github.com/asecurityguru/devsecops-gitlab-dast-with-owasp-zap-repo).
- Licence et notices : [LICENSE](LICENSE), [LICENSE-APACHE-2.0](LICENSE-APACHE-2.0). Les droits et attributions de l'application d'origine sont préservés.
- [Docker Compose — ordre de démarrage](https://docs.docker.com/compose/how-tos/startup-order/) ; [publication des ports](https://docs.docker.com/engine/network/port-publishing/).
- [SonarQube Community Build — analyse Java](https://docs.sonarsource.com/sonarqube-community-build/analyzing-source-code/languages/java) ; [prérequis Linux](https://docs.sonarsource.com/sonarqube-community-build/server-installation/pre-installation/linux).
- [Semgrep — version 1.187.0](https://github.com/semgrep/semgrep/releases/tag/v1.187.0) ; [catalogue de règles utilisé](https://github.com/semgrep/semgrep-rules/tree/a5ad1714f00c9f7fde980cab0ea1d6dc6d414fd2).
- [GitHub Actions — facturation et utilisation](https://docs.github.com/en/actions/concepts/billing-and-usage).
- [OWASP — stockage des mots de passe](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) ; [prévention SSRF](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html).
- Preuves d'exécution : [pipeline initial](https://github.com/Oussaouab/workshop2-Groupe10/actions/runs/46717430772) et [pipeline après correction](https://github.com/Oussaouab/workshop2-Groupe10/actions/runs/46728056575).

---

## Workshop 3 — Sécurisation des dépendances Maven avec Dependabot et OWASP Dependency-Check

**Module** — DevSecOps\
**Groupe** — Groupe10\
**Projet** — `workshop3-Groupe10`\
**Période de réalisation** — 2 et 3 décembre 2026, heure de Casablanca\
**Dépôt de remise** — [Oussaouab/workshop3-Groupe10](https://github.com/Oussaouab/workshop3-Groupe10) (privé)\
**Référence technique finale** — `main` au commit `511a6da`

### 1. Synthèse du travail réalisé

Ce workshop étudie les risques introduits par les bibliothèques tierces d’un projet Maven. Nous avons constitué un état initial avec deux dépendances directes volontairement vulnérables, compilé le projet sous Java 21, puis établi deux inventaires de sécurité. Dependabot a signalé cinq alertes sur GitHub. OWASP Dependency-Check a détecté trois CVE sur le graphe résolu localement, dont une critique à 9,8 qui a déclenché le blocage prévu. Le même contrôle a été intégré à GitHub Actions avant la mise à jour des dépendances.

La remédiation a été réalisée sur une branche dédiée, validée localement, puis intégrée à `main` par la pull request manuelle nº 1. Après fusion, GitHub Actions a réussi et GitHub a indiqué que les cinq alertes étaient corrigées.

| Indicateur | Avant correction | Après correction |
|---|---|---|
| Alertes Dependabot ouvertes sur `main` | 5 — 1 critique, 1 élevée, 3 moyennes | **0** — les 5 alertes initiales sont fermées avec le statut `Fixed` |
| Dépendances analysées par Dependency-Check | 11, dont 10 entrées uniques | 11, dont 10 entrées uniques |
| Dépendances vulnérables / CVE distinctes dans le rapport local | 3 / 3 | **0 / 0** |
| Tests JUnit locaux | 2 réussis | **2 réussis** |
| Security Gate local, seuil CVSS ≥ 7 | Échec attendu, Commons Text à 9,8 | **Réussi** |
| Workflow Maven DevSecOps CI | Exécution nº 1 en échec au contrôle SCA | **Exécutions nº 2 et nº 3 réussies** |

L’objectif d’observer une pull request générée automatiquement par Dependabot demeure non démontré. Le fichier de configuration est présent sur `main`, tandis que l’interface signalait que les mises à jour de version n’étaient pas configurées lors du relevé. Les limites de comparaison et de couverture sont détaillées aux sections 8 et 13.

### 2. Objectifs et périmètre

Le travail couvre la préparation d’un projet compilable, l’inventaire des dépendances directes et transitives, la détection d’avis de sécurité, le blocage automatisé au seuil CVSS de 7, la remédiation des versions et la validation avant et après fusion. Le livrable associe à chaque résultat mesuré une preuve issue du dépôt, du scanner ou de l’interface GitHub.

Le périmètre technique est le projet Java autonome dans `workshops/workshop-03` et son dépôt GitHub. Le Workshop 2 a servi de modèle documentaire. Le code, les configurations et les résultats décrits ici proviennent exclusivement du Workshop 3. La démonstration utilise des chaînes et du HTML statique, sans service web ni test d’exploitation. Les résultats concernent la composition logicielle et les deux comportements couverts par les tests.

### 3. Projet, environnement et architecture

#### 3.1. Application Maven

Le [POM](https://github.com/Oussaouab/workshop3-Groupe10/blob/f2c36f030f15e7483cfb2285f323a6b1ea365314/pom.xml) définit le module `com.groupe10.devsecops:workshop3:1.0.0-SNAPSHOT`, empaqueté en JAR. `App.escapeHtml` utilise Commons Text pour échapper les caractères HTML spéciaux. `App.extractText` utilise jsoup pour extraire le texte visible d’un fragment HTML statique. Ces appels rendent les deux bibliothèques effectivement utiles au projet. Les deux tests de [`AppTest`](https://github.com/Oussaouab/workshop3-Groupe10/blob/f2c36f030f15e7483cfb2285f323a6b1ea365314/src/test/java/com/groupe10/devsecops/AppTest.java) vérifient leur résultat sur des entrées connues.

#### 3.2. Environnements vérifiés

| Composant | Configuration ou version |
|---|---|
| Hôte Windows | Windows 11 Professionnel sur HP Pavilion 15-eg0007nk |
| Matériel | Intel Core i7-1165G7, 4 cœurs et 8 threads, 24 Go de RAM, SSD NVMe de 512 Go |
| Laboratoire | Distribution WSL2 `Lab-DevSecOps`, Ubuntu 24.04.5 LTS, utilisateur `devsecops` |
| Configuration globale WSL2 | 12 Go de RAM, 6 processeurs logiques et 4 Go de swap |
| Docker local | Docker Desktop 4.99.0, client et moteur 29.9.3, moteur Linux `amd64` |
| Environnement de travail | Visual Studio Code connecté à WSL2 et OpenAI Codex |
| Image Maven locale | `maven:3.9.13-eclipse-temurin-21`, digest `sha256:850d3575de1cf32ee99e6da31acd943242113ee9b7d320564784a30b2f9b0a42` |
| Outils dans le conteneur | Apache Maven 3.9.13, Eclipse Temurin 21.0.10+7-LTS, UTF-8 |
| Compilation et tests | `maven.compiler.release=21`, Compiler Plugin 3.13.0, Surefire 3.5.2, JUnit Jupiter 5.11.4 |
| Limites des scans locaux | Conteneur éphémère `--rm`, 4 Gio de RAM, 2 CPU, JVM `-Xmx2g`, UID/GID `1000:1000` |
| Ressources au contrôle avant le scan initial | Moteur Docker avec 6 CPU logiques et environ 11,7 Gio de RAM, environ 9,8 Gio disponibles sous WSL, 951 Gio disponibles selon le système de fichiers virtuel WSL |
| GitHub Actions | Runner hébergé `ubuntu-24.04`, Temurin 21 via `actions/setup-java@v5`, Maven fourni par le runner |

Les 951 Gio observés correspondent à la capacité logique disponible dans le système de fichiers virtuel de WSL. L’espace physique libre sur le SSD Windows reste non mesuré.

#### 3.3. Architecture locale

```mermaid
flowchart LR
    W["WSL2 Lab-DevSecOps"] --> D["Docker Desktop et moteur Linux"]
    W --> P["Workshop 3 : POM, sources et tests"]
    D --> C["Conteneur temporaire : Maven 3.9.13 et Temurin 21"]
    P -->|"Seul dossier monté"| C
    C -->|"Résolution Maven"| M["Maven Central"]
    C -->|"Initialisation ou actualisation NVD"| N["Miroir DependencyCheck_Builder"]
    C --> A[".m2/repository : cache Maven"]
    C --> B[".m2/dependency-check-data : base locale"]
    C --> T["target : JAR, résultats Surefire, rapports HTML et JSON"]
    T --> E[".m2/workshop3-evidence : copies locales avant et après"]
```

Les commandes locales écrivent leurs sorties dans le seul projet monté. L’UID/GID du conteneur correspond à celui de `devsecops` sur l’hôte, ce qui permet de réutiliser les fichiers et caches lors des validations suivantes. Le référentiel d’artefacts Maven et les données du scanner sont conservés séparément dans `.m2/`.

### 4. Préparation, compilation et validation initiale

#### 4.1. Projet de référence

Le commit `0f51c36` a créé le projet avec quatre fichiers suivis. Commons Text `1.9` et jsoup `1.15.2` sont déclarées avec la portée Maven `compile`. JUnit Jupiter `5.11.4` reste en portée `test`. La première résolution a établi que Commons Text `1.9` introduisait Commons Lang `3.11` comme dépendance transitive d’exécution. Les fichiers `target/` et `.m2/` sont exclus par [`.gitignore`](https://github.com/Oussaouab/workshop3-Groupe10/blob/f2c36f030f15e7483cfb2285f323a6b1ea365314/.gitignore).

| Vérification locale initiale | Résultat |
|---|---|
| `mvn -B -ntp clean verify` | `BUILD SUCCESS`, 19,207 s |
| Surefire | 2 tests exécutés et réussis, 0 échec, 0 erreur, 0 ignoré |
| JAR | `target/workshop3-1.0.0-SNAPSHOT.jar`, 2 629 octets |
| Contrôle de l’archive | `App.class` présent, bytecode de version majeure 65, correspondant à Java 21 |
| `mvn -B -ntp dependency:tree` | `BUILD SUCCESS`, 13,165 s. Commons Lang `3.11` résolue via Commons Text. |
| Propriété des sorties | `devsecops:devsecops`, fichiers au mode `0644`, répertoires au mode `0755` |

#### 4.2. Préparation du contrôle de sécurité

Dependency-Check `13.0.0` a d’abord été ajouté au POM et contrôlé via `help:describe` et le descripteur Maven embarqué. En l’absence de liaison automatique du goal `check` à `verify`, le build de préparation a réussi avec les mêmes deux tests. Le scan explicite a ensuite été exécuté sur les versions initiales, après validation du miroir NVD.

### 5. Analyse des dépendances avec Dependabot

#### 5.1. Graphe de dépendances et activation

Le graphe de dépendances, la soumission automatique des dépendances et Dependabot Alerts ont été activés dans GitHub. La soumission automatique transmet à GitHub le graphe Maven établi au build. Cette étape a permis d’observer des alertes sur des bibliothèques déclarées directement et sur Commons Lang, résolue indirectement.

![Paramètres du graphe de dépendances et de la soumission Maven](docs/screenshots/w3/01-dependency-graph-automatic-submission.webp)

*Capture 01 — GitHub affiche le graphe de dépendances actif, la soumission automatique activée et Dependabot Alerts sur On.*

![Paramètres des alertes et des mises à jour de sécurité](docs/screenshots/w3/02-dependabot-security-settings.webp)

*Capture 02 — Les alertes, les mises à jour de sécurité et le regroupement des mises à jour de sécurité sont activés au moment du relevé.*

![Exécution de la soumission automatique Maven](docs/screenshots/w3/03-automatic-dependency-submission-success.webp)

*Capture 03 — L’exécution nº 1 d’Automatic Dependency Submission (Maven), distincte de Maven DevSecOps CI, est réussie sur main en 24 s.*

#### 5.2. Alertes initiales

GitHub a recensé cinq alertes ouvertes dans `pom.xml`. Quatre concernaient des dépendances directes et une la dépendance transitive Commons Lang.

| Alerte du dépôt | CVE | Composant initial | Portée dans le graphe | Gravité GitHub |
|---|---|---|---|---|
| nº 2 | `CVE-2022-42889` | Commons Text `1.9` | Directe | Critique, 9,8 affiché |
| nº 5 | `CVE-2026-75140` | jsoup `1.15.2` | Directe | Élevée |
| nº 3 | `CVE-2025-48924` | Commons Lang `3.11` | Transitive | Moyenne |
| nº 1 | `CVE-2022-36033` | jsoup `1.15.2` | Directe | Moyenne |
| nº 4 | `CVE-2026-71497` | jsoup `1.15.2` | Directe | Moyenne |

![Liste des cinq alertes ouvertes](docs/screenshots/w3/04-dependabot-alerts-before.webp)

*Capture 04 — Cinq alertes initiales ouvertes, dont l’alerte transitive sur Commons Lang et trois alertes sur jsoup.*

![Détail de l’alerte critique Commons Text](docs/screenshots/w3/05-commons-text-critical-alert.webp)

*Capture 05 — L’alerte nº 2 associe Commons Text à CVE-2022-42889, affiche un CVSS de 9,8 et indique 1.10.0 comme première version corrigée. L’interface indique alors une mise à jour de sécurité en cours de préparation.*

#### 5.3. Mises à jour de version déclarées et état observé

Le fichier [`.github/dependabot.yml`](https://github.com/Oussaouab/workshop3-Groupe10/blob/f2c36f030f15e7483cfb2285f323a6b1ea365314/.github/dependabot.yml) a été publié dans `2ab4763`. Il utilise le schéma `version: 2`, l’écosystème `maven`, le répertoire `/`, l’intervalle `daily` et une limite de cinq pull requests de mise à jour de version ouvertes simultanément. La documentation GitHub associe `daily` aux jours ouvrés du lundi au vendredi. Les alertes, les mises à jour de sécurité et les mises à jour régulières de version sont des fonctions distinctes. [Référence des options Dependabot](https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference)

```yaml
version: 2
updates:
  - package-ecosystem: "maven"
    directory: "/"
    schedule:
      interval: "daily"
    open-pull-requests-limit: 5
```

![Configuration Dependabot publiée sur main](docs/screenshots/w3/06-dependabot-yml.webp)

*Capture 06 — Le fichier Dependabot est visible sur main, avec la configuration Maven à la racine.*

![Liste des pull requests avant la remédiation manuelle](docs/screenshots/w3/16-dependabot-no-automatic-pr.webp)

*Capture 16 — Avant l’ouverture de la pull request manuelle, l’interface affiche zéro pull request ouverte et zéro fermée.*

![Onglet Dependabot du graphe des dépendances](docs/screenshots/w3/17-dependabot-version-updates-not-recognized.webp)

*Capture 17 — L’onglet Dependabot indique encore que les mises à jour de version ne sont pas configurées, alors que le fichier est visible dans le dépôt.*

La présence du YAML a été vérifiée dans Git et son contenu a été validé localement. La cause exacte de l’écart avec l’interface reste inconnue. Aucune pull request automatique n’a été observée pendant la période documentée. La correction du projet s’appuie sur la pull request manuelle décrite en section 9.

### 6. Analyse SCA avec OWASP Dependency-Check

#### 6.1. Paramètres et alimentation NVD

Le plugin `org.owasp:dependency-check-maven:13.0.0` produit des rapports HTML et JSON sous `target/`. `skipTestScope=false` inclut les bibliothèques de test. `failOnError=true` maintient l’échec Maven en présence d’une erreur du scanner, et `failBuildOnCVSS=7` bloque le build lorsqu’un score atteint ou dépasse ce seuil. Le goal `check` est invoqué explicitement.

```xml
<plugin>
    <groupId>org.owasp</groupId>
    <artifactId>dependency-check-maven</artifactId>
    <version>13.0.0</version>
    <configuration>
        <formats>
            <format>HTML</format>
            <format>JSON</format>
        </formats>
        <failBuildOnCVSS>7</failBuildOnCVSS>
        <failOnError>true</failOnError>
        <skipTestScope>false</skipTestScope>
        <nvdDatafeedUrl>https://dependency-check.github.io/DependencyCheck_Builder/nvd_cache/nvdcve-{0}.json.gz</nvdDatafeedUrl>
        <dataDirectory>${project.basedir}/.m2/dependency-check-data</dataDirectory>
    </configuration>
</plugin>
```

Pour alimenter la base locale, le POM utilise `https://dependency-check.github.io/DependencyCheck_Builder/nvd_cache/nvdcve-{0}.json.gz` et conserve les données dans `.m2/dependency-check-data/`. Le contrôle préalable a reçu HTTP 200 pour l’index, les 25 archives annuelles de 2002 à 2026 et l’archive `modified`. Les en-têtes indiquaient environ 199 Mio compressés pour les millésimes et 202 Mio en incluant `modified`. À ce stade, seul l’index de 1 278 octets a été récupéré. Le scan initial a ensuite importé les données du miroir, datées du 2 décembre 2026 à 09 h 17, heure de Casablanca. [Index du miroir](https://dependency-check.github.io/DependencyCheck_Builder/nvd_cache/cache.properties)

#### 6.2. Résultats de l’analyse initiale

| Composant analysé | Relation Maven | CVE remontée | CVSS 3.1 | Gravité |
|---|---|---|---:|---|
| Commons Text `1.9` | Directe, `compile` | `CVE-2022-42889` | **9,8** | Critique |
| jsoup `1.15.2` | Directe, `compile` | `CVE-2022-36033` | 6,1 | Moyenne |
| Commons Lang `3.11` | Transitive de Commons Text, `compile` | `CVE-2025-48924` | 5,3 | Moyenne |

Le rapport HTML recense 11 dépendances analysées, dont 10 entrées uniques. Le rapport JSON regroupe `junit-platform-commons` sous l’entrée apparentée `junit-platform-engine`. Les deux formats identifient trois dépendances vulnérables et trois CVE. Maven a renvoyé le code 1 après l’analyse et l’écriture des deux rapports. Le journal attribue explicitement cet échec au score de Commons Text, au-dessus du seuil de 7. Le téléchargement et l’initialisation de la base ont abouti.

![Rapport OWASP initial et inventaire des dépendances vulnérables](docs/screenshots/w3/07-owasp-dependency-check-before.webp)

*Capture 07 — Dependency-Check 13.0.0 recense 11 dépendances analysées, trois dépendances vulnérables, trois CVE et zéro vulnérabilité supprimée du rapport.*

### 7. Intégration dans GitHub Actions

#### 7.1. Organisation du workflow

Le workflow [Maven DevSecOps CI](https://github.com/Oussaouab/workshop3-Groupe10/blob/f2c36f030f15e7483cfb2285f323a6b1ea365314/.github/workflows/ci.yml) est déclenché par une poussée sur `main`, une pull request ciblant `main` ou une commande manuelle `workflow_dispatch`. Son job `maven` s’exécute sur `ubuntu-24.04` avec un délai maximal de 15 minutes. Les permissions se limitent à `contents: read`. `actions/checkout@v6` utilise `persist-credentials: false` et `actions/setup-java@v5` configure Temurin 21 et le cache Maven à partir du POM.

Le cache NVD utilise le chemin `.m2/dependency-check-data` et les actions distinctes de restauration et de sauvegarde `actions/cache/restore@v5` et `actions/cache/save@v5`. Le préfixe de restauration tient compte du système, de l’architecture et de la version de Dependency-Check. La sauvegarde suit la réussite de `update-only` si la clé exacte n’est pas déjà en cache. Elle intervient avant le Security Gate, ce qui préserve les données même en cas d’échec ultérieur de `check`. Avec `actions/upload-artifact@v6`, les rapports écrits sont collectés dans `dependency-check-reports` même quand `check` échoue, sous réserve que l’exécution n’ait pas été annulée. La rétention configurée est de sept jours. Le statut d’échec est conservé.

```mermaid
flowchart TD
    A["Push sur main, PR vers main ou déclenchement manuel"] --> B["Ubuntu 24.04 : checkout et Temurin 21"]
    B --> C["Vérifier Java et Maven, puis clean verify"]
    C --> D["Restaurer le cache NVD distinct"]
    D --> E["Dependency-Check update-only"]
    E -->|"Réussite"| F["Sauvegarder les données NVD si la clé exacte manque"]
    E -->|"Erreur de mise à jour"| X["Échec de la préparation SCA"]
    F --> G{"Dependency-Check check : seuil CVSS 7"}
    G -->|"Contrôle réussi"| H["Étape SCA réussie"]
    G -->|"Seuil atteint ou erreur du scanner"| I["Échec SCA conservé"]
    H --> J["Publier les rapports HTML et JSON"]
    I -->|"Si rapports produits et exécution active"| J
```

#### 7.2. Exécution initiale

L’[exécution nº 1, ID 46993457806](https://github.com/Oussaouab/workshop3-Groupe10/actions/runs/46993457806) a été déclenchée par un push du commit `0709b9b` sur `main`. Le statut `Failure` correspond au blocage SCA attendu, confirmé lors de la validation humaine. La capture montre un code de sortie 1 et la présence d’un artefact de rapports malgré l’échec du job.

![Première exécution GitHub Actions et artefact SCA](docs/screenshots/w3/08-ci-initial-failure.webp)

*Capture 08 — Exécution nº 1 en échec après 3 min 17 s, dont 3 min 12 s pour le job Maven. L’artefact dependency-check-reports apparaît avec une taille affichée de 63,2 KB.*

### 8. Comparaison des deux outils

| Axe | Dependabot | OWASP Dependency-Check |
|---|---|---|
| Entrée observée | Graphe de dépendances GitHub, alimenté par la soumission Maven | Dépendances résolues par Maven, y compris les transitives et la portée `test` |
| Source et rapprochement | Avis de la GitHub Advisory Database associés aux paquets du graphe | Rapprochement des artefacts via leurs métadonnées et recherche de CVE dans les données NVD du miroir |
| Résultat initial | 5 alertes sur 3 bibliothèques | 3 CVE sur les mêmes 3 bibliothèques |
| Fonction dans le projet | Suivi des alertes sur la branche principale et de leur état après fusion | Contrôle exécutable en local et en CI, rapports HTML et JSON, seuil bloquant |
| Limite constatée | Les mises à jour automatiques n’ont pas abouti à une PR observée | Sonatype OSS Index indisponible faute d’identifiants lors des exécutions locales |

Le recoupement porte précisément sur `CVE-2022-42889`, `CVE-2022-36033` et `CVE-2025-48924`. Les avis jsoup `CVE-2026-71497` et `CVE-2026-75140` figurent dans Dependabot et sont absents du rapport local initial. Cet écart établit une différence de résultats pour les configurations et les données relevées. Les preuves disponibles ne permettent pas de l’attribuer à une cause unique, par exemple à la présence d’un avis dans une source ou aux règles de correspondance des versions.

### 9. Remédiation des dépendances vulnérables

#### 9.1. Versions choisies et résolues

Le diff de la branche `fix/vulnerable-dependencies` porte sur deux versions déclarées dans le POM. Les deux JAR cibles ont répondu HTTP 200 sur Maven Central et ont été résolus dans le build Java 21. Commons Lang a été actualisée transitivement par Commons Text. JUnit, les plugins Maven, les sources Java et les tests sont restés identiques.

| Coordonnées Maven | Type | Avant | Après |
|---|---|---|---|
| `org.apache.commons:commons-text` | Directe, `compile` | `1.9` | `1.15.0` |
| `org.jsoup:jsoup` | Directe, `compile` | `1.15.2` | `1.24.1` |
| `org.apache.commons:commons-lang3` | Transitive via Commons Text | `3.11` | `3.20.0` |
| `org.junit.jupiter:junit-jupiter` | Directe, `test` | `5.11.4` | `5.11.4` |

L’arbre Maven final confirme les relations transitives et la portée de test des composants JUnit.

```text
com.groupe10.devsecops:workshop3:1.0.0-SNAPSHOT
├── org.apache.commons:commons-text:1.15.0 (compile)
│   └── org.apache.commons:commons-lang3:3.20.0 (compile)
├── org.jsoup:jsoup:1.24.1 (compile)
└── org.junit.jupiter:junit-jupiter:5.11.4 (test)
    ├── org.junit.jupiter:junit-jupiter-api:5.11.4
    │   ├── org.opentest4j:opentest4j:1.3.0
    │   ├── org.junit.platform:junit-platform-commons:1.11.4
    │   └── org.apiguardian:apiguardian-api:1.1.2
    ├── org.junit.jupiter:junit-jupiter-params:5.11.4
    └── org.junit.jupiter:junit-jupiter-engine:5.11.4
        └── org.junit.platform:junit-platform-engine:1.11.4
```

| CVE | Vérification de la correction |
|---|---|
| `CVE-2022-42889` | La correction Apache est disponible dès Commons Text `1.10.0`. [Avis Apache](https://blogsarchive.apache.org/security/entry/cve-2022-42889) |
| `CVE-2022-36033` | La correction est incluse dès jsoup `1.15.3`. [Avis jsoup](https://github.com/jhy/jsoup/security/advisories/GHSA-gp7f-rwcx-9369) |
| `CVE-2025-48924` | Commons Lang `3.18.0` corrige le problème. `dependency:tree` confirme la résolution de `3.20.0`. [Fiche NVD](https://nvd.nist.gov/vuln/detail/CVE-2025-48924) |
| `CVE-2026-71497` | L’avis du mainteneur désigne jsoup `1.23.1` comme version corrigée. [Avis jsoup](https://github.com/jhy/jsoup/security/advisories/GHSA-pmhh-3w7g-xqp8) |
| `CVE-2026-75140` | Le commit `862ba2f` référencé pour la correction figure dans l’ascendance du tag `jsoup-1.24.1`. L’inclusion a été vérifiée via l’API GitHub. [Avis GitHub](https://github.com/advisories/GHSA-65r4-943x-97jj) · [Correction amont](https://github.com/jhy/jsoup/pull/2556) |

#### 9.2. Publication et fusion de la correction

Le commit `7ef965b` a été publié sur la branche dédiée, puis la [pull request nº 1](https://github.com/Oussaouab/workshop3-Groupe10/pull/1) a été ouverte manuellement. Elle présente les mises à jour, la validation locale et le passage du Security Gate, avec un seul fichier modifié. La fusion dans `main` est attestée par le commit `511a6da`.

![Pull request manuelle avant fusion](docs/screenshots/w3/09-pull-request-remediation.webp)

*Capture 09 — La pull request nº 1 relie la branche de correction à main. Sa description attribue explicitement son ouverture à une intervention manuelle.*

![Pull request de remédiation fusionnée](docs/screenshots/w3/12-pull-request-merged.webp)

*Capture 12 — GitHub affiche la pull request au statut Merged et le commit de fusion 511a6da sur main.*

### 10. Résultats après correction

#### 10.1. Analyse locale et conservation du périmètre

| Indicateur Dependency-Check 13.0.0 | Avant | Après |
|---|---:|---:|
| Dépendances analysées | 11 (10 uniques) | 11 (10 uniques) |
| Dépendances vulnérables | 3 | 0 |
| CVE critiques | 1 | 0 |
| CVE élevées | 0 | 0 |
| CVE moyennes | 2 | 0 |
| CVE totales | 3 | 0 |
| Vulnérabilités supprimées du rapport | 0 | 0 |
| Résultat Maven du goal `check` | `BUILD FAILURE`, seuil dépassé | `BUILD SUCCESS`, seuil respecté |

Les deux scans utilisent les mêmes données NVD. Le scanner a réutilisé le cache lors de la deuxième analyse, dans la fenêtre de fraîcheur de quatre heures signalée dans le journal. La baisse observée concerne les CVE recensées dans ce périmètre. Les paramètres du plugin, le seuil CVSS et les réglages des analyseurs sont restés identiques.

![Rapport OWASP après correction](docs/screenshots/w3/10-owasp-dependency-check-after.webp)

*Capture 10 — Le rapport après correction conserve le périmètre de 11 dépendances analysées et affiche zéro dépendance vulnérable, zéro CVE et zéro suppression.*

| Mesure locale | Analyse initiale | Validation après correction |
|---|---|---|
| Durée | 130 s pour le goal lancé, dont 123,4 s de mise à jour et environ 3 s d’analyse | 15 s pour les trois commandes Maven cumulées, dont 6,237 s pour le goal SCA et environ 3 s d’analyse |
| Pic mémoire du conteneur | 3,17 Gio | 672 Mio |
| Temps CPU cumulé du conteneur | 234,6 s | 27,9 s pour les trois commandes |
| Cache final du scanner | 257 Mio après import et défragmentation | 257 Mio, cache réutilisé |
| Mémoire et fin du conteneur | Aucun événement OOM, conteneur supprimé | Aucun événement OOM, conteneur supprimé |

Les temps cumulés et les pics après correction incluent le build et l’arbre de dépendances. Le cache chaud et la différence de périmètre de mesure limitent la comparaison directe des durées. Aucune erreur réseau n’a été observée pendant le scan initial.

#### 10.2. Réévaluation sur GitHub

Après fusion de la correction, le contrôle humain sur GitHub a constaté **zéro alerte ouverte** et **cinq alertes fermées avec le statut `Fixed`**. Ce statut relie la clôture aux versions intégrées sur la branche par défaut.

![Dependabot après fusion, aucune alerte ouverte](docs/screenshots/w3/14-dependabot-no-open-alerts.webp)

*Capture 14 — La liste des alertes ouvertes est vide et le compteur des alertes fermées indique cinq.*

![Cinq alertes Dependabot fermées avec le statut Fixed](docs/screenshots/w3/15-dependabot-five-alerts-fixed.webp)

*Capture 15 — Les cinq alertes initiales sont visibles dans la liste des alertes fermées, chacune avec le statut Fixed.*

### 11. Tests de régression et validation finale

#### 11.1. Tests et artefact Maven

| Contrôle local après correction | Résultat |
|---|---|
| Compilation et vérification `clean verify` | `BUILD SUCCESS`, 3,950 s |
| Échappement HTML Commons Text | Test `escapesHtmlCharactersWithCommonsText` réussi |
| Extraction du texte avec jsoup | Test `extractsTextFromStaticHtmlWithJsoup` réussi |
| Bilan Surefire | 2 tests réussis, 0 échec, 0 erreur, 0 ignoré |
| Résolution du graphe Maven | `dependency:tree` réussi en 1,144 s, Commons Lang `3.20.0` confirmée |
| Archivage | JAR de 2 852 octets, archive intacte et classe `App.class` au format Java 21 |
| Contrôle SCA | `check` réussi, zéro CVE dans le JSON et les compteurs HTML |

Pour la validation après correction, l’enveloppe de commande a affiché un code 1. Les trois commandes Maven ont affiché `BUILD SUCCESS`, le code Maven final était 0 et le moteur Docker a enregistré `die exitCode=0`. Les rapports et le JAR ont été contrôlés après l’exécution. L’origine de cet écart d’affichage reste indéterminée.

#### 11.2. Exécutions GitHub Actions

| Exécution Maven DevSecOps CI | Déclencheur et référence | Résultat observé | Durée totale |
|---|---|---|---:|
| [Nº 1, ID 46993457806](https://github.com/Oussaouab/workshop3-Groupe10/actions/runs/46993457806) | Push sur `main`, `0709b9b` | `Failure`, blocage SCA attendu. Artefact affiché. | 3 min 17 s |
| Nº 2 | Ouverture de la PR nº 1 depuis `fix/vulnerable-dependencies` | `Success`. Job Maven de 56 s, un artefact affiché de 58,2 KB. | 1 min 01 s |
| Nº 3 | Push du commit de fusion `511a6da` sur `main` | `Success` | 1 min 00 s |

Les captures établissent les numéros d’exécution nº 2 et nº 3. Leurs identifiants numériques de run ne sont pas visibles dans les preuves disponibles. Les résultats sont également consultables dans l’[historique du workflow](https://github.com/Oussaouab/workshop3-Groupe10/actions/workflows/ci.yml) avec un accès au dépôt privé.

![Exécution de la pull request de remédiation](docs/screenshots/w3/11-ci-remediation-success.webp)

*Capture 11 — L’exécution nº 2, déclenchée par la pull request nº 1, réussit et affiche l’artefact dependency-check-reports.*

![Historique des trois exécutions Maven DevSecOps CI](docs/screenshots/w3/13-ci-execution-history.webp)

*Capture 13 — L’historique montre l’échec initial nº 1, la réussite de la remédiation nº 2 et la réussite finale nº 3 sur le commit de fusion 511a6da.*

### 12. Reproduction et traçabilité

#### 12.1. Références Git

| Commit | Rôle |
|---|---|
| `0f51c3672d3b87c738eaac55b00473e77e95124b` | Initialisation du projet Maven |
| `2ab4763bc0ce7503e3ff5bd4144681e81e373621` | Configuration des mises à jour de version de Dependabot |
| `0709b9b5518606b76caf589749e94c3472864d48` | POM avec Dependency-Check, workflow et versions de référence vulnérables |
| `7ef965bf3964c3fd689f7a7d8244f85d61e6ad50` | Mise à jour de Commons Text et de jsoup |
| `511a6da045abb2468c6b98eeac186409ca775bd0` | Fusion de la PR nº 1 et état technique final de `main` |

Après fusion, `git fetch origin`, le retour sur `main` et une avance `--ff-only` ont aligné la branche locale sur le commit distant de fusion. Cette synchronisation a modifié uniquement les deux lignes de version du POM dans l’arbre de travail. Les branches ont été conservées.

#### 12.2. Commandes de reproduction dans le laboratoire

Depuis la racine du Workshop 3, utiliser le bloc suivant en choisissant `0709b9b` pour la référence initiale ou `511a6da` pour l’état corrigé. L’export de la référence dans un sous-dossier de `.m2/` conserve la branche courante et isole ses sorties `target/`. Les deux reproductions s’exécutent successivement pour partager les caches sans concurrence. Le cache et l’image utilisés pendant le workshop sont supposés disponibles.

```bash
(
set -euo pipefail
cd /home/devsecops/lab-devsecops/workshops/workshop-03

docker version
docker image inspect maven:3.9.13-eclipse-temurin-21 >/dev/null
git status --short --branch

reference=511a6da
dossier=$(mktemp -d "$PWD/.m2/reproduction.XXXXXX")
git archive "$reference" | tar -x -C "$dossier"
mkdir -- "$dossier/.m2"
ln -s ../../dependency-check-data "$dossier/.m2/dependency-check-data"
printf 'Répertoire des sorties Maven %s\n' "$dossier/target/"

docker run --rm --pull=never --memory=4g --cpus=2 --user 1000:1000 \
  --mount "type=bind,source=$PWD,target=/workspace" \
  --workdir "/workspace/${dossier#"$PWD"/}" \
  --env HOME=/workspace/.m2 \
  --env MAVEN_CONFIG=/workspace/.m2 \
  --env 'MAVEN_OPTS=-Xmx2g -Duser.home=/workspace/.m2 -Dmaven.repo.local=/workspace/.m2/repository' \
  maven:3.9.13-eclipse-temurin-21 \
  bash -euc '
    java -version
    mvn --version
    mvn -B -ntp clean verify
    mvn -B -ntp dependency:tree
    mvn -B -ntp org.owasp:dependency-check-maven:13.0.0:check
  '
)
```

Sur la référence initiale, un code 1 est attendu si le miroir et le scanner remontent la vulnérabilité de Commons Text au-dessus du seuil. Vérifier dans le journal que l’analyse s’achève et que les rapports sont écrits avant l’échec. Une erreur de résolution, de mise à jour ou du scanner doit être examinée séparément. Chaque export place les nouvelles preuves sous `$dossier/target/`. Les résultats peuvent évoluer si le miroir a publié de nouvelles données depuis les observations consignées ici.

#### 12.3. Inventaire et intégrité des preuves

| Preuve | Emplacement ou accès |
|---|---|
| Projet et contrat de build | [POM Maven](https://github.com/Oussaouab/workshop3-Groupe10/blob/f2c36f030f15e7483cfb2285f323a6b1ea365314/pom.xml), [sources Java](https://github.com/Oussaouab/workshop3-Groupe10/blob/f2c36f030f15e7483cfb2285f323a6b1ea365314/src/main/java/com/groupe10/devsecops/App.java), [tests JUnit](https://github.com/Oussaouab/workshop3-Groupe10/blob/f2c36f030f15e7483cfb2285f323a6b1ea365314/src/test/java/com/groupe10/devsecops/AppTest.java) |
| Configuration suivie | [Dependabot](https://github.com/Oussaouab/workshop3-Groupe10/blob/f2c36f030f15e7483cfb2285f323a6b1ea365314/.github/dependabot.yml) et [Maven DevSecOps CI](https://github.com/Oussaouab/workshop3-Groupe10/blob/f2c36f030f15e7483cfb2285f323a6b1ea365314/.github/workflows/ci.yml) |
| État initial du scanner, copies de remise | [HTML](https://github.com/Oussaouab/workshop3-Groupe10/blob/f2c36f030f15e7483cfb2285f323a6b1ea365314/docs/reports/before/dependency-check-report.html) · [JSON](https://github.com/Oussaouab/workshop3-Groupe10/blob/f2c36f030f15e7483cfb2285f323a6b1ea365314/docs/reports/before/dependency-check-report.json) |
| État corrigé du scanner, copies de remise | [HTML](https://github.com/Oussaouab/workshop3-Groupe10/blob/f2c36f030f15e7483cfb2285f323a6b1ea365314/docs/reports/after/dependency-check-report.html) · [JSON](https://github.com/Oussaouab/workshop3-Groupe10/blob/f2c36f030f15e7483cfb2285f323a6b1ea365314/docs/reports/after/dependency-check-report.json) |
| Rapports bruts conservés localement | `.m2/workshop3-evidence/before/` et `.m2/workshop3-evidence/after/`, ignorés par Git |
| Captures d’origine | Les 17 fichiers WebP de [`docs/screenshots/`](docs/screenshots/w3/), intégrés aux sections correspondantes |
| Exécutions distantes | [Historique Actions](https://github.com/Oussaouab/workshop3-Groupe10/actions/workflows/ci.yml) · [PR nº 1](https://github.com/Oussaouab/workshop3-Groupe10/pull/1) · [Alertes Dependabot](https://github.com/Oussaouab/workshop3-Groupe10/security/dependabot) |

Les quatre copies de remise proviennent des rapports OWASP locaux. Le contrôle a recherché des marqueurs de jetons, de clés privées, d’identifiants dans les URL et de chemins personnels de l’hôte. Les adresses électroniques provenant des métadonnées et références tierces ont été masquées. Trois URL de références externes associées à l’exploitation ont été neutralisées dans chacun des rapports initiaux. La comparaison préserve les dépendances, les CVE, les scores, les compteurs et les horodatages d’analyse. Les chemins `/workspace/` identifient le montage du conteneur. Pour lire un rapport HTML dans un navigateur, télécharger le fichier depuis le dépôt.

| Rapport brut local | SHA-256 vérifié |
|---|---|
| Avant, HTML | `8b9f467a15dd01c1689db7b0a1022eb1fb4b8a155fbe38722679f1dc6514873c` |
| Avant, JSON | `e56e5844d6899c5763766950ec01b63f0f6714156ee8d1850aad48be9e3549c2` |
| Après, HTML | `31de44407350305945a743e13606246ac53bbcc6075f97948ba241bf8bf9f2c0` |
| Après, JSON | `008074d2e1030473a67219fea9ced1b620c67d4828e38ca48c63b2de85042448` |

### 13. Difficultés, limites et bilan de conformité

#### 13.1. Difficultés rencontrées et portée des conclusions

- **Docker Desktop.** Lors de la première tentative, la CLI était présente et le moteur Linux inaccessible. La validation a repris après rétablissement du moteur. L’accès à la socket Docker depuis la session restreinte a nécessité des exécutions autorisées hors du bac à sable.
- **Collecte des preuves GitHub.** L’API sans authentification a renvoyé HTTP 404 sur le dépôt privé. Les résultats du workflow et l’état des alertes ont été vérifiés dans le navigateur, puis documentés par les captures disponibles.
- **Actualisation des alertes Dependabot.** Un retard initial dans l’affichage des alertes a été résolu par une actualisation manuelle.
- **Avertissements Maven et Java.** La validation du certificat TLS du dépôt Maven `jvnet-nexus-releases` a généré un avertissement non bloquant. Java a également signalé un accès natif restreint.
- **Protection de branche.** Le Security Gate a effectivement bloqué le pipeline initial. Aucune règle de protection de `main` n’imposait la réussite de ce contrôle avant la fusion, qui a été effectuée après validation humaine des contrôles.
- **Couverture du scanner.** Sonatype OSS Index a signalé l’absence d’identifiants. Les deux analyses locales se sont achevées avec les sources disponibles, dont le miroir NVD. L’absence de CVE dans le rapport final reste un résultat daté, lié au graphe, à la couverture et au cache examinés.
- **Automatisation Dependabot.** Les alertes, le graphe et la soumission automatique ont été observés. L’interface des mises à jour de version n’a pas reconnu la configuration au moment du relevé. La génération d’une pull request automatique demeure non démontrée.
- **Validation fonctionnelle.** Les deux tests couvrent les appels utilisés par le projet. Ils établissent la non-régression de ces comportements précis. Aucune mesure de couverture de tests ni campagne d’analyse dynamique n’a été réalisée.

#### 13.2. Bilan de conformité aux exigences du Workshop 3

| Exigence | État | Preuve principale |
|---|---|---|
| Projet Maven autonome, initialement vulnérable et compilable | Validée | Commit initial, POM, build local et deux tests |
| Inventaire direct et transitif des dépendances | Validée | `dependency:tree` avant et après, alerte Commons Lang |
| Dependabot Alerts | Validé | 5 alertes initiales et 5 fermetures `Fixed` |
| Dependabot Security Updates | Activé, génération automatique de PR non démontrée | Captures 02, 05 et 16 |
| Dependabot Version Updates | Fichier publié, exécution automatique non démontrée | Commit `2ab4763` et captures 06, 16 et 17 |
| Analyser les dépendances avec OWASP Dependency-Check | Validée | Quatre rapports HTML/JSON et captures 07 et 10 |
| Intégrer un contrôle bloquant en CI | Validée | Workflow, échec SCA attendu nº 1 et artefact associé |
| Corriger les bibliothèques et valider la non-régression | Validée | Deux mises à jour directes, deux tests réussis, Security Gate réussi |
| Valider la remédiation après intégration à `main` | Validée | PR manuelle nº 1, commit `511a6da`, exécutions nº 2 et nº 3 réussies |
| Comparer les outils et fournir des preuves vérifiables | Validée | Recoupement par CVE, 17 captures originales et inventaire des rapports |

Le dépôt étant privé, l’accès à l’enseignant devra être accordé selon les modalités de remise du module.

### 14. Conclusion

Le Workshop 3 a relié la détection de vulnérabilités à une décision exécutable dans la CI. Dependabot a documenté l’exposition du dépôt et le statut des alertes après fusion. Dependency-Check a fourni un relevé reproductible sur le graphe Maven résolu et a bloqué l’état initial au seuil CVSS prévu. La mise à jour de Commons Text et de jsoup a entraîné celle de Commons Lang, ramené le rapport local à zéro CVE détectée, préservé les deux tests et permis la réussite du pipeline final. La génération automatique de pull requests demeure une limite documentée du parcours réalisé.

### 15. Références officielles

- Apache Maven — [Mécanisme des dépendances et des portées](https://maven.apache.org/guides/introduction/introduction-to-dependency-mechanism.html). Maven Central — [Commons Text 1.15.0](https://repo.maven.apache.org/maven2/org/apache/commons/commons-text/1.15.0/) et [jsoup 1.24.1](https://repo.maven.apache.org/maven2/org/jsoup/jsoup/1.24.1/).
- GitHub — [Graphe des dépendances](https://docs.github.com/en/code-security/supply-chain-security/understanding-your-software-supply-chain/about-the-dependency-graph) et [options de configuration de Dependabot](https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference).
- OWASP — [Plugin Maven Dependency-Check](https://dependency-check.github.io/DependencyCheck/dependency-check-maven/) et [miroir DependencyCheck_Builder](https://github.com/dependency-check/DependencyCheck_Builder).
- GitHub Actions — [Syntaxe des workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax), [Checkout v6](https://github.com/actions/checkout/tree/v6), [Setup Java v5](https://github.com/actions/setup-java/tree/v5), [Cache v5](https://github.com/actions/cache/tree/v5) et [Upload Artifact v6](https://github.com/actions/upload-artifact/tree/v6).
- Docker — [Contraintes de mémoire et de CPU](https://docs.docker.com/engine/containers/resource_constraints/) et [montages bind](https://docs.docker.com/engine/storage/bind-mounts/).
- Mainteneurs — [Historique Apache Commons Text](https://commons.apache.org/proper/commons-text/changes.html), [publication de jsoup 1.24.1](https://jsoup.org/news/release-1.24.1) et avis officiels associés aux CVE dans la section 9.

---

## OWASP ZAP : Détection automatique des vulnérabilités web

**Workshop 4 · Module DevSecOps · Groupe10**

- **Application étudiée** — Vulnado
- **Date de réalisation** — 3 décembre 2026
- **Dépôt de remise** — Oussaouab/workshop4-Groupe10, branche principale `main`. [Dépôt GitHub](https://github.com/Oussaouab/workshop4-Groupe10)

### 1. Synthèse du travail réalisé

Le Workshop 4 met en pratique l’analyse dynamique de sécurité (DAST) avec OWASP ZAP. Une instance Vulnado dédiée a été préparée avec Docker Compose. Deux analyses Baseline ont examiné le client web et l’API en accès anonyme. Les résultats ont ensuite été recoupés avec des requêtes HTTP simples et reproduits sur un runner GitHub Actions.

| Point de contrôle | Résultat |
|---|---|
| Instance locale | Quatre services, réseau interne, volume PostgreSQL dédié, aucun port publié |
| Baseline client | 13 URL comptabilisées, 6 alertes, code ZAP `2` |
| Baseline API | 5 URL comptabilisées, 0 alerte, code ZAP `0` et couverture anonyme limitée |
| Construction et tests Maven en CI | Réussis sur les deux exécutions documentées |
| Dernière CI documentée | Run `47224003955` réussi en 3 min 18 s, intégrité de l’artefact vérifiée |
| Scan actif facultatif | Évalué et écarté pour l’instance actuelle |

### 2. Objectifs et périmètre

L’objectif est d’utiliser ZAP via Docker pour identifier des faiblesses observables sur une application web, lire les preuves, examiner les cookies et les en-têtes, puis intégrer l’analyse dans un pipeline CI/CD. Le dépôt privé contient le Compose, le workflow, les rapports originaux et sept captures. Le livrable est publié sur `main`. La branche `dast-zap` conserve l’historique de réalisation.

Le périmètre DAST est anonyme. Il porte sur `http://client:8080/login.html` et `http://vulnado:8080/comments`. Le site interne sert de dépendance applicative et a fait l’objet de vérifications de disponibilité. Les recommandations décrivent des remédiations possibles. La réalisation porte sur la détection et l’analyse.

### 3. Application, environnement et architecture

#### 3.1. Versions et outils

| Composant | Configuration |
|---|---|
| Hôte et laboratoire | Windows 11 Professionnel, WSL2, Ubuntu 24.04.5 LTS, distribution `Lab-DevSecOps`, utilisateur `devsecops` |
| Répertoire | `/home/devsecops/lab-devsecops/workshops/workshop-04` |
| Docker | Docker Desktop 4.99.0, Engine 29.9.3, Compose v5.7.0 |
| Application et build | Java 8, Maven 3.9.13, Spring Boot 2.1.2.RELEASE |
| Analyse | OWASP ZAP 2.17.1, image officielle GHCR, plateforme `linux/amd64` |
| Édition | Visual Studio Code et OpenAI Codex |
| CI/CD | GitHub Actions, runner hébergé `ubuntu-24.04` |

#### 3.2. Services et flux locaux

| Service | Image réutilisée localement | Rôle et accès |
|---|---|---|
| `vulnado` | `workshop-02-vulnado:latest` | API Spring Boot sur `8080`, connexion JDBC à `db` et accès au site interne |
| `client` | `workshop-02-client:latest` | Pages statiques servies par Nginx sur `8080` |
| `internal_site` | `workshop-02-internal_site:latest` | Site Nginx de démonstration sur `8080` |
| `db` | `postgres:16-bookworm` | PostgreSQL sur `5432`, données dans `workshop-04_postgres-data` |

Le projet Compose `workshop-04` utilise le réseau bridge interne `workshop-04_lab`. Les images locales existantes sont réutilisées sans copie des sources ni réutilisation de la base du Workshop 2. Le client et l’API sont joignables via les noms DNS Docker depuis le réseau dédié. Aucun des quatre services ne publie de port sur l’hôte. [Configuration Compose](https://github.com/Oussaouab/workshop4-Groupe10/blob/60adc9adaf7fa4a8fccfc95502110bc3c73f8ab3/compose.yaml)

```mermaid
flowchart LR
    subgraph LAB["Réseau Docker interne workshop-04_lab"]
        Z["Conteneur ZAP temporaire"]
        C["Client Nginx · 8080"]
        A["API Vulnado · 8080"]
        I["Site interne Nginx · 8080"]
        P["PostgreSQL · 5432"]
        Z -->|HTTP passif| C
        Z -->|HTTP passif| A
        A -->|JDBC| P
        A -->|HTTP interne| I
    end
    V[("Volume dédié workshop-04_postgres-data")]
    R[("Rapports sur l’hôte")]
    P --- V
    Z -->|Montage /zap/wrk| R
```

### 4. Préparation et validation de l’instance Vulnado

Le Compose impose `pull_policy: never` pour les quatre images. L’API attend PostgreSQL sain et le démarrage du site interne. Le contrôle `pg_isready` valide la disponibilité TCP de la base. Au démarrage, Vulnado initialise les tables `users` et `comments` dans le volume dédié. Une lecture SQL ultérieure a compté un utilisateur de démonstration et zéro commentaire. Les mots de passe de test locaux restent dans `.env`, ignoré par Git et protégé en mode `600`.

![Docker Desktop affiche les quatre services du projet Workshop 4 en cours d’exécution](docs/screenshots/w4/01-docker-services.webp)

*Capture 1 — Docker Desktop montre les quatre conteneurs actifs du projet workshop-04. La colonne des ports publiés est vide.*

| GET interne | Code | Interprétation |
|---|---:|---|
| `http://client:8080/login.html` | 200 | Page de connexion livrée |
| `http://client:8080/index.html` | 200 | Page d’accueil livrée |
| `http://vulnado:8080/` | 404 | L’API répond et ne sert pas de page d’accueil à cette URI |
| `http://vulnado:8080/comments` | 401 | L’API exige une authentification pour cette route |
| `http://internal_site:8080/` | 200 | Site interne joignable |

Les codes `401` et `404` sont cohérents avec le comportement attendu des routes. Ils confirment l’accès au service HTTP et réduisent le contenu que le spider peut examiner.

### 5. Installation et préparation d’OWASP ZAP

ZAP a été récupéré depuis `ghcr.io/zaproxy/zaproxy:stable`. La commande `zap.sh -version` a confirmé `2.17.1`. Un essai du démon en boucle locale, sans réseau ni publication de port, a confirmé son démarrage. L’avertissement de résolution du nom d’hôte observé pendant cet essai n’a pas empêché le démarrage. L’aide `zap-baseline.py -h` a été vérifiée avant les analyses.

| Repère | Valeur vérifiée |
|---|---|
| Digest du tag, également utilisé en CI | `sha256:d0fa70b1d435b883ed66ab97f8b50a5406dc75e9fbaeef80a8884293c8f9437c` |
| Manifeste `linux/amd64` | `sha256:5ca82326d46caeb263d64ace43af453219ba1c86375017d079b315680e24e2d7` |
| Taille indiquée par Docker | 3 486 311 536 octets |
| Utilisateur du conteneur | `zap`, UID et GID `1000` |
| Montage local | `reports/zap` vers `/zap/wrk`, répertoire en mode `700` |

Le premier téléchargement a progressé lentement. La reprise en mode interactif a conservé les couches partielles et s’est terminée avec succès. Un fichier temporaire créé par ZAP en mode `600` a confirmé l’écriture par le conteneur et la lecture par `devsecops`, dont l’UID et le GID coïncident. [Documentation Docker de ZAP](https://www.zaproxy.org/docs/docker/about/)

### 6. Exécution et résultats des Baseline Scans

#### 6.1. Méthode et compteurs

Les deux Baseline ont été exécutés successivement à l’intérieur de `workshop-04_lab`, avec le spider classique, une fenêtre de découverte de 1 minute et les règles passives standard. Les conteneurs temporaires ont utilisé `--rm` et `--pull never`. Les codes réels ont été conservés, avec un rapport HTML, un JSON et un journal par cible. [Documentation Baseline ZAP](https://www.zaproxy.org/docs/docker/baseline-scan/)

| Indicateur local | Client | API |
|---|---:|---:|
| URL comptabilisées | 13 | 5 |
| PASS | 56 | 62 |
| WARN | 6 | 0 |
| FAIL | 0 | 0 |
| IGNORE | 0 | 0 |
| Code de sortie | 2 | 0 |
| Durée mesurée | 30,90 s | 29,42 s |

#### 6.2. Client web

Le rapport client répartit les alertes en **0 élevée, 2 moyennes, 3 faibles et 1 informative**. Le code `2` traduit la présence de six règles classées `WARN`, dont l’observation informative.

![Résumé des alertes et des statistiques Insights du client ZAP](docs/screenshots/w4/02-zap-baseline-client.webp)

*Capture 2 — Le rapport client identifie la version ZAP, la cible interne et la répartition des six alertes par niveau de risque.*

![Les six alertes du client affichées dans le rapport ZAP](docs/screenshots/w4/03-zap-alertes-client.webp)

*Capture 3 — Les six règles sont visibles. Le détail CSP affiche des URL et la méthode GET. Le HTML marque deux règles « Systemic ». Le JSON fournit cinq occurrences enregistrées pour chacune.*

#### 6.3. API et diagnostics de couverture

Le spider a reçu `401` sur `/comments` et `404` sur `/`. Son journal les signale comme écarts au code `200` attendu. ZAP a produit ses rapports et a terminé avec le code `0`. Ces résultats décrivent le trafic recueilli en accès anonyme. Ils ne valident ni les routes protégées ni l’application de toutes les règles passives à la réponse `401`. [Journal API](https://github.com/Oussaouab/workshop4-Groupe10/blob/60adc9adaf7fa4a8fccfc95502110bc3c73f8ab3/reports/zap/baseline-api.log)

![Rapport ZAP de l’API avec zéro alerte et statistiques de couverture](docs/screenshots/w4/04-zap-baseline-api.webp)

*Capture 4 — Le rapport de l’API présente zéro alerte et affiche les diagnostics Insights liés aux échecs réseau et aux réponses 4xx.*

| Indicateur de la section Insights | Client | API |
|---|---:|---:|
| Erreurs ZAP journalisées | 12 | 7 |
| Échecs réseau | 54 % | 57 % |
| Réponses 2xx | 81 % | Non affiché |
| Réponses 4xx | 18 % | 100 % |
| Endpoints comptés par Insights | 9 | 4 |
| Endpoints avec méthode GET | 100 % | 100 % |

Les pourcentages et les décomptes Insights sont des mesures distinctes des 13 et 5 URL des journaux Baseline. Les preuves conservées ne permettent pas d’attribuer chaque échec réseau. Les diagnostics agrégés ne suffisent pas à conclure que le service était indisponible. [HTML client](https://github.com/Oussaouab/workshop4-Groupe10/blob/60adc9adaf7fa4a8fccfc95502110bc3c73f8ab3/reports/zap/baseline-client.html) · [HTML API](https://github.com/Oussaouab/workshop4-Groupe10/blob/60adc9adaf7fa4a8fccfc95502110bc3c73f8ab3/reports/zap/baseline-api.html)

### 7. Analyse des alertes, des en-têtes HTTP et des cookies

#### 7.1. Analyse des six règles

Les chemins du tableau sont relatifs à `http://client:8080`. Les occurrences et la confiance proviennent du JSON ZAP. Les GET de contrôle ont recoupé les preuves d’en-têtes et de bannières. [Rapport JSON client](https://github.com/Oussaouab/workshop4-Groupe10/blob/60adc9adaf7fa4a8fccfc95502110bc3c73f8ab3/reports/zap/baseline-client.json) · [Relevé de la phase E](https://github.com/Oussaouab/workshop4-Groupe10/blob/60adc9adaf7fa4a8fccfc95502110bc3c73f8ab3/reports/zap/analysis.md)

| Règle | Risque / confiance | URL et occurrences | Preuve, risque associé et recommandation |
|---|---|---|---|
| **10038** — Content Security Policy (CSP) Header Not Set | Moyen / élevée | `/`, `/index.html`, `/login.html`, `/robots.txt` · **4** | **Défaut confirmé.** Les GET n’envoient aucune CSP. Les trois documents en `200` ne montrent pas de balise méta CSP. Cette absence réduit la défense en profondeur face aux injections et aux chargements imprévus. Évaluer une politique adaptée en mode rapport avant application sur les documents utiles. |
| **10020** — Missing Anti-clickjacking Header | Moyen / moyenne | `/`, `/index.html`, `/login.html` · **3** | **Défaut confirmé.** Les pages en `200` n’envoient ni `X-Frame-Options` ni CSP contenant `frame-ancestors`. Un encadrement non prévu est possible. Définir `frame-ancestors` selon les intégrations autorisées et prévoir `X-Frame-Options` selon la compatibilité requise. |
| **10009** — In Page Banner Information Leak | Faible / élevée | `/robots.txt`, `/sitemap.xml` · **2** | **Divulgation confirmée.** Les pages d’erreur `404` affichent `nginx/1.30.8` dans leur corps HTML. Cette signature facilite le profilage. Servir des pages d’erreur génériques et contrôler leur contenu. |
| **10036** — Server Leaks Version Information via "Server" HTTP Response Header Field | Faible / élevée | `/`, `/css/main.css`, `/login.html`, `/robots.txt`, `/sitemap.xml` · **5** | **Divulgation confirmée.** `Server` annonce `nginx/1.30.8` sur les cinq occurrences ZAP. La divulgation facilite le rapprochement avec des avis de sécurité. Masquer la version dans les réponses et maintenir le serveur à jour. |
| **10021** — X-Content-Type-Options Header Missing | Faible / moyenne | `/`, `/css/main.css`, `/images/doggo.jpg`, `/index.html`, `/login.html` · **5** | **Défaut confirmé.** L’en-tête est absent des cinq réponses. Le navigateur dispose d’une protection en moins contre la confusion de type MIME. Ajouter `nosniff` et vérifier les types annoncés. |
| **10109** — Modern Web Application | Informatif / moyenne | `/login.html` · **1** | **Observation informative.** Un lien de marque `href="#"` déclenche l’heuristique. Le client utilise JavaScript pour la connexion. Une validation navigateur serait nécessaire pour mesurer les interactions que le spider classique manque. |

#### 7.2. En-têtes et cookies

Dix requêtes GET ordinaires ont été réalisées sur le client, l’API et le site interne. L’API a renvoyé des erreurs JSON sans en-tête `Server`. Le client et le site interne ont annoncé `nginx/1.30.8`.

| En-têtes | Résultat et portée |
|---|---|
| `Content-Security-Policy`, `X-Frame-Options`, `X-Content-Type-Options` | Absents des dix réponses. Les observations sur les documents du client recoupent les alertes ZAP. |
| `Referrer-Policy`, `Permissions-Policy` | Absents des dix réponses. Leur pertinence dépend des usages navigateur. |
| `Strict-Transport-Security` | Absent. HSTS s’évalue sur un transport HTTPS et les navigateurs ignorent l’en-tête reçu en HTTP. |
| `Set-Cookie` | Aucun en-tête observé. Les attributs `HttpOnly`, `Secure` et `SameSite` n’ont pas pu être évalués sur un cookie réel. |

Les journaux signalent `PASS` pour les règles cookies, notamment `10010`, `10011` et `10054`. Ce résultat décrit uniquement le périmètre des réponses recueillies. [Analyse détaillée des en-têtes et cookies](https://github.com/Oussaouab/workshop4-Groupe10/blob/60adc9adaf7fa4a8fccfc95502110bc3c73f8ab3/reports/zap/analysis.md) · [RFC 6797](https://www.rfc-editor.org/rfc/rfc6797.html#section-8.1)

#### 7.3. Authentification et stockage navigateur

Dans le code de référence, `POST /login` peut retourner un JWT signé avec expiration. Le JavaScript le stocke dans `sessionStorage` et le transmet explicitement via `x-auth-token`. Un cookie, lui, est joint automatiquement par le navigateur selon sa portée et ses attributs. `HttpOnly` limite son accès depuis JavaScript, `Secure` conditionne son envoi au transport sécurisé et `SameSite` encadre son envoi intersite.

Le JWT de `sessionStorage` reste accessible au code JavaScript de la même origine et pourrait être exposé en cas d’injection de script. Une architecture de session sous HTTPS avec cookie protégé exige également de traiter le risque CSRF lié à l’envoi automatique. Le parcours authentifié ne fait pas partie des essais réalisés. [OWASP Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)

### 8. Interprétation des risques et recommandations

Les défauts confirmés concernent les protections navigateur et la divulgation de version. La CSP et la protection anti-encadrement sont prioritaires sur les pages interactives. Les bannières et `nosniff` relèvent du durcissement des réponses. L’exploitabilité d’un scénario d’injection, de clickjacking ou de confusion MIME reste à démontrer. La règle `10109` décrit une limite de découverte. Les recommandations de cette section restent à mettre en œuvre et à valider lors d’un travail de remédiation distinct. [OWASP HTTP Headers](https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html) · [OWASP Content Security Policy](https://cheatsheetseries.owasp.org/cheatsheets/Content_Security_Policy_Cheat_Sheet.html)

La sévérité exprime le risque estimé, la confiance le degré de certitude et `WARN` ou `FAIL` le traitement par la politique Baseline. Le succès CI signifie que les étapes techniques et la politique configurée ont accepté l’exécution. Les six avertissements du client restent ouverts.

### 9. Évaluation du scan actif facultatif

Le scan actif n’a pas été réalisé. L’énoncé le prévoit si les conditions s’y prêtent. Le client est majoritairement statique dans le périmètre anonyme, les routes métier sont protégées et des requêtes actives pourraient modifier l’état de l’application ou de PostgreSQL. Le réseau interne réduit l’exposition du service tout en laissant l’API capable d’écrire dans sa base. Un exercice actif distinct nécessiterait une instance jetable explicitement autorisée, des données fictives et un périmètre adapté à l’objectif pédagogique. [Évaluation F1](https://github.com/Oussaouab/workshop4-Groupe10/blob/60adc9adaf7fa4a8fccfc95502110bc3c73f8ab3/reports/zap/analysis.md#f1--évaluation-du-scan-actif-facultatif)

### 10. Intégration dans GitHub Actions

#### 10.1. Sources, versions et permissions

Le workflow `DAST Baseline` est défini dans `.github/workflows/dast.yml`. Il réagit aux pushes sur `dast-zap` et `main` et déclare `workflow_dispatch`. GitHub exige que le fichier existe sur la branche par défaut pour le déclenchement manuel. La branche de réalisation reste `dast-zap`. Le job est limité à 30 minutes avec `contents: read`. [Workflow DAST](https://github.com/Oussaouab/workshop4-Groupe10/blob/60adc9adaf7fa4a8fccfc95502110bc3c73f8ab3/.github/workflows/dast.yml) · [Syntaxe GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#onworkflow_dispatch)

Le dépôt privé du Workshop 2 est récupéré dans `workshop-02-source` au commit `bc55a9de5c04d4fa949fb36640edd1c22727e49d`. Le checkout utilise `WORKSHOP2_READ_TOKEN` en lecture seule, avec `persist-credentials: false`. L’expiration communiquée du jeton est le **2 janvier 2027**. Son renouvellement sera nécessaire si les exécutions se poursuivent au-delà. Le job génère ses propres identifiants de test et conserve le fichier d’environnement dans le répertoire temporaire du runner.

| Action officielle | Version | SHA épinglé |
|---|---|---|
| `actions/checkout` | v7.0.1 | `3d3c42e5aac5ba805825da76410c181273ba90b1` |
| `actions/upload-artifact` | v7.0.1 | `043fb46d1a93c77aae656e7c1c64a875d1fc6a0a` |
| `actions/download-artifact` | v8.0.2 | `9000827ccba6bdab643e8b6fd33ac0654aef8333` |

#### 10.2. Étapes réelles et politique de sortie

```mermaid
flowchart TD
    A["Push sur la branche de réalisation"] --> B["Checkout Workshop 4 et Workshop 2 épinglé"]
    B --> C["Compilation Maven, tests et construction des trois images"]
    C --> D["Compose éphémère et contrôles HTTP"]
    D --> E["Baseline client puis API"]
    E --> F["Rapports et codes ZAP bruts"]
    F --> G["Nettoyage des ressources du job"]
    G --> H["Manifeste SHA-256 et publication si preuves disponibles"]
    H --> I["Retéléchargement par ID"]
    I --> J["Comparaison du manifeste et contrôle des empreintes"]
    J --> K["Job Summary"]
```

1. Le runner récupère les deux dépôts. Il vérifie le SHA de Vulnado avant construction.
2. Le Dockerfile de l’API exécute `mvn -B clean package` sous Java 8 et Maven 3.9.13. Le job contrôle `BUILD SUCCESS` et les compteurs Surefire. Il construit les images du client et du site interne.
3. Le Compose démarre un projet et un volume propres à l’exécution. Il contrôle PostgreSQL, le réseau interne, les ports hôte et les cinq codes HTTP attendus.
4. À partir de l’image `ghcr.io/zaproxy/zaproxy` épinglée au digest de la section 5, le script exécute les deux Baseline. Il conserve les journaux, les rapports HTML et JSON et `baseline-results.tsv`.
5. Le job nettoie les ressources Docker propres à l’exécution, calcule `SHA256SUMS` et publie les preuves disponibles, y compris en cas d’échec. La rétention configurée est de sept jours.
6. Il retélécharge l’artefact, compare le manifeste téléchargé à l’original avec `cmp`, vérifie les fichiers avec `sha256sum --check` et restitue les états et compteurs dans le Job Summary. [Script Baseline CI](https://github.com/Oussaouab/workshop4-Groupe10/blob/60adc9adaf7fa4a8fccfc95502110bc3c73f8ab3/zap/ci-baseline.sh)

| Code ZAP | Traitement CI |
|---:|---|
| 0 | Succès de l’analyse |
| 1 | Au moins une règle `FAIL`, échec du job |
| 2 | Avertissements visibles, poursuite du job |
| 3 ou code inattendu | Échec technique |

### 11. Exécutions réelles, incident et correction

#### 11.1. Comparaison des exécutions

| Contrôle | [Run 47208061583](https://github.com/Oussaouab/workshop4-Groupe10/actions/runs/47208061583) | [Run 47224003955](https://github.com/Oussaouab/workshop4-Groupe10/actions/runs/47224003955) |
|---|---|---|
| Commit | `76cfe9a27026eff38b91e2834b5836ad565bc607` | `626e75cb411273091e8d50dfe8640f28e828b5b3` |
| Durée totale | 3 min 7 s | 3 min 18 s |
| Statut global | Failure | Success |
| Construction et tests Maven | Success | Success |
| Démarrage et HTTP | Success | Success |
| Baseline et nettoyage | Success | Success |
| Publication | Success, artefact ID `15774627958` | Success, `dast-47224003955-1` |
| Retéléchargement | Failure | Success |
| Intégrité | Skipped | Success |

![Historique GitHub Actions avec le premier run en échec et le deuxième réussi sur dast-zap](docs/screenshots/w4/05-github-actions-success.webp)

*Capture 5 — L’historique relie le premier échec au commit d’intégration et la deuxième exécution réussie au commit de correction sur dast-zap.*

#### 11.2. Incident et correction

Le premier run avait publié son artefact. Le téléchargement a ensuite renvoyé `Artifact not found for name: dast-47208061583-1` malgré la concordance du nom configuré. La cause interne exacte côté GitHub reste indéterminée.

Le commit `626e75c` relie directement la sortie de l’étape de publication à l’entrée de l’action de téléchargement. Cette modification sélectionne l’identifiant unique renvoyé par le service pour le run. La destination et le contrôle SHA-256 ont été conservés. [Diff du commit](https://github.com/Oussaouab/workshop4-Groupe10/commit/626e75cb411273091e8d50dfe8640f28e828b5b3) · [Téléchargement par ID](https://github.com/actions/download-artifact#download-artifacts-by-id)

```diff
-          name: dast-${{ github.run_id }}-${{ github.run_attempt }}
+          artifact-ids: ${{ steps.upload.outputs.artifact-id }}
```

#### 11.3. Résultats locaux et CI après correction

| Indicateur | Client local | Client CI | API locale | API CI |
|---|---:|---:|---:|---:|
| URL comptabilisées | 13 | 13 | 5 | 5 |
| PASS | 56 | 56 | 62 | 62 |
| WARN | 6 | 6 | 0 | 0 |
| FAIL | 0 | 0 | 0 | 0 |
| IGNORE | 0 | 0 | 0 | 0 |
| Code ZAP | 2 | 2 | 0 | 0 |
| Durée | 30,90 s | 45 s | 29,42 s | 40 s |

La compilation et les tests Maven ont réussi d’après le Job Summary. Le nombre exact de tests ne figure pas parmi les preuves reproduites dans ce rapport. [Deuxième exécution GitHub Actions](https://github.com/Oussaouab/workshop4-Groupe10/actions/runs/47224003955)

![Job Summary de la deuxième exécution avec les étapes réussies et les compteurs ZAP](docs/screenshots/w4/06-github-actions-summary.webp)

*Capture 6 — Le Job Summary confirme la réussite de la construction, des tests et de l’intégrité. Le client a rendu le code 2 en 45 s, l’API le code 0 en 40 s.*

#### 11.4. Artefact et intégrité

L’artefact `dast-47224003955-1` affiche **56,7 Ko** et une empreinte SHA-256 dans GitHub Actions. L’empreinte affichée concerne l’archive. Le contrôle du job compare séparément `SHA256SUMS` et vérifie les fichiers qu’il référence après extraction. Le Job Summary indique `success` pour ce contrôle. [Artefacts et résumé du run](https://github.com/Oussaouab/workshop4-Groupe10/actions/runs/47224003955)

![Artefact DAST avec son nom, sa taille et son empreinte sur GitHub Actions](docs/screenshots/w4/07-github-actions-artifact.webp)

*Capture 7 — GitHub Actions affiche l’artefact, sa taille et son digest. L’annotation conserve l’avertissement Baseline du client.*

### 12. Reproduction et traçabilité

#### 12.1. Contrôles reproductibles dans le laboratoire

Depuis la racine du dépôt, avec les quatre images disponibles localement et un `.env` de test préparé hors Git selon les variables de [compose.yaml](https://github.com/Oussaouab/workshop4-Groupe10/blob/60adc9adaf7fa4a8fccfc95502110bc3c73f8ab3/compose.yaml).

```bash
docker compose --env-file .env -f compose.yaml config --quiet
docker compose --env-file .env -f compose.yaml up -d --no-build --pull never --wait
docker compose --env-file .env -f compose.yaml ps --all
docker network inspect --format '{{.Internal}}' workshop-04_lab

docker image inspect --format '{{json .RepoDigests}}' ghcr.io/zaproxy/zaproxy:stable
docker run --rm --pull never --network none \
  ghcr.io/zaproxy/zaproxy:stable zap.sh -version
```

Pour reproduire les deux analyses passives sans toucher aux fichiers d’origine, utiliser un répertoire neuf dédié. Le script vérifie les rapports et conserve les codes par cible dans `baseline-results.tsv`.

```bash
resultats=$(mktemp -d "$PWD/reports/zap-reproduction.XXXXXX")
COMPOSE_PROJECT_NAME=workshop-04 \
ZAP_IMAGE=ghcr.io/zaproxy/zaproxy@sha256:d0fa70b1d435b883ed66ab97f8b50a5406dc75e9fbaeef80a8884293c8f9437c \
  bash zap/ci-baseline.sh "$resultats"
cat "$resultats/baseline-results.tsv"
```

#### 12.2. Sources et preuves

| Élément | Référence |
|---|---|
| Environnement applicatif | [compose.yaml](https://github.com/Oussaouab/workshop4-Groupe10/blob/60adc9adaf7fa4a8fccfc95502110bc3c73f8ab3/compose.yaml) |
| Workflow et script | [dast.yml](https://github.com/Oussaouab/workshop4-Groupe10/blob/60adc9adaf7fa4a8fccfc95502110bc3c73f8ab3/.github/workflows/dast.yml) · [ci-baseline.sh](https://github.com/Oussaouab/workshop4-Groupe10/blob/60adc9adaf7fa4a8fccfc95502110bc3c73f8ab3/zap/ci-baseline.sh) |
| Client local | [HTML](https://github.com/Oussaouab/workshop4-Groupe10/blob/60adc9adaf7fa4a8fccfc95502110bc3c73f8ab3/reports/zap/baseline-client.html) · [JSON](https://github.com/Oussaouab/workshop4-Groupe10/blob/60adc9adaf7fa4a8fccfc95502110bc3c73f8ab3/reports/zap/baseline-client.json) · [journal](https://github.com/Oussaouab/workshop4-Groupe10/blob/60adc9adaf7fa4a8fccfc95502110bc3c73f8ab3/reports/zap/baseline-client.log) |
| API locale | [HTML](https://github.com/Oussaouab/workshop4-Groupe10/blob/60adc9adaf7fa4a8fccfc95502110bc3c73f8ab3/reports/zap/baseline-api.html) · [JSON](https://github.com/Oussaouab/workshop4-Groupe10/blob/60adc9adaf7fa4a8fccfc95502110bc3c73f8ab3/reports/zap/baseline-api.json) · [journal](https://github.com/Oussaouab/workshop4-Groupe10/blob/60adc9adaf7fa4a8fccfc95502110bc3c73f8ab3/reports/zap/baseline-api.log) |
| Analyse et évaluation F1 | [analysis.md](https://github.com/Oussaouab/workshop4-Groupe10/blob/60adc9adaf7fa4a8fccfc95502110bc3c73f8ab3/reports/zap/analysis.md) |
| Source Vulnado épinglée | [bc55a9de](https://github.com/Oussaouab/workshop2-Groupe10/commit/bc55a9de5c04d4fa949fb36640edd1c22727e49d) |
| Initialisation de la branche | [e9d859e](https://github.com/Oussaouab/workshop4-Groupe10/commit/e9d859e828cca1872f8a94dfe2cfa3778ec5cae7) |
| Intégration CI et correction | [76cfe9a](https://github.com/Oussaouab/workshop4-Groupe10/commit/76cfe9a27026eff38b91e2834b5836ad565bc607) · [626e75c](https://github.com/Oussaouab/workshop4-Groupe10/commit/626e75cb411273091e8d50dfe8640f28e828b5b3) |
| Preuves CI | [Premier run](https://github.com/Oussaouab/workshop4-Groupe10/actions/runs/47208061583) · [Deuxième run](https://github.com/Oussaouab/workshop4-Groupe10/actions/runs/47224003955) |

Les sept captures conservent les octets des fichiers WebP sources. Leurs empreintes SHA-256 correspondent avant et après copie. Les rapports ZAP originaux ont été préservés.

### 13. Limites et bilan de conformité

Le spider classique découvre les liens et ressources accessibles. Le JavaScript du client appelle `http://localhost:8080`, qui désigne l’environnement du navigateur. Ce nom n’est pas interchangeable avec `vulnado` sur le réseau Docker. Aucun parcours authentifié n’a été couvert, et les réponses `401` et `404` réduisent les observations sur l’API. Les résultats attestent uniquement des observations effectuées sur le trafic recueilli.

Le SAST examine le code et les contrôles implémentés. Le SCA examine les dépendances et leur exposition aux avis connus. Le DAST observe les réponses d’un service démarré. Un pipeline DAST reproductible requiert une cible interne, des données fictives, des versions épinglées, des permissions minimales, un nettoyage ciblé et la conservation des résultats bruts. Les erreurs techniques et les avertissements de sécurité doivent rester visibles dans le suivi. [GitHub Actions, référence de sécurité](https://docs.github.com/en/actions/reference/security/secure-use)

| Exigence du professeur | État et preuve |
|---|---|
| Découvrir et utiliser OWASP ZAP pour détecter des faiblesses web | Réalisé. Six alertes analysées individuellement en sections 6 à 8. |
| Disposer de Docker et d’une application de test | Réalisé. Vulnado isolé, architecture et capture 1. |
| Exécuter un Baseline passif via Docker | Réalisé. Deux cibles en local et en CI. |
| Observer le rapport généré | Réalisé. HTML, JSON, journaux et captures 2 à 4. |
| Examiner HttpOnly, Secure et les en-têtes | Réalisé dans le périmètre GET. En-têtes absents recensés, attributs des cookies non évaluables faute de cookie observé. |
| Effectuer si possible un scan actif en préproduction | Facultatif, non réalisé. Évaluation des risques et conditions en section 9. |
| Discuter les résultats, risques et bonnes pratiques DAST/CI | Réalisé. Distinction entre sévérité, couverture et politique CI. |
| Créer une nouvelle branche dans workshop4-Groupe10 | Réalisé sur la branche `dast-zap`. |
| Assurer la compilation sans erreur | Confirmé par les deux runs et le Job Summary. |
| Fournir un workflow fonctionnel | Confirmé par le run `47224003955`, y compris le contrôle d’intégrité. |
| Fournir un rapport avec des captures authentiques | Les sept captures sont intégrées à leurs sections et vérifiées par SHA-256. |

### 14. Conclusion

Les deux analyses Baseline ont produit des résultats concordants en local et dans GitHub Actions. Les preuves caractérisent cinq défauts de configuration ou divulgations et une observation sur la structure du client. La couverture de l’API s’arrête au périmètre anonyme observé. La deuxième exécution CI confirme le fonctionnement de la chaîne de preuves, de la compilation jusqu’à la vérification des rapports téléchargés.

### 15. Références et attribution

- Vulnado est attribué à ScaleSec. Les sources et leur historique restent dans le dépôt applicatif de référence. [Workshop 2 au commit utilisé](https://github.com/Oussaouab/workshop2-Groupe10/tree/bc55a9de5c04d4fa949fb36640edd1c22727e49d)
- [OWASP ZAP, image Docker](https://www.zaproxy.org/docs/docker/about/) et [Baseline Scan](https://www.zaproxy.org/docs/docker/baseline-scan/).
- [OWASP, en-têtes HTTP](https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html), [CSP](https://cheatsheetseries.owasp.org/cheatsheets/Content_Security_Policy_Cheat_Sheet.html) et [gestion des sessions](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html).
- [GitHub Actions, checkout](https://github.com/actions/checkout), [publication des artefacts](https://github.com/actions/upload-artifact) et [téléchargement des artefacts](https://github.com/actions/download-artifact).

---

## Workshop 5 — Sécurisation des images Docker avec Trivy

**Master DevOps & Cloud Computing · Module DevSecOps · Groupe 10 · 2026/2027**

Ce workshop analyse les vulnérabilités, les mauvaises configurations et les secrets d’une image Docker de Vulnado. Les constats HIGH et CRITICAL servent à établir les priorités de remédiation. Une seconde analyse mesure les effets des changements, puis GitHub Actions applique le seuil de blocage.

La [branche de remise `workshop5-trivy`](https://github.com/Oussaouab/workshop4-Groupe10/tree/workshop5-trivy) est hébergée dans `Oussaouab/workshop4-Groupe10`, conformément à la consigne du professeur.

### Environnement et méthode

Le lab `Lab-DevSecOps` utilise WSL2, Ubuntu 24.04.5 LTS, Docker Engine 29.9.3 et Trivy 0.77.0. Maven 3.9.13 et Java 8 s’exécutent dans Docker. Le travail a été réalisé avec Visual Studio Code et OpenAI Codex. Le pipeline tourne sur un runner GitHub Actions Ubuntu 24.04, `linux/amd64`.

Le binaire officiel Trivy a été vérifié par SHA-256 et signature Sigstore. L’analyse locale a utilisé la base CVE de schéma 2 mise à jour le 4 décembre 2026 à 01:13:19 UTC, l’index Java de schéma 1 mis à jour à 01:00:32 UTC et les règles embarquées. Trivy a analysé les paquets Ubuntu et les bibliothèques du JAR, les secrets dans les fichiers et les métadonnées, ainsi que la configuration de l’image. Le Dockerfile a été analysé séparément. [Métadonnées et méthode de l’analyse initiale](https://github.com/Oussaouab/workshop4-Groupe10/blob/a514e7d65ea1624cc193345bf7adeb61c169a010/reports/analyse-initiale.md) · [Vérification des signatures Trivy](https://trivy.dev/docs/latest/getting-started/signature-verification/)

![Sortie originale de Trivy avec la version et les métadonnées des bases CVE et Java](docs/screenshots/w5/01-trivy-bases.png)

*Sortie de commande locale — version installée et instantané des bases de l’analyse locale.*

| Image locale | Rôle | Identifiant SHA-256 |
|---|---|---|
| `workshop-02-vulnado:latest` | Image historique préservée | `e106a0c146d627aa25a11cc0d448c83e4d695107e6e0ebfd6d4d52c253fbec48` |
| `workshop-05-vulnado:baseline` | Référence W5 reconstruite | `2f32e67763bc104ad4227accf98c85d8198104266772a550941894e2291cca8e` |
| `workshop-05-vulnado:remediated` | Image W5 corrigée | `2d66119a3b2c57d135c53733085d3aa6a3b05b4dc7114e96d7224e4fcf5cc05a` |

Le [script de build](https://github.com/Oussaouab/workshop4-Groupe10/blob/a514e7d65ea1624cc193345bf7adeb61c169a010/scripts/build-image.sh) extrait temporairement les sources de `Oussaouab/workshop2-Groupe10` au commit `bc55a9de5c04d4fa949fb36640edd1c22727e49d`. L’image historique et la référence reconstruite produisent les mêmes constats par avis, composant, version et sévérité. Le commit qui a produit l’image historique reste indéterminé. La comparaison avant/après utilise les deux images W5 et un même instantané des bases.

### Analyse initiale et remédiations

L’analyse initiale a remonté **79 constats Ubuntu** et **192 constats Java**. Les **127 HIGH et CRITICAL** concernent les dépendances Java, principalement Jackson, Tomcat et Spring. Le contrôle `DS-0026` (LOW) a signalé l’absence de `HEALTHCHECK` sur l’image et le Dockerfile de référence. Le scanner de secrets a signalé **0 alerte** dans son périmètre. [Inventaire HIGH et CRITICAL](https://github.com/Oussaouab/workshop4-Groupe10/blob/a514e7d65ea1624cc193345bf7adeb61c169a010/reports/vulnerabilites-prioritaires.md) · [Plan de remédiation](https://github.com/Oussaouab/workshop4-Groupe10/blob/a514e7d65ea1624cc193345bf7adeb61c169a010/reports/plan-remediation.md)

| Dépendance | Avant | Après |
|---|---|---|
| Spring Boot / Spring Framework | 2.1.2.RELEASE / 5.1.4.RELEASE | 2.7.18 / 5.3.39 |
| Jackson | 2.9.x | BOM 2.22.3 |
| Tomcat embarqué | 9.0.14 | 9.0.124 |
| pgJDBC / jsoup | 42.2.5 / 1.8.3 | 42.7.14 / 1.24.1 |
| SnakeYAML / Logback | 1.23 / 1.2.3 | 2.6 / 1.2.13 |

Le [patch Maven](https://github.com/Oussaouab/workshop4-Groupe10/blob/a514e7d65ea1624cc193345bf7adeb61c169a010/remediation/pom.patch) aligne les dépendances en conservant Java 8. Le [Dockerfile](https://github.com/Oussaouab/workshop4-Groupe10/blob/a514e7d65ea1624cc193345bf7adeb61c169a010/Dockerfile) conserve le build multiétape, l’épinglage des bases par digest et l’UID:GID `1000:1000`. La base Temurin/Noble d’exécution a été actualisée. Le JAR est copié en lecture seule (`0444`) et `wget` vérifie la route locale `/cowsay`.

![Extrait du rapport des dépendances Maven résolues avant et après remédiation](docs/screenshots/w5/02b-dependances-corrigees.png)

*Rapport récapitulatif — versions résolues et empaquetées dans les JAR.*

| Indicateur | Référence W5 | Corrigée W5 | Évolution |
|---|---:|---:|---:|
| CRITICAL | 27 | 2 | −92,59 % |
| HIGH | 100 | 9 | −91,00 % |
| MEDIUM | 117 | 78 | −39 |
| LOW | 27 | 24 | −3 |
| UNKNOWN | 0 | 0 | 0 |
| **Total** | **271** | **113** | **−58,30 %** |
| **HIGH et CRITICAL** | **127** | **11** | **−91,34 %** |
| CVE distinctes | 232 | 79 | 161 absentes, 8 nouvelles dans le résultat |
| Constats avec correctif indiqué | 219 | 61 | −158 |
| Constats sans correctif indiqué | 52 | 52 | 0 |
| Absence de `HEALTHCHECK` | 1 par objet analysé | 0 | Constat levé |
| Alertes de secrets | 0 | 0 | 0 |
| Taille de l’image | 392 980 864 octets | 385 001 030 octets | −2,03 % |

![Extrait du rapport comparatif Trivy pour l’image historique et les deux images W5](docs/screenshots/w5/02-analyse-comparatif.png)

*Rapport récapitulatif — constats Trivy et évolution par sévérité.*

### Compilation et tests fonctionnels

Les deux builds Docker ont réussi, avec **6 tests Maven réussis par image**. La validation isolée a testé les routes HTTP, JSON, l’authentification, le JWT, les écritures PostgreSQL et l’analyse HTML avec jsoup. La sonde de l’image corrigée a atteint l’état `healthy` avec un code de sortie `0`. [Preuves de compilation, tests et résultats détaillés](https://github.com/Oussaouab/workshop4-Groupe10/blob/a514e7d65ea1624cc193345bf7adeb61c169a010/reports/remediation-validation.md)

![Extrait du rapport de compilation et de validation fonctionnelle des deux images](docs/screenshots/w5/03a-compilation-fonctionnement.png)

*Rapport récapitulatif — builds, tests fonctionnels et UID:GID des deux images.*

![Extraits des journaux locaux montrant les six tests Maven par image et le HEALTHCHECK réussi](docs/screenshots/w5/03-maven-healthcheck.png)

*Journaux d’exécution locaux — deux builds Maven réussis et sonde `healthy` avec code `0`.*

### GitHub Actions et Security Gate

Le [workflow Trivy](https://github.com/Oussaouab/workshop4-Groupe10/blob/a514e7d65ea1624cc193345bf7adeb61c169a010/.github/workflows/trivy.yml) se déclenche sur les push vers `workshop5-trivy`. Il récupère le commit source W2 épinglé, lance les tests Maven lors du build, vérifie le binaire Trivy, télécharge les bases officielles et scanne l’image et le Dockerfile. Le [script de contrôle](https://github.com/Oussaouab/workshop4-Groupe10/blob/a514e7d65ea1624cc193345bf7adeb61c169a010/scripts/trivy-ci-report.py) valide l’identité de l’image et la couverture, assainit les rapports et compte toutes les occurrences HIGH et CRITICAL. L’artefact est publié avant l’étape finale de blocage.

| Code | Décision |
|---:|---|
| 0 | `PASS` si le rapport est valide et contient zéro HIGH et zéro CRITICAL |
| 1 | `SECURITY_FAIL` dès le premier HIGH ou CRITICAL |
| 2 | `TECHNICAL_FAIL` si une analyse ou une preuve obligatoire manque ou est invalide |

**Exécution GitHub Actions nº 1 — `Failure` attendu, 1 min 57 s.** Le workflow **DevSecOps — Docker Image Security with Trivy**, exécution `47331649090`, a traité le commit `a64ac41a36950f2b8ec13038ca6cd0a54e098c16` sur `workshop5-trivy`. Les captures de GitHub Actions fournies par le Groupe 10 attestent le succès des étapes techniques, du checkout à la publication de l’artefact. L’image CI avait l’identifiant `sha256:c56c49823e681bf8e8f734cde018e704e3749e0bf3743d5b12cea2dc145dcd4b`. [Exécution GitHub Actions nº 1](https://github.com/Oussaouab/workshop4-Groupe10/actions/runs/47331649090)

| Résultat CI | Valeur |
|---|---:|
| CRITICAL / HIGH | 2 / 9 |
| MEDIUM / LOW / UNKNOWN | 78 / 24 / 0 |
| Total | 113 |
| Mauvaises configurations, image et Dockerfile | 0 |
| Alertes de secrets, fichiers et métadonnées | 0 |

Trivy 0.77.0 a utilisé en CI la base CVE mise à jour le 4 décembre 2026 à 07:08:40 UTC et l’index Java mis à jour à 01:00:32 UTC. Les totaux CI correspondent aux résultats locaux malgré cet instantané CVE plus récent.

```text
Security Gate: SECURITY_FAIL (HIGH=9, CRITICAL=2)
Error: Process completed with exit code 1.
```

Le pipeline a fonctionné jusqu’au contrôle final. Les 11 constats prioritaires rendent l’image non conforme à la politique de sécurité. L’artefact assaini `workshop5-trivy-security-reports` a été publié avec une taille affichée de **2,74 KB** et une rétention configurée de **7 jours**.

![Vue de synthèse GitHub Actions du run numéro 1 avec les résultats et la durée](docs/screenshots/w5/04-github-actions-artefact.png)

*Interface GitHub Actions — résultat global, durée et répartition du scan CI.*

![Extrait du journal GitHub Actions avec étapes techniques réussies et Security Gate en échec](docs/screenshots/w5/05-security-gate.png)

*Journal GitHub Actions — blocage du Security Gate avec 9 HIGH, 2 CRITICAL et code de sortie 1.*

![Liste des artefacts GitHub Actions montrant les rapports de sécurité et leur taille](docs/screenshots/w5/04b-artefact.png)

*Interface GitHub Actions — artefact de rapports assainis et taille affichée.*

### Reproduire dans le lab

Depuis le clone W5, avec Docker accessible et le dépôt source W2 disponible à côté, lancer les builds ci-dessous. Le contexte est extrait dans un dossier temporaire. Les commandes créent uniquement les tags W5.

```bash
bash scripts/build-image.sh baseline ../workshop-02
bash scripts/build-image.sh remediated ../workshop-02
```

Le [script de validation](https://github.com/Oussaouab/workshop4-Groupe10/blob/a514e7d65ea1624cc193345bf7adeb61c169a010/scripts/validate-images.py) requiert les deux images W5 ci-dessus, ainsi que `postgres:16-bookworm` et `workshop-02-internal_site:latest` présentes localement. Il crée ses propres conteneurs et les arrête en fin de test.

```bash
preuves=$(mktemp -d)
python3 -B scripts/validate-images.py "$preuves"
"${HOME}/.local/bin/trivy" --cache-dir "${HOME}/.cache/trivy-workshop-05" --version
```

Pour reproduire les scans, utiliser les étapes du [workflow](https://github.com/Oussaouab/workshop4-Groupe10/blob/a514e7d65ea1624cc193345bf7adeb61c169a010/.github/workflows/trivy.yml) et consigner les versions des bases. Les JSON bruts susceptibles de contenir des données sensibles doivent rester hors Git.

### Conformité de la remise

| Exigence | Réalisation | Preuve | Statut |
|---|---|---|---|
| Créer une branche dans `workshop4-Groupe10` | Branche dédiée `workshop5-trivy` | [Branche distante](https://github.com/Oussaouab/workshop4-Groupe10/tree/workshop5-trivy) | Vérifiée |
| Compiler le projet | Builds W5 et six tests Maven par variante | [Validation](https://github.com/Oussaouab/workshop4-Groupe10/blob/a514e7d65ea1624cc193345bf7adeb61c169a010/reports/remediation-validation.md) | Vérifiée |
| Analyser CVE, configuration et secrets | Scan initial puis comparaison avec Trivy | [Analyse initiale](https://github.com/Oussaouab/workshop4-Groupe10/blob/a514e7d65ea1624cc193345bf7adeb61c169a010/reports/analyse-initiale.md) · [Comparaison](https://github.com/Oussaouab/workshop4-Groupe10/blob/a514e7d65ea1624cc193345bf7adeb61c169a010/reports/remediation-validation.md) | Vérifiée |
| Interpréter les priorités et remédier | Dépendances actualisées, base revue, Dockerfile durci | [Inventaire](https://github.com/Oussaouab/workshop4-Groupe10/blob/a514e7d65ea1624cc193345bf7adeb61c169a010/reports/vulnerabilites-prioritaires.md) · [Patch](https://github.com/Oussaouab/workshop4-Groupe10/blob/a514e7d65ea1624cc193345bf7adeb61c169a010/remediation/pom.patch) · [Dockerfile](https://github.com/Oussaouab/workshop4-Groupe10/blob/a514e7d65ea1624cc193345bf7adeb61c169a010/Dockerfile) | Vérifiée |
| Livrer un pipeline et appliquer un seuil | GitHub Actions bloque l’image pour 9 HIGH et 2 CRITICAL | [Workflow](https://github.com/Oussaouab/workshop4-Groupe10/blob/a514e7d65ea1624cc193345bf7adeb61c169a010/.github/workflows/trivy.yml) et [exécution nº 1](https://github.com/Oussaouab/workshop4-Groupe10/actions/runs/47331649090) | Attestée par les captures |
| Fournir un petit rapport et des captures authentiques | README, annexes techniques et huit captures légendées | [Dossier des captures](docs/screenshots/w5/) | Vérifiée |

### Limites et conclusion

Les 2 CRITICAL et 9 HIGH résiduels portent sur Spring, dont les lignes retenues ont atteint la fin du support open source. Pour Logback `CVE-2023-6378`, l’éditeur indique que l’efficacité du rétroportage en `1.2.13` requiert Java 9 ou plus. La validation fonctionnelle ne comprend pas de scénario YAML dédié. Les 8 CVE nouvellement présentes sont documentées dans la comparaison. La disparition d’un avis dans un scan ne suffit pas à prouver son inexploitabilité. Le résultat sur les secrets dépend des formats et métadonnées couverts, et un nouvel instantané des bases peut faire évoluer les chiffres. [Résiduels et nouvelles CVE](https://github.com/Oussaouab/workshop4-Groupe10/blob/a514e7d65ea1624cc193345bf7adeb61c169a010/reports/remediation-validation.md) · [Fin du support Spring Boot 2.x](https://spring.io/blog/2023/11/23/spring-boot-2-7-18-available-now/) · [Notes Logback](https://logback.qos.ch/news-archive.html) · [Périmètre de la recherche de secrets](https://trivy.dev/docs/latest/guide/scanner/secret/)

La remédiation réduit les constats HIGH et CRITICAL de **91,34 %** tout en préservant les fonctionnalités testées. Le refus de l’image en CI démontre l’application du seuil de sécurité.

---

## Workshop 6 — Supervision et détection avec Wazuh

Le Workshop déploie Wazuh Single-Node **4.14.11** sur Docker Desktop et
WSL2 et supervise une cible **Ubuntu 24.04.5 LTS** avec l’agent **001**.
L’agent collecte les journaux SSH et sudo et alimente l’inventaire
Syscollector. Le Manager analyse les événements, l’Indexer les conserve
et le Dashboard les rend consultables sur **https://127.0.0.1:8443**.
Les quatre services communiquent sur le réseau dédié du projet
`workshop-06`. Le service SSH reste interne. [Architecture et résultats](https://github.com/Oussaouab/workshop4-Groupe10/blob/cf99a7907a21ef2a529addeb00c43d2f335f6f17/reports/Workshop-06-Wazuh.md)

### Résultats du laboratoire

| Contrôle | Résultat observé |
|---|---|
| SSH | Sept alertes individuelles 5710, niveau 5, et une corrélation 5712, niveau 10, MITRE T1110. |
| sudo | Une action autorisée, règle 5403 de niveau 4, et un refus, règle 5406 de niveau 5. |
| Inventaire | 116 paquets pour l’agent 001. |
| Vulnérabilités | Sept constats élevés pour CVE-2026-76642, CVSS 3.1 de 7,8. |
| Persistance et clôture | Quatre conteneurs arrêtés proprement, 18 volumes conservés et port 8443 libre après l’arrêt. |

La vulnérabilité a été évaluée à partir des versions installées.
L’exploitabilité locale reste indéterminée. La mise à jour Canonical
de la famille `util-linux` reste une remédiation à appliquer lors
d’une intervention autorisée. [Analyse H1](https://github.com/Oussaouab/workshop4-Groupe10/blob/cf99a7907a21ef2a529addeb00c43d2f335f6f17/reports/H1.md) · [Bulletin Canonical USN-9444-1](https://ubuntu.com/security/notices/USN-9444-1)

### Captures et preuves

Les captures proviennent du laboratoire. Les masquages préservent les éléments nécessaires à la lecture des résultats.
[Guide de reproduction](https://github.com/Oussaouab/workshop4-Groupe10/blob/cf99a7907a21ef2a529addeb00c43d2f335f6f17/reports/Guide-Captures.md) · [Empreintes SHA-256](https://github.com/Oussaouab/workshop4-Groupe10/blob/cf99a7907a21ef2a529addeb00c43d2f335f6f17/reports/evidence/K1-captures.json)

#### Dashboard et agent

![Vue d’ensemble Wazuh et résumé des alertes](docs/screenshots/w6/01-dashboard-wazuh.png)

*L’accueil Wazuh présente la santé des agents et la répartition des alertes sur 24 heures.*

<details>
<summary>État et version de l’agent</summary>

![Agent 001 actif sur Ubuntu 24.04.5 LTS](docs/screenshots/w6/02-agent-active.png)

*La vue Endpoints confirme que l’agent 001 est actif et utilise Wazuh 4.14.11.*

</details>

#### Corrélation SSH

![Huit alertes SSH filtrées sur l’agent 001](docs/screenshots/w6/03-ssh-alertes.png)

*Threat Hunting montre sept alertes 5710 de niveau 5 et une corrélation 5712 de niveau 10.* [Analyse F1](https://github.com/Oussaouab/workshop4-Groupe10/blob/cf99a7907a21ef2a529addeb00c43d2f335f6f17/reports/F1.md)

<details>
<summary>Détails de l’alerte corrélée</summary>

![Règle 5712 avec niveau 10 et technique MITRE ATT&CK T1110](docs/screenshots/w6/04-ssh-brute-force.png)

*Le détail de la règle indique la technique MITRE ATT&CK T1110.*

![Agent, source locale et journal de l’alerte 5712](docs/screenshots/w6/04-ssh-brute-force-complement.png)

*Le complément relie l’alerte à l’agent 001 et aux messages SSH du scénario local.*

</details>

#### Contrôle sudo

![Deux alertes sudo pour l’agent 001](docs/screenshots/w6/05-sudo-alertes.png)

*Les règles 5403 et 5406 distinguent l’usage sudo autorisé du refus de commande.* [Analyse G1](https://github.com/Oussaouab/workshop4-Groupe10/blob/cf99a7907a21ef2a529addeb00c43d2f335f6f17/reports/G1.md)

<details>
<summary>Détails du refus sudo</summary>

![Alerte sudo 5406 de niveau 5 avec refus explicite](docs/screenshots/w6/06-sudo-refus.png)

*L’alerte identifie le refus de politique et son horodatage.*

![Détail de l’agent, du compte de test et de la commande sudo refusée](docs/screenshots/w6/06-sudo-refus-complement.png)

*Le complément associe le compte de test et la commande demandée à l’agent 001.*

</details>

#### Inventaire des vulnérabilités

![Tableau de bord des vulnérabilités avec sept constats élevés](docs/screenshots/w6/07-vulnerability-dashboard.png)

*Le tableau de bord regroupe sept constats de gravité élevée associés à une seule CVE.* [Analyse H1](https://github.com/Oussaouab/workshop4-Groupe10/blob/cf99a7907a21ef2a529addeb00c43d2f335f6f17/reports/H1.md)

<details>
<summary>Inventaire et justificatifs CVE</summary>

![Les sept paquets affectés par CVE-2026-76642](docs/screenshots/w6/08-vulnerability-inventory.png)

*L’inventaire associe chaque constat au paquet et à la version relevée.*

![Fiche CVE-2026-76642 pour le paquet util-linux](docs/screenshots/w6/09-cve-details.png)

*La fiche détaillée indique le paquet, sa version et la date de détection.*

![Contexte Ubuntu et version Wazuh de l’agent 001](docs/screenshots/w6/09-cve-details-agent.png)

*Le document rattache le constat à l’agent 001 et à Ubuntu 24.04.5 LTS.*

![Score CVSS 3.1 de 7,8 et seuil de correction Canonical](docs/screenshots/w6/09-cve-details-cvss.png)

*Le détail présente le score et le seuil de version utilisé par le scanner.*

</details>

#### Services du laboratoire

![Les quatre conteneurs Wazuh avant l’arrêt définitif](docs/screenshots/w6/10-docker-containers.png)

*Le relevé Docker montre les quatre services en fonctionnement avant l’arrêt K1 et la publication du Dashboard sur la boucle locale.*

<details>
<summary>Vue Docker Desktop du projet</summary>

![Groupe workshop-06 avec quatre services dans Docker Desktop](docs/screenshots/w6/10-docker-containers-desktop.png)

*Docker Desktop regroupe le Manager, l’Indexer, le Dashboard et l’agent sous le projet du Workshop.* [Arrêt et persistance](https://github.com/Oussaouab/workshop4-Groupe10/blob/cf99a7907a21ef2a529addeb00c43d2f335f6f17/reports/K1.md)

</details>

### Installation locale

Suivre cette procédure depuis une copie d’exploitation dédiée sous
`Lab-DevSecOps`, avec Docker Desktop Linux, Bash, Python 3, PyYAML et
bcrypt. Le compte d’exploitation doit avoir l’UID 1000 et l’accès au
moteur Docker. Vérifier les prérequis de l’Indexer et la disponibilité
du port 8443. S’assurer que le nom de projet Docker `workshop-06` est
libre sur le moteur choisi avant une nouvelle installation.
[Préparation et TLS](https://github.com/Oussaouab/workshop4-Groupe10/blob/cf99a7907a21ef2a529addeb00c43d2f335f6f17/reports/C1.md) · [Sources Wazuh](https://github.com/Oussaouab/workshop4-Groupe10/blob/cf99a7907a21ef2a529addeb00c43d2f335f6f17/reports/evidence/source-wazuh.txt)

Depuis la racine de la copie d’exploitation, générer
les identifiants locaux, puis lancer le déploiement central et celui
de l’agent.

```bash
python3 scripts/preparer-identifiants.py
bash scripts/deploy-wazuh.sh
bash scripts/deploy-agent.sh
```

Le déploiement central crée les certificats dans
`deployment/config/wazuh_indexer_ssl_certs/` au premier démarrage.
La commande officielle de génération séparée et les précautions TLS
figurent dans la note de déploiement. Les identifiants sont générés dans
`deployment/secrets/`, en mode privé. Pour une connexion navigateur,
faire approuver la CA publique de cette instance puis consulter
localement le fichier `workshop.env` pour le mot de passe administrateur
de l’Indexer. [Génération des certificats](https://github.com/Oussaouab/workshop4-Groupe10/blob/cf99a7907a21ef2a529addeb00c43d2f335f6f17/deployment/README.md) · [Rotation des mots de passe](https://documentation.wazuh.com/current/deployment-options/docker/changing-default-password.html)

### Cycle de vie

Depuis PowerShell, placer le terminal à la racine de la copie
d’exploitation du Workshop avant d’exécuter l’action voulue.

```powershell
wsl.exe -d Lab-DevSecOps -- bash ./scripts/status-workshop.sh
wsl.exe -d Lab-DevSecOps -- bash ./scripts/start-workshop.sh
Start-Process 'https://127.0.0.1:8443'
wsl.exe -d Lab-DevSecOps -- bash ./scripts/stop-workshop.sh
```

L’arrêt transmet SIGTERM au processus Node du Dashboard et conserve
les conteneurs, les volumes et l’identité de l’agent. [Ressources et persistance](https://github.com/Oussaouab/workshop4-Groupe10/blob/cf99a7907a21ef2a529addeb00c43d2f335f6f17/reports/I1.md) · [Clôture K1](https://github.com/Oussaouab/workshop4-Groupe10/blob/cf99a7907a21ef2a529addeb00c43d2f335f6f17/reports/K1.md)

### Preuves et validation statique

Les extraits JSON et TXT conservent les résultats observés, avec
retrait des données d’hôte, des identifiants techniques inutiles et
des journaux bruts. Les quinze PNG couvrent les dix catégories du
guide. Le manifeste contient les empreintes des copies préparées
pour GitHub. [SSH](https://github.com/Oussaouab/workshop4-Groupe10/blob/cf99a7907a21ef2a529addeb00c43d2f335f6f17/reports/F1.md) · [sudo](https://github.com/Oussaouab/workshop4-Groupe10/blob/cf99a7907a21ef2a529addeb00c43d2f335f6f17/reports/G1.md) · [Captures](https://github.com/Oussaouab/workshop4-Groupe10/blob/cf99a7907a21ef2a529addeb00c43d2f335f6f17/reports/Guide-Captures.md#captures-disponibles) · [Empreintes des PNG](https://github.com/Oussaouab/workshop4-Groupe10/blob/cf99a7907a21ef2a529addeb00c43d2f335f6f17/reports/evidence/K1-captures.json)

Depuis la racine de ce dépôt Git, lancer le contrôle utilisé par
GitHub Actions avec Python 3, PyYAML et Docker Compose.

```bash
python3 scripts/validate-publication.py
```

Le workflow s’exécute sur les pushes de `workshop6-wazuh` et valide
les fichiers, les exclusions, les scripts et les trois modèles Compose
avec des valeurs factices. Les tests Manager simulent les réponses de
`wazuh-control status`. Le déploiement Wazuh, les événements SSH/sudo
et le scan CVE demeurent les résultats historiques documentés du
laboratoire. [Workflow Wazuh](https://github.com/Oussaouab/workshop4-Groupe10/blob/cf99a7907a21ef2a529addeb00c43d2f335f6f17/.github/workflows/wazuh.yml)
