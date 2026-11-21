---
titre: Le fil rouge catalogue-api porté sur OpenShift
domaine: OpenShift
tags: [openshift, exemple, catalogue-api, postgresql, route, scc, networkpolicy, portage]
derniere_revision: 2026-11-21
---

# Le fil rouge `catalogue-api` sur OpenShift

## Contexte

Les [exemples Kubernetes](../Kubernetes/exemples/README.md) déploient `catalogue-api` et
PostgreSQL dans le namespace `boutique` d'AKS. Cette note porte les mêmes objets (exemples
1 à 5) sur un cluster **OpenShift 4.22**, en ne changeant que le nécessaire. Les raisons
de chaque changement sont dans [differences-kubernetes.md](differences-kubernetes.md) et
[scc.md](scc.md).

## Notes

### 🗺️ Vue d'ensemble

![Le fil rouge sur OpenShift](assets/catalogue-api-openshift.svg)

| # | Objet | Sur AKS | Sur OpenShift | Pourquoi |
|---|---|---|---|---|
| ① | exposition | Ingress (ou Gateway) | **Route** `edge` (un Ingress marcherait aussi) | objet natif d'OpenShift |
| ② | Deployment `catalogue-api` | `runAsUser: 10001`, `runAsGroup: 10001` | ces deux champs **retirés** | `restricted-v2` impose un UID de la plage du projet |
| ③ | StatefulSet `postgres` | image `postgres:18.6`, UID 999, `fsGroup: 999` | image **Red Hat** `rhel9/postgresql-18`, sans UID ni fsGroup | image prévue pour un UID arbitraire |
| ④ | NetworkPolicy | contrôleur Ingress dans `edge`, DNS dans `kube-system` | routeur par **label** de namespace, DNS dans `openshift-dns` | composants d'OpenShift ailleurs |
| ⑤ | accès au registre | identité kubelet (`AcrPull`) | **secret de registre** | pas d'identité Azure sur ce cluster |

### 1️⃣ Le projet

```bash
oc new-project boutique --display-name="Boutique en ligne"
```

Le créateur devient `admin` du projet, qui reçoit sa plage d'UID
(`openshift.io/sa.scc.uid-range`) à la création.

### 2️⃣ Tirer l'image de `catalogue-api` depuis ACR

Sur AKS, l'identité kubelet tire les images d'`acrboutique`. Ici, un **secret de registre**
(un jeton ACR limité au dépôt en lecture, par exemple), référencé par le Pod :

```bash
oc create secret docker-registry acr-boutique \
  --docker-server=acrboutique.azurecr.io \
  --docker-username=<nom du jeton> \
  --docker-password=<mot de passe du jeton>
```

```yaml
# Dans le modèle de Pod de catalogue-api
spec:
  template:
    spec:
      imagePullSecrets:
        - name: acr-boutique
```

### 3️⃣ `catalogue-api` : laisser OpenShift choisir l'UID

