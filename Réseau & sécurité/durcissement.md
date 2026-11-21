---
titre: Durcissement Linux et conteneurs (utilisateurs, capabilities, seccomp, images minimales)
domaine: Réseau & sécurité
tags: [durcissement, linux, conteneur, capabilities, seccomp, apparmor, selinux, user-namespaces, distroless, securite]
derniere_revision: 2026-11-21
---

# Durcissement Linux et conteneurs

## Contexte

Un conteneur n'est pas une machine virtuelle : c'est un **processus Linux** que le noyau
isole et limite. Si l'application est compromise, ce sont les réglages de ce processus qui
décident jusqu'où l'attaquant peut aller : lire le nœud, charger un module noyau, ouvrir des
sockets brutes, ou rien de tout cela.

[securite-pod.md](../Kubernetes/securite-pod.md) détaille le `securityContext` côté
Kubernetes et Pod Security Admission. Cette note remonte d'un cran : les mécanismes Linux
derrière ces champs, et les images minimales.

## Notes

### 🗺️ Vue d'ensemble

![Durcir un conteneur, couche par couche](assets/durcissement.svg)

### 🧱 Ce qu'est un conteneur pour le noyau

| Mécanisme | Rôle |
|---|---|
| **namespaces** | donnent au processus sa **propre vue** d'une ressource globale (processus, réseau, montages, utilisateurs…) ; ses changements ne sont visibles que des membres du namespace |
| **cgroups** | regroupent les processus pour **limiter et mesurer** leur usage des ressources (CPU, mémoire…), c'est ce que règlent `requests` et `limits` |

L'isolation repose donc sur le **noyau partagé** du nœud : chaque privilège laissé au
processus est un moyen d'agir sur ce noyau.

### 👤 L'utilisateur : pas root

Un processus d'UID 0 (root) **contourne toutes les vérifications de permissions** du noyau.

| Réglage | Effet |
|---|---|
| `runAsNonRoot: true`, `runAsUser` | le processus tourne sous un utilisateur ordinaire ; le manifeste l'emporte sur l'image |
| **user namespace** (`hostUsers: false`) | le processus peut être root (UID 0) **dans** son namespace, mais garde un UID ordinaire sur le nœud : privilégié dedans, **sans privilège dehors** |

Les user namespaces sont **stables** depuis Kubernetes 1.36. Sur OpenShift, la SCC
`restricted-v3` les impose ([SCC](../OpenShift/scc.md)).

### 🔑 Les capabilities : découper les pouvoirs de root

Depuis Linux 2.2, les privilèges de root sont découpés en **capabilities** activables une
par une. Un runtime de conteneurs n'en accorde qu'un sous-ensemble par défaut (pour CRI-O :
`CHOWN`, `DAC_OVERRIDE`, `FSETID`, `FOWNER`, `SETGID`, `SETUID`, `SETPCAP`,
`NET_BIND_SERVICE`, `KILL`).

```yaml
securityContext:
  capabilities:
    drop: ["ALL"]                 # retirer tout, y compris le sous-ensemble du runtime
    # add: ["NET_BIND_SERVICE"]   # seulement si le processus doit écouter sous le port 1024
```

| Capability | Pourquoi la craindre |
|---|---|
| `CAP_SYS_ADMIN` | une capability « surchargée » : de nombreuses opérations d'administration y sont regroupées |
| `CAP_NET_ADMIN` | modifier la pile réseau (routes, règles) |
| `CAP_NET_RAW` | sockets brutes (`RAW`, `PACKET`) |

### 🧪 seccomp : filtrer les appels système

**seccomp** limite les **appels système** qu'un processus peut faire vers le noyau : il
enferme ses privilèges dans un bac à sable. Le profil `RuntimeDefault` est celui que fournit
le runtime ; `Unconfined` n'applique aucun filtre.

```yaml
securityContext:
  seccompProfile:
    type: RuntimeDefault          # profil du runtime ; Localhost pour un profil maison
```

Le kubelet peut appliquer `RuntimeDefault` **par défaut** à toutes les charges, au lieu de
`Unconfined`.

### 🛡️ AppArmor et SELinux

Deux mécanismes de **contrôle d'accès obligatoire** (MAC) : ils complètent les permissions
classiques par utilisateur et groupe en confinant un programme à un ensemble limité de
ressources, d'après un **profil** (AppArmor) ou des **labels** (SELinux, celui d'OpenShift
et de RHCOS).

### 🚫 Pas d'escalade, pas de privilège

| Réglage | Effet |
|---|---|
| `allowPrivilegeEscalation: false` | pose `no_new_privs` : un binaire setuid ne donne pas plus de droits (vaut `true` si absent) |
| `readOnlyRootFilesystem: true` | le système de fichiers de l'image est en lecture seule ; écrire seulement dans des volumes prévus (`emptyDir`) |
| **jamais `privileged: true`** | un conteneur privilégié reçoit **toutes** les capabilities et **annule** seccomp, AppArmor et SELinux ; à réserver à l'administration du nœud (pile réseau, matériel) |

