# Transmission retardée DXY -> or H1 — rapport (2026-12-27)
Hypothèse figée avant test : HYPOTHESE_DXY_H1.md,
SHA256 3fd301a2effbc72646e22c760bd267d4782269defb68010560610fee5e98d037,
déposée sur GitHub muse/dxy-transmission-h1/ avant toute mesure.

## Étape 1 — données DXY : fiables et synchronisables, avec un trou 2023
- Source : HistData UDXUSD (US Dollar Index) M1 ASCII, fichiers annuels
  2019-2025, téléchargés via le paquet histdata, SHA256 archivés
  (data_hashes.json). Tronqué à 2025-06-30 à la lecture.
  Dukascopy écarté : 429 rate-limit au premier appel.
- 1 967 014 minutes, 331 doublons (heure dupliquée aux changements
  d'heure, dédupliqués), 0 NaN, 0 incohérence OHLC, 34 minutes à
  |rendement| > 0,5 % (toutes des publications macro identifiables).
- Fuseau : timestamps en heure locale America/New_York, DST inclus
  (preuve : doublons au retour à l'heure standard ; minutes CPI à
  08:30 fichier été comme hiver). Convertis en serveur UTC+2.
  Sans anticipation : la clôture H1 DXY de l'heure signal est connue
  avant l'entrée or à l'ouverture H1 suivante.
- Synchronisation vérifiée : corrélation rendements H1 DXY/or
  contemporaine -0,370, décalages ±1h : -0,038 / -0,012. Minutes CPI
  alignées (15:30 serveur hiver, 14:30 été, or et DXY même minute).
- Niveaux validés contre Yahoo DX-Y.NYB quotidien : corrélation
  0,9993 sur 1 634 jours, écart médian 0,15 point (niveau CFD
  légèrement décalé, rendements fidèles).
- Trou de couverture : mars-juillet 2023, heures de session US
  largement absentes (379 bougies H1 de fenêtre signal manquantes
  sur 18 392, dont 335 en 2023). Conséquence : moins de signaux
  2023, pas d'anticipation. Placebo soumis au même trou.

## Étape 2 — mesure (2019-02-01 -> 2025-06-30, périodes vues)
Coûts séparés : (a) spread or observé seul ; (b) commission
vérifiable = 0 (rapports MetaQuotes-Demo : zéro commission + swap,
swap non applicable en intraday ; tarif prop firm futur inconnu,
rien inventé) donc (b) = (a) ; (c) stress scénario +0,60 $/oz.

### Hypothèse
| Capital | Coût | Net | PF | Trades | R/trade | R/an | IC95 R | Verrou 8 % |
|---|---|---|---|---|---|---|---|---|
| 10k | spread | -7,39 % | 0,80 | 230 | -0,144 | -5,2 | [-0,30;+0,02] | oui 2020 |
| 10k | stress | -8,20 % | 0,64 | 128 | -0,352 | -7,0 | [-0,56;-0,14] | oui 2019 |
| 25k | spread | -7,73 % | 0,87 | 534 | -0,100 | -8,3 | [-0,20;0,00] | oui 2023 |
| 25k | stress | -8,20 % | 0,68 | 223 | -0,311 | -10,8 | [-0,47;-0,14] | oui 2020 |
| 50k | spread | -0,82 % | 0,99 | 839 | -0,059 | -7,7 | [-0,14;+0,02] | non |
| 50k | stress | -8,02 % | 0,76 | 485 | -0,246 | -18,6 | [-0,36;-0,14] | oui 2022 |

Par année (50k, spread seul, sumR) : 2019 -4,0 ; 2020 -33,0 ;
2021 +2,7 ; 2022 -10,8 ; 2023 -16,7 ; 2024 -12,8 ; 2025 H1 +25,5.
Win rate 32-37 %, SL médian 4,1-5,6 $/oz, coût médian spread seul
0,066-0,082 R (au-dessus de la cible 0,05 : entrer à contre-sens de
l'impulsion place l'entrée près du swing, SL plus court qu'en
breakout or). Fréquence 131 trades/an à 50k.

### Placebo DXY décalé d'un jour
| Capital | Coût | Net | PF | Trades | R/trade | R/an | Verrou |
|---|---|---|---|---|---|---|---|
| 10k | spread | -7,97 % | 0,78 | 222 | -0,141 | -4,9 | oui |
| 25k | spread | -7,50 % | 0,81 | 398 | -0,138 | -8,6 | oui |
| 50k | spread | -7,83 % | 0,80 | 677 | -0,109 | -11,5 | oui |
| 50k | stress | -8,06 % | 0,66 | 387 | -0,314 | -19,0 | oui |

Diagnostic sans verrou 50k : hypothèse -0,059 R/trade spread seul
(-0,197 stress), placebo -0,117 (-0,277 stress). L'hypothèse est
moins mauvaise que le placebo (~+0,06 R/trade d'écart), mais les
deux sont négatifs et l'IC95 de l'hypothèse inclut zéro même sans
stress. Le signal directionnel existe peut-être faiblement ; il ne
paie ni le spread, ni a fortiori le stress.

## Contraintes
Risque max observé 0,350 %, jamais de lot forcé ; RR 2 par
construction ; DD jour max 0,41 % ; verrou DD total 8 % atteint
dans 11 scénarios sur 12 = échec, protection fonctionnelle.
Critère "prometteur" fixé avant test : NON atteint sur tous les
points (espérance après stress négative, IC incluant zéro sans
stress, R/an négatifs contre ~34 requis). Aucun EA codé.

## Comparaisons
- Mantis V9 (Rinx) : +2,03 %/2 ans, PF 1,10 sur 2019-2020. Ici,
  2019-2020 sont les pires années (-37 R cumulés à 50k spread
  seul) : la version H1 impulsion/range ne reproduit même pas le
  modeste résultat Mantis, et l'étendre à 2021-2025 ne sauve rien.
  Pas de doublon, mais même conclusion : insuffisant.
- Breakout or H1 seul (témoin) : +0,047 R/trade spread seul.
  Conditionner au DXY à contre-sens dégrade à -0,059 : l'or suit
  le dollar contemporainement (corr -0,37), il ne le rattrape pas
  avec retard exploitable à cette échelle ; entrer contre
  l'impulsion revient à parier contre la continuation, comme le
  sweep-rejet M15 déjà rejeté.
- Le +25,5 R de 2025 H1 est un régime vu, pas une validation :
  ne pas sélectionner la période après coup.

## Verdict
Hypothèse rejetée sous les contraintes. Pas d'EA, pas de gel,
protocole pré-2019 non exécuté, données pré-2019 intactes.
