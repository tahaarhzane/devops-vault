# Vérification — Kubernetes/exemples/07-rbac.md

Double vérification de [07-rbac.md](../../Kubernetes/exemples/07-rbac.md).

Re-vérification (note écrite avant la mise en place des fiches).

Corrections apportées pendant la vérification :
- `replicasets` : « kubectl rollout status lit les ReplicaSets » est faux (le code ne lit que le Deployment) ; ce sont l'attente de Helm (`--wait`, les deux stratégies) et `kubectl rollout history` qui les lisent ;
- comptes locaux AKS : activés par défaut, et après leur désactivation il faut faire tourner les certificats du cluster pour révoquer ceux déjà distribués ;
- liens AKS mis à jour (pages renommées).

```yaml
note: Kubernetes/exemples/07-rbac.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'Role : toujours dans un namespace'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    citation: A Role always sets permissions within a particular {{< glossary_tooltip text="namespace" term_id="namespace" >}};
  - affirmation: 'ClusterRole dans un RoleBinding : droits limités au namespace du binding'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    citation: can reference a ClusterRole and bind that ClusterRole to the namespace of the RoleBinding.
  - affirmation: 'ClusterRoleBinding : tout le cluster'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    citation: To grant permissions across a whole cluster, you can use a ClusterRoleBinding.
  - affirmation: pas d'objet User
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/authentication.md
    citation: _Kubernetes does not have objects which represent normal user accounts._
  - affirmation: kubelogin pour l'authentification Entra ID
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/entra-id-control-plane-authentication.md
    citation: Clusters running Kubernetes 1.24 or later automatically use the `kubelogin` exec-plugin format
  - affirmation: sujet Group = objectId du groupe Entra
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/kubernetes-rbac-entra-id.md
    citation: '# Replace the placeholder below with the group''s objectId (GUID)'
  - affirmation: sous-ressource pods/log à nommer
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    citation: 'resources: ["pods", "pods/log"]'
  - affirmation: 'roleRef immuable : supprimer et recréer'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    citation: If you try to change a binding's `roleRef`, you get a validation error. If you do want to change the `roleRef` for a binding, you need to remove the binding object and create a replacement.
  - affirmation: kubectl auth reconcile supprime et recrée le binding
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    citation: and handles deleting and recreating binding objects if required to change the role they refer to.
  - affirmation: Helm stocke les Releases dans des Secrets par défaut ; HELM_DRIVER configmap
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/topics/advanced.mdx
    citation: By default, release information is stored in Secrets in the
  - affirmation: HELM_DRIVER=configmap
    source: https://raw.githubusercontent.com/helm/helm-www/main/docs/topics/advanced.mdx
    citation: '`HELM_DRIVER` to `configmap`.'
  - affirmation: 'Helm 4 : défaut secret si HELM_DRIVER vide'
    source: https://raw.githubusercontent.com/helm/helm/v4.3.1/pkg/action/action.go
    citation: 'case "secret", "secrets", "":'
  - affirmation: 'attente Helm (legacy) : lit le ReplicaSet du Deployment'
    source: https://raw.githubusercontent.com/helm/helm/v4.3.1/pkg/kube/ready.go
    citation: newReplicaSet, err := deploymentutil.GetNewReplicaSet(currentDeployment, c.client.AppsV1())
  - affirmation: 'attente Helm (watcher, kstatus) : lecteur de ReplicaSets'
    source: https://raw.githubusercontent.com/fluxcd/cli-utils/main/pkg/kstatus/polling/statusreaders/default.go
    citation: deploymentStatusReader := NewDeploymentResourceReader(mapper, replicaSetStatusReader)
  - affirmation: kubectl rollout history lit les ReplicaSets
    source: https://raw.githubusercontent.com/kubernetes/kubernetes/master/staging/src/k8s.io/kubectl/pkg/polymorphichelpers/history.go
    citation: allRSs, err := getDeploymentReplicaSets(h.c.AppsV1(), namespace, name)
  - affirmation: kubectl rollout status ne lit que le Deployment
    source: https://raw.githubusercontent.com/kubernetes/kubernetes/master/staging/src/k8s.io/kubectl/pkg/polymorphichelpers/rollout_status.go
    citation: if deployment.Spec.Replicas != nil && deployment.Status.UpdatedReplicas < *deployment.Spec.Replicas {
  - affirmation: 'view : pas de Secrets'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    citation: This role does not allow viewing Secrets, since reading
  - affirmation: 'view : pas de rôles ni bindings'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    citation: It does not allow viewing roles or role bindings.
  - affirmation: 'edit : Secrets et Pods sous n''importe quel ServiceAccount'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    citation: However, this role allows accessing Secrets and running Pods as any ServiceAccount in
  - affirmation: 'admin : rôles et bindings du namespace'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    citation: including the ability to create roles and role bindings within the namespace.
  - affirmation: 'admin : Secrets'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    manuel: admin agrège edit (ClusterRoles agrégés, section « Aggregated ClusterRoles ») ; il donne donc au moins les droits d'edit, Secrets compris
  - affirmation: 'cluster-admin : tout'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    citation: When used in a <b>RoleBinding</b>, it gives full control over every resource in the role binding's namespace, including the namespace itself.
  - affirmation: ClusterRole pour les ressources cluster (nodes)
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    citation: 'Because ClusterRoles are cluster-scoped, you can also use them to grant access to:'
  - affirmation: 'anti-escalade : escalate'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    citation: permission to perform the `escalate` verb on `roles` or `clusterroles` resources in the
  - affirmation: 'anti-escalade : bind'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    citation: (at the same scope as the role binding) *or* if you have been authorized to perform the `bind` verb on the referenced role.
  - affirmation: escalate à réserver
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/rbac-good-practices.md
    citation: users with this right can effectively escalate their privileges.
  - affirmation: --as et --as-group
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/user-impersonation.md
    citation: kubectl drain mynode --as=superman --as-group=system:masters
  - affirmation: verbe impersonate
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/user-impersonation.md
    citation: 'verbs: ["impersonate"]'
  - affirmation: kubectl auth whoami
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/authentication.md
    citation: 'For convenience, the `kubectl auth whoami` subcommand is also available:'
  - affirmation: 'créer des workloads : accès implicite aux Secrets et ServiceAccounts'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/rbac-good-practices.md
    citation: implicitly grants access to many other resources in that namespace, such as Secrets, ConfigMaps, and
  - affirmation: list et watch révèlent le contenu des Secrets
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/rbac-good-practices.md
    citation: It is also important to note that `list` and `watch` access also effectively allow for users to reveal the Secret contents.
  - affirmation: comptes locaux activés par défaut, porte dérobée --admin
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/local-accounts.md
    citation: When you deploy an AKS cluster, local accounts are enabled by default. Even when you enable RBAC or Microsoft Entra integration, `--admin` access still exists as a non-auditable backdoor option.
  - affirmation: --admin contourne Entra
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/entra-id-control-plane-authentication.md
    citation: This credential is a certificate-based kubeconfig that bypasses Microsoft Entra.
  - affirmation: az aks update --disable-local-accounts
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/entra-id-control-plane-authentication.md
    citation: az aks update --resource-group $RESOURCE_GROUP --name $CLUSTER_NAME --disable-local-accounts
  - affirmation: 'après désactivation : faire tourner les certificats'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/local-accounts.md
    citation: the administrator must [rotate the cluster certificates](certificate-rotation.md) to revoke certificates they might have had access to.
  - affirmation: az aks rotate-certs
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/certificate-rotation.md
    citation: '[`az aks rotate-certs`](/cli/azure/aks#az-aks-rotate-certs)'
  - affirmation: 'Azure RBAC : rôles Reader / Writer, portée namespace possible'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/entra-id-authorization.md
    citation: You can create the Azure Kubernetes Service RBAC Reader and Azure Kubernetes Service RBAC Writer role assignments scoped to a specific namespace within the cluster
  - affirmation: Role de la CI cohérent avec le fil rouge (chart, HPA, PDB, HTTPRoute ; Secret hors CI)
    source: Kubernetes/exemples/02-deployment-helm.md
    manuel: 'relu dans les exemples 1, 2, 5, 6 et 10 : objets du chart, HPA et PDB de l''exemple 6, Ingress/HTTPRoute de l''exemple 5, Secret géré par External Secrets'
  - affirmation: kubectl auth can-i --subresource
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    manuel: syntaxe de kubectl auth can-i (--subresource, --list, -A) relue dans l'aide kubectl ; résultats attendus déduits des rôles de la note
```
