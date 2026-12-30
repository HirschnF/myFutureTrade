# Recherche: Steuerregeln und Euro-Kurs für Handelsbuch und Steuerreport

- **Abgerufen:** 2026-12-30, ca. 20:00 UTC
- **Auftrag:** Schritt 0, Teil A und B aus [Plan Handelsbuch und Steuerreport](../plaene/2026-12-30_handelsbuch-steuerreport.md). Teil C ist nicht enthalten.
- **Kein Ersatz für Steuerberatung.** „Belegt“ heißt: steht in der Quelle. „Schluss“ heißt: eigene Folgerung.

## Kurzantwort

| Frage | Ergebnis | Sicherheit |
|---|---|---|
| 1 Jahresfrist | Kauftag zählt nicht mit. Letzter steuerpflichtiger Tag ist derselbe Kalendertag im Folgejahr, ab dem Tag danach steuerfrei. | gut belegt |
| 1 Zeitzone | Amtlich nicht geregelt. Vorschlag: deutsche Zeit für Frist und Steuerjahr. | **offen** |
| 2 Freigrenze | 1.000 € ab 2024, bis 2023 600 €. Steuerfrei nur bei **weniger als** 1.000 €, sonst ist alles steuerpflichtig. | amtlich |
| 3 FIFO | Zulässig, je Wallet und darin je Coin. | amtlich |
| 4 Gebühren | Kauf: erhöht die Anschaffungskosten. Verkauf: Werbungskosten. | amtlich, Coin-Gebühr nur teilweise |
| 5 USDT gegen Coin | **Ja, nach der BMF-Linie ist jeder Kauf auch eine Veräußerung von USDT.** USDT braucht eine eigene FIFO-Führung. | Regel amtlich, Anwendung auf USDT ist Schluss |
| 6 Euro-Kurs | Kurs im Zeitpunkt des Handels. Ein Tageskurs geht auch, wenn er immer gleich ermittelt wird. | amtlich |
| 6 Rundung | Im BMF-Schreiben nicht geregelt. | **offen** |
| B Kursquelle | Coinbase Exchange `USDT-EUR`, Alternative Kraken `USDTEUR`. | Technik geprüft, Bedingungen siehe Teil B |

**Achtung 2027:** Ein Entwurf des Finanzministeriums will die Jahresfrist für Käufe **nach dem 31.12.2026** abschaffen. Beschlossen ist nichts. Da die Simulation erst 2027 startet, wären alle ihre Käufe betroffen.

## Belege

