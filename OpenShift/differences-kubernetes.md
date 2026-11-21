---
titre: OpenShift face à Kubernetes (projets, Routes, SCC, registre, console)
domaine: OpenShift
tags: [openshift, kubernetes, route, scc, project, rhcos, cri-o, ovn-kubernetes, imagestream, oc]
derniere_revision: 2026-11-21
---

# OpenShift face à Kubernetes

## Contexte

**OpenShift Container Platform** (OCP) est la distribution Kubernetes de Red Hat. La
version 4.22 s'appuie sur **Kubernetes 1.35** avec le runtime CRI-O : tout ce que décrivent
les notes [Kubernetes](../Kubernetes/README.md) s'y applique. Mais OpenShift ajoute un
système d'exploitation, ses propres objets, des règles de sécurité plus strictes par défaut
et des opérateurs qui gèrent le cluster lui-même.

Cette note fait le tour de ces différences, du point de vue de quelqu'un qui connaît
Kubernetes (et le fil rouge sur AKS). Les sujets lourds ont leur propre note :
[SCC](scc.md), [Operators et OLM](operators-olm.md), et le
[fil rouge porté sur OpenShift](catalogue-api-sur-openshift.md).

## Notes

### 🗺️ Vue d'ensemble

![OpenShift face à Kubernetes](assets/openshift-vs-kubernetes.svg)

### 🖥️ Les nœuds : RHCOS, CRI-O, Machine Config Operator

| | Détail |
|---|---|
| **RHCOS** | Red Hat Enterprise Linux CoreOS, obligatoire pour le plan de contrôle et les nœuds de calcul |
| Système de fichiers | `/usr` (binaires et bibliothèques du système) est en **lecture seule** ; Red Hat ne prend pas en charge sa modification |
| Mises à jour | transactionnelles, par `rpm-ostree`, livrées comme images de conteneur dans la mise à jour d'OpenShift |
| Configuration | par le **Machine Config Operator** (MCO), pas en se connectant aux nœuds |
| Runtime | **CRI-O**, avec `crun` par défaut (`runC` possible) ; outils `podman`, pas Docker |

Les rôles de machines sont `master` (plan de contrôle) et `worker`, plus `bootstrap`,
utilisé seulement pendant l'installation.

### 📁 Projets

Un **projet** est un namespace Kubernetes **avec des annotations en plus** ; c'est par lui
que l'on donne aux utilisateurs l'accès aux ressources.

```bash
oc new-project boutique --display-name="Boutique en ligne"
```

| Règle | Détail |
|---|---|
| Création | l'API crée le projet à partir d'un **modèle** (`projectRequestTemplate` de la configuration du cluster), sinon d'un modèle par défaut |
| Droits | le demandeur reçoit le rôle `admin` sur le projet |
| Noms réservés | `oc new-project` refuse les noms commençant par `openshift-` ou `kube-` |

Le modèle de projet permet de créer **automatiquement** des objets dans chaque nouveau
projet, par exemple une NetworkPolicy par défaut.

### 🌐 Routes

L'objet natif d'exposition HTTP est la **Route** (`route.openshift.io/v1`), servie par
l'Ingress Controller d'OpenShift :

| Terminaison TLS | Le chiffrement s'arrête… | Certificat sur la Route |
|---|---|---|
| **edge** | au routeur ; trafic en clair vers le Pod | certificat et clé |
| **passthrough** | au **Pod** ; le routeur relaie sans déchiffrer | aucun |
| **reencrypt** | au routeur, qui **rechiffre** vers le Pod | certificat, clé et CA de destination |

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
    name: catalogue-api          # le Service de l'exemple 1
  tls:
    termination: edge            # TLS terminé au routeur
