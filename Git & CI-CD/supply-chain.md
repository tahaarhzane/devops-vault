---
titre: Sécurité de la chaîne d'approvisionnement (SLSA, provenance, SBOM, signature, dépendances)
domaine: Git & CI-CD
tags: [supply-chain, slsa, sbom, provenance, attestation, sigstore, notation, acr, aks, dependabot]
derniere_revision: 2026-11-20
---

# Sécurité de la chaîne d'approvisionnement

## Contexte

L'image `catalogue-api` qui tourne sur AKS est le produit d'une chaîne : du code relu, des
dépendances tirées d'Internet, un build, un registre, un déploiement. Chaque maillon peut
être attaqué : une action GitHub compromise qui vide les secrets (incident
`tj-actions/changed-files`, mars 2025, voir le [pipeline](pipeline-github-actions-aks.md)),
une dépendance piégée, une image remplacée dans le registre.

Sécuriser la chaîne, c'est **produire des preuves** à chaque étape (qui a construit quoi, à
partir de quoi, avec quels composants) et les **vérifier** avant d'utiliser l'artefact.

## Notes

### 🗺️ Vue d'ensemble

![Sécuriser la chaîne d'approvisionnement de catalogue-api](assets/supply-chain.svg)

### 🧭 SLSA : un vocabulaire et des niveaux

**SLSA** (*Supply-chain Levels for Software Artifacts*, prononcé « salsa ») est un cadre de
sécurité de la source au service. La version **1.2** (novembre 2025) est organisée en
**pistes** (*tracks*), chacune avec ses niveaux.

**Piste Build** : la confiance dans la **provenance**, c'est-à-dire qui a construit
l'artefact, avec quel processus et quelles entrées.

| Niveau | Exigence | Protège contre |
|---|---|---|
| Build L0 | aucune | — |
| **Build L1** | une provenance existe | les erreurs ; facile à contourner ou falsifier |
| **Build L2** | provenance **signée**, produite par une plateforme de build **hébergée** | la falsification **après** le build |
| **Build L3** | plateforme de build **durcie** | la falsification **pendant** le build |

**Piste Source** (nouvelle en 1.2) : la confiance dans la façon dont une révision du code a
été créée.

| Niveau | Exigence |
|---|---|
| Source L1 | utiliser un système de gestion de versions |
| Source L2 | conserver l'historique des changements et produire une provenance de la source |
| Source L3 | faire appliquer les contrôles techniques de l'organisation |
| Source L4 | exiger une revue de code |

Pour `catalogue-api` : branche `main` protégée, revue obligatoire en pull request
([règles de branches](git-fondamentaux.md)), push forcé bloqué.

### 📦 Les dépendances

**Dependabot** ouvre des pull requests de mise à jour, y compris pour les actions des
workflows, l'image de base du `Dockerfile` et les charts Helm dépendants :

```yaml
# .github/dependabot.yml du dépôt catalogue-api
version: 2
updates:
  - package-ecosystem: "github-actions"   # versions des actions de .github/workflows
    directory: "/"
    schedule:
      interval: "weekly"
  - package-ecosystem: "docker"           # image de base du Dockerfile
    directory: "/"
    schedule:
      interval: "weekly"
  - package-ecosystem: "helm"             # dépendances du chart
    directory: "/charts/catalogue-api"
    schedule:
      interval: "weekly"
```

| Outil | Rôle |
|---|---|
| **revue des dépendances** (*dependency review*) | dans une PR qui touche un manifeste ou un fichier de verrouillage, montre les dépendances ajoutées ou changées (indirectes comprises) et leurs vulnérabilités connues |
| **verrouillage des actions** | épinglage sur SHA, ou fichier `actions.lock` ([GitHub Actions](github-actions.md)) |

### 🧾 Le SBOM

Un **SBOM** (*Software Bill of Materials*) est la liste des composants d'un artefact :
paquets, versions, licences. Quand une vulnérabilité est publiée, il dit en quelques
secondes quelles images la contiennent.

| | SPDX | CycloneDX |
|---|---|---|
| Chez GitHub | export du graphe de dépendances d'un dépôt au format SPDX | accepté par l'API de soumission de dépendances |
| `anchore/sbom-action` (Syft) | `spdx-json` (par défaut), `spdx` | `cyclonedx-json`, `cyclonedx` |

> [!NOTE]
> Le SBOM du **dépôt** (graphe de dépendances) et celui de l'**image** ne sont pas les
> mêmes : l'image contient aussi les paquets de l'image de base. Pour l'image, on scanne
> l'image construite.

### ✍️ Provenance et signature : les attestations GitHub

Une **attestation d'artefact** GitHub est une déclaration **signée** de provenance : le
workflow, le dépôt, le commit, l'événement déclencheur, tirés du jeton OIDC du job. Elle
peut aussi accompagner un SBOM. GitHub signe avec **Sigstore** : l'instance publique (avec
journal de transparence public) pour les dépôts publics, l'instance de GitHub (sans
journal public) pour les dépôts privés.

