---
titre: Cycle de vie du cluster (versions, décalage autorisé, montées de version, etcd, AKS)
domaine: Kubernetes
tags: [kubernetes, versions, upgrade, version-skew, kubeadm, etcd, aks, maintenance]
derniere_revision: 2026-11-03
---

# Cycle de vie du cluster

## Contexte

Un cluster Kubernetes n'est jamais « fini » : seules les trois dernières versions mineures
sont maintenues, chacune n'est corrigée que pendant **un an environ**, et les API
dépréciées finissent par disparaître. Monter de version est donc une **opération
courante**, à préparer comme telle.

Cette note couvre les règles du projet Kubernetes (versions maintenues, décalage autorisé
entre composants, ordre de montée de version), la façon de faire sur un cluster `kubeadm`
(dont la sauvegarde d'etcd) et ce que gère AKS à notre place. La maintenance d'un nœud
(`cordon`, `drain`, `uncordon`) est détaillée dans
[operations-troubleshooting.md](operations-troubleshooting.md) ; une montée complète de la
boutique sur AKS, dans [l'exemple 12](exemples/12-montee-version-aks.md).

## Notes

### 🗓️ Versions et fenêtre de support

Une version s'écrit `x.y.z` : **x** majeure, **y** mineure, **z** correctif (*patch*).

| Règle (projet Kubernetes) | Conséquence |
|---|---|
| seules les **trois dernières versions mineures** ont une branche maintenue | en 1.37, ce sont 1.37, 1.36 et 1.35 |
| chaque mineure reçoit des correctifs **environ un an** | un cluster qui ne bouge pas est hors support en un an |
| avant de monter, se mettre sur le **dernier patch** de sa mineure, puis viser le dernier patch de la cible | on profite d'un maximum de corrections pendant l'opération |

### ↔️ Décalage de versions autorisé

Les composants n'ont pas besoin d'être tous à la même version, ce qui permet de monter un
cluster **sans l'arrêter**. Tout se mesure par rapport à `kube-apiserver` :

![Décalage de versions entre composants et ordre de montée de version](assets/decalage-versions.svg)

| Composant | Par rapport à `kube-apiserver` (N) |
|---|---|
| autres `kube-apiserver` (cluster HA) | la plus récente et la plus ancienne à **une mineure** d'écart au plus |
| `kube-controller-manager`, `kube-scheduler`, `cloud-controller-manager` | jamais plus récents ; même mineure attendue, **N-1** toléré pendant la montée |
| `kubelet`, `kube-proxy` | jamais plus récents ; jusqu'à **trois mineures de retard** (N-3) |
| `kubectl` | **une mineure** d'écart, dans un sens ou dans l'autre (N-1 à N+1) |

> [!WARNING]
> Des `kubelet` laissés **en permanence** trois mineures en retard bloquent la suite : ils
> doivent être montés **avant** de pouvoir monter à nouveau le plan de contrôle, sinon ils
> sortiraient de la fenêtre N-3.

### 🔼 Ordre de montée de version

Une **mineure à la fois** : `kube-apiserver` ne saute jamais de version mineure, même sur un
cluster à un seul plan de contrôle.

| Étape | Prérequis | Action |
|---|---|---|
| ① `kube-apiserver` | toutes les instances, les contrôleurs et le scheduler en N-1 ; les **webhooks d'admission** savent traiter les nouvelles versions d'API | monter chaque instance en N |
| ② contrôleurs et scheduler | **toutes** les instances de l'apiserver en N | les monter en N, dans n'importe quel ordre |
| ③ `kubelet` et `kube-proxy` | l'apiserver en N | facultatif tant qu'ils restent dans la fenêtre N-3 ; **drainer** le nœud avant une montée de mineure du `kubelet` |
| ④ outils et manifestes | — | `kubectl` dans sa fenêtre ; manifestes et charts migrés vers les API encore servies |

> [!IMPORTANT]
> Une montée de mineure du `kubelet` **en place** n'est pas supportée : on vide le nœud
> (`kubectl drain`, qui respecte les PodDisruptionBudget de
> [l'exemple 6](exemples/06-hpa-pdb-priorityclass.md)) avant de le mettre à jour.

**Les API retirées** sont le piège classique : une version d'API dépréciée finit par ne
plus être servie, et les manifestes qui l'emploient sont refusés. Exemples passés :
`batch/v1beta1` des CronJob n'est plus servie depuis 1.25 (remplacée par `batch/v1`),
`autoscaling/v2beta2` de l'HPA depuis 1.26 (remplacée par `autoscaling/v2`). Le guide de
migration des API dépréciées liste, version par version, ce qui disparaît et par quoi le
remplacer ; [l'exemple 3](exemples/03-apiversion-par-kind.md) donne les versions actuelles
par kind.

### 🧰 Avec kubeadm

Sur un cluster installé avec `kubeadm`, la montée suit l'ordre ci-dessus ; sauter une
version mineure n'est pas supporté.

```bash
# Premier nœud du plan de contrôle (après avoir mis à jour le paquet kubeadm)
sudo kubeadm upgrade plan                # vérifie et propose les versions cibles
sudo kubeadm upgrade apply v1.37.x       # monte les composants du plan de contrôle

# Autres nœuds du plan de contrôle
sudo kubeadm upgrade node

# Chaque nœud, un par un
kubectl drain <nœud> --ignore-daemonsets # vider le nœud (DaemonSets laissés en place)
# ... mise à jour des paquets kubelet et kubectl, redémarrage du kubelet ...
kubectl uncordon <nœud>                  # le rendre à nouveau planifiable
```

`kubeadm upgrade` ne touche pas aux workloads, seulement aux composants internes de
Kubernetes. Pendant l'opération, il sauvegarde dans `/etc/kubernetes/tmp` les données etcd
locales et les manifestes des Pods statiques (dossiers `kubeadm-backup-etcd-…` et
`kubeadm-backup-manifests-…`), à nettoyer à la main ensuite. Après un échec,
`sudo kubeadm upgrade apply --force` (sans changer de version) remet le nœud dans un état
cohérent.

### 💾 Sauvegarder etcd

Tout l'état du cluster est dans **etcd** : avant une montée de version d'un cluster
auto-géré, on en prend un **instantané**.

| Outil | Rôle |
|---|---|
| `etcdctl` | client réseau d'etcd : prendre un instantané d'un membre en marche, gérer les membres |
| `etcdutl` | utilitaire qui travaille **directement sur les fichiers** : vérifier et restaurer un instantané |

```bash
# Instantané d'un membre en marche
ETCDCTL_API=3 etcdctl --endpoints $ENDPOINT snapshot save snapshot.db

# Vérification (etcdctl snapshot status est déprécié depuis etcd 3.5)
etcdutl --write-out=table snapshot status snapshot.db

# Restauration dans un nouveau répertoire de données
etcdutl --data-dir <répertoire> snapshot restore snapshot.db
```

> [!NOTE]
> Sur **AKS**, etcd fait partie du plan de contrôle géré par Azure : on n'y a pas accès et
> on ne le sauvegarde pas soi-même. Ce qu'on protège, ce sont les **manifestes** (dépôt Git et
> [pipeline de déploiement](../Git%20%26%20CI-CD/pipeline-github-actions-aks.md)) et les **données** des
> volumes persistants ([exemple 8](exemples/08-cronjob-backup-postgres.md)).

### ☁️ Sur AKS

**Versions supportées.** AKS supporte **trois mineures GA** : la dernière (N), N-1 et N-2.
La mineure suivante (**N-3**) n'a plus qu'un *support plateforme* : Microsoft ne traite plus
que les problèmes liés à Azure, pendant un délai de grâce de **60 jours**, après quoi AKS
monte lui-même le cluster, **une mineure à la fois**, jusqu'à une version supportée. Le
**support long terme** (LTS) porte la durée totale à environ **24 mois**, mais exige le
**niveau Premium**.

**Sauter des versions.** Un cluster sur une version supportée non-LTS monte **une mineure à
la fois** (1.33 → 1.34 → 1.35, jamais 1.33 → 1.35). Un cluster LTS peut aller directement
vers une LTS plus récente, si le décalage de versions et les vérifications le permettent.

```bash
az aks get-upgrades --resource-group <rg> --name <cluster>   # versions cibles proposées
```

**Deux canaux de mise à jour automatique**, indépendants :

| Canal Kubernetes (`--auto-upgrade-channel`) | Effet |
|---|---|
| `none` | aucune montée automatique (**défaut**) |
| `patch` | dernier patch de la mineure actuelle |
| `stable` | dernier patch de la mineure **N-1** |
| `rapid` | dernier patch de la dernière mineure |
| `node-image` | ancien canal (*legacy*), à ne plus utiliser : remplacé par le canal d'OS ci-dessous |

| Canal d'OS des nœuds (`--node-os-upgrade-channel`) | Effet |
|---|---|
| `None` | rien : les mises à jour de l'OS sont à la charge de l'utilisateur |
| `Unmanaged` | mécanismes de l'OS lui-même (mises à jour automatiques d'Ubuntu, Azure Linux) |
| `SecurityPatch` | correctifs de sécurité testés et appliqués par AKS |
| `NodeImage` | nouvelle image de nœud (sécurité **et** corrections de bugs) chaque semaine ; **défaut** des nouveaux clusters Standard |

Avec la montée automatique activée, le plan de contrôle et les pools sont montés
**ensemble** : `az aks upgrade --control-plane-only` n'est plus possible. AKS Automatic
préconfigure `stable` et `NodeImage`.

**Fenêtres de maintenance** (`az aks maintenanceconfiguration`) :

| Configuration | Ce qu'elle encadre |
|---|---|
| `aksManagedAutoUpgradeSchedule` | les montées de version du canal Kubernetes |
| `aksManagedNodeOSUpgradeSchedule` | les mises à jour du canal d'OS des nœuds |
| `default` | les publications hebdomadaires d'AKS (composants du plan de contrôle, modules) |

Avec la montée automatique, prévoir une fenêtre d'**au moins quatre heures**.

**Comment AKS monte un pool de nœuds** : il ajoute des nœuds **temporaires** (*surge*),
puis **cordonne et draine** les nœuds un par un (ou par lots), les réimage dans la nouvelle
version, et retire les nœuds temporaires à la fin.

| Réglage | Rôle |
|---|---|
| `maxSurge` | nombre de nœuds temporaires : plus il est grand, plus la montée est rapide et gourmande ; 33 % conseillé en production |
| délai de drainage | temps laissé à l'éviction des Pods d'un nœud ; 30 minutes par défaut |
| temps d'attente (*soak*) | pause entre deux nœuds, pour échelonner ; 0 par défaut |
| `--undrainable-node-behavior Cordon` | un nœud qu'un PDB empêche de vider est **mis de côté** (cordonné, laissé dans l'ancienne version) au lieu de faire échouer la montée |

> [!CAUTION]
> Un **PodDisruptionBudget trop strict** bloque le drainage, donc la montée de version.
> Avec `maxUnavailable: 0`, AKS refuse même de commencer (`UnsatisfiablePDB`, contrôle
> fait avant l'opération). Et lors d'une
> montée **imposée par la plateforme** (fin du délai de grâce), AKS tente un drainage
> normal puis **passe outre** les PDB.

### ⚠️ Points de vigilance

> [!WARNING]
> - **Préparer avant de monter** : patchs à jour, API migrées, webhooks prêts, sauvegardes.
>   Sur AKS, revenir à une version qui n'est plus supportée n'est pas supporté ; pour garder
>   une porte de sortie, la montée **bleu/vert** crée un nouveau pool dans la version cible
>   à côté de l'ancien, qui reste disponible jusqu'à sa suppression (mais double la
>   capacité, donc le quota, pendant l'opération).
> - **Webhooks d'admission** : un webhook qui ne comprend pas les nouvelles versions d'API
>   peut tout bloquer après la montée de l'apiserver
>   ([admission-politiques.md](admission-politiques.md)).
> - **Capacité** : les nœuds temporaires consomment du quota ; une montée échoue si Azure ne
>   peut pas les créer (quota, taille de VM indisponible dans la région). Baisser
>   `maxSurge` le cas échéant.
> - **Disques zonaux** : un volume sur un disque à redondance locale est lié à sa zone ; si
>   le nœud temporaire est dans une autre zone, le Pod qui l'utilise ne peut pas y
>   redémarrer. Pour garder les zones équilibrées, un `maxSurge` multiple de trois.

## Références

- [Kubernetes : versions publiées](https://kubernetes.io/releases/)
- [Version Skew Policy](https://kubernetes.io/releases/version-skew-policy/)
- [Upgrading kubeadm clusters](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade/)
- [Operating etcd clusters for Kubernetes](https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/)
- [Deprecated API Migration Guide](https://kubernetes.io/docs/reference/using-api/deprecation-guide/)
- [AKS : versions de Kubernetes supportées](https://learn.microsoft.com/azure/aks/supported-kubernetes-versions)
- [AKS : support long terme](https://learn.microsoft.com/azure/aks/long-term-support)
- [AKS : montée de version automatique du cluster](https://learn.microsoft.com/azure/aks/auto-upgrade-cluster)
- [AKS : mise à jour automatique de l'OS des nœuds](https://learn.microsoft.com/azure/aks/auto-upgrade-node-os-image)
- [AKS : maintenance planifiée](https://learn.microsoft.com/azure/aks/planned-maintenance)
- [AKS : déroulement d'une montée de version](https://learn.microsoft.com/azure/aks/upgrade-conceptual)
- [AKS : options de montée de version](https://learn.microsoft.com/azure/aks/upgrade-options)
