# OpenShift

Notes techniques sur OpenShift : spécificités par rapport à Kubernetes vanilla, opérateurs, routes, projets.

## Sommaire

### 🧭 Bases

- [differences-kubernetes.md](differences-kubernetes.md) — OpenShift 4.22 face à Kubernetes :
  RHCOS et CRI-O, projets, Routes (edge, passthrough, reencrypt), SCC, registre intégré et
  ImageStreams, builds, DeploymentConfig déprécié, `oc`, OAuth, OVN-Kubernetes, supervision
  intégrée

### 🔒 Sécurité

- [scc.md](scc.md) — Security Context Constraints : SCC fournies (`restricted-v2`, `-v3`,
  `nonroot-v2`, `anyuid`…), choix par l'admission, UID tiré de la plage du projet, images
  pour UID arbitraire, attribution par RBAC, coexistence avec Pod Security Admission, user
  namespaces, le fil rouge face aux SCC

### ⚙️ Opérateurs

- [operators-olm.md](operators-olm.md) — opérateurs du cluster (Cluster Version Operator,
  `ClusterOperator`) et optionnels : OLM classique (CatalogSource, Subscription,
  InstallPlan, CSV, OperatorGroup) et OLM v1 (ClusterCatalog, ClusterExtension, droits par
  ServiceAccount)

### 🧵 Fil rouge

- [catalogue-api-sur-openshift.md](catalogue-api-sur-openshift.md) — les exemples 1 à 5
  portés sur OpenShift 4.22 : projet, secret de registre, UID laissé à OpenShift, image
  PostgreSQL de Red Hat, Route edge, NetworkPolicy du routeur et du DNS, vérifications