| Résultat | Niveau SLSA |
|---|---|
| attestation produite par un workflow sur runner hébergé | **Build L2** |
| build fait dans un **workflow réutilisable** partagé, isolé du workflow appelant | **Build L3** |

Le job `build` du [pipeline](pipeline-github-actions-aks.md), complété :

```yaml
  build:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      id-token: write          # jeton OIDC : Azure ET signature Sigstore
      attestations: write      # enregistrer l'attestation dans GitHub
    steps:
      # … checkout, azure/login, az acr login, setup-buildx (comme dans le pipeline)
      - id: push
        uses: docker/build-push-action@v7
        with:
          context: .
          push: true
          tags: ${{ env.IMAGE }}:${{ steps.tag.outputs.tag }}

      - uses: actions/attest@v4                  # provenance SLSA de l'image
        with:
          subject-name: ${{ env.IMAGE }}         # acrboutique.azurecr.io/catalogue-api, sans tag
          subject-digest: ${{ steps.push.outputs.digest }}
          push-to-registry: true                 # stockée aussi dans ACR, liée à l'image

      - uses: anchore/sbom-action@v0             # SBOM de l'image construite
        with:
          image: ${{ env.IMAGE }}@${{ steps.push.outputs.digest }}
          format: spdx-json
          output-file: sbom.spdx.json

      - uses: actions/attest@v4                  # SBOM attesté
        with:
          subject-name: ${{ env.IMAGE }}
          subject-digest: ${{ steps.push.outputs.digest }}
          sbom-path: sbom.spdx.json
          push-to-registry: true
```

Vérifier, avant de déployer (dans le job `deploy`, ou à la main) :

```bash
gh attestation verify oci://acrboutique.azurecr.io/catalogue-api@sha256:… -R contoso/catalogue-api
# l'attestation SBOM : préciser son type de prédicat
gh attestation verify oci://acrboutique.azurecr.io/catalogue-api@sha256:… -R contoso/catalogue-api \
  --predicate-type https://spdx.dev/Document/v2.3
```

> [!IMPORTANT]
> **Disponibilité** : sur les offres Free, Pro et Team, les attestations ne sont possibles
> que pour les dépôts **publics** ; pour un dépôt privé, il faut GitHub Enterprise Cloud.

### 🔏 Signer pour Azure : Notation

Côté Azure, Microsoft s'appuie sur le **Notary Project** et son outil **Notation** pour
signer et vérifier les artefacts OCI (images, SBOM, charts Helm) dans ACR :

| Fournisseur de clés | Certificats |
|---|---|
| **Azure Key Vault** | gérés par vous : émission, rotation, expiration |
| **Artifact Signing** | gérés par le service : certificats de courte durée émis automatiquement |