```

Un **Ingress** Kubernetes marche aussi : OpenShift crée et supprime automatiquement la
Route correspondante. Les manifestes portables (Ingress, Gateway API,
[ingress-gateway-api.md](../Concepts%20transverses/ingress-gateway-api.md)) restent donc
utilisables.

### 🔒 Sécurité des Pods : les SCC

Les **Security Context Constraints** (SCC) décident ce qu'un Pod peut demander : utilisateur,
espaces de noms de l'hôte, volumes de l'hôte, conteneurs privilégiés. Elles s'attribuent par
RBAC.

| SCC | Effet |
|---|---|
| `restricted-v2` | utilisée par défaut pour les utilisateurs authentifiés : UID imposé dans la plage du projet, toutes les capabilities retirées, seccomp `runtime/default`, pas d'escalade de privilèges |
| `restricted-v3` | comme `restricted-v2`, avec en plus un **user namespace** Linux obligatoire (`hostUsers: false`) ; la plus restrictive fournie |
| `anyuid`, `privileged`… | plus permissives, à réserver aux charges qui en ont vraiment besoin |

Conséquence la plus visible : une image qui veut tourner en **root**, ou avec un UID fixe,
échoue sur OpenShift sans changement, alors qu'elle passait sur AKS. L'UID est tiré de la
plage annotée sur le projet (`openshift.io/sa.scc.uid-range`). Détails dans [scc.md](scc.md).

### 📦 Images et builds

| Brique | Rôle |
|---|---|
| **registre intégré** | registre d'images qui tourne comme une charge du cluster, géré par un opérateur, intégré à l'authentification et au RBAC du cluster |
| **ImageStream** | une vue virtuelle d'images (sans données d'image), qu'on peut **surveiller** : un nouveau tag déclenche un build ou un déploiement |
| **BuildConfig** | la définition d'un build exécuté **dans le cluster**, qui pousse l'image produite dans un registre |

Rien n'oblige à les utiliser : le fil rouge garde sa CI externe et son registre
([pipeline](../Git%20%26%20CI-CD/pipeline-github-actions-aks.md)).

### 🚀 Déployer : Deployment, pas DeploymentConfig

Le **DeploymentConfig**, objet historique d'OpenShift, est **déprécié depuis 4.14** :
encore pris en charge, mais déconseillé pour les nouvelles installations, avec seulement
des correctifs de sécurité et critiques. La doc recommande le **Deployment** Kubernetes,
sauf besoin d'une fonction propre au DeploymentConfig.

### 🧰 Outils, authentification, supervision

| Sujet | OpenShift |
|---|---|
| CLI | **`oc`** : les mêmes capacités que `kubectl`, plus les objets OpenShift (Route, ImageStream, BuildConfig…), `oc login` et les projets |
| Console | une **console web**, servie par un Pod du plan de contrôle |
| Authentification | un **serveur OAuth intégré** au plan de contrôle délivre les jetons d'accès à l'API, en s'appuyant sur des fournisseurs d'identité configurés |
| Réseau | **OVN-Kubernetes**, plugin réseau par défaut (réseau overlay) |
| Supervision | pile installée d'office : le Cluster Monitoring Operator déploie et met à jour Prometheus, Alertmanager, Thanos Querier… |

### ⚠️ Points de vigilance

> [!WARNING]
> - **Images qui supposent root** : la première cause d'échec en arrivant sur OpenShift.
>   Construire des images qui tournent avec un UID arbitraire ([SCC](scc.md)).
> - **Ne pas modifier les SCC par défaut** : la doc l'interdit (certaines mises à jour les
>   réinitialisent) ; créer ses propres SCC.
> - **Pas de modification manuelle des nœuds** : `/usr` est en lecture seule et la
>   configuration passe par le Machine Config Operator.
> - **DeploymentConfig** dans un manifeste existant : à migrer vers Deployment.
> - **Noms `openshift-*` et `kube-*`** réservés aux projets du système.
> - **Le label `openshift.io/run-level`** ne doit jamais être posé sur un namespace : il
>   est réservé aux composants internes d'OpenShift.

## Références

Sources AsciiDoc de la documentation OpenShift 4.22 (dépôt `openshift/openshift-docs`,
branche `enterprise-4.22`) :

- [Notes de version 4.22](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/release_notes/ocp-4-22-release-notes.adoc)
- [RHCOS](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/architecture/architecture-rhcos.adoc)
- [Projets et namespaces](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/rbac-projects-namespaces.adoc)
- [Créer un projet](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/applications/projects/working-with-projects.adoc)
- [Routes : edge, passthrough, reencrypt](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/nw-ingress-creating-an-edge-route-with-a-custom-certificate.adoc)
- [Ingress et Routes](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/nw-ingress-creating-a-route-via-an-ingress.adoc)
- [SCC](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/authentication/managing-security-context-constraints.adoc)
- [Registre intégré](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/registry-integrated-openshift-registry.adoc)
- [ImageStreams](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/images-imagestream-use.adoc)
- [Deployment et DeploymentConfig](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/deployments-comparing-deploymentconfigs.adoc)
- [La CLI oc](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/cli_reference/openshift_cli/usage-oc-kubectl.adoc)
- [OVN-Kubernetes](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/networking/ovn_kubernetes_network_provider/about-ovn-kubernetes.adoc)
- [Supervision : composants par défaut](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/monitoring-default-monitoring-components.adoc)
