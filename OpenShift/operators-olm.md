---
titre: Operators et OLM sur OpenShift (Cluster Version Operator, OLM classique, OLM v1)
domaine: OpenShift
tags: [openshift, operator, olm, clusterextension, clustercatalog, subscription, csv, cvo]
derniere_revision: 2026-11-21
---

# Operators et OLM sur OpenShift

## Contexte

Un **opérateur** empaquette, déploie et gère une application Kubernetes : un contrôleur qui
surveille ses ressources personnalisées et agit comme le ferait un administrateur (voir
[crd-operators.md](../Kubernetes/crd-operators.md)). Sur OpenShift, les opérateurs sont
partout : la plateforme **elle-même** est un ensemble d'opérateurs, et les logiciels
optionnels (pipelines, cert-manager, bases de données…) s'installent aussi comme des
opérateurs, par **OLM** (*Operator Lifecycle Manager*).

OpenShift 4.22 a deux générations d'OLM : l'OLM **classique** (v0), présent depuis
OpenShift 4, et **OLM v1**, disponible et pris en charge. Vue d'ensemble d'OpenShift dans
[differences-kubernetes.md](differences-kubernetes.md).

## Notes

### 🗺️ Vue d'ensemble

![Opérateurs sur OpenShift : CVO, OLM classique, OLM v1](assets/operateurs-olm.svg)

### 🏗️ Les opérateurs du cluster

| | Opérateurs du cluster | Opérateurs optionnels (*add-on*) |
|---|---|---|
| Installés | **d'office**, avec la plateforme | à la demande |
| Gérés par | le **Cluster Version Operator** (CVO) | **OLM** |
| Rôle | chaque fonction du cluster (plan de contrôle, réseau, ingress, registre, supervision…) | les logiciels pour les applications |
| Visibles | objets `ClusterOperator` (`oc get co`), page *Administration → Cluster Settings* | catalogue logiciel de la console, `Subscription` / `ClusterExtension` |

Les opérateurs du cluster ne passent **pas** par OLM : on ne les installe ni ne les
supprime, on suit leur état (`oc get co`) pendant une mise à jour ou un incident. Certains peuvent être désactivés **avant l'installation** (*cluster
capabilities*).

### 📦 OLM classique (v0)

| Objet | Rôle |
|---|---|
| **CatalogSource** | un magasin de métadonnées où OLM découvre les opérateurs et leurs dépendances |
| **Subscription** | « tiens à jour cet opérateur » : un paquet, un **canal** suivi |
| **InstallPlan** | la liste calculée des ressources à créer pour installer ou mettre à jour |
| **ClusterServiceVersion** (CSV) | la description d'une version : logo, description, mais aussi RBAC nécessaire et ressources personnalisées gérées |
| **OperatorGroup** | les namespaces surveillés par les opérateurs de son namespace : une liste, ou tout le cluster |

```yaml
apiVersion: operators.coreos.com/v1alpha1
kind: Subscription
metadata:
  name: example-operator
  namespace: example-operator
spec:
  channel: stable                    # canal suivi
  name: example-operator             # paquet du catalogue
  source: redhat-operators           # CatalogSource
  sourceNamespace: openshift-marketplace
  installPlanApproval: Manual        # chaque mise à jour attend une approbation
```

> [!TIP]
> `installPlanApproval: Manual` (avec `startingCSV` pour une version précise) empêche
> qu'une nouvelle version du catalogue s'installe d'elle-même : chaque InstallPlan attend
> qu'on l'approuve. La console, elle, crée `OperatorGroup` et `Subscription` à notre place.

### 🆕 OLM v1 : ClusterExtension et ClusterCatalog

OLM v1 simplifie le modèle en **deux API**, déclaratives (prêtes pour GitOps) :

| API | Rôle |
|---|---|
| **ClusterCatalog** (composant *catalogd*) | publie le contenu installable ; des catalogues Red Hat sont présents **par défaut** |
| **ClusterExtension** (composant *Operator Controller*) | une extension installée : paquet, canal, version ou **plage** de versions, namespace, et **ServiceAccount** d'installation |