```bash
notation sign --signature-format cose --id "$KEY_ID" --plugin azure-kv "$IMAGE"   # IMAGE par digest
notation verify "$IMAGE"
```

> [!WARNING]
> **Docker Content Trust** (DCT) dans ACR sera **retiré le 31 mars 2028** : Microsoft
> oriente vers le Notary Project.

### 🛡️ Vérifier au déploiement

| Où | Outil | État |
|---|---|---|
| dans le pipeline, avant `helm upgrade` | `gh attestation verify`, `notation verify` | disponible ; le plus simple |
| à l'admission dans AKS | **Image Integrity** (Ratify + Azure Policy) | **préversion** : Notation comme seul vérificateur, effet **Audit** seulement (n'empêche pas le déploiement) |
| à l'admission, tout cluster | **Kyverno** (vérification de signatures d'images) | voir [admission et politiques](../Kubernetes/admission-politiques.md) |

Dans tous les cas, déployer l'image **par digest** (`catalogue-api@sha256:…`) : un tag peut
être déplacé vers une autre image, un digest désigne un contenu précis, celui qui a été
signé.

### ⚠️ Points de vigilance

> [!WARNING]
> - **Une preuve non vérifiée ne protège de rien** : une attestation n'est utile que si
>   une étape suivante la vérifie et bloque en cas d'échec.
> - **Une attestation n'est pas un certificat de sécurité** : elle dit d'où vient l'image
>   et comment elle a été construite, pas qu'elle est sans faille. La politique (quel
>   dépôt, quel workflow, quelle branche sont acceptés) reste à définir.
> - **Signer ce qui est livré**, pas tout : les images publiées et déployées, pas chaque
>   build de test.
> - **Vérifier par digest** : signer `catalogue-api:2.4.1` puis déployer le tag laisse la
>   porte ouverte à un tag déplacé.
> - **Image Integrity d'AKS est en préversion et en audit** : il signale, il ne bloque
>   pas. Bloquer demande Kyverno (ou une vérification dans le pipeline).
> - **Le pipeline lui-même** fait partie de la chaîne : actions épinglées ou verrouillées,
>   `permissions` minimales, pas de secrets longue durée ([GitHub Actions](github-actions.md)).

## Références

- [SLSA 1.2 : pistes](https://slsa.dev/spec/v1.2/tracks)
- [SLSA 1.2 : piste Build, niveaux](https://slsa.dev/spec/v1.2/build-track-basics)
- [SLSA 1.2 : piste Source](https://slsa.dev/spec/v1.2/source-requirements)
- [SLSA 1.2 : nouveautés](https://slsa.dev/spec/v1.2/whats-new)
- [GitHub : attestations d'artefacts](https://docs.github.com/actions/concepts/security/artifact-attestations)
- [GitHub : produire et vérifier des attestations](https://docs.github.com/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations)
- [GitHub : options de Dependabot](https://docs.github.com/code-security/reference/supply-chain-security/dependabot-options-reference)
- [GitHub : revue des dépendances](https://docs.github.com/code-security/concepts/supply-chain-security/dependency-review)
- [GitHub : exporter un SBOM](https://docs.github.com/code-security/how-tos/secure-your-supply-chain/establish-provenance-and-integrity/export-dependencies-as-sbom)
- [anchore/sbom-action](https://github.com/anchore/sbom-action)
- [Azure : signer et vérifier des artefacts OCI](https://learn.microsoft.com/azure/container-registry/overview-sign-verify-artifacts)
- [Azure : signer une image avec Notation et Key Vault](https://learn.microsoft.com/azure/container-registry/container-registry-tutorial-sign-build-push)
- [Azure : retrait de Docker Content Trust](https://learn.microsoft.com/azure/container-registry/container-registry-content-trust)
- [AKS : Image Integrity (préversion)](https://learn.microsoft.com/azure/aks/image-integrity)