Le niveau **Restricted** des Pod Security Standards impose : utilisateur non root, `drop:
ALL` (seul `NET_BIND_SERVICE` peut être rajoutée), pas d'escalade de privilèges, profil
seccomp explicite (`Unconfined` et l'absence de profil interdits). L'[exemple
1](../Kubernetes/exemples/01-deployment-annote.md) du fil rouge s'y conforme.

### 📦 Des images minimales

| Image | Contient |
|---|---|
| distribution complète (`debian`, environ 124 Mio) | shell, gestionnaire de paquets, outils |
| `alpine` (environ 5 Mio) | une distribution réduite, avec shell |
| **distroless** (`gcr.io/distroless/static-debian13`, environ 2 Mio) | **seulement** l'application et ses dépendances d'exécution : ni shell, ni gestionnaire de paquets |

Moins de contenu, c'est moins de choses à exploiter, des **analyses de vulnérabilités plus
lisibles** et une provenance plus simple à établir ([chaîne d'approvisionnement](../Git%20%26%20CI-CD/supply-chain.md)).
Les images distroless existent en variantes `nonroot` (utilisateur non root) et `debug`
(avec un shell busybox, pour le dépannage). Sans shell, l'`ENTRYPOINT` s'écrit en forme
**tableau**, sinon le runtime le préfixe d'un shell absent.

```dockerfile
# Construction en deux étapes : outils de build d'un côté, image minimale de l'autre
FROM golang:1.25 AS build
WORKDIR /src
COPY . .
RUN CGO_ENABLED=0 go build -o /catalogue-api ./cmd/api

FROM gcr.io/distroless/static-debian13:nonroot
COPY --from=build /catalogue-api /catalogue-api
ENTRYPOINT ["/catalogue-api"]
```

> [!TIP]
> Sans shell, `kubectl exec … sh` ne marche plus : c'est voulu. Pour dépanner, un
> **conteneur éphémère** (`kubectl debug`) apporte ses propres outils
> ([dépannage](../Kubernetes/operations-troubleshooting.md)).

### 🖥️ Le nœud

| Mesure | Sur AKS |
|---|---|
| système minimal | **Azure Linux** : seulement les paquets nécessaires aux conteneurs, surface d'attaque réduite, noyau durci par Microsoft |
| mises à jour | canal d'OS des nœuds `NodeImage` ou `SecurityPatch` ([architecture AKS](../Azure/aks-architecture.md)) |

### ⚠️ Points de vigilance

> [!WARNING]
> - **`privileged: true` « pour tester »** : il annule tous les autres réglages. À
>   proscrire hors des agents d'infrastructure qui en ont réellement besoin.
> - **`allowPrivilegeEscalation` absent** vaut `true` : l'écrire explicitement à `false`.
> - **Ajouter `SYS_ADMIN`** pour débloquer un outil : c'est presque donner root.
> - **`Unconfined`** pour seccomp : refusé par le niveau Restricted ; partir de
>   `RuntimeDefault` et ne s'en écarter qu'avec un profil `Localhost` précis.
> - **Image avec shell et outils** en production : autant d'outils offerts à un attaquant.
>   Construire en deux étapes, livrer une image minimale.
> - **Un réglage dans l'image n'est pas une garantie** : le `USER` d'une image se contourne ;
>   l'imposer dans le manifeste (`runAsNonRoot`), et le faire vérifier à l'admission.

## Références

- [Kubernetes : contraintes de sécurité du noyau Linux](https://kubernetes.io/docs/concepts/security/linux-kernel-security-constraints/)
- [Kubernetes : configurer un contexte de sécurité](https://kubernetes.io/docs/tasks/configure-pod-container/security-context/)
- [Kubernetes : seccomp](https://kubernetes.io/docs/tutorials/security/seccomp/)
- [Kubernetes : AppArmor](https://kubernetes.io/docs/tutorials/security/apparmor/)
- [Kubernetes : user namespaces](https://kubernetes.io/docs/concepts/workloads/pods/user-namespaces/)
- [Kubernetes : Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/)
- [Linux : capabilities(7)](https://man7.org/linux/man-pages/man7/capabilities.7.html)
- [Linux : namespaces(7)](https://man7.org/linux/man-pages/man7/namespaces.7.html), [user_namespaces(7)](https://man7.org/linux/man-pages/man7/user_namespaces.7.html), [cgroups(7)](https://man7.org/linux/man-pages/man7/cgroups.7.html)
- [Images distroless](https://github.com/GoogleContainerTools/distroless)
- [AKS : Azure Linux](https://learn.microsoft.com/azure/aks/use-azure-linux)
