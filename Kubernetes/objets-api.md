---
titre: Objets et API (labels, annotations, propriétaires, finalizers, server-side apply)
domaine: Kubernetes
tags: [kubernetes, api, labels, selecteurs, annotations, ownerreferences, finalizers, server-side-apply]
derniere_revision: 2026-10-30
---

# Objets et API

## Contexte

Tout ce qu'on crée dans Kubernetes (Pod, Service, Deployment, CRD…) est un **objet** : un
enregistrement d'intention stocké par l'apiserver, que des contrôleurs s'efforcent de
rendre vrai ([architecture.md](architecture.md), boucle de réconciliation). Tous les objets
partagent la même structure et les mêmes mécanismes transverses : identité, labels et
sélecteurs, annotations, liens de propriété, finalizers, et suivi de qui a écrit quel champ.

Ces mécanismes expliquent beaucoup de comportements « mystérieux » : un Service qui ne
trouve aucun Pod, un namespace bloqué en `Terminating`, des Pods qui survivent à la
suppression de leur Deployment, un `kubectl apply` qui remet `replicas` à 1.

## Notes

### 🗺️ Vue d'ensemble

![Anatomie d'un objet ; ownerReferences contre sélecteurs](assets/objets-api.svg)

Ce que montre `kubectl get pod <nom> -o yaml` pour un Pod de l'API du fil rouge (champs
système conservés, le reste abrégé) :

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: catalogue-api-6d8f7c9b4d-2xkqp        # généré : <ReplicaSet>-<suffixe aléatoire>
  generateName: catalogue-api-6d8f7c9b4d-     # préfixe fourni par le ReplicaSet à la création
  namespace: boutique
  uid: 0b6c3f8e-6a1d-4c55-9a43-2f1e7d5c8b90   # unique dans tout le cluster, jamais réutilisé
  labels:                                     # sélectionnables : le Service et le ReplicaSet s'en servent
    app.kubernetes.io/name: catalogue-api
    app.kubernetes.io/component: api
    pod-template-hash: 6d8f7c9b4d             # ajouté par le Deployment, distingue les ReplicaSets
  annotations:                                # non sélectionnables : informations pour les outils et les humains
    kubectl.kubernetes.io/restartedAt: "2026-10-29T20:41:00Z"   # posé par kubectl rollout restart
  ownerReferences:                            # « mon propriétaire est… »
    - apiVersion: apps/v1
      kind: ReplicaSet
      name: catalogue-api-6d8f7c9b4d
      uid: 5e2a9d14-8c3b-4f6e-b1a7-93d0c2e4f815
      controller: true                        # c'est LE contrôleur qui gère ce Pod
      blockOwnerDeletion: true                # bloque la suppression « foreground » du propriétaire
spec:                                         # l'état désiré
  containers:
    - name: api
      image: registry.example.com/catalogue-api:2.4.1
status:                                       # l'état observé, écrit par le kubelet
  phase: Running
