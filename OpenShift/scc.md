---
titre: Security Context Constraints et Pods non-root par défaut
domaine: OpenShift
tags: [openshift, scc, securite, pod-security-admission, uid, rbac, user-namespaces, images]
derniere_revision: 2026-11-21
---

# Security Context Constraints (SCC)

## Contexte

Sur Kubernetes, [Pod Security Admission](../Kubernetes/securite-pod.md) **valide** les
Pods contre un profil. OpenShift ajoute un mécanisme plus ancien et plus actif, les
**Security Context Constraints** : elles décident ce qu'un Pod peut demander (utilisateur,
volumes et espaces de noms de l'hôte, privilèges) **et complètent** son contexte de
sécurité, en particulier son **UID**, tiré d'une plage propre au projet.

C'est la première surprise en arrivant d'AKS : des manifestes qui marchaient sont refusés,
ou des images partent avec un utilisateur inattendu. Vue d'ensemble d'OpenShift dans
[differences-kubernetes.md](differences-kubernetes.md).

## Notes

### 🗺️ Vue d'ensemble

![Admission d'un Pod par les SCC](assets/scc-admission.svg)

### 🧱 Les SCC fournies

| SCC | Permet |
|---|---|
| `restricted-v2` | **accordée par défaut à tous les utilisateurs authentifiés**, donc utilisée dans la plupart des cas : UID dans la plage du projet, label SELinux et fsGroup du projet, toutes les capabilities retirées (`NET_BIND_SERVICE` peut être rajoutée), seccomp `runtime/default`, pas d'escalade de privilèges |
| `restricted-v3` | comme `restricted-v2`, plus un **user namespace** obligatoire (`hostUsers: false`) ; la plus restrictive fournie |
| `restricted` | l'ancienne version ; pas accessible par défaut sur une installation 4.11 ou plus récente |
| `nonroot-v2` | comme `restricted-v2`, mais **n'importe quel UID non root**, à préciser dans le Pod ou l'image |
| `anyuid` | les fonctions de `restricted`, avec n'importe quel UID et GID (root compris) |
| `hostnetwork-v2`, `hostaccess`, `hostmount-anyuid`… | accès au réseau, aux espaces de noms ou aux fichiers de l'hôte |
| `privileged` | tout : conteneurs privilégiés, fonctions de l'hôte, n'importe quel utilisateur |

> [!CAUTION]
> **Ne pas modifier les SCC par défaut** : des Pods de la plateforme peuvent ne plus
> démarrer, et certaines mises à jour du cluster les **réinitialisent**, perdant les
> changements. Créer ses propres SCC. Et ne pas donner aux SCC par défaut une priorité
> supérieure à 0 : risque d'instabilité grave du cluster.

### 🔀 Comment l'admission choisit

1. **Quelles SCC ?** Celles accessibles à l'utilisateur et à ses groupes, plus celles du
   ServiceAccount du Pod. Pour un Pod créé par une charge (Deployment, StatefulSet…),
   **seul le ServiceAccount compte**.
2. **Dans quel ordre ?** Priorité la plus haute d'abord ; à priorité égale, de la **plus
   restrictive** à la moins restrictive ; puis par nom.
3. **Pour chaque SCC** : compléter les champs que le Pod n'a pas demandés, puis valider
   **tous** les champs. Un seul champ refusé, et la SCC suivante est essayée.
4. **Résultat** : la première SCC qui valide est retenue, et notée dans l'annotation
   `openshift.io/scc` du Pod ; si aucune ne valide, le Pod est **refusé**.

```bash
# Quelle SCC a admis ce Pod ?
oc get pod <pod> -o jsonpath='{.metadata.annotations.openshift\.io/scc}{"\n"}'
```

> [!NOTE]
> `privileged: true` dans le Pod ne sélectionne pas forcément la SCC `privileged` : c'est
> la SCC de plus haute priorité, autorisant les conteneurs privilégiés et accessible à
> l'utilisateur, qui est choisie. De même, les administrateurs du cluster ont `anyuid` en
> tête de liste : un Pod qu'ils lancent avec un `runAsUser` peut tourner sous cet UID.

### 🔢 L'UID tiré de la plage du projet

Chaque projet porte des annotations de valeurs **pré-allouées** :

| Annotation du namespace | Sert à |
|---|---|
| `openshift.io/sa.scc.uid-range` | la plage d'UID (stratégie `MustRunAsRange`) |
| `openshift.io/sa.scc.mcs` | le label SELinux (MCS) |
| `openshift.io/sa.scc.supplemental-groups` | les groupes supplémentaires et le fsGroup |

| Le Pod… | Avec `restricted-v2` |
|---|---|
| ne précise pas `runAsUser` | il tourne sous le **premier UID de la plage** du projet, différent d'un projet à l'autre |
| précise un `runAsUser` dans la plage | accepté |
| précise un `runAsUser` hors plage (`10001`, `999`…) | **refusé**, sauf SCC qui autorise cet UID pour son ServiceAccount |

L'`USER` de l'image n'est donc pas celui qui tourne : le processus prend un UID **arbitraire**,
toujours **membre du groupe root (0)**.

### 🖼️ Des images prêtes pour un UID arbitraire

La doc d'OpenShift donne la règle : tout ce que le processus **écrit** doit appartenir au
**groupe root** et être lisible et modifiable par ce groupe ; ce qu'il **exécute** doit avoir
le droit d'exécution pour le groupe.

```dockerfile
# Les répertoires où l'application écrit : au groupe 0, mêmes droits pour le groupe que pour le propriétaire
RUN chgrp -R 0 /var/lib/catalogue && \
    chmod -R g=u /var/lib/catalogue
```

| Règle | Pourquoi |
|---|---|
| pas de `chmod` large sur `/etc/passwd` | rendre ce fichier modifiable par le groupe permettrait à d'autres de le changer |
| pas de fichier `/etc/passwd` dans l'image | s'il existe, CRI-O ne peut pas y injecter l'UID aléatoire, et le conteneur peut mal résoudre son utilisateur |
| pas de port sous 1024 | le processus n'est pas privilégié |

### 🔑 Donner une SCC : par RBAC

Une SCC s'utilise avec le verbe **`use`** sur la ressource `securitycontextconstraints`
(groupe `security.openshift.io`). Par un Role, on limite ce droit à **un projet** ; en
attribuant directement une SCC à un utilisateur, un groupe ou un ServiceAccount, le droit
vaut pour **tout le cluster**.

```bash
# Le ServiceAccount catalogue-api, dans le projet boutique, peut utiliser nonroot-v2
oc create role scc-nonroot-v2 --verb=use --resource=scc --resource-name=nonroot-v2 -n boutique
oc create rolebinding catalogue-api-nonroot-v2 --role=scc-nonroot-v2 \
  --serviceaccount=boutique:catalogue-api -n boutique
```

Pour **épingler** une SCC (qu'une autre ne la supplante pas), une charge peut porter
l'annotation `openshift.io/required-scc` sur son modèle de Pod ; la SCC doit exister et être
utilisable par le ServiceAccount, sinon l'admission échoue :

```yaml
spec:
  template:
    metadata:
      annotations:
        openshift.io/required-scc: "nonroot-v2"   # cette SCC, et aucune autre
```

### 🧩 SCC et Pod Security Admission

Les deux mécanismes sont **indépendants** et doivent accepter le Pod **tous les deux** :

| Étape | Mécanisme |
|---|---|
| 1 | la SCC peut **modifier** des champs (par exemple poser seccomp `RuntimeDefault` si sa règle l'impose) |
| 2 | la SCC **valide** le contexte de sécurité du Pod |
| 3 | Pod Security Admission **valide** le Pod contre le profil du namespace |

Au niveau du cluster, OpenShift **applique** le profil `privileged` et utilise `restricted`
pour les **avertissements** et l'**audit**. Les labels Pod Security des namespaces sont,
pour la plupart des namespaces, **synchronisés** automatiquement d'après les SCC ; le label
`security.openshift.io/scc.podSecurityLabelSync: "false"` désactive cette synchronisation.

### 🧑‍🚀 User namespaces : root dedans, pas dehors

Avec `hostUsers: false`, le Pod tourne dans un **user namespace** Linux : ses conteneurs
peuvent être administrateurs **dans** le namespace, en restant **non privilégiés sur
l'hôte**, ce qui limite l'effet d'une évasion de conteneur. Les SCC `restricted-v3` et
`nested-container` sont faites pour ces charges.

### 🧭 Le fil rouge face aux SCC

| Manifeste | Sur OpenShift avec `restricted-v2` | Solutions |
|---|---|---|
| `catalogue-api` ([exemple 1](../Kubernetes/exemples/01-deployment-annote.md)) : `runAsUser: 10001` | refusé (UID hors plage) | retirer `runAsUser`/`runAsGroup` si l'image tolère un UID arbitraire ; sinon `nonroot-v2` pour son ServiceAccount |
| PostgreSQL ([exemple 4](../Kubernetes/exemples/04-statefulset-postgres.md)) : `runAsUser: 999`, `fsGroup: 999` | refusé (UID et fsGroup hors plage) | une image PostgreSQL prévue pour un UID arbitraire, sans ces champs ; ou une SCC à soi, limitée à ce ServiceAccount |

Le détail du portage est dans [catalogue-api-sur-openshift.md](catalogue-api-sur-openshift.md).

### ⚠️ Points de vigilance

> [!WARNING]
> - **`anyuid` « pour que ça marche »** : c'est rendre root possible pour tout le
>   ServiceAccount. Corriger l'image, ou viser `nonroot-v2`.
> - **Accorder une SCC à un utilisateur ou un groupe directement** : le droit vaut pour
>   tout le cluster ; passer par un Role dans le projet.
> - **Un UID qui change d'un projet à l'autre** : ne jamais coder un UID en dur dans
>   l'application ou les droits de fichiers ; s'appuyer sur le groupe 0.
> - **Deux contrôles** : un Pod accepté par la SCC peut encore être refusé par Pod
>   Security Admission, et inversement.
> - **Modifier l'annotation `openshift.io/required-scc` d'un Pod en cours** fait échouer
>   son admission : la changer sur la charge (Deployment…), pas sur le Pod.

## Références

Sources AsciiDoc de la documentation OpenShift 4.22 (dépôt `openshift/openshift-docs`,
branche `enterprise-4.22`) :

- [Gérer les SCC](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/authentication/managing-security-context-constraints.adoc)
- [SCC : liste, stratégies, admission, priorités](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/security-context-constraints-about.adoc)
- [SCC : valeurs pré-allouées](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/security-context-constraints-pre-allocated-values.adoc)
- [SCC : exemples (avec ou sans runAsUser)](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/security-context-constraints-example.adoc)
- [SCC : accès par RBAC](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/security-context-constraints-rbac.adoc)
- [SCC : exiger une SCC](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/security-context-constraints-requiring.adoc)
- [Pod Security Admission et SCC](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/security-context-constraints-psa-coexistence.adoc)
- [Pod Security Admission : synchronisation](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/security-context-constraints-psa-opting.adoc)
- [Images : prise en charge d'un UID arbitraire](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/images-create-guide-openshift.adoc)
- [User namespaces](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/nodes-pods-user-namespaces-configuring.adoc)
