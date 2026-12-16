# Démonstration · 17 décembre 2026

**Durée cible de quatre minutes.** Utiliser les exécutions et captures existantes.

| Temps | Écran | Commentaire |
|---|---|---|
| 0:00–0:45 | [Graphe du run validé](https://github.com/Oussaouab/devsecops-final-Groupe10/actions/runs/49892741450) | Montrer la chaîne à six jobs. Vulnado est compilée une fois. Trivy et ZAP utilisent la même image. |
| 0:45–1:45 | [Verdict et artefacts](preuves/run-final.md) | Ouvrir Surefire, le rapport Trivy et le Baseline ZAP. Indiquer que les deux Baseline ont terminé et publié leurs rapports malgré les 14 constats bloquants de Trivy. Montrer pourquoi SonarQube est classé `INCOMPLETE`. |
| 1:45–3:00 | [Avant/après des Workshops](preuves/README.md) | W2 · SonarQube 34 → 0 et Semgrep 17 → 0 sur le périmètre historique. W3 · trois CVE → zéro sur le projet Maven W3. W5 · 127 → 11 HIGH/CRITICAL après remédiation historique. Le run final compte 14 occurrences bloquantes avec sa propre version d’image et ses données de scan. |
| 3:00–4:00 | [Preuves Wazuh](wazuh/README.md) | Montrer l’agent Ubuntu et les alertes SSH/sudo du laboratoire. La collecte des journaux Vulnado est hors du périmètre de cette livraison. |

Présenter le verdict rouge comme le résultat attendu d’une politique qui bloque sur les constats vérifiés et les contrôles incomplets. Les rapports et les captures s’ouvrent avec un compte ayant accès aux dépôts privés.
