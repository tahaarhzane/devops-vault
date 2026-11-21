# Vérification — OpenShift/catalogue-api-sur-openshift.md

Double vérification de [catalogue-api-sur-openshift.md](../../OpenShift/catalogue-api-sur-openshift.md).

Note nouvelle (O4). Sources : openshift-docs (enterprise-4.22), manifestes de cluster-ingress-operator et cluster-dns-operator (release-4.22), sclorg/postgresql-container (master), doc Kubernetes des NetworkPolicy.

Retiré ou reformulé pendant la vérification :
- `port.targetPort` de la Route : non sourcé ici, retiré (la Route vise le Service) ;
- nom du certificat par défaut (`*.apps.<cluster>`) : non sourcé, retiré ;
- label du routeur « nécessaire en réseau de l'hôte » : reformulé d'après le manifeste du namespace ;
- « secret global déjà configuré à l'installation » : non sourcé, réduit ;
- ports 53 et 5353 tous deux autorisés pour le DNS : la doc Kubernetes ne définit pas si la traduction d'adresse du Service a lieu avant ou après la NetworkPolicy.

```yaml
note: OpenShift/catalogue-api-sur-openshift.md
verifie_le: 2026-11-03
verifications:
  - affirmation: oc new-project ; créateur admin
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/about-project-creation.adoc
    citation: The API server then assigns the requesting user to the `admin` role for that project.
  - affirmation: plage d'UID du projet
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-pre-allocated-values.adoc
    citation: Admission looks for the `openshift.io/sa.scc.uid-range` annotation to populate
  - affirmation: restricted-v2 refuse un runAsUser hors plage
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-example.adoc
    citation: A container or pod that requests a specific user ID will be accepted by
  - affirmation: 'sans runAsUser : premier UID de la plage'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-example.adoc
    citation: In the end, a container will have `runAsUser` equal to the first value of the range that is
  - affirmation: 'restricted-v2 : drop ALL, seccomp, pas d''escalade'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: '* `allowPrivilegeEscalation` must be unset or set to `false` in security contexts.'
  - affirmation: 'exemple 1 : runAsUser 10001, emptyDir /tmp, FS en lecture seule'
    source: Kubernetes/exemples/01-deployment-annote.md
    manuel: 'relu dans l''exemple 1 : runAsUser/runAsGroup 10001, readOnlyRootFilesystem: true, emptyDir pour /tmp'
  - affirmation: 'exemple 4 : image postgres:18.6, UID 999, fsGroup 999, variables POSTGRES_*'
    source: Kubernetes/exemples/04-statefulset-postgres.md
    manuel: 'relu dans l''exemple 4 : runAsUser/runAsGroup/fsGroup 999, POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB, sondes pg_isready'
  - affirmation: 'secret de registre : lier ou référencer dans le Pod'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/create-and-link-pull-secrets-con.adoc
    citation: you link it to a service account or reference it directly from the pod
  - affirmation: oc create secret docker-registry
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/creating-pull-secrets.adoc
    citation: $ oc create secret docker-registry <pull_secret_name> \
  - affirmation: image Red Hat rhel9/postgresql-18
    source: https://raw.githubusercontent.com/sclorg/postgresql-container/master/README.md
    citation: '`registry.redhat.io/rhel9/postgresql-18`'
  - affirmation: variables POSTGRESQL_USER, _PASSWORD, _DATABASE
    source: https://raw.githubusercontent.com/sclorg/postgresql-container/master/18/root/usr/share/container-scripts/postgresql/README.md
    citation: '**`POSTGRESQL_DATABASE`**'
  - affirmation: POSTGRESQL_ADMIN_PASSWORD
    source: https://raw.githubusercontent.com/sclorg/postgresql-container/master/18/root/usr/share/container-scripts/postgresql/README.md
    citation: '**`POSTGRESQL_ADMIN_PASSWORD`**'
  - affirmation: données /var/lib/pgsql/data
    source: https://raw.githubusercontent.com/sclorg/postgresql-container/master/18/root/usr/share/container-scripts/postgresql/README.md
    citation: '**`/var/lib/pgsql/data`**'
  - affirmation: port 5432
    source: https://raw.githubusercontent.com/sclorg/postgresql-container/master/18/Dockerfile.rhel9
    citation: EXPOSE 5432
  - affirmation: 'fix-permissions : GID 0 en lecture-écriture'
    source: https://raw.githubusercontent.com/sclorg/postgresql-container/master/18/root/usr/libexec/fix-permissions
    citation: Recursively fix permissions on the given directories to allow GID=0
  - affirmation: fix-permissions appliqué aux répertoires de données
    source: https://raw.githubusercontent.com/sclorg/postgresql-container/master/18/Dockerfile.rhel9
    citation: /usr/libexec/fix-permissions /var/lib/pgsql /run/postgresql
  - affirmation: UID du volume monté
    source: https://raw.githubusercontent.com/sclorg/postgresql-container/master/18/root/usr/share/container-scripts/postgresql/README.md
    citation: matches the user UID or name which is running inside the container.
  - affirmation: Route edge
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/nw-ingress-creating-an-edge-route-with-a-custom-certificate.adoc
    citation: This configuration terminates encryption at the Ingress Controller before forwarding traffic to the destination pod.
  - affirmation: 'insecureEdgeTerminationPolicy: Redirect'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/nw-ingress-edge-route-default-certificate.adoc
    citation: '      insecureEdgeTerminationPolicy: Redirect'
  - affirmation: certificat par défaut si pas de certificat
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/nw-ingress-edge-route-default-certificate.adoc
    citation: '`spec.tls`:: To use the default certificate, the route should not specify `spec.certificate`.'
  - affirmation: Ingress marcherait aussi
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/nw-ingress-creating-a-route-via-an-ingress.adoc
    citation: '{product-title} automatically manages the lifecycle of the corresponding route objects'
  - affirmation: label du routeur, préféré avec OVN-Kubernetes
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/nw-networkpolicy-multitenant-isolation.adoc
    citation: '`policy-group.network.openshift.io/ingress: ""` is the preferred namespace selector label for OVN-Kubernetes.'
  - affirmation: namespace openshift-ingress porte le label
    source: https://raw.githubusercontent.com/openshift/cluster-ingress-operator/release-4.22/pkg/manifests/assets/router/namespace.yaml
    citation: '    policy-group.network.openshift.io/ingress: ""'
  - affirmation: routeur en réseau de l'hôte sur site
    source: https://raw.githubusercontent.com/openshift/cluster-ingress-operator/release-4.22/pkg/manifests/assets/router/namespace.yaml
    citation: '# network and host ports for the "HostNetwork" endpoint publishing strategy,'
  - affirmation: 'DNS : namespace openshift-dns'
    source: https://raw.githubusercontent.com/openshift/cluster-dns-operator/release-4.22/pkg/manifests/assets/dns/namespace.yaml
    citation: '  name: openshift-dns'
  - affirmation: 'Pods DNS : port 5353'
    source: https://raw.githubusercontent.com/openshift/cluster-dns-operator/release-4.22/pkg/manifests/assets/dns/daemonset.yaml
    citation: '- containerPort: 5353'
  - affirmation: 'Service DNS : port 53 vers le port dns'
    source: https://raw.githubusercontent.com/openshift/cluster-dns-operator/release-4.22/pkg/manifests/assets/dns/service.yaml
    citation: '    targetPort: dns'
  - affirmation: 'traduction avant ou après la NetworkPolicy : non défini'
    source: https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md
    citation: it is not defined whether this happens before or
  - affirmation: OVN-Kubernetes applique les NetworkPolicy (plugin par défaut)
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/networking/ovn_kubernetes_network_provider/about-ovn-kubernetes.adoc
    citation: OVN-Kubernetes is the default networking solution for {product-title} and {sno} deployments.
  - affirmation: annotation openshift.io/scc
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-requiring.adoc
    citation: View the value of the pod's `openshift.io/scc` annotation
  - affirmation: 'anyuid : n''importe quel UID'
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/security-context-constraints-about.adoc
    citation: '| Provides all features of the `restricted` SCC, but allows users to run with any UID and any GID.'
  - affirmation: secret de tirage global
    source: https://raw.githubusercontent.com/openshift/openshift-docs/enterprise-4.22/modules/images-update-global-pull-secret.adoc
    manuel: 'module « images-update-global-pull-secret » de la doc 4.22 : secret de tirage global du cluster'
  - affirmation: jeton ACR par dépôt
    source: https://raw.githubusercontent.com/MicrosoftDocs/azure-management-docs/main/articles/container-registry/container-registry-token-based-repository-permissions.md
    manuel: 'page ACR « token-based repository permissions » lue le 2026-11-21 : jetons limités à des dépôts'
```
