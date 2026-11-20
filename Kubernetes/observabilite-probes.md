---
titre: Observabilité : probes et logs
domaine: Kubernetes
tags: [kubernetes, probes, liveness, readiness, logs, observabilite]
derniere_revision: 2026-11-20
---

# Observabilité : probes et logs

## Contexte

Kubernetes ne sait pas "deviner" si une application est en bonne santé — il faut le lui dire
explicitement via des probes. Mal configurées, elles causent plus d'incidents qu'elles n'en
évitent (redémarrages en boucle, trafic coupé inutilement).

## Notes

### 💓 Les trois probes

![Arbre de décision des probes](assets/probes-flow.svg)

- **startupProbe** : vérifie que l'appli a fini de démarrer avant que liveness/readiness ne
  prennent le relais. Essentiel pour les applis à démarrage lent (JVM, gros cache à charger)
  — évite qu'un liveness trop impatient tue le pod pendant qu'il démarre encore.
- **livenessProbe** : "l'appli est-elle vivante ?" Un échec entraîne un **redémarrage** du
  conteneur. À utiliser uniquement pour détecter un état bloqué irrécupérable (deadlock),
  pas pour des dépendances externes temporairement indisponibles (sinon boucle de redémarrage
  inutile — le problème n'est pas dans le conteneur).
- **readinessProbe** : "l'appli peut-elle recevoir du trafic maintenant ?" Un échec retire le
  pod du trafic : son IP est retirée des EndpointSlices des Services qui le sélectionnent
  (pas de redémarrage — voir [services-reseau.md](services-reseau.md)). À utiliser pour les dépendances externes (DB, cache)
  et la charge temporaire.

### 🔍 Types de vérification

| Type | Condition de succès |
|---|---|
| `httpGet` | requête HTTP, code de réponse 200-399 |
| `tcpSocket` | simple ouverture de connexion TCP |
| `exec` | exécution d'une commande dans le conteneur, exit code 0 |
| `grpc` | health check natif gRPC (protocole standard `grpc.health.v1`) |

Paramètres communs : `initialDelaySeconds`, `periodSeconds`, `timeoutSeconds`,
`failureThreshold`, `successThreshold`.

### 📜 Logs

- Les logs d'un conteneur = ce qui est écrit sur **stdout/stderr**, récupérés via
  `kubectl logs` (le kubelet lit les fichiers du nœud).
- `kubectl logs --previous` : logs du conteneur précédent, indispensable pour diagnostiquer
  un crash (CrashLoopBackOff).
- Le kubelet fait tourner ces fichiers (10 Mi × 5 par défaut) et Kubernetes ne stocke pas
  les logs au-delà du nœud : collecte en DaemonSet, événements, métriques et traces dans
  [observabilite-cluster.md](observabilite-cluster.md).

> [!WARNING]
> - Une `livenessProbe` qui dépend d'une ressource externe (DB down) peut provoquer un
>   redémarrage en cascade de tous les pods sans résoudre le problème réel.
> - `initialDelaySeconds` trop court sur liveness = redémarrages intempestifs au démarrage
>   → préférer un `startupProbe` dédié plutôt que d'allonger le délai de liveness.
> - Sans `readinessProbe`, un conteneur est considéré prêt dès qu'il a démarré → le pod peut
>   recevoir du trafic avant que l'application soit réellement prête.

## Références

- [Configure Liveness, Readiness and Startup Probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)
- [Logging Architecture](https://kubernetes.io/docs/concepts/cluster-administration/logging/)