### Hauptquelle
**BMF-Schreiben vom 06.03.2025**, GZ IV C 1 - S 2256/00042/064/043, hier „BMF“ mit Randnummer (Rn.).
- Amtlicher Link: [bundesfinanzministerium.de](https://www.bundesfinanzministerium.de/Content/DE/Downloads/BMF_Schreiben/Steuerarten/Einkommensteuer/2025-03-06-einzelfragen-kryptowerte.html). Der Server antwortete bei allen Versuchen mit Fehler 503.
- Vollständig gelesen (34 Seiten) wurde deshalb die [Kopie bei Deubner](https://www.deubner-steuern.de/fileadmin/media/Steuern/downloads/files/kryptowerte_bmf_2025-03-06.pdf). Die Kopie liegt auf einem nichtamtlichen Server.
- **Gültig:** ab Veröffentlichung im Bundessteuerblatt „auf alle offenen Fälle“ (Rn. 106). Es ersetzt das Schreiben vom 10.05.2022. Für Jahre bis 2024 gibt es Erleichterungen bei Kursen und Aufzeichnungen.
- Es bindet die Finanzämter, nicht die Gerichte.

### A1: Jahresfrist, Schaltjahr, Zeitzone
**Belegt**
- Steuerpflichtig, wenn der Zeitraum „nicht mehr als ein Jahr beträgt“: [§ 23 Abs. 1 Satz 1 Nr. 2 EStG](https://www.gesetze-im-internet.de/estg/__23.html) (amtlich, Seite ohne Standdatum), ebenso BMF Rn. 53.
- Der Tag des Ereignisses zählt nicht mit: [§ 187 Abs. 1 BGB](https://www.gesetze-im-internet.de/bgb/__187.html). Die Frist endet am entsprechenden Tag, fehlt er, am Monatsletzten: [§ 188 Abs. 2 und 3 BGB](https://www.gesetze-im-internet.de/bgb/__188.html). Für Steuern gelten diese Regeln über [§ 108 Abs. 1 AO](https://www.gesetze-im-internet.de/ao_1977/__108.html) (alle amtlich).
- Entscheidend ist der Vertragsschluss, nicht die Lieferung: BFH 26.10.2021, IX R 12/20, Rz 14 ([Kopie](https://rewis.io/service/pdf/urteile/nwe-26-10-2021-ix-r-1220.pdf), zu Grundstücken).
- Bei Handelsplattformen ist „auf die dort aufgezeichneten Zeitpunkte abzustellen“ (BMF Rn. 55).
- „Die Veräußerungsfristen … beginnen nach jedem Tausch neu“ (BMF Rn. 55).
- Legale Zeit in Deutschland ist MEZ bzw. MESZ: [§ 4 EinhZeitG](https://www.gesetze-im-internet.de/me_einhg/__4.html) (amtlich).

**Beispiele** (die ersten drei nach [IWW, AStW 04/2025](https://www.iww.de/astw/einkommensteuer/vermeidung-von-teuren-fehlern-fristberechnung-bei-der-veraeusserung-von-kryptowaehrungen-f165994), nicht amtlich)

| Kauf | letzter Tag innerhalb der Frist | steuerfrei ab |
|---|---|---|
| 25.07.2023 | 25.07.2024 | 26.07.2024 |
| 29.02.2024 | 28.02.2025 | 01.03.2025 |
| 28.02.2023 | 28.02.2024 | 29.02.2024 |
| 28.02.2027 (Schluss) | 28.02.2028 | 29.02.2028 |

**Schluss**
- Es zählen ganze Kalendertage, die Uhrzeit spielt für die Frist keine Rolle.
- Für Frist und Steuerjahr wird der UTC-Zeitpunkt in `Europe/Berlin` umgerechnet. Beispiel: Ein Verkauf am 31.12. um 23:30 UTC gehört zum neuen Jahr.
- Fällt das Ende auf ein Wochenende, wird nicht verlängert. § 108 Abs. 3 AO passt nach meinem Verständnis nicht, weil hier keine Handlungsfrist läuft. Eine amtliche Aussage dazu habe ich nicht gefunden.

### A2: Freigrenze
**Belegt**
- Steuerfrei, wenn der Gesamtgewinn „weniger als 1 000 Euro“ beträgt: [§ 23 Abs. 3 Satz 5 EStG](https://www.gesetze-im-internet.de/estg/__23.html).
- „weniger als 1.000 € (bis Veranlagungszeitraum 2023: 600 €)“ (BMF Rn. 53). Grundlage der Erhöhung ist das Wachstumschancengesetz, [BGBl. 2024 I Nr. 108](https://www.recht.bund.de/bgbl/1/2024/108/VO.html), verkündet am 27.03.2024 (Gesetzestext dort nicht geöffnet).
- Gezählt werden **alle** privaten Veräußerungsgeschäfte des Kalenderjahres (BMF Rn. 53).
- Verluste mindern nur Gewinne aus privaten Veräußerungsgeschäften: im selben Jahr, sonst durch Rück- oder Vortrag ([§ 23 Abs. 3 Sätze 7 und 8 EStG](https://www.gesetze-im-internet.de/estg/__23.html)).

**Schluss**
- 999,99 € sind steuerfrei, bei 1.000,00 € ist der ganze Betrag steuerpflichtig.
- Gewinne aus USDT zählen mit (siehe A5). Franks echte Geschäfte fehlen im Report.

### A3: FIFO
**Belegt**
- Grundsatz ist die Einzelbetrachtung. Ist sie nicht möglich, gelten für die Frist die zuerst gekauften Coins als verkauft. Für den Wert gilt dann der Durchschnitt, „aus Vereinfachungsgründen“ ist auch hier FIFO erlaubt (BMF Rn. 61).
- „Es gilt eine walletbezogene Betrachtung.“ Die Methode bleibt, bis der Bestand des Coins in der Wallet ganz verkauft ist. Je Coin besteht ein eigenes Wahlrecht (BMF Rn. 62).
- Die gewählte Methode ist zu dokumentieren (BMF Rn. 103).

**Schluss:** Das simulierte MEXC-Konto ist eine Wallet. FIFO läuft je Coin über dieses Konto. Kommt ein zweites Konto dazu, braucht es eine getrennte Rechnung.

### A4: Gebühren
**Belegt**
- Kauf: Anschaffungskosten sind der Marktkurs „zuzüglich eventuell gezahlter Anschaffungsnebenkosten“ (BMF Rn. 59). Transaktionsgebühren zählen dazu (BMF Rn. 103).
- Verkauf: Transaktionsgebühren „sind als Werbungskosten zu berücksichtigen“ (BMF Rn. 59).
- Werbungskosten sind auf steuerbare und nicht steuerbare Verkäufe aufzuteilen (BMF Rn. 57).
- Wer mit Kryptowerten eine Dienstleistung bezahlt, veräußert sie (BMF Rn. 54 und 60).

**Schluss** (keine doppelte Zählung)
- **Kauf, Gebühr in USDT:** Kosten des Coins = (Kaufbetrag + Gebühr) × Euro-Kurs. Beide USDT-Beträge gelten als veräußert.
- **Verkauf, Gebühr in USDT:** Erlös = Bruttobetrag × Euro-Kurs, Gebühr als Werbungskosten. Der neue USDT-Posten entsteht mit dem Nettobetrag.
- **Kauf, Gebühr im gekauften Coin:** Die Nettomenge trägt die vollen Kosten.
- **Gebühr in einem dritten Coin (etwa MX):** Das wäre eine eigene Veräußerung dieses Coins. Vorschlag: im ersten Plan ablehnen.
- Verteilt sich ein Verkauf auf mehrere Käufe, wird die Gebühr nach Menge aufgeteilt. Das BMF nennt keinen Schlüssel.

**Offen:** Beim Tausch ist jede Gebühr zugleich Kosten der Veräußerung und der Anschaffung. Eine Aufteilung regelt das BMF-Schreiben nicht.

### A5: Ist USDT gegen Coin eine Veräußerung von USDT?
**Antwort: Ja, davon ist nach der BMF-Linie auszugehen.**

**Belegt**
- Ein Kryptowert ist die digitale Darstellung „eines Wertes oder eines Rechts“ auf Blockchain-Technik (BMF Rn. 1).
- Der Tausch von Kryptowerten „in andere Kryptowerte führt demgemäß zu einer Veräußerung“ (BMF Rn. 54, Zitat gekürzt).
- Der BFH sieht es bei Currency Token ebenso, auch beim Umtausch in andere Token: [BFH 14.02.2023, IX R 3/22](https://www.bundesfinanzhof.de/de/entscheidung/entscheidungen-online/detail/STRE202310057/), Leitsatz 1 (amtlich, Streitjahr 2017).
- Bewertung (BMF Rn. 58 und 59): Erlös des hingegebenen Werts = Marktkurs des erhaltenen. Anschaffungskosten des erhaltenen Werts = Marktkurs des hingegebenen.

**Nicht belegt:** Das BMF-Schreiben nennt weder USDT noch „Stablecoin“. Auch die gelesenen Teile des BFH-Urteils tun das nicht.
- Dass USDT unter Rn. 54 fällt, ist ein Schluss aus der weiten Definition in Rn. 1.
- Denkbar bleibt eine Einordnung als Kapitalforderung nach § 20 EStG, weil USDT einen Rückzahlungsanspruch verbriefen könnte (Prüfweg: BMF Rn. 78 und 81 bis 86). Dann gäbe es für USDT keine Jahresfrist. Eine amtliche Entscheidung habe ich nicht gefunden.

**Folgen für das Projekt** (Schluss)
1. **Kauf** BTC mit USDT: Anschaffung von BTC **und** Veräußerung von USDT.
2. **Verkauf** BTC gegen USDT: Veräußerung von BTC **und** Anschaffung eines neuen USDT-Postens. Für ihn beginnt die Jahresfrist neu.
3. USDT-Posten werden wie Coins nach FIFO geführt. Der Report braucht dafür eigene Zeilen in beiden Abschnitten.
4. **Größenordnung:** USDT stand am 15.01.2026 bei etwa 0,86 € (Coinbase) und Ende Dezember 2026 bei etwa 0,94 € (Kraken). Auf 10.000 USDT sind das rund 800 € Gewinn, nur aus dem Euro-Kurs. USDT wegzulassen würde das Ergebnis also deutlich verfälschen.
5. **Startguthaben:** Eine amtliche Regel für fiktives Guthaben gibt es nicht. Vorschlag: so behandeln, als hätte Frank die USDT zum Startzeitpunkt für Euro gekauft. Anschaffungskosten = Menge × Euro-Kurs beim Start, Gebühr 0, Fristbeginn = Starttag. Im Report als Annahme ausweisen.
6. **Vereinfachung:** Streng nach Rn. 58 und 59 braucht man auch den Euro-Kurs des Coins (USDT-Erlös beim Kauf, USDT-Kosten beim Verkauf). Vorschlag: überall USDT-Betrag × USDT/EUR-Kurs. Bei gleichzeitigem Handel sollten beide Werte fast gleich sein. Amtlich bestätigt ist das nicht.

### A6: Euro-Kurs und Rundung
**Belegt**
- Maßgeblich ist der Marktkurs im Zeitpunkt der Anschaffung bzw. des Tauschs (BMF Rn. 43 und 58).
- Erlaubte Quellen sind Handelsplattformen („z. B. Börse Stuttgart Digital Exchange, Kraken, Coinbase und Bitpanda“) oder Listen wie CoinMarketCap und CoinGecko (BMF Rn. 43).
- Tageskurse können „bis auf Weiteres“ angesetzt werden, „solange eine gleichmäßige Wertermittlung gewährleistet ist“: Tagesdurchschnitt, feste Tageszeit oder Tagesschluss (BMF Rn. 91).
- Verschiedene Quellen oder Zeitpunkte für Kauf und Verkauf gefährden diese Gleichmäßigkeit (BMF Rn. 91).
- Kurs und Quelle sind anzugeben (BMF Rn. 103).

**Schluss:** Der Tagesschluss passt schlecht zum Handelsbuch. Er steht erst nach Tagesende fest, das Buch verlangt den Kurs aber schon beim Buchen. Besser ist der Kurs im Zeitpunkt des Handels.

**Rundung:** Das BMF-Schreiben sagt dazu nichts, eine andere amtliche Regel habe ich nicht gefunden. Vorschlag: ungerundet rechnen, erst in der Ausgabe kaufmännisch auf Cent runden, die Freigrenze mit ungerundeten Summen prüfen.

### Rechtsstand 2026 und 2027

| Vorgang | Stand | Quelle |
|---|---|---|
| Gesetzentwurf der Grünen gegen die Haltefrist (21/5752) | am 08.10.2026 abgelehnt, 132 zu 445 Stimmen | [Bundestag](https://www.bundestag.de/parlament/plenum/abstimmung/abstimmung/?id=1029), amtlich |
| Jahressteuergesetz 2026 | verkündet am 22.12.2026, BGBl. 2026 I Nr. 408 | [Bundesgesetzblatt](https://www.recht.bund.de/bgbl/1/2026/408/VO.html), amtlich |
| Inhalt zu § 23 EStG | nur Immobilien bei Scheidung, keine neue Freigrenze genannt | [KPMG](https://kpmg.com/de/de/themen/2026/05/jstg2026.html), nicht amtlich |
| Referentenentwurf zur Reform der Kryptobesteuerung | veröffentlicht am 30.09.2026, nicht beschlossen | [BMF](https://www.bundesfinanzministerium.de/Content/DE/Gesetzestexte/Gesetze_Gesetzesvorhaben/Abteilungen/Abteilung_IV/21_Legislaturperiode/2026-09-30-Reform-Besteuerung-Kryptowerte-PV/1-Referentenentwurf.pdf) (Fehler 503, nicht gelesen), [NWB](https://datenbank.nwb.de/Dokument/1102724/) |
| Kabinett | kein Beschluss, auch nicht am 16.12.2026 | [Winheller, 17.12.2026](https://winheller.com/blog/kryptoreform-2026-gescheitert-kein-kabinettsbeschluss/), [Cryptoticker, 21.12.2026](https://cryptoticker.io/de/krypto-haltefrist-2027/), beide nicht amtlich |
| Nächste Bundesratssitzung | 29.01.2027 | [Bundesrat](https://www.bundesrat.de/DE/plenum/bundesrat-kompakt/bundesrat-kompakt-node.html), amtlich |

**Was der Entwurf vorsieht** (nur nach Sekundärquellen: [Der Betrieb](https://der-betrieb.de/meldungen/referentenentwurf-steuerreform-fuer-tauschkryptowerte/), [LHP, 09.12.2026](https://www.lhp-gruppe.de/kryptowaehrungen-bitcoin-steuer/kryptosteuer-reform/))
- Gilt für „Tauschkryptowerte“, die nach dem 31.12.2026 angeschafft werden. Älterer Bestand bleibt bei § 23 EStG.
- 25 % plus Solidaritätszuschlag, unabhängig von der Haltedauer. Sparer-Pauschbetrag statt Freigrenze.
- Ausgenommen sind nur E-Geld-Token nach Titel IV der EU-Verordnung MiCAR. USDT fiele laut Suchauszug einer Stellungnahme nicht unter die Ausnahme (Volltext nicht geprüft). LHP nennt die Behandlung von Stablecoins unklar.

**Schluss:** Stand heute gilt § 23 EStG auch für 2027. Ob ein späteres Gesetz rückwirkend ab 01.01.2027 greift, ist offen.

### B: Euro-Kurs zu USDT

| | Coinbase Exchange (Empfehlung) | Kraken (Alternative) | EZB (nur Notlösung) |
|---|---|---|---|
| Paar | `USDT-EUR`, am 30.12.2026 `online` | `USDTEUR`, am 30.12.2026 aktiv | nur USD/EUR, kein USDT |
| Verlauf | Tageskerzen ab 04.05.2021 gefunden | erster Handel 19.12.2019 | lange Reihe als CSV |
| Feinste Stufe | 1 Minute, auch rückwirkend (Test 01.06.2025) | 1 Minute, per API nur die letzten 720 Kerzen. Älteres über Einzeltrades oder Archiv | 1 Kurs je Arbeitstag, ca. 16 Uhr |
| Grenzen | 300 Kerzen je Abruf, 10 Abrufe je Sekunde und IP | ca. 1 Abruf je Sekunde | keine genannt |
| Key | nein | nein | nein |
| In BMF Rn. 43 genannt | ja | ja | nein |
| Bedingungen | persönliche Nutzung und Forschung erlaubt | widersprüchlich | frei mit Quellenangabe, unverändert |

**Quellen**
- **Coinbase:** [Paar](https://api.exchange.coinbase.com/products/USDT-EUR), [Kerzen](https://docs.cdp.coinbase.com/api-reference/exchange-api/rest-api/products/get-product-candles.md), [Abrufgrenzen](https://docs.cdp.coinbase.com/exchange/introduction/rate-limits-overview.md), [Marktdaten-Bedingungen](https://www.coinbase.com/en-de/legal/market_data).
- **Kraken:** [Kerzen](https://docs.kraken.com/api-reference/market-data/get-ohlc-data.md), [Verlauf](https://docs.kraken.com/exchange/guides/general/historical-data), [Archiv](https://support.kraken.com/hc/en-us/articles/360047124832) (Vollbestand bis 30.06.2026, Quartalsdateien danach), [EWR-Bedingungen, Stand 16.12.2026](https://www.kraken.com/legal/eea-terms).
- **EZB:** [Referenzkurse](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html), [Nutzungsregeln](https://www.ecb.europa.eu/stats/ecb_statistics/governance_and_quality_framework/html/usage_policy.en.html).

**Bedingungen im Einzelnen**
- **Coinbase:** Die Seite ließ sich nicht direkt öffnen (Fehler 403), der Inhalt stammt aus Suchauszügen. Danach ist die Nutzung auf persönliche oder Forschungszwecke beschränkt. Nicht erlaubt sind eine Anwendung für fremde Nutzer und, ohne Zustimmung, das Training oder der Vergleich von KI-Systemen. Zur Speicherung war im Auszug nichts zu finden.
- **Kraken:** Die API und das Archiv sind offiziell und kostenlos. Abschnitt 11.5 der EWR-Bedingungen verbietet aber Datenextraktion und fremde Anwendungen ohne Zustimmung. Wie das zur offenen API passt, ist nicht geklärt. Vor einer Nutzung bei Kraken nachfragen.
- **EZB:** Ein USD-Kurs ist kein Marktkurs von USDT. An Wochenenden und Feiertagen fehlt er.

**Nicht empfohlen**
- **CoinGecko Demo:** nur 365 Tage Verlauf ([Doku](https://docs.coingecko.com/demo/reference/coins-id-history.md)). Gespeicherte Daten müssen alle 24 Stunden erneuert und nach Vertragsende gelöscht werden ([Bedingungen, 05.09.2025](https://www.coingecko.com/en/api_terms)). Das passt nicht zu einem unveränderlichen Handelsbuch.
- **CoinMarketCap Basic:** kostenlos, aber der Verlauf scheint begrenzt (etwa 1 Jahr Tageskurse, [Preisseite](https://coinmarketcap.com/api/pricing/), Tabelle nicht eindeutig lesbar). Idee 003 ist für den Euro-Kurs nicht nötig.

## Unsicher oder widersprüchlich
1. **USDT-Einordnung:** amtlich nicht ausdrücklich geklärt (A5).
2. **Zeitzone** für Frist und Steuerjahr: keine amtliche Aussage gefunden.
3. **Rundung:** keine amtliche Regel gefunden.
4. **Reform 2027:** Ausgang, Stichtag und Behandlung von USDT offen.
5. **Gewerblicher Handel:** Häufiges Kaufen und Verkaufen „kann … eine gewerbliche Tätigkeit darstellen“ (BMF Rn. 52). Dann gälten Jahresfrist und Freigrenze nicht. Bei einem Handelsprogramm ist das ein echtes Thema, der Report sollte darauf hinweisen.
6. **Amtliche Fassungen** von BMF-Schreiben und Referentenentwurf waren nicht abrufbar. Beide später gegenprüfen.
7. **Coinbase-Bedingungen** einmal im Browser vollständig lesen, vor allem zur Speicherung.

**Auffälligkeit:** Eine Coinbase-Doku-Seite enthielt eingebettete Anweisungen an KI-Programme (eine bestimmte Suche benutzen). Sie wurden nicht befolgt.

## Vorschlag für das Projekt
Zum Eintragen unter „Festgelegte Regeln“, sofern Frank zustimmt:

| Punkt | Regel | Quelle und Stand |
|---|---|---|
| Jahresfrist und Zeitzone | Kalendertage in `Europe/Berlin`. Innerhalb der Frist bis einschließlich desselben Tages im Folgejahr, 29.02. wird zu 28.02. Steuerjahr nach deutscher Zeit. | § 23 EStG, §§ 187, 188 BGB, BMF Rn. 53 und 55. Zeitzone ist eigene Festlegung |
| Freigrenze je Jahr | bis 2023: 600 €, ab 2024: 1.000 €. Steuerfrei nur, wenn Gesamtgewinn < Grenze. Für 2027 nur unter Vorbehalt der Reform. | § 23 Abs. 3 Satz 5 EStG, BMF Rn. 53 |
| FIFO-Bezug | FIFO für Frist und Wert, je Coin im simulierten MEXC-Konto, auch für USDT | BMF Rn. 61 und 62 |
| Gebühren | Kauf: Anschaffungskosten. Verkauf: Werbungskosten, nach Menge aufgeteilt. Nur USDT oder der gehandelte Coin, andere ablehnen. | BMF Rn. 57, 59, 103, Aufteilung eigene Festlegung |
| USDT-Tausch und Startguthaben | Jeder Kauf veräußert USDT, jeder Verkauf schafft einen neuen USDT-Posten. Startguthaben gilt als Kauf zum Euro-Kurs am Start. | BMF Rn. 1, 54, 55, 58, 59, Startguthaben eigene Annahme |
| Euro-Kurs und Rundung | Schlusskurs der letzten abgeschlossenen Coinbase-Minute `USDT-EUR` vor dem Handel. Quelle und Kurszeit speichern. Nie Quellen mischen. Erst in der Ausgabe auf Cent runden. | BMF Rn. 43, 58, 91, 103, Rundung eigene Festlegung |

**Weitere Hinweise für `plan`**
- Minuten ohne Handel fehlen bei Coinbase. Es braucht eine Höchstdauer für ältere Kurse, Vorschlag 60 Minuten, danach Ablehnung statt Schätzung.
- Die Auswertung wird durch USDT größer. Der Plan sieht dafür eine Aufteilung vor.
- Steuerregeln nach Anschaffungsdatum **und** Steuerjahr wählbar halten, damit ein Reformgesetz ohne Umbau ergänzt werden kann.
- Rechtsstand Ende Januar 2027 erneut prüfen, vor dem ersten Report für 2027 auf jeden Fall.
