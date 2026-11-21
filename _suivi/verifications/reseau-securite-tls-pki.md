# Vérification — Réseau & sécurité/tls-pki.md

Double vérification de [tls-pki.md](../../Réseau & sécurité/tls-pki.md).

Note nouvelle (S3). Sources : exigences de base du CA/Browser Forum (cabforum/servercert), site de Let's Encrypt (letsencrypt/website), docs de cert-manager (cert-manager/website). Les RFC ne sont pas joignables ici.

Retiré ou reformulé pendant la vérification :
- « chaîne incomplète : marche dans certains navigateurs qui l'ont en cache » : non sourcé, retiré ;
- clé racine hors ligne : précisé « chez Let's Encrypt » ;
- exemple de Gateway complété d'un listener HTTP sur le port 80, nécessaire au défi HTTP-01 selon la doc de cert-manager ;
- schéma : frise des durées dessinée en segments (défaut de chevauchement corrigé).

```yaml
note: Réseau & sécurité/tls-pki.md
verifie_le: 2026-11-03
verifications:
  - affirmation: 'racine : clé hors ligne (Let''s Encrypt)'
    source: https://raw.githubusercontent.com/letsencrypt/website/main/content/en/certificates.md
    citation: Our root key material is kept safely offline.
  - affirmation: intermédiaires signent les certificats des abonnés
    source: https://raw.githubusercontent.com/letsencrypt/website/main/content/en/certificates.md
    citation: We issue end-entity certificates to subscribers from the intermediates described in the next section.
  - affirmation: certificat livré avec une chaîne d'intermédiaires
    source: https://raw.githubusercontent.com/letsencrypt/website/main/content/en/certificates.md
    citation: that certificate comes as part of a "chain" that also includes one or more intermediates.
  - affirmation: contenu d'un certificat (noms, clé, validité, signature)
    source: https://raw.githubusercontent.com/cabforum/servercert/main/docs/BR.md
    manuel: 'notions X.509 de base (période de validité, noms couverts) : définitions « Validity Period » du BR et dnsNames de cert-manager ; formulation de synthèse'
  - affirmation: 'magasin de confiance : seulement des CA contrôlées'
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/trust/README.md
    citation: A trust store must contain only CAs you control.
  - affirmation: pas de CA publique comme magasin de confiance
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/trust/README.md
    citation: anyone with a certificate from that CA could then authenticate to your
  - affirmation: 'avant 2026-03-15 : 398 jours'
    source: https://raw.githubusercontent.com/cabforum/servercert/main/docs/BR.md
    citation: Subscriber Certificates issued before 2026-03-15 SHOULD NOT have a Validity Period greater than 397 days and MUST NOT have a Validity Period greater than 398 days.
  - affirmation: '2026-03-15 : 200 jours'
    source: https://raw.githubusercontent.com/cabforum/servercert/main/docs/BR.md
    citation: Subscriber Certificates issued on or after 2026-03-15 and before 2027-03-15 SHOULD NOT have a Validity Period greater than 199 days and MUST NOT have a Validity Period greater than 200 days.
  - affirmation: '2027-03-15 : 100 jours'
    source: https://raw.githubusercontent.com/cabforum/servercert/main/docs/BR.md
    citation: Subscriber Certificates issued on or after 2027-03-15 and before 2029-03-15 SHOULD NOT have a Validity Period greater than 99 days and MUST NOT have a Validity Period greater than 100 days.
  - affirmation: '2029-03-15 : 47 jours'
    source: https://raw.githubusercontent.com/cabforum/servercert/main/docs/BR.md
    citation: '| 2029-03-15 | [6.3.2](#632-certificate-operational-periods-and-key-pair-usage-periods) | Maximum validity period of Subscriber Certificates is 47 days. |'
  - affirmation: 'Let''s Encrypt : 90 jours'
    source: https://raw.githubusercontent.com/letsencrypt/website/main/content/en/docs/faq.md
    citation: Our default certificates are valid for 90 days.
  - affirmation: 'Let''s Encrypt : 6 jours sur option'
    source: https://raw.githubusercontent.com/letsencrypt/website/main/content/en/docs/faq.md
    citation: Subscribers can opt in to short-lived certificates which are valid for six days.
  - affirmation: renouveler tous les 60 jours
    source: https://raw.githubusercontent.com/letsencrypt/website/main/content/en/docs/faq.md
    citation: We recommend renewing 90 day certificates every 60 days and six day certificates every three days.
  - affirmation: ARI
    source: https://raw.githubusercontent.com/letsencrypt/website/main/content/en/docs/integration-guide.md
    citation: We recommend [checking ACME Renewal Information]
  - affirmation: dernier tiers
    source: https://raw.githubusercontent.com/letsencrypt/website/main/content/en/docs/integration-guide.md
    citation: As a backstop to ARI, we recommend renewing certificates automatically when they have a third of their total lifetime left.
  - affirmation: fin des courriels d'expiration
    source: https://raw.githubusercontent.com/letsencrypt/website/main/content/en/docs/expiration-emails.md
    citation: Let's Encrypt has [ended its email expiration service]
  - affirmation: 'HTTP-01 : .well-known'
    source: https://raw.githubusercontent.com/letsencrypt/website/main/content/en/docs/challenge-types.md
    citation: server at `http://<YOUR_DOMAIN>/.well-known/acme-challenge/<TOKEN>`.
  - affirmation: 'HTTP-01 : port 80'
    source: https://raw.githubusercontent.com/letsencrypt/website/main/content/en/docs/challenge-types.md
    citation: The HTTP-01 challenge can only be done on port 80.
  - affirmation: 'HTTP-01 : pas de joker'
    source: https://raw.githubusercontent.com/letsencrypt/website/main/content/en/docs/challenge-types.md
    citation: '- This challenge cannot be used to issue wildcard certificates.'
  - affirmation: 'DNS-01 : plus complexe, jokers'
    source: https://raw.githubusercontent.com/letsencrypt/website/main/content/en/docs/challenge-types.md
    citation: It also allows you to issue wildcard certificates.
  - affirmation: 'TLS-ALPN-01 : port 80 indisponible ; pas de joker'
    source: https://raw.githubusercontent.com/letsencrypt/website/main/content/en/docs/challenge-types.md
    citation: '- It works if port 80 is unavailable to you.'
  - affirmation: cert-manager v1.21
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/usage/certificate.md
    manuel: 'git ls-remote --tags https://github.com/cert-manager/cert-manager le 2026-11-21 : dernière version stable v1.21.3'
  - affirmation: 'Issuer : namespacé'
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/concepts/issuer.md
    citation: An `Issuer` is a namespaced resource, and it is not possible to issue
  - affirmation: 'ClusterIssuer : tout le cluster'
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/concepts/issuer.md
    citation: namespaces, you should consider creating a `ClusterIssuer` resource.
  - affirmation: serveur ACME de production
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/configuration/acme/README.md
    citation: '    server: https://acme-v02.api.letsencrypt.org/directory'
  - affirmation: 'privateKeySecretRef : compte ACME'
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/configuration/acme/README.md
    citation: '# Secret resource that will be used to store the account''s private key.'
  - affirmation: solveur HTTP-01 par gatewayHTTPRoute
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/configuration/acme/http01/README.md
    citation: '          gatewayHTTPRoute:'
  - affirmation: 'Gateway : listener port 80'
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/configuration/acme/http01/README.md
    citation: Gateway, as long as it has a listener on port 80.
  - affirmation: annotation cert-manager.io/cluster-issuer sur la Gateway
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/usage/gateway.md
    citation: The annotations `cert-manager.io/issuer` or `cert-manager.io/cluster-issuer`
  - affirmation: Certificate nommé d'après le Secret, dnsNames depuis hostname
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/usage/gateway.md
    citation: The `dnsNames` field is set with
  - affirmation: Gateway API à activer
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/usage/gateway.md
    citation: '  --set config.gatewayAPI.enabled=true'
  - affirmation: renouvellement aux 2/3 par défaut
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/usage/certificate.md
    citation: By default this will be 2/3 through the X.509 certificate's duration.
  - affirmation: durée par défaut 90 jours
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/usage/certificate.md
    citation: Default value for `spec.duration` is 90 days.
  - affirmation: renewBefore, renewBeforePercentage
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/usage/certificate.md
    citation: '`spec.duration` and `spec.renewBefore`/`spec.renewBeforePercentage` fields on a `Certificate` can be used'
  - affirmation: duration > renewBefore
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/usage/certificate.md
    citation: It is also required that `spec.duration` > `spec.renewBefore`.
  - affirmation: boucle de renouvellement
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/usage/certificate.md
    citation: '`duration` as this can lead to a renewal loop'
  - affirmation: 'spec.renewal : fenêtres, Disabled'
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/usage/certificate.md
    citation: '- `Disabled`: disables automatic renewal for the `Certificate`.'
  - affirmation: distribuer la CA à part ; trust-manager
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/trust/README.md
    citation: Download the CA out of band and store it in a `Secret` or `ConfigMap` separate from the `Secret` containing the server's private key and certificate.
  - affirmation: ne pas monter le Secret du serveur ; rotation de CA
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/trust/README.md
    citation: Rotating CA certificates safely relies on being able to have both the old and new CA certificates trusted at the same time.
  - affirmation: 'ca.crt : meilleure estimation'
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/faq/README.md
    citation: '`ca.crt` is filled by cert-manager with a "best guess" of what the issuing CA was.'
  - affirmation: ACME n'écrit pas ca.crt
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/trust/README.md
    citation: The ACME issuer never does, so that Secret has no `ca.crt`
  - affirmation: RBAC sur les Secrets TLS
    source: https://raw.githubusercontent.com/cert-manager/website/master/content/docs/trust/README.md
    citation: You should use RBAC to ensure that the `Secret` containing the serving certificate and private key are only accessible to Pods that need it.
  - affirmation: mTLS et certificats courts du mesh
    source: Concepts transverses/service-mesh.md
    manuel: 'relu dans service-mesh.md (vérifié en C4) : certificats X.509 de courte durée par workload'
  - affirmation: gatewayClassName approuting-istio
    source: Concepts transverses/ingress-gateway-api.md
    manuel: classe vérifiée en C2 et E5 (app routing en mode Gateway API)
```
