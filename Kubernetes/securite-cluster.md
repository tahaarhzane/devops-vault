---
titre: Sécurité du cluster (audit, chaîne d'approvisionnement, isolation et détection à l'exécution)
domaine: Kubernetes
tags: [kubernetes, securite, audit, supply-chain, sbom, cosign, sigstore, runtimeclass, kata, falco, cks, aks]
derniere_revision: 2026-10-30
---

# Sécurité du cluster

## Contexte

Les notes précédentes ont posé les briques une à une : le
[RBAC](../Concepts%20transverses/rbac.md) (qui a le droit), le `securityContext` et Pod
Security ([securite-pod.md](securite-pod.md)), l'[admission](admission-politiques.md)
(ce qui a le droit d'entrer), les [secrets externes](secrets-externes.md) et les
[NetworkPolicy](../Concepts%20transverses/networkpolicy.md). Cette note couvre ce qui
reste, sur le chemin d'une image et dans la durée :

| Question | Réponse |
|---|---|
| **qui a fait quoi** dans l'API, et quand ? | le **journal d'audit** de l'apiserver |
| d'où vient cette image, que contient-elle, a-t-elle été modifiée ? | la **chaîne d'approvisionnement** : SBOM, signature, vérification à l'admission |
| que peut faire un conteneur compromis ? | l'**isolation** : seccomp, AppArmor / SELinux, runtime isolé (`RuntimeClass`) |
| comment savoir qu'un conteneur se comporte mal ? | la **détection à l'exécution** (Falco) |

## Notes

### 🗺️ Vue d'ensemble

![Sécurité de la chaîne : construction, registre, admission, exécution, audit](assets/securite-chaine.svg)

### 📝 Journal d'audit

L'audit enregistre, dans l'ordre, les actions faites dans le cluster : celles des
utilisateurs, des applications qui utilisent l'API et du plan de contrôle lui-même. Il
répond à **quoi, quand, qui, sur quoi, d'où**. Tout part de l'apiserver : chaque requête
produit un événement à chaque **étape** de son traitement, filtré par une **politique**
puis écrit dans un **backend**.

| Étape | Moment |
|---|---|
| `RequestReceived` | dès la réception, avant tout traitement |
| `ResponseStarted` | en-têtes de réponse envoyés ; seulement pour les requêtes longues (`watch`) |
| `ResponseComplete` | réponse terminée |
| `Panic` | erreur interne |

La politique est une liste de règles lues **dans l'ordre** : la **première** qui
correspond fixe le niveau.

| Niveau | Ce qui est noté |
|---|---|
| `None` | rien |
| `Metadata` | utilisateur, date, ressource, verbe… sans le corps des requêtes |
| `Request` | métadonnées et corps de la requête |
| `RequestResponse` | métadonnées, corps de la requête et de la réponse |

```yaml
apiVersion: audit.k8s.io/v1
kind: Policy
omitStages:
  - "RequestReceived"                 # ne pas noter l'étape de réception
rules:
  - level: Metadata                   # Secrets et ConfigMaps : qui y touche, jamais leur contenu
    resources:
      - group: ""                     # groupe core
        resources: ["secrets", "configmaps"]
  - level: RequestResponse            # changements des Pods : tout le détail
    resources:
      - group: ""
        resources: ["pods"]           # ne couvre pas les sous-ressources (pods/log…)
  - level: None                       # bruit : watch de kube-proxy
    users: ["system:kube-proxy"]
    verbs: ["watch"]
    resources:
      - group: ""
        resources: ["endpoints", "services"]
  - level: Metadata                   # tout le reste : métadonnées seulement
```

| Réglage de l'apiserver | Rôle |
|---|---|
| `--audit-policy-file` | la politique ; **sans elle, aucun événement** n'est enregistré |
| `--audit-log-path` | backend fichier : chemin du journal |
| `--audit-log-maxage`, `--audit-log-maxbackup`, `--audit-log-maxsize` | rotation : jours de rétention, nombre de fichiers, taille en Mo |
| backend webhook | envoie les événements à une API HTTP externe |

> [!WARNING]
> - L'audit **consomme de la mémoire** dans l'apiserver, d'autant plus que la politique
>   est détaillée.
> - Un niveau `Request` ou `RequestResponse` sur les **Secrets** recopie leur contenu
>   dans le journal : les garder en `Metadata`.
> - Le journal d'audit lui-même doit être **protégé** contre la lecture par tous.

**Sur AKS**, l'audit est un journal de ressource du plan de contrôle (catégories
`kube-audit` et `kube-audit-admin`), envoyé vers Log Analytics par un *diagnostic
setting* ; `kube-audit-admin` exclut les `get` et `list`, pour réduire le volume et le
coût ([observabilite-cluster.md](observabilite-cluster.md)).