```

### 🧾 spec, status et validation

| Champ | Écrit par | Contient |
|---|---|---|
| `apiVersion`, `kind` | vous | le type et le schéma ([exemple 3](exemples/03-apiversion-par-kind.md)) |
| `metadata` | vous et le système | identité, labels, annotations, relations |
| `spec` | vous | l'**état désiré** |
| `status` | les contrôleurs | l'**état observé** ; ne jamais l'écrire dans un manifeste |

`metadata.generation` augmente à chaque modification de `spec` ; beaucoup de contrôleurs
recopient dans `status.observedGeneration` la génération qu'ils ont **traitée**. Tant que les
deux diffèrent, le `status` décrit encore l'ancienne version de l'objet : à vérifier avant de
conclure qu'une modification « n'a rien changé ».

L'apiserver valide les champs côté serveur : avec `kubectl` (option `--validate=true` par
défaut, soit `strict`), un champ inconnu ou dupliqué est une **erreur**, pas un champ
ignoré en silence. `--validate=warn` le transforme en simple avertissement.

### 🪪 Noms et UID

| | Unicité | Remarque |
|---|---|---|
| `name` | par type de ressource et par namespace, **toutes versions d'API confondues** | un Pod et un Deployment peuvent porter le même nom |
| `uid` | dans tout le cluster | un objet supprimé puis recréé sous le même nom a un **nouvel** UID |
| `generateName` | préfixe ; l'apiserver ajoute un suffixe aléatoire | utilisé par les ReplicaSets, Jobs, `kubectl create job` |

### 🏷️ Labels et sélecteurs

Des paires clé/valeur **sélectionnables**, le mécanisme de regroupement de Kubernetes.

| Élément | Règle |
|---|---|
| Clé | `[préfixe/]nom` ; nom ≤ 63 caractères, alphanumérique au début et à la fin, `-`, `_`, `.` au milieu |
| Préfixe | optionnel, sous-domaine DNS ≤ 253 caractères ; `kubernetes.io/` et `k8s.io/` sont réservés au cœur de Kubernetes ; obligatoire pour les outils qui étiquettent les objets des utilisateurs |
| Valeur | ≤ 63 caractères, peut être vide, mêmes caractères que le nom |

Deux familles de sélecteurs :

| Type | Opérateurs | Où |
|---|---|---|
| **égalité** | `=`, `==`, `!=` | partout, y compris `spec.selector` des **Services** (seul type accepté) |
| **ensemble** | `in`, `notin`, existence (`clé`, `!clé`) | `kubectl -l`, `matchExpressions` des Deployment, ReplicaSet, Job, DaemonSet, NetworkPolicy… |

```bash
kubectl get pods -n boutique -l 'app.kubernetes.io/name=catalogue-api'
kubectl get pods -n boutique -l 'app.kubernetes.io/version in (2.4.1, 2.5.0)'   # OU sur les valeurs
kubectl get pods -n boutique -l 'app.kubernetes.io/component,!canary'          # la clé existe, l'autre non
kubectl label pod <pod> -n boutique incident=1234                               # ajouter un label à chaud
```

Plusieurs conditions séparées par des virgules, ou `matchLabels` + `matchExpressions`, se
combinent en **ET** ; il n'existe pas de OU entre clés différentes. `!=` et `notin`
retiennent aussi les objets qui **n'ont pas** la clé.

> [!TIP]
> Les **labels recommandés** `app.kubernetes.io/name`, `instance`, `version`, `component`,
> `part-of`, `managed-by` sont reconnus par les outils (tableaux de bord, Helm, Argo CD).
> Le fil rouge les utilise partout ([exemple 1](exemples/01-deployment-annote.md)).

### 📝 Annotations

Des paires clé/valeur **non sélectionnables**, pour les informations destinées aux outils et
aux humains : causes de changement (`kubernetes.io/change-cause`), somme de contrôle de
configuration (le `checksum/config` d'un chart Helm), réglages d'un contrôleur
(`cert-manager.io/cluster-issuer` de [l'exemple 5](exemples/05-exposition-networkpolicy.md)),
liens vers un dépôt, un ticket, une procédure.

| | Labels | Annotations |
|---|---|---|
| Sélectionnables | oui | non |
| Valeurs | courtes, caractères limités | **chaînes** de n'importe quelle taille et forme (JSON, URL…) |
| Taille | 63 caractères par valeur | **256 Kio** pour l'ensemble des annotations d'un objet |
| Usage | regrouper, cibler | décrire, configurer un outil |

### 🔗 Propriétaires et ramasse-miettes

Un objet **dépendant** porte dans `metadata.ownerReferences` le nom et l'UID de son
**propriétaire**. Les contrôleurs les posent eux-mêmes : Deployment → ReplicaSet → Pods,
CronJob → Job → Pods, DaemonSet → Pods, Service → EndpointSlices.

Règles :
- une référence vise un propriétaire du **même namespace**, ou un objet cluster ; les
  références entre namespaces sont interdites ;
- labels et propriétaires sont deux liens distincts : le Job retrouve ses Pods par labels
  pour les **suivre**, mais c'est l'`ownerReference` qui décide de leur **suppression**.

À la suppression d'un propriétaire, le **ramasse-miettes** (*garbage collector*) applique
une politique de cascade :

| Politique | `kubectl delete … --cascade=` | Effet |
|---|---|---|
| arrière-plan (défaut) | `background` | le propriétaire disparaît tout de suite, les dépendants sont supprimés ensuite |
| premier plan | `foreground` | le propriétaire reste visible (finalizer `foregroundDeletion`) jusqu'à la suppression des dépendants à `blockOwnerDeletion: true` |
| orphelins | `orphan` | les dépendants sont **conservés** et deviennent orphelins |

```bash
# Remplacer un Deployment sans couper le service : les ReplicaSets et Pods restent en place
kubectl delete deployment catalogue-api -n boutique --cascade=orphan
kubectl apply -f catalogue-api-deployment.yaml   # le nouveau Deployment adopte les ReplicaSets dont le selector correspond
```

### 🔒 Finalizers

Une liste de clés dans `metadata.finalizers` qui **retarde** la suppression d'un objet jusqu'à
ce qu'un contrôleur ait fait son ménage. À la demande de suppression, l'apiserver :

1. pose `metadata.deletionTimestamp` et répond `202 Accepted` ;
2. **garde** l'objet (il apparaît en `Terminating`) tant que `finalizers` n'est pas vide ;
3. le supprime dès que le dernier contrôleur concerné a retiré sa clé.

| Finalizer | Posé sur | Retient l'objet tant que… |
|---|---|---|
| `kubernetes.io/pv-protection` | PersistentVolume | il est lié |
| `kubernetes.io/pvc-protection` | PersistentVolumeClaim | un Pod l'utilise ([exemple 4](exemples/04-statefulset-postgres.md)) |
| `foregroundDeletion` | tout propriétaire | ses dépendants bloquants existent (cascade premier plan) |
| `spec.finalizers` du Namespace | Namespace | les composants concernés n'ont pas purgé son contenu ; un finalizer qui n'existe pas le bloque en `Terminating` |
| `<domaine>/<nom>` | objets d'un Operator | l'Operator a nettoyé les ressources externes (base, DNS, disque) |

Une fois la suppression demandée, on peut **retirer** des finalizers mais plus en
**ajouter**, et l'objet ne peut plus être « ressuscité ». Les finalizers personnalisés
doivent avoir un nom qualifié (`example.com/nettoyage`) : l'apiserver refuse les autres.

> [!CAUTION]
> **Retirer un finalizer à la main** (`kubectl patch … -p '{"metadata":{"finalizers":null}}'`)
> débloque la suppression, mais saute le nettoyage qu'il protégeait : disque cloud ou
> enregistrement DNS laissé à l'abandon, volume supprimé alors qu'un Pod l'utilise. Ne le
> faire qu'après avoir compris **quel** contrôleur devait agir et pourquoi il ne l'a pas
> fait (souvent : Operator désinstallé avant ses objets, ou webhook injoignable).

### ✍️ Appliquer un manifeste : client-side et server-side apply

| | `kubectl apply` (client-side) | `kubectl apply --server-side` |
|---|---|---|
| Calcul des changements | par kubectl, avec l'annotation `kubectl.kubernetes.io/last-applied-configuration` | par l'apiserver |
| Mémoire | le dernier fichier appliqué | **qui gère quel champ** (`metadata.managedFields`) |
| Plusieurs acteurs sur un objet | s'écrasent sans prévenir | **conflit** si l'on change un champ géré par un autre |
| Champ retiré du fichier | supprimé de l'objet | supprimé seulement si aucun autre gestionnaire ne le gère |

Chaque écrivain est un **gestionnaire de champs** (*field manager*) : `kubectl` par défaut
pour `kubectl apply --server-side`, les contrôleurs, ou le nom choisi par un outil
(`--field-manager=<nom>`). Face à un conflit, trois choix :

| Choix | Comment | Résultat |
|---|---|---|
| imposer sa valeur | `--force-conflicts` | on devient seul gestionnaire du champ |
| renoncer au champ | le retirer de son manifeste | la valeur actuelle reste, on n'en est plus gestionnaire |
| partager | mettre la même valeur que l'objet | gestion partagée |

> [!TIP]
> Le piège de `replicas` et de l'HPA ([exemple 6](exemples/06-hpa-pdb-priorityclass.md))
> vient de là : l'HPA et le fichier se disputent le même champ. En server-side apply, la
> solution propre consiste à **transférer** la gestion du champ à l'HPA avant de le retirer
> du fichier. `kubectl get … -o yaml --show-managed-fields` montre qui gère quoi.

### ⚠️ Points de vigilance

> [!WARNING]
> - **Selector immuable, labels changeants** : le `selector` d'un Deployment, d'un
>   StatefulSet ou d'un Job ne change plus après création. N'y mettre que des labels
>   stables (`name`, `component`), jamais la version.
> - **Deux selectors qui se chevauchent** : deux ReplicaSets (ou Deployments) dont les
>   selectors visent les mêmes Pods dans un namespace se disputent ces Pods.
> - **Retirer un label d'un Pod** le fait sortir de son ReplicaSet et du Service : le
>   ReplicaSet en recrée un autre, et l'ancien reste en vie, isolé. C'est une technique de
>   débogage (garder un Pod malade pour l'examiner), mais aussi un piège.
> - **Namespace bloqué en `Terminating`** : un finalizer (du namespace ou d'un objet qu'il
>   contient) attend un contrôleur qui n'agit pas. Chercher les objets restants et leurs
>   `finalizers` avant toute intervention manuelle (encadré ci-dessus).
> - **Annotations volumineuses** : la limite de 256 Kio concerne **toutes** les annotations
>   de l'objet, et l'annotation `last-applied-configuration` contient une copie complète du
>   manifeste appliqué. `kubectl apply` la pose, et `kubectl apply --server-side` la tient
>   aussi à jour (pour permettre de revenir au client-side). Un très gros ConfigMap appliqué
>   avec kubectl peut donc dépasser la limite à cause de cette seule copie.

## Références

- [Objects In Kubernetes](https://kubernetes.io/docs/concepts/overview/working-with-objects/)
- [Object Names and IDs](https://kubernetes.io/docs/concepts/overview/working-with-objects/names/)
- [Labels and Selectors](https://kubernetes.io/docs/concepts/overview/working-with-objects/labels/)
- [Annotations](https://kubernetes.io/docs/concepts/overview/working-with-objects/annotations/)
- [Recommended Labels](https://kubernetes.io/docs/concepts/overview/working-with-objects/common-labels/)
- [Owners and Dependents](https://kubernetes.io/docs/concepts/overview/working-with-objects/owners-dependents/)
- [Garbage Collection](https://kubernetes.io/docs/concepts/architecture/garbage-collection/)
- [Finalizers](https://kubernetes.io/docs/concepts/overview/working-with-objects/finalizers/)
- [Server-Side Apply](https://kubernetes.io/docs/reference/using-api/server-side-apply/)
- [API Conventions (spec, status, observedGeneration)](https://github.com/kubernetes/community/blob/master/contributors/devel/sig-architecture/api-conventions.md)
