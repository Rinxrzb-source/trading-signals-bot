# Hypothèse figée avant test — transmission retardée DXY -> or, H1
Date de gel : 2026-12-27. Aucun résultat mesuré avant ce gel.
Distincte de Mantis V9 (Rinx, 2019-2020, +2,03 %/2 ans, PF 1,10) :
ici impulsion H1 définie par cassure de range, échelle H1, intraday.

## Mécanisme
Les flux macro se transmettent d'abord au change (DXY), ensuite au métal
coté en USD. Une impulsion H1 du dollar précède un ajustement de l'or en
sens inverse sur les heures suivantes.

## Règles exactes (aucun paramètre libre après gel)
- Données or : XAUUSD M1 bid/ask Market-Data-Lab commit 9d19afba,
  serveur UTC+2 fixe. Données DXY : HistData UDXUSD M1 ASCII, timestamps
  heure locale America/New_York (DST inclus, vérifié sur jours CPI),
  convertis en serveur UTC+2. Périodes vues 2019-01-01 -> 2025-06-30,
  warmup janvier 2019, trading dès 2019-02-01. Pré-2019 non consulté.
- Bougie signal H1 or, heure de début serveur 7..17 incluses, semaine.
- Impulsion DXY : clôture H1 DXY (même heure serveur, >=30 minutes)
  strictement au-delà du range des 20 bougies H1 DXY précédentes
  (max des highs / min des lows, bougie signal exclue). Garde qualité :
  bougie DXY précédente à <= 3 h (évite les ranges périmés après trou).
- Sens : impulsion DXY haussière -> SELL or ; baissière -> BUY or.
- Entrée : ouverture H1 suivante, premier M1 or dans les 5 minutes,
  prix exécutable (ask si buy, bid si sell).
- SL : swing des 5 dernières H1 or incluant la bougie signal
  (min des lows si buy, max des highs si sell). Distance exigée
  0,5x a 2,5x ATR14 H1 or, sinon pas de trade.
- TP : 2R. Sortie forcée 22:00 serveur le même jour. Max 1 trade/jour.
  Sorties M1 adverse-first, gap SL au prix d'ouverture adverse.
- Risque : 0,35 % du solde, lots arrondis au plancher (pas 0,01,
  plafond 0,10), refus si lot minimal dépasse le risque. RR >= 1,3
  par construction (TP 2R). DD journalier stop 2,5 %, DD total
  verrou 8 %.
- Placebo figé : même protocole, série DXY décalée de +24 h
  (signal lu sur la bougie DXY de la veille à la même heure).
- Bras témoin cité, non remesuré : breakout or H1 sans condition DXY,
  +0,047 R/trade spread seul, -0,03 a -0,05 R avec stress.

## Coûts en trois couches
(a) spread or réellement observé (bid/ask) ; (b) commissions
vérifiables : rapports MetaQuotes-Demo = zéro commission + swap,
swap non applicable en intraday, tarif prop firm futur inconnu,
aucune commission inventée ; (c) scénario de stress supplémentaire
+0,60 $/oz, présenté comme scénario, pas comme frais constaté.

## Critère "prometteur" fixé avant test
Espérance après stress > 0 ET IC95 bootstrap (IID, 10000 tirages,
graine 42, sur trades 25k) excluant zéro ET placebo nettement
inférieur ET trajectoire compatible ~34 R/an (objectif +12 %
annualisés à 0,35 %). Sinon : pas d'EA, échec honnête rapporté.
Si atteint : EA + gel + protocole pré-2019 déposé non exécuté.