Le `securityContext` de [l'exemple 1](../Kubernetes/exemples/01-deployment-annote.md),
moins deux lignes :

```yaml
      securityContext:                 # niveau Pod
        runAsNonRoot: true             # gardé : l'UID attribué n'est jamais 0
        # runAsUser: 10001             # retiré : hors de la plage du projet, refusé par restricted-v2
        # runAsGroup: 10001            # retiré pour la même raison
        seccompProfile:
          type: RuntimeDefault         # gardé (restricted-v2 l'impose de toute façon)
```

Le conteneur garde `allowPrivilegeEscalation: false`, `readOnlyRootFilesystem: true` et
`capabilities: drop: [ALL]` : tout est compatible avec `restricted-v2`. L'application
n'écrit que dans son `emptyDir` `/tmp`, accessible à n'importe quel UID : rien d'autre à
changer dans l'image.

### 4️⃣ PostgreSQL : une image faite pour OpenShift

L'image officielle `postgres` suppose l'UID 999 : avec `restricted-v2`, le Pod est refusé
(`runAsUser` et `fsGroup` hors plage). Plutôt que d'accorder une SCC plus large, on prend
l'image PostgreSQL de **Red Hat** (projet `sclorg`), construite pour OpenShift : ses
répertoires appartiennent au **groupe 0**, inscriptibles par ce groupe, donc par l'UID
arbitraire.

| | Image officielle (exemple 4) | Image Red Hat |
|---|---|---|
| Image | `docker.io/library/postgres:18.6` | `registry.redhat.io/rhel9/postgresql-18` |
| Utilisateur, base, mot de passe | `POSTGRES_USER`, `POSTGRES_DB`, `POSTGRES_PASSWORD` | `POSTGRESQL_USER`, `POSTGRESQL_DATABASE`, `POSTGRESQL_PASSWORD` (et `POSTGRESQL_ADMIN_PASSWORD` pour `postgres`) |
| Données | `/var/lib/postgresql` | `/var/lib/pgsql/data` |
| Port | 5432 | 5432 |

```yaml
      securityContext:
        runAsNonRoot: true
        # runAsUser: 999, runAsGroup: 999, fsGroup: 999 : retirés
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: postgres
          image: registry.redhat.io/rhel9/postgresql-18
          env:
            - name: POSTGRESQL_USER
              valueFrom:
                secretKeyRef:
                  name: catalogue-db-credentials
                  key: username
            - name: POSTGRESQL_PASSWORD
              valueFrom:
                secretKeyRef:
                  name: catalogue-db-credentials
                  key: password
            - name: POSTGRESQL_DATABASE
              value: catalogue
          volumeMounts:
            - name: data
              mountPath: /var/lib/pgsql/data   # le PVC data-postgres-0 de l'exemple 4
```

> [!NOTE]
> Le Secret `catalogue-db-credentials` et la ConfigMap de l'API ne changent pas : seuls
> les **noms des variables** lues par l'image changent. Les sondes `pg_isready` de
> l'exemple 4 lisent `$POSTGRES_USER` et `$POSTGRES_DB` : les adapter aux nouveaux noms.
> L'option `readOnlyRootFilesystem` de l'exemple 4 est à **revalider** avec cette image
> (répertoires d'écriture différents), avant de la remettre.

### 5️⃣ La Route

```yaml
apiVersion: route.openshift.io/v1
kind: Route
metadata:
  name: catalogue-api
  namespace: boutique
spec:
  host: catalogue.example.com
  to:
    kind: Service
    name: catalogue-api
  tls:
    termination: edge            # TLS terminé au routeur, HTTP vers le Pod
    insecureEdgeTerminationPolicy: Redirect   # HTTP redirigé vers HTTPS
```

Sans certificat sur la Route, le routeur sert le **certificat par défaut** de l'Ingress
Controller ; pour `catalogue.example.com`, fournir certificat et clé (`spec.tls`).

### 6️⃣ Les NetworkPolicy

Celles de [l'exemple 5](../Kubernetes/exemples/05-exposition-networkpolicy.md) restent
valables (OVN-Kubernetes les applique), sauf deux sélecteurs :

```yaml
# ③ L'API : reçoit du routeur d'OpenShift (au lieu du namespace edge)
  ingress:
    - from:
        - namespaceSelector:
            matchLabels:
              policy-group.network.openshift.io/ingress: ""   # label du namespace openshift-ingress
      ports:
        - protocol: TCP
          port: http
---
# ② Le DNS : namespace openshift-dns (au lieu de kube-system)
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-dns
  namespace: boutique
spec:
  podSelector: {}
  policyTypes:
    - Egress
  egress:
    - to:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: openshift-dns
      ports:
        - protocol: UDP
          port: 53
        - protocol: TCP
          port: 53
        - protocol: UDP
          port: 5353             # port des Pods DNS d'OpenShift, derrière le Service en 53
        - protocol: TCP
          port: 5353
```

> [!IMPORTANT]
> **Le label `policy-group.network.openshift.io/ingress`** est le sélecteur que la doc
> recommande avec OVN-Kubernetes pour autoriser le routeur ; il est posé sur le namespace
> `openshift-ingress` par l'opérateur d'Ingress. Sur site, le routeur tourne par défaut
> dans le réseau de l'hôte.

### ✅ Vérifier

```bash
# Chaque Pod a été admis par restricted-v2
oc get pods -n boutique \
  -o custom-columns=POD:.metadata.name,SCC:.metadata.annotations.openshift\\.io/scc

# L'UID attribué : dans la plage du projet, groupe 0
oc exec -n boutique deploy/catalogue-api -- id
oc get project boutique -o jsonpath='{.metadata.annotations.openshift\.io/sa\.scc\.uid-range}{"\n"}'

# L'entrée
curl -I https://catalogue.example.com/
```

### ⚠️ Points de vigilance

> [!WARNING]
> - **Ne pas « réparer » avec `anyuid`** : c'est autoriser root pour tout le
>   ServiceAccount ; changer d'image ou retirer les UID fixes.
> - **Les PVC d'un ancien cluster** ne se transfèrent pas tels quels : les fichiers de
>   données appartiennent à l'ancien UID. Migrer par une sauvegarde logique
>   ([exemple 8](../Kubernetes/exemples/08-cronjob-backup-postgres.md)), pas en recopiant
>   le volume.
> - **Images de `registry.redhat.io`** : le cluster doit pouvoir s'y authentifier (secret de
>   tirage global du cluster).
> - **NetworkPolicy DNS** : oublier `openshift-dns` coupe toute résolution de noms,
>   `DB_HOST=postgres` compris.
> - **Helm** : le chart de [l'exemple 2](../Kubernetes/exemples/02-deployment-helm.md) peut
>   rester le même, avec des valeurs propres à OpenShift (`securityContext`, image de base,
>   Route ou Ingress) dans un `values-openshift.yaml`.

## Références

Sources AsciiDoc de la documentation OpenShift 4.22 (branche `enterprise-4.22`) et
manifestes des opérateurs (branches `release-4.22`) :

- [SCC : exemples avec ou sans runAsUser](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/security-context-constraints-example.adoc)
- [Routes edge](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/nw-ingress-creating-an-edge-route-with-a-custom-certificate.adoc)
- [NetworkPolicy multi-projets (label du routeur)](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/nw-networkpolicy-multitenant-isolation.adoc)
- [Secrets de registre](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/creating-pull-secrets.adoc)
- [Namespace du routeur (cluster-ingress-operator)](https://github.com/openshift/cluster-ingress-operator/blob/release-4.22/pkg/manifests/assets/router/namespace.yaml)
- [DNS du cluster (cluster-dns-operator)](https://github.com/openshift/cluster-dns-operator/blob/release-4.22/pkg/manifests/assets/dns/daemonset.yaml)
- [Images PostgreSQL de Red Hat (sclorg)](https://github.com/sclorg/postgresql-container)
- [PostgreSQL 18 (sclorg) : variables et volume](https://github.com/sclorg/postgresql-container/tree/master/18)
