---
titre: Exemple 12 — Montée de version du cluster AKS sans coupure de l'API
domaine: Kubernetes
tags: [kubernetes, exemple, aks, upgrade, pdb, surge, drain, maintenance]
derniere_revision: 2026-11-03
---

# Exemple 12 — Montée de version du cluster AKS sans coupure de l'API

## Contexte

Douzième exemple du [fil rouge](README.md). Le cluster `aks-boutique` (groupe de ressources
`rg-boutique`) tourne en Kubernetes **1.36** ; on le monte en **1.37**, une version mineure
plus loin, en mode manuel (pas de canal de montée automatique). Les règles générales
(versions supportées, décalage autorisé, canaux, fenêtres de maintenance) sont dans
[cycle-de-vie-cluster.md](../cycle-de-vie-cluster.md) ; ici, on les applique à la boutique.

L'objectif, avec ce qui a été mis en place dans les exemples précédents :

| Objet | Protection | Effet attendu pendant la montée |
|---|---|---|
| `catalogue-api` | 3 réplicas minimum (HPA), PDB `maxUnavailable: 1` ([exemple 6](06-hpa-pdb-priorityclass.md)) | **aucune coupure** : au plus un Pod évincé à la fois |
| `postgres-0` | un seul réplica, **pas de PDB** (choix de l'exemple 6) | coupure courte quand son nœud est drainé : on la place en heure creuse, après une sauvegarde |

## Notes

### 🗺️ Vue d'ensemble

![Montée de version AKS en quatre phases](../assets/exemple-montee-version-aks.svg)

### ① Préparer (la veille)

**Les versions proposées.** Un cluster sur une version supportée non-LTS monte d'une
version mineure à la fois :

```bash
az aks get-upgrades --resource-group rg-boutique --name aks-boutique --output table
```

**Les API retirées.** Lister les objets qui utilisent encore une version d'API dépréciée
dans la version cible, et corriger leurs manifestes (et le chart Helm de
[l'exemple 2](02-deployment-helm.md)) avant toute chose :

```bash
kubent        # kube-no-trouble : objets classés par version de Kubernetes, avec KIND, NAMESPACE, NAME, API_VERSION
```

AKS fait aussi sa propre vérification : il **bloque** une montée de version mineure du
plan de contrôle s'il a vu des appels à une API dépréciée dans la version cible au cours
des 12 dernières heures (`UpgradeBlockedOnDeprecatedAPIUsage`). Ce n'est pas une raison de
sauter `kubent` : un client qui n'a pas tourné dans ces 12 heures (la sauvegarde
hebdomadaire d'un outil, par exemple) passe inaperçu.

**Les budgets de perturbation.** Chaque PDB doit pouvoir autoriser au moins une éviction,
sinon le drain s'arrête :

```bash
kubectl get pdb -n boutique
# NAME            MIN AVAILABLE   MAX UNAVAILABLE   ALLOWED DISRUPTIONS   AGE
# catalogue-api   N/A             1                 1                     42d
```

**Le quota.** Les nœuds en surplus (*surge*) consomment du quota de l'abonnement : vérifier
qu'il reste de la marge, sinon la montée peut échouer.

**La sauvegarde.** Une sauvegarde fraîche de la base, lancée à la main depuis le CronJob de
[l'exemple 8](08-cronjob-backup-postgres.md), et la procédure de restauration relue :

```bash
kubectl create job postgres-backup-avant-1-37 --from=cronjob/postgres-backup -n boutique
kubectl wait --for=condition=Complete job/postgres-backup-avant-1-37 -n boutique --timeout=30m
```

### ② Monter le plan de contrôle seul

Le plan de contrôle d'abord, toujours : la version d'un pool de nœuds ne peut jamais
dépasser celle du plan de contrôle. Le monter **seul** permet de vérifier la compatibilité
des API avant de toucher aux Pods.

```bash
az aks upgrade --resource-group rg-boutique --name aks-boutique \
  --kubernetes-version <1.37.x proposée par get-upgrades> --control-plane-only

# Le plan de contrôle est en 1.37, les pools n'ont pas bougé
az aks show --resource-group rg-boutique --name aks-boutique --output table
az aks nodepool list --resource-group rg-boutique --cluster-name aks-boutique \
  --query "[].{Name:name,Version:orchestratorVersion}" --output table
```

Les nœuds restent en 1.36 : c'est permis, le plan de contrôle peut avoir jusqu'à trois
versions mineures d'avance sur les pools. Les workloads ne sont pas touchés. On peut
alors vérifier que les manifestes passent contre la nouvelle API, sans rien changer :

```bash
helm upgrade --install catalogue-api ./catalogue-api -n boutique -f values-prod.yaml --dry-run=server
kubectl apply --dry-run=server -f <dossier>/   # les manifestes hors chart (PDB, NetworkPolicy...)
```

> [!NOTE]
> Un cluster avec un **canal de montée automatique** ne permet pas `--control-plane-only` :
> plan de contrôle et pools y sont toujours montés ensemble.

### ③ Monter le pool de nœuds

Régler d'abord la façon dont AKS remplace les nœuds (le `max-surge` reste enregistré sur le
pool pour les montées suivantes) :

```bash
az aks nodepool update --resource-group rg-boutique --cluster-name aks-boutique \
  --name <pool> \
  --max-surge 33% \
  --drain-timeout 30 \
  --node-soak-duration 5
```

| Réglage | Valeur | Pourquoi |
|---|---|---|
| `--max-surge 33%` | un nœud en plus pour un pool de 3 (arrondi au supérieur) | valeur conseillée en production ; le surplus garde la capacité pendant qu'un nœud est vidé |
| `--drain-timeout 30` | 30 minutes (le défaut) | temps laissé à l'éviction ; au-delà, la montée **s'arrête** et reprend à la prochaine opération |
| `--node-soak-duration 5` | 5 minutes entre deux nœuds | le temps de regarder les alertes ([exemple 9](09-observabilite-prometheus.md)) avant le nœud suivant |

Puis **une seule** commande pour tout le pool : AKS ajoute le nœud en surplus, cordonne et
draine les anciens nœuds, les réimage en 1.37, enchaîne, puis retire le surplus. Pas de
`kubectl drain` à la main, ni une commande par nœud.

```bash
az aks nodepool upgrade --resource-group rg-boutique --cluster-name aks-boutique \
  --name <pool> --kubernetes-version <1.37.x>

# Suivre la progression
kubectl get events --field-selector reason=Drain,reason=Surge,reason=Upgrade
kubectl get nodes -w
kubectl get pods -n boutique -o wide -w
```

Ce qui se passe pour la boutique :

| Moment | `catalogue-api` | `postgres-0` |
|---|---|---|
| un nœud est drainé | le PDB laisse partir **un** Pod ; le ReplicaSet en recrée un ailleurs, les deux autres servent le trafic | s'il est sur ce nœud : arrêté (`terminationGracePeriodSeconds: 60`), puis recréé sur un autre nœud |
| redémarrage de la base | les requêtes qui touchent la base échouent le temps du redémarrage (coupure acceptée dans l'exemple 6) | le disque est détaché puis rattaché au nouveau nœud (disque ZRS : n'importe quelle zone ; disque LRS : sa zone seulement) |
| fin du pool | 3 Pods Ready, répartis sur des nœuds en 1.37 | Ready, mêmes données |

> [!WARNING]
> **Zones de disponibilité.** Le nœud en surplus est créé dans une zone qu'on ne choisit
> pas. Sur un cluster en zones, `managed-csi-premium` crée depuis 1.29 un disque **ZRS**,
> que `postgres-0` peut retrouver depuis n'importe quelle zone ([exemple 4](04-statefulset-postgres.md)).
> Avec une classe **LRS** personnalisée, le disque est lié à sa zone : si les nœuds en
> surplus sont dans une autre zone, la coupure peut s'allonger. Avec un
> pool réparti sur trois zones, AKS conseille un surplus **multiple de trois** pour garder
> l'équilibre, et un PDB pour les workloads concernés.

### ④ Vérifier

```bash
kubectl get nodes                       # colonne VERSION : v1.37.x partout
az aks nodepool show --resource-group rg-boutique --cluster-name aks-boutique --name <pool> \
  --query '{etat:provisioningState,version:currentOrchestratorVersion,image:nodeImageVersion}'
kubectl get pods -n boutique            # tout Running et Ready
kubectl version                         # kubectl à une version mineure au plus du serveur
```

Puis les alertes de l'exemple 9 : aucune ne doit être restée active, en particulier sur
les réplicas disponibles et sur la dernière sauvegarde réussie.

### 🔙 Si ça se passe mal

| Situation | Que faire |
|---|---|
| plan de contrôle bloqué sur une API dépréciée | corriger les manifestes et les clients signalés, puis relancer ; sinon rester en 1.36 tant qu'elle est supportée |
| drain arrêté au bout du délai | trouver le Pod qui ne part pas (PDB à 0 éviction autorisée, Pod sans contrôleur…), corriger, relancer l'opération qui reprend la montée |
| régression sur les nœuds en 1.37 | **retour arrière du pool** vers sa version précédente, possible pendant 7 jours |

```bash
az aks nodepool get-rollback-versions --resource-group rg-boutique --cluster-name aks-boutique --name <pool>
az aks nodepool rollback --resource-group rg-boutique --cluster-name aks-boutique --name <pool>
```

Le retour arrière (Azure CLI 2.88.0 ou plus récent) remplace à nouveau les nœuds (mêmes
contraintes de PDB et de capacité), ne revient que d'**une** version, exige de couper le
canal de montée automatique, et ne doit être que temporaire : la version précédente perd
les correctifs de sécurité de la nouvelle.

### ⚠️ Points de vigilance

> [!WARNING]
> - **Une montée par an au minimum** : une version mineure n'est supportée qu'un temps ;
>   un cluster laissé trop longtemps est monté par AKS lui-même (montée imposée par la
>   plateforme), qui ignore alors la fenêtre de maintenance et la vérification des API
>   dépréciées.
> - **Un PDB trop strict bloque tout** : avec un PDB à `maxUnavailable: 0`, AKS refuse
>   même de lancer la montée (`UnsatisfiablePDB`, contrôle fait avant de commencer) ; un PDB
>   qui bloque autrement (`minAvailable` égal au nombre de réplicas) arrête la montée au
>   bout du délai de drain. C'est pour cela que `postgres` n'a pas de PDB dans l'exemple 6.
> - **Ne pas drainer à la main avant la montée**, ni lancer une commande par nœud : la doc
>   AKS le déconseille, l'opération gère elle-même cordon, drain et réimage.
> - **Pools non critiques d'abord** : avec plusieurs pools, monter d'abord celui qui porte
>   le moins de risques (ou un cluster de recette) pour valider la version.

## Références

- [AKS : monter le plan de contrôle](https://learn.microsoft.com/azure/aks/upgrade-aks-control-plane)
- [AKS : montée progressive des pools de nœuds](https://learn.microsoft.com/azure/aks/upgrade-aks-node-pools-rolling)
- [AKS : options de montée de version](https://learn.microsoft.com/azure/aks/upgrade-options)
- [AKS : arrêt automatique sur les API dépréciées](https://learn.microsoft.com/azure/aks/stop-cluster-upgrade-api-breaking-changes)
- [AKS : retour arrière d'un pool de nœuds](https://learn.microsoft.com/azure/aks/roll-back-node-pool-version)
- [AKS : montées de version et workloads stateful](https://learn.microsoft.com/azure/aks/stateful-workload-upgrades)
- [kube-no-trouble (kubent)](https://github.com/doitintl/kube-no-trouble)
- [kubectl create job](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_create/kubectl_create_job/)