```yaml
apiVersion: olm.operatorframework.io/v1
kind: ClusterExtension
metadata:
  name: pipelines-operator
spec:
  namespace: pipelines                       # namespace d'installation
  serviceAccount:
    name: pipelines-installer                # ses droits RBAC bornent ce qui est installé
  source:
    sourceType: Catalog
    catalog:
      packageName: openshift-pipelines-operator-rh
      version: "1.14.x"                      # plage : les correctifs 1.14 seulement
```

| Point | OLM classique | OLM v1 |
|---|---|---|
| Droits d'installation | un compte **administrateur du cluster** gère toutes les extensions | le **ServiceAccount** de chaque extension, avec les rôles qu'on lui donne |
| Mise à jour qui veut plus de droits | appliquée | **bloquée** jusqu'à ce qu'un administrateur accorde ces droits |
| Choix de version | canal, `startingCSV`, approbation | `version` (exacte ou plage) et canaux ; retour arrière ou saut possible avec `upgradeConstraintPolicy: SelfCertified` |
| Portée | opérateurs namespacés ou cluster | extensions de portée **cluster** (préfixe `Cluster`) |
| Format accepté | bundles et dépendances déclarées | bundles `registry+v1`, **sans** dépendances déclarées (`olm.gvk.required`, `olm.package.required`, `olm.constraint`) |
| Console | catalogue logiciel, assistant d'installation | procédures documentées **en ligne de commande** seulement |

> [!NOTE]
> Pour OLM v1, il faut donc **préparer les droits** : un namespace, un ServiceAccount, et
> un ClusterRole (ou Role) lié, qui couvre ce que le bundle crée. C'est plus de travail que
> l'OLM classique, mais chaque extension n'a que ses droits.

### 🧭 Lequel choisir ?

| Situation | Choix |
|---|---|
| opérateur Red Hat ou certifié, installation depuis la console | OLM classique, toujours pris en charge |
| gestion déclarative (GitOps), droits minimaux par extension, versions maîtrisées | OLM v1, si l'opérateur respecte ses contraintes de format |
| opérateur qui déclare des dépendances | OLM classique |

Dans les deux cas, les objets (Subscription ou ClusterExtension) se versionnent dans Git
comme le reste ([GitOps](../Git%20%26%20CI-CD/gitops-argocd.md)).

### ⚠️ Points de vigilance

> [!WARNING]
> - **Approbation automatique** (OLM classique) : une nouvelle version du canal s'installe
>   seule, parfois avec des changements de CRD. En production, `Manual`, et des mises à
>   jour planifiées.
> - **`SelfCertified`** (OLM v1) contourne les contraintes de mise à jour fixées par
>   l'auteur du paquet : à réserver aux retours arrière ou corrections délibérés.
> - **Droits du ServiceAccount d'OLM v1** : trop larges, ils annulent l'intérêt du modèle ;
>   trop étroits, l'installation ou la mise à jour s'arrête. Partir des ressources du
>   bundle.
> - **Ne pas confondre** : un `ClusterOperator` dégradé (plateforme) se traite par la mise à
>   jour ou le support du cluster, pas par OLM.
> - **Un opérateur, c'est du code avec des droits** : lire son CSV (RBAC demandé) avant de
>   l'installer, comme pour un chart Helm.

## Références

Sources AsciiDoc de la documentation OpenShift 4.22 (dépôt `openshift/openshift-docs`,
branche `enterprise-4.22`) :

- [Opérateurs : vue d'ensemble (cluster et add-on)](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/operators/index.adoc)
- [Opérateurs du cluster](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/operators/operator-reference.adoc)
- [OLM : termes (CatalogSource, Subscription, InstallPlan, CSV, OperatorGroup)](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/snippets/of-terms-snippet.adoc)
- [OLM classique : installer en ligne de commande](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/olm-installing-from-software-catalog-using-cli.adoc)
- [OLM v1 : vue d'ensemble](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/extensions/index.adoc)
- [OLM v1 : points forts (ClusterExtension, ClusterCatalog)](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/olmv1-highlights.adoc)
- [OLM v1 : installer une extension](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/olmv1-installing-an-operator.adoc)
- [OLM v1 : droits des extensions](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/olmv1-cluster-extension-permissions.adoc)
- [OLM v1 : formats pris en charge](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/olmv1-about-supported-bundle-formats.adoc)
- [OLM v1 : catalogues Red Hat](https://github.com/openshift/openshift-docs/blob/enterprise-4.22/modules/olmv1-red-hat-catalogs.adoc)
