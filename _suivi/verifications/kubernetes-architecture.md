# Vérification — Kubernetes/architecture.md

Double vérification de [architecture.md](../../Kubernetes/architecture.md).

Re-vérification R1 (note écrite avant la mise en place des fiches).

Corrections apportées pendant la vérification :
- cloud-controller-manager : les « volumes » ne passent pas par lui (ses contrôleurs : nœuds, routes, load balancers) ; tableau et schéma corrigés ; composant facultatif ;
- kube-proxy : modes mis à jour (iptables par défaut, nftables, IPVS déprécié depuis 1.35) ; composant facultatif ;
- kubelet : précision tirée de la doc (il ne gère pas les conteneurs créés hors Kubernetes) ;
- etcd : renvoi vers la sauvegarde (cycle-de-vie-cluster.md) et cas d'AKS (etcd dans le plan de contrôle géré).

```yaml
note: Kubernetes/architecture.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'apiserver : front end du plan de contrôle'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/glossary/kube-apiserver.md
    citation: The API server is the front end for the Kubernetes control plane.
  - affirmation: 'apiserver : scalable horizontalement'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/glossary/kube-apiserver.md
    citation: kube-apiserver is designed to scale horizontally&mdash;that is, it scales by deploying more instances.
  - affirmation: 'etcd : magasin clé-valeur de toutes les données du cluster'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/glossary/etcd.md
    citation: Consistent and highly-available key value store used as Kubernetes' backing store for all cluster data.
  - affirmation: 'etcd : prévoir des sauvegardes'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/glossary/etcd.md
    citation: make sure you have a
  - affirmation: 'scheduler : critères (ressources, contraintes, affinité)'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/glossary/kube-scheduler.md
    citation: requirements, hardware/software/policy constraints, affinity and anti-affinity specifications,
  - affirmation: 'controller-manager : boucles de contrôle (ex. Node controller)'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/architecture/_index.md
    citation: '- Node controller: Responsible for noticing and responding when nodes go down.'
  - affirmation: cloud-controller-manager facultatif
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/components.md
    citation: '[cloud-controller-manager](/docs/concepts/architecture/#cloud-controller-manager) (optional)'
  - affirmation: 'CCM : nœuds, routes, load balancers'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/architecture/_index.md
    citation: '- Route controller: For setting up routes in the underlying cloud infrastructure

  - Service controller: For creating, updating and deleting cloud provider load balancers'
  - affirmation: 'CCM node controller : machine supprimée dans le cloud'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/architecture/_index.md
    citation: "- Node controller: For checking the cloud provider to determine if a node has been\n  deleted in the cloud after it stops responding"
  - affirmation: CCM scalable horizontalement
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/architecture/_index.md
    citation: 'You can scale

  horizontally (run more than one copy) to improve performance or to help tolerate failures.'
  - affirmation: 'AKS : etcd dans le plan de contrôle géré'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/planned-maintenance.md
    citation: Use `default` if you want to control the upgrade schedule for AKS control plane components (such as API Server, ETCD, etc.)
  - affirmation: 'kubelet : conteneurs des PodSpecs en marche et en bonne santé'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/glossary/kubelet.md
    citation: ensures that the containers described in those
  - affirmation: 'kubelet : ne gère pas les conteneurs hors Kubernetes'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/glossary/kubelet.md
    citation: The kubelet doesn't manage containers which were not created by
  - affirmation: kube-proxy facultatif
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/components.md
    citation: '[kube-proxy](/docs/concepts/architecture/#kube-proxy) (optional)'
  - affirmation: 'kube-proxy : règles réseau sur les nœuds'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/glossary/kube-proxy.md
    citation: maintains network rules on nodes.
  - affirmation: iptables par défaut, futur nftables
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/networking/virtual-ips.md
    citation: but a future version of Kubernetes will change the default to `nftables`.
  - affirmation: IPVS déprécié depuis 1.35
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/networking/virtual-ips.md
    citation: '{{< feature-state for_k8s_version="v1.35" state="deprecated" >}}'
  - affirmation: runtime de conteneurs, CRI
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/overview/components.md
    citation: '[Container runtime](/docs/concepts/architecture/#container-runtime)'
  - affirmation: 'boucle de réconciliation : état désiré / état réel'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/architecture/controller.md
    citation: controller(s) for that resource are responsible for making the current state come closer to that desired state.
  - affirmation: aucun composant ne parle à etcd sauf l'apiserver ; sauvegarde des objets et volumes sur AKS
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/architecture/_index.md
    manuel: schéma et conseil de la note ; l'architecture de la doc montre etcd derrière kube-apiserver
```
