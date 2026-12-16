# Validation du pipeline global

Le [run nº 49892741450](https://github.com/Oussaouab/devsecops-final-Groupe10/actions/runs/49892741450) a exécuté le [commit ac0a1f8](https://github.com/Oussaouab/devsecops-final-Groupe10/commit/ac0a1f87883ef3eb2bb4b2bca428b23d39331031) sur `devsecops-integration` le 16 décembre 2026. Les six jobs ont suivi la chaîne prévue. Le job VERDICT a échoué sur les constats bloquants et le contrôle SonarQube incomplet. Trivy et ZAP ont utilisé la même image, dont l’identité a été vérifiée après transfert.

## Artefacts GitHub Actions

| Artefact | Contenu |
|---|---|
| [maven-tests-1](https://github.com/Oussaouab/devsecops-final-Groupe10/actions/runs/49892741450/artifacts/17043522518) | Journal Maven et rapports Surefire des six tests. |
| [maven-build](https://github.com/Oussaouab/devsecops-final-Groupe10/actions/runs/49892741450/artifacts/17044077039) | JAR, classes, bibliothèques et empreinte du build. |
| [sonar-sast-1](https://github.com/Oussaouab/devsecops-final-Groupe10/actions/runs/49892741450/artifacts/17043454508) | Résultats, mesures, journaux et conditions du Quality Gate. |
| [semgrep-sast-1](https://github.com/Oussaouab/devsecops-final-Groupe10/actions/runs/49892741450/artifacts/17043407594) | Rapports JSON, SARIF et TSV, règles et empreintes. |
| [dependency-check-1](https://github.com/Oussaouab/devsecops-final-Groupe10/actions/runs/49892741450/artifacts/17044453818) | Rapports HTML, JSON et journal du seuil CVSS. |
| [vulnado-image](https://github.com/Oussaouab/devsecops-final-Groupe10/actions/runs/49892741450/artifacts/17042533448) | Archive Docker, SHA-256 et révision source. |
| [trivy-1](https://github.com/Oussaouab/devsecops-final-Groupe10/actions/runs/49892741450/artifacts/17043079048) | Inventaire des vulnérabilités, mauvaises configurations et résultats du scan de secrets. |
| [zap-baseline-1](https://github.com/Oussaouab/devsecops-final-Groupe10/actions/runs/49892741450/artifacts/17043204455) | Preuves réseau et HTTP, rapports client/API et identité de l’image. |

Les artefacts sont conservés sept jours par le workflow. Les [comparatifs historiques](README.md) restent accessibles dans les dépôts sources.

## Constats et remédiations à traiter

Le [premier run nº 49889331722](https://github.com/Oussaouab/devsecops-final-Groupe10/actions/runs/49889331722) a servi à qualifier les constats. Le run séquentiel a reproduit les verdicts par contrôle.

- **SonarQube.** Le Quality Gate `Sonar way` a évalué zéro condition sur l’instance éphémère. La couverture reportée est de 0 % en l’absence de rapport JaCoCo. Configurer des conditions mesurables et importer la couverture réelle.
- **Semgrep.** La règle `missing-image-version` a signalé `FROM runtime AS ci` et `FROM runtime AS standalone` aux lignes 18 et 21. `runtime` est un étage local adossé à une image épinglée par digest. Adapter la structure du Dockerfile ou faire reconnaître correctement les alias locaux par la règle.
- **Dependency-Check.** Sur 49 dépendances, le premier rapport comptait 40 associations composant–CVE au seuil CVSS ≥ 7, soit 24 CVE distinctes. Plusieurs avis Spring sont dupliqués entre modules. Corriger AssertJ 3.22.0 dans les dépendances de test avec la version 3.27.7 ou ultérieure. Vérifier les prérequis d’exposition des avis Spring. Pour CVE-2026-34479, l’avis Apache cible `log4j-1.2-api`, absent du graphe inspecté, alors que le scanner signale `log4j-api`. [Avis AssertJ](https://github.com/advisories/GHSA-rqfh-9r24-8c9r) · [Avis Apache Log4j](https://logging.apache.org/security.html#CVE-2026-34479)
- **Trivy.** Les 14 occurrences bloquantes comprennent 11 constats Spring et trois paquets issus de la même glibc affectée par CVE-2026-136270. Mettre à jour l’image de base épinglée vers une version qui contient glibc `2.39-0ubuntu8.13` ou ultérieure pour Ubuntu 24.04. Qualifier les avis Spring d’après les fonctionnalités déployées, dont HttpInvoker et XsltView. La remédiation durable suppose une ligne Spring maintenue et une décision séparée sur Java. Aucun secret n’a été remonté. Le constat LOW `DS-0026` reste à qualifier, car Docker a confirmé le healthcheck de l’image. [Avis Ubuntu](https://ubuntu.com/security/CVE-2026-136270) · [Avis HttpInvoker](https://knowledge.broadcom.com/external/article/457652/clarification-cve20161000027-as-a-false.html) · [Avis XsltView](https://spring.io/security/cve-2026-47884/)
- **ZAP.** Le premier run comptait deux alertes moyennes, trois faibles et une informative côté client. Prioriser la CSP, la protection anti-cadrage et `X-Content-Type-Options: nosniff`, puis limiter les informations exposées. Le Baseline couvre des observations passives sur le client et l’API. Il ne valide pas le parcours authentifié.

Le résultat confirme l’exécution du pipeline et l’application de sa politique. Les remédiations et les validations incomplètes restent ouvertes.
