# Vérification — Kubernetes/stockage.md

Double vérification de [stockage.md](../../Kubernetes/stockage.md).

Re-vérification R2 (note écrite avant la mise en place des fiches).

Corrections apportées pendant la vérification :
- « Azure Disk est zone-bound » : vrai pour un disque LRS ; les classes intégrées d'AKS créent des disques ZRS sur un cluster en zones depuis 1.29 ; `WaitForFirstConsumer` ajouté comme cause normale de `Pending` ;
- PVC d'un StatefulSet « jamais supprimés » : vrai par défaut seulement ; `persistentVolumeClaimRetentionPolicy` stable depuis 1.32 ;
- réduction d'un PVC : « souvent pas » remplacé par « jamais » (Kubernetes ne le permet pas).

```yaml
note: Kubernetes/stockage.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'emptyDir : vit avec le Pod'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/storage/volumes.md
    citation: When a Pod is removed from a node for any reason, the data in the `emptyDir` is deleted permanently.
  - affirmation: 'hostPath : risques'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/storage/volumes.md
    citation: Using the `hostPath` volume type presents many security risks.
  - affirmation: 'PV : ressource du cluster, provisionnement statique ou dynamique'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/storage/persistent-volumes.md
    citation: A _PersistentVolume_ (PV) is a piece of storage in the cluster that has been provisioned by an administrator or dynamically provisioned using [Storage Classes](/docs/concepts/storage/storage-classes/).
  - affirmation: 'PVC : demande de stockage'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/storage/persistent-volumes.md
    citation: A _PersistentVolumeClaim_ (PVC) is a request for storage by a user.
  - affirmation: 'RWOP : un seul Pod'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/storage/persistent-volumes.md
    citation: the volume can be mounted as read-write by a single Pod. Use ReadWriteOncePod
  - affirmation: 'RWO : un nœud, plusieurs Pods du nœud'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/storage/persistent-volumes.md
    citation: running on the same node. For single pod access, please see ReadWriteOncePod.
  - affirmation: 'StorageClass : reclaimPolicy Delete par défaut'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/storage/storage-classes.md
    citation: 'If no `reclaimPolicy` is specified when a

  StorageClass object is created, it will default to `Delete`.'
  - affirmation: 'Retain : PV « released », pas réutilisable tel quel'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/storage/persistent-volumes.md
    citation: and the volume is considered "released". But it is not yet available for
  - affirmation: Recycle déprécié
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/storage/persistent-volumes.md
    citation: The `Recycle` reclaim policy is deprecated.
  - affirmation: pas de réduction d'un PVC
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/storage/persistent-volumes.md
    citation: Kubernetes does not support shrinking a PVC to less than its current size.
  - affirmation: 'AKS : ZRS sur cluster en zones depuis 1.29'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/concepts-storage.md
    citation: Effective starting with Kubernetes version 1.29, in Azure Kubernetes Service (AKS) clusters deployed across multiple availability zones, this storage class utilizes Azure Premium zone-redundant storage (ZRS) to create managed disks.
  - affirmation: 'AKS : WaitForFirstConsumer'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/create-volume-azure-disk.md
    citation: 'The default storage classes use `volumeBindingMode: WaitForFirstConsumer` class.'
  - affirmation: 'Azure Disk : pas de RWX ; Azure Files : RWX'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/concepts-storage.md
    manuel: 'doc AKS concepts-storage : Azure Disk en ReadWriteOnce, Azure Files partagé entre nœuds ; relu'
  - affirmation: rétention des PVC d'un StatefulSet
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/controllers/statefulset.md
    citation: The optional `.spec.persistentVolumeClaimRetentionPolicy` field controls if
  - affirmation: StatefulSetAutoDeletePVC stable depuis 1.32
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/command-line-tools-reference/feature-gates/StatefulSetAutoDeletePVC.md
    citation: '- stage: stable defaultValue: true fromVersion: "1.32"'
```
