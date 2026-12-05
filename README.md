# Projet — Attaque par force brute et contre-mesures

Projet de design 4A S7 · Groupe de 4 · Application web pédagogique

## Objectif

Construire une petite application web avec une page de connexion, montrer
concrètement comment un outil automatisé peut deviner les mots de passe
**en local uniquement**, puis mettre en place et expliquer les protections.
Le fil conducteur imposé par le sujet : **passer du risque à la solution**.

Les quatre points notés :

1. Une application web avec une page de login et une authentification basique.
2. Une démonstration de l'attaque par force brute sur notre propre application.
3. Une analyse des risques liés aux mots de passe faibles.
4. Trois contre-mesures : CAPTCHA, verrouillage de compte, double authentification (2FA).

## Idée centrale

Une seule application, dans laquelle **chaque protection s'active ou se
désactive par un réglage** (par exemple `CAPTCHA=on`, `LOCKOUT=off`, `2FA=on`).

- Pour la démo : on lance le même script d'attaque avec tout désactivé
  (il trouve le mot de passe), puis avec chaque protection activée (il échoue).
  C'est la preuve concrète demandée par le sujet.
- Pour le travail en groupe : chacun avance sur sa partie sans bloquer les autres.

## Stack technique

| Élément | Choix |
|---|---|
| Backend | Flask (Python) |
| Base de données | SQLite |
| Mots de passe | hachés avec **bcrypt** |
| 2FA | **pyotp** + QR code pour Google Authenticator |
| CAPTCHA | généré en local (librairie `captcha`), pour marcher sans Internet |
| Limitation des tentatives | Flask-Limiter |
| Script d'attaque | Python + `requests` |

## Contrat de l'API (figé dès le départ)

Tout le monde dépend de ce format, donc on ne le change plus :

```
POST http://127.0.0.1:5000/login
Champs du formulaire : username, password

Réponses JSON :
  succès  : {"success": true}
  échec   : {"success": false, "error": "..."}
  erreurs possibles plus tard : "locked", "captcha_required", "2fa_required"
```

## Répartition des rôles

Chaque membre porte **un des quatre piliers du sujet**, pour une répartition
équilibrée au compte rendu. Chacun garde ses captures et rédige sa propre
section du rapport.

| Qui | Pilier | Livrable |
|---|---|---|
| HATHOUTI Mohammed Taha | Application + intégration | App Flask + SQLite, authentification, journal des tentatives, assemblage des contre-mesures, coordination |
| KADRI KASMI Imane | Interface de connexion | Page de login, page du code 2FA, page admin, dashboard des tentatives |
| ELKHADRAJ Yahia | Risques des mots de passe faibles | Section du rapport (entropie, temps de cassage, conséquences) + jeu de comptes de test |
| ALAKHOUCH Yassir | Démonstration de l'attaque | Script de test, wordlist, mesures (tentatives/s, temps), scénario de démo avec/sans protection |

## Planning

Tout est bouclé le **dimanche 13 décembre**, pour laisser la semaine
d'examens (14–18) libre.

- **Sa 5 – Di 7** : les trois coéquipiers livrent leur morceau (bornés au
  week-end, pour être libres pendant la prépa aux exams du 7 au 13).
- **Di 7 – Ve 11** : Taha branche les contre-mesures sur le backend, fait
  tourner la démo.
- **Me 9 – Di 13** : rapport, slides, vidéo de démonstration.
- **Di 13** : relecture et rendu.

## Organisation et suivi

- **Dépôt git** : géré par Taha. Les coéquipiers n'utilisent pas git ; ils
  envoient leur partie (fichiers) à Taha, qui les intègre et versionne le tout.
- **Échanges** : WhatsApp pour le groupe, avec un point régulier (fait / à
  faire / bloqué).
- **Suivi des tâches** : le tableur du groupe (Gantt + rôles).

## Livrables attendus

- L'application web fonctionnelle.
- Le script de démonstration de l'attaque (avec avertissement « usage
  pédagogique, local uniquement »).
- Le rapport : fonctionnement de l'attaque, risques, protections et leur efficacité.
- Une démonstration (vidéo ou présentation live) montrant l'attaque puis les protections.

## Règles à respecter

- **Tests en local uniquement.** Aucune attaque sur un site réel ou public.
- Le but est de **comprendre et d'expliquer**, pas d'attaquer.
- Le script affiche un avertissement d'usage pédagogique au démarrage.
