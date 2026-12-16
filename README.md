# DevSecOps final · Groupe 10

Projet d’intégration des Workshops DevSecOps de l’Université Abdelmalek Essaâdi.
Le projet utilise Vulnado corrigée comme application de référence.

- `src/`, `client/`, `internal_site/` et `Dockerfile` contiennent l’application, ses tests et les images.
- `sonarqube/`, `semgrep/`, `zap/` et `scripts/trivy-ci-report.py` contiennent les composants de contrôle réutilisés.
- `compose.yaml` isole l’application, le client, le site interne et PostgreSQL pour les tests DAST.
- `pom.xml` configure Dependency-Check. `.github/dependabot.yml` configure les mises à jour Maven.

[Provenance et adaptations](docs/provenance.md) · [Preuves historiques pour la soutenance](docs/preuves/README.md) · [Supervision Wazuh](docs/wazuh/README.md)