### 📦 Chaîne d'approvisionnement des images

Ce que recommande la liste de contrôle de sécurité de Kubernetes pour les images :

| Règle | Pourquoi |
|---|---|
| image **minimale** : le programme et ses dépendances, sans shell ni outils de débogage | moins de failles possibles ; pour déboguer, un conteneur éphémère ([pods.md](pods.md)) |
| lancée avec un **utilisateur non privilégié** (`USER` dans le Dockerfile) | `runAsUser` ne suffit pas toujours : les permissions des fichiers de l'image peuvent l'empêcher |
| référencée par **digest** `@sha256:…`, ou signature vérifiée à l'admission | un tag peut être déplacé vers une autre image |
| **scannée** régulièrement, à la construction et en production | une image saine aujourd'hui peut avoir une faille connue demain |

**SBOM** (*Software Bill of Materials*) : l'inventaire de ce que contient l'image (nom,
version, licence, auteurs, identifiant de chaque paquet). Le produire **pendant la
construction** voit aussi ce qui a servi à construire l'image et n'apparaît plus dans
l'image finale. Avec Docker BuildKit, il est attaché à l'image au format **SPDX** :

```bash
docker buildx build --tag monregistre.azurecr.io/catalogue-api:1.4.2 --sbom=true --push .
```

**Signature avec cosign** (projet Sigstore). Par défaut, signature **sans clé** (*keyless*) :
cosign obtient un certificat de signature de l'autorité **Fulcio** au nom de l'identité
OIDC du signataire (une adresse e-mail, un compte de service), inscrit la signature dans le journal
public **Rekor** et la pousse dans le registre, à côté de l'image.

```bash
# Toujours signer un digest, jamais un tag
cosign sign monregistre.azurecr.io/catalogue-api@sha256:<digest>

# Vérifier : qui a signé, et quel fournisseur d'identité l'a authentifié
cosign verify monregistre.azurecr.io/catalogue-api@sha256:<digest> \
  --certificate-identity=<identité attendue> \
  --certificate-oidc-issuer=<émetteur OIDC attendu>

# Attestation in-toto signée (par exemple un SBOM) attachée à l'image
cosign attest --predicate sbom.spdx.json --key cosign.key <image>@sha256:<digest>
```

> [!NOTE]
> Kubernetes applique la même recette à lui-même : binaires, images et SBOM (au format
> SPDX) de chaque version sont signés avec cosign en mode *keyless*, vérifiables par
> `cosign verify` / `cosign verify-blob`.

**Vérifier à l'admission**, pour refuser une image non signée avant qu'elle tourne :

| Outil | Remarque |
|---|---|
| **sigstore policy-controller** | contrôleur d'admission de Sigstore, cité par la doc Kubernetes |
| **Kyverno** | vérification des signatures d'images parmi ses politiques ([admission-politiques.md](admission-politiques.md)) |
| **AKS Image Integrity** | basé sur Ratify, avec Azure Policy ; en **préversion**, vérifieur Notation uniquement, effet **audit** uniquement, à ne pas utiliser en production |

### 🧱 Isolation à l'exécution

**seccomp** filtre les appels système. Le niveau `restricted` de Pod Security
([securite-pod.md](securite-pod.md)) exige un profil explicite, `RuntimeDefault` ou
`Localhost` ; le kubelet peut aussi appliquer `RuntimeDefault` **par défaut** à tous les
Pods qui n'en demandent pas (`--seccomp-default`, nœud par nœud). **AppArmor** ou **SELinux**, quand le nœud les propose, restreignent en
plus ce que chaque conteneur peut faire (profils appliqués conteneur par conteneur).

**RuntimeClass** choisit la **configuration du runtime** qui exécute les conteneurs d'un
Pod : par exemple un runtime à base de **virtualisation**, plus isolé, au prix d'un
surcoût.

