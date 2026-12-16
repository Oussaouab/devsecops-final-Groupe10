# DevSecOps final · Groupe 10

Projet du Master DevOps & Cloud Computing de l’Université Abdelmalek Essaâdi, Faculté Polydisciplinaire de Larache. Il rassemble les Workshops 2 à 6 autour de Vulnado corrigée, avec un pipeline GitHub Actions et une démonstration de supervision Wazuh en laboratoire.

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

[Déroulé de soutenance du 17 décembre 2026](docs/soutenance.md)

## Comparaison avant/après dans la CI

Le workflow reconstitue les références historiques pour SonarQube et Semgrep, analyse les deux POM W3 avec Dependency-Check et compare l’image de référence avant W5 à l’image livrée avec Trivy. Le tableau du job VERDICT et l’artefact `avant-apres` proviennent des rapports de cette même exécution. [Références et corrections reprises](comparaison/README.md)
