# Vérification — Concepts transverses/rbac.md

Double vérification de [rbac.md](../../Concepts transverses/rbac.md).

Re-vérification C1 (note écrite avant la mise en place des fiches).

Corrections apportées pendant la vérification :
- verbe `approve` : il porte sur la ressource `signers` (groupe `certificates.k8s.io`), avec `update` sur `certificatesigningrequests/approval` ; la note le plaçait sur `certificatesigningrequests/approval` ;
- deny assignments Azure : « applications managées » non confirmé par la doc actuelle, retiré (exemple conservé : Deployment Stacks) ;
- `--admin` sur AKS : « donne system:masters » non sourcé, remplacé par ce que dit la doc (certificat administrateur qui contourne Entra ID).

```yaml
note: Concepts transverses/rbac.md
verifie_le: 2026-11-03
verifications:
  - affirmation: autorisateurs consultés dans l'ordre ; premier oui ou non décisif ; tous sans avis = refus
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/authorization.md
    citation: 'If any authorizer _approves_ or _denies_ a request, that decision is immediately

  returned and no other authorizer is consulted. If all modules have _no opinion_

  on the request, then the request is denied.'
  - affirmation: refus = 403
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/authorization.md
    citation: the API server rejects the request and responds with an HTTP 403 (Forbidden)
  - affirmation: 'RBAC : droits purement additifs, pas de règle de refus'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    citation: Permissions are purely additive (there are no "deny" rules).
  - affirmation: resourceNames sans effet sur create
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    citation: For **create**, this limitation is because the name of the new object may not be known at authorization time.
  - affirmation: nonResourceURLs
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    citation: '- nonResourceURLs: ["/healthz", "/healthz/*"] # ''*'' in a nonResourceURL is a suffix glob match'
  - affirmation: 'pods/log : sous-ressource à nommer'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    citation: 'resources: ["pods", "pods/log"]'
  - affirmation: roleRef immuable ; kubectl auth reconcile
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    citation: and handles deleting and recreating binding objects if required to change the role they refer to.
  - affirmation: 'view : pas de Secrets'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    citation: This role does not allow viewing Secrets, since reading
  - affirmation: 'edit : Secrets et ServiceAccounts'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    citation: However, this role allows accessing Secrets and running Pods as any ServiceAccount in
  - affirmation: 'admin : ni quotas ni namespace'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    citation: This role does not allow write access to resource quota or to the namespace itself.
  - affirmation: rôles par défaut réconciliés au démarrage
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    citation: '### Auto-reconciliation'
  - affirmation: 'agrégation : label aggregate-to-view'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    citation: '    rbac.authorization.k8s.io/aggregate-to-view: "true"'
  - affirmation: verbes escalate / bind
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/rbac.md
    citation: permission to perform the `escalate` verb on `roles` or `clusterroles` resources in the
  - affirmation: approve sur signers + update sur certificatesigningrequests/approval
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/certificate-signing-requests.md
    citation: '* Verbs: `approve`, group: `certificates.k8s.io`, resource: `signers`'
  - affirmation: update sur certificatesigningrequests/approval
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/certificate-signing-requests.md
    citation: '* Verbs: `update`, group: `certificates.k8s.io`, resource: `certificatesigningrequests/approval`'
  - affirmation: impersonate
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/user-impersonation.md
    citation: 'verbs: ["impersonate"]'
  - affirmation: 'system:masters : à éviter, contourne tout'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/rbac-good-practices.md
    citation: Avoid adding users to the `system:masters` group.
  - affirmation: 'nodes/proxy : accès à l''API du kubelet'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/rbac-good-practices.md
    citation: Users with access to the `nodes/proxy` sub-resource have rights to the Kubelet API,
  - affirmation: 'jokers : aussi les ressources futures'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/rbac-good-practices.md
    citation: which are created in the future.
  - affirmation: 'system:unauthenticated : à revoir'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/rbac-good-practices.md
    citation: Review bindings for the `system:unauthenticated` group and remove them where possible
  - affirmation: list et watch révèlent les Secrets
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/rbac-good-practices.md
    citation: It is also important to note that `list` and `watch` access also effectively allow for users to reveal the Secret contents.
  - affirmation: 'créer des workloads : ServiceAccounts du namespace'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/rbac-good-practices.md
    citation: to create workloads also implicitly grants the API access levels of any service account in that
  - affirmation: pas d'objet User
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/authentication.md
    citation: _Kubernetes does not have objects which represent normal user accounts._
  - affirmation: kubectl auth whoami
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/reference/access-authn-authz/authentication.md
    citation: 'For convenience, the `kubectl auth whoami` subcommand is also available:'
  - affirmation: 'AKS : sujet Group = objectId'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/kubernetes-rbac-entra-id.md
    citation: '# Replace the placeholder below with the group''s objectId (GUID)'
  - affirmation: 'AKS : get-credentials demande un rôle Azure (Cluster User Role)'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/kubernetes-rbac-entra-id.md
    citation: --role "Azure Kubernetes Service Cluster User Role"
  - affirmation: 'AKS : Azure RBAC pour Kubernetes, rôles Reader/Writer par namespace'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/entra-id-authorization.md
    citation: You can create the Azure Kubernetes Service RBAC Reader and Azure Kubernetes Service RBAC Writer role assignments scoped to a specific namespace within the cluster
  - affirmation: 'AKS : --admin contourne Entra ID'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-aks-docs/main/articles/aks/entra-id-control-plane-authentication.md
    citation: This credential is a certificate-based kubeconfig that bypasses Microsoft Entra.
  - affirmation: 'Azure : quatre niveaux de portée, hérités vers le bas'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/scope-overview.md
    citation: Lower levels inherit role permissions from higher levels.
  - affirmation: 'Azure : deny assignments créées par Azure, pas à la main'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/deny-assignments.md
    citation: You can't directly create your own deny assignments. Deny assignments are created and managed by Azure.
  - affirmation: 'Azure : Deployment Stack crée une deny assignment'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/deny-assignments.md
    citation: You can specify deny settings when creating a deployment stack, which creates a deny assignment that the deployment stack resources own.
  - affirmation: 'Azure : DataActions = plan de données'
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-docs/main/articles/role-based-access-control/role-definitions.md
    citation: '| `DataActions`</br>`dataActions` | Array of strings that specifies the data plane actions that the role allows to be performed to your data within that object. |'
  - affirmation: 'OpenShift : oc adm policy add-role-to-user'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/main/modules/rbac-adding-roles.adoc
    citation: $ oc adm policy add-role-to-user <role> <user> -n <project>
  - affirmation: 'OpenShift : verbe use sur les SCC'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/main/modules/security-context-constraints-rbac.adoc
    citation: $ oc create role <role-name> --verb=use --resource=scc --resource-name=<scc-name> -n <namespace>
```
