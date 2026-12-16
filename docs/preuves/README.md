# Preuves historiques pour la soutenance

Ces résultats concernent les révisions d’origine. La validation du dépôt central nécessitera une nouvelle exécution.

| Atelier | Avant | Après ou résultat observé |
|---|---|---|
| W2 · SonarQube | 34 problèmes actifs uniques | 0 sur la version corrigée. En CI, la première analyse de l’instance neuve a renvoyé `OK` avec zéro condition évaluée. |
| W2 · Semgrep | 17 constats, dont des risques d’injection SQL, d’injection de commandes, de XSS, de hachage faible et de privilèges excessifs | 0 dans le périmètre analysé après correction. La SSRF a été identifiée séparément lors de la revue du code. |
| W3 · Dependency-Check | 3 CVE sur le projet Maven W3, dont une critique | 0 dans le rapport après correction du même projet. [Extraits avant/après](dependency-check.json) |
| W4 · ZAP Baseline local | Client et API sur Vulnado corrigée de W2 | 6 avertissements côté client, 0 côté API et 0 règle bloquante sur les deux cibles. |
| W5 · Trivy | 100 HIGH et 27 CRITICAL sur l’image de référence | 9 HIGH et 2 CRITICAL après remédiation. La CI a publié son rapport avant de bloquer sur le seuil. [CVE résiduelles](trivy-residuelles.md) |
| W6 · Wazuh | Agent Ubuntu du laboratoire | Alertes SSH et sudo et inventaire attestés pour cet agent. |

- W2 · [Rapport SonarQube et Semgrep](https://github.com/Oussaouab/workshop2-Groupe10/blob/7a73f62b0c55d2d9a66384b16817971b5917d010/README.md) · [Capture Semgrep avant](https://github.com/Oussaouab/workshop2-Groupe10/blob/7a73f62b0c55d2d9a66384b16817971b5917d010/docs/screenshots/before/09-semgrep-before-correction.webp) · [Capture Semgrep après](https://github.com/Oussaouab/workshop2-Groupe10/blob/7a73f62b0c55d2d9a66384b16817971b5917d010/docs/screenshots/after/12-semgrep-after-correction.webp)
- W3 · [Rapport original avant](https://github.com/Oussaouab/workshop3-Groupe10/blob/f2c36f030f15e7483cfb2285f323a6b1ea365314/docs/reports/before/dependency-check-report.json) · [Rapport original après](https://github.com/Oussaouab/workshop3-Groupe10/blob/f2c36f030f15e7483cfb2285f323a6b1ea365314/docs/reports/after/dependency-check-report.json)
- W4 · [Rapports ZAP d’origine](https://github.com/Oussaouab/workshop4-Groupe10/tree/60adc9adaf7fa4a8fccfc95502110bc3c73f8ab3/reports/zap) · [Exécution Actions](https://github.com/Oussaouab/workshop4-Groupe10/actions/runs/47230370083)
- W5 · [Validation et comparaison](https://github.com/Oussaouab/workshop4-Groupe10/blob/a514e7d65ea1624cc193345bf7adeb61c169a010/reports/remediation-validation.md) · [Capture du seuil bloquant](https://github.com/Oussaouab/workshop4-Groupe10/blob/a514e7d65ea1624cc193345bf7adeb61c169a010/screenshots/05-security-gate.png)
- W6 · [Captures issues du laboratoire](https://github.com/Oussaouab/workshop4-Groupe10/tree/cf99a7907a21ef2a529addeb00c43d2f335f6f17/screenshots)