```yaml
apiVersion: node.k8s.io/v1
kind: RuntimeClass
metadata:
  name: isole                         # objet cluster ; nom repris par les Pods
handler: kata                         # configuration du runtime (CRI) sur les nœuds
scheduling:
  nodeSelector:                       # fusionné avec celui du Pod à l'admission
    runtime: kata
overhead:
  podFixed:                           # surcoût du runtime, compté par le scheduler
    cpu: 250m
    memory: 160Mi
```

| Règle | Conséquence |
|---|---|
| le Pod la demande par `spec.runtimeClassName` | sans ce champ, runtime par défaut du nœud |
| RuntimeClass absente, ou handler inconnu du nœud | le Pod passe en phase **`Failed`** (voir ses Events) |
| `scheduling` : `nodeSelector` et `tolerations` | les Pods ne vont que sur les nœuds qui ont ce runtime |
| écriture des RuntimeClass | à réserver aux administrateurs du cluster |

**Sur AKS, le *Pod sandboxing*** s'appuie sur **Kata Containers** : chaque Pod tourne dans
une petite VM avec **son propre noyau**, isolé du noyau de l'hôte. On crée un pool avec
`--workload-runtime KataVmIsolation` (Azure Linux uniquement), puis on demande la
RuntimeClass fournie :

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: traitement-non-fiable
  namespace: boutique
spec:
  runtimeClassName: kata-vm-isolation   # RuntimeClass fournie par AKS
  containers:
    - name: worker
      image: monregistre.azurecr.io/worker:1.0.0
      resources:
        limits:
          memory: 1Gi                    # fixe la taille mémoire de la VM du Pod (512Mi sinon)
```

Limites : pas d'Ubuntu ni de Windows, pas d'accès au réseau de l'hôte, pas d'évaluation
par Defender for Containers, performances d'E/S parfois inférieures.

> [!TIP]
> Isoler aussi par **placement** : des Pods de sensibilités différentes sur des nœuds
> différents (sélecteurs de nœuds, taints), pour qu'une évasion de conteneur ne donne pas
> directement accès à une application plus sensible.

### 🚨 Détection à l'exécution : Falco

**Falco** (projet CNCF *graduated*) surveille le noyau : il observe des événements, comme
les **appels système**, et les compare à des **règles** (un jeu officiel est fourni),
enrichies des métadonnées du runtime et de Kubernetes. Son rôle est de **détecter** les
comportements anormaux et les menaces, et d'**alerter** en temps réel. Le projet publie des
charts Helm pour le déployer.

### ⚠️ Points de vigilance

> [!WARNING]
> - **Signer sans vérifier ne sert à rien** : la signature n'a de valeur que si
>   l'admission refuse les images non signées, ou signées par une autre identité.
> - **Vérifier l'identité, pas seulement la présence** d'une signature : en mode
>   *keyless*, le certificat porte l'identité de **celui qui a signé**, quel qu'il soit.
>   Depuis cosign 2.0, `cosign verify` exige l'identité et l'émetteur attendus.
> - **Le digest, pas le tag** : signer ou autoriser un tag, c'est accepter que l'image
>   derrière change.
> - **Audit et politique** : sans `--audit-policy-file`, il n'y a pas d'audit du tout ;
>   avec une politique trop bavarde, l'apiserver consomme plus de mémoire et le stockage
>   explose.
> - **RuntimeClass n'est pas magique** : un runtime isolé protège le noyau de l'hôte, pas
>   l'application elle-même ; les autres couches (RBAC, Pod Security, NetworkPolicy)
>   restent nécessaires.

## Références

- [Auditing](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/)
- [Security Checklist](https://kubernetes.io/docs/concepts/security/security-checklist/)
- [Verify Signed Kubernetes Artifacts](https://kubernetes.io/docs/tasks/administer-cluster/verify-signed-artifacts/)
- [Runtime Class](https://kubernetes.io/docs/concepts/containers/runtime-class/)
- [Restrict a Container's Syscalls with seccomp](https://kubernetes.io/docs/tutorials/security/seccomp/)
- [Cosign (Sigstore)](https://github.com/sigstore/cosign)
- [Docker : SBOM attestations](https://docs.docker.com/build/metadata/attestations/sbom/)
- [Falco](https://github.com/falcosecurity/falco)
- [AKS : Pod sandboxing](https://learn.microsoft.com/azure/aks/use-pod-sandboxing)
- [AKS : Image Integrity](https://learn.microsoft.com/azure/aks/image-integrity)
