# Analyse: Agilität vs. Wasserfall in DevCycleSim

Du hast absolut recht mit deiner Beobachtung: In der aktuellen Simulation zeigt sich der Vorteil von Agilität primär in der **Lead Time** (Durchlaufzeit), während die **Produktivität** (Durchsatz pro Ressource) oft gleich bleibt oder sogar sinkt, da im Wasserfall-Modell die Ressourcen durch die großen "Batches" (Losgrößen) ständig ausgelastet sind ("Resource Efficiency").

Hier sind die Effekte, die für die *wirtschaftliche* Überlegenheit von Agilität sprechen. Die ersten beiden sind inzwischen in der Simulation abgebildet, die übrigen fehlen noch:

## 1. Die Kosten von Rework (Feedback-Loops)
Je länger ein Fehler unentdeckt bleibt, desto mühsamer wird die Korrektur, weil der Kontext verloren geht ("Was habe ich da damals programmiert?"). Große Batches lassen Fehler altern: Die Story wartet am Gate, bis der ganze Batch fertig ist, und erst danach findet der Test den Fehler.

**Im Modell:** Jede Korrekturphase kostet `1 + Alter × Faktor` Tage, gerundet auf ganze Tage. Das Alter zählt vom Entstehen bis zum Entdecken des Fehlers. Den Faktor legt `--rework-factor` fest (Standard 0,05, also ein zusätzlicher Tag je Korrekturphase pro 20 Tage Alter). Das gilt für Fehler, die mit `defect_discovery_phase` modelliert sind. Rework, der wie in Example 5 fest als Task in der Story steht, kostet immer gleich viel.

**Das Experiment:** 60 kleine Storys (360 Personentage) laufen mit identischen Fehlern durch den Prozess. Verschieden ist nur, wie viele Storys gemeinsam durch die Gates nach Spec, Dev und Test gehen. Alle Zahlen sind Mittelwerte aus 200 Läufen mit jeweils anderen Fehlern. Das Team ist fest besetzt (2 Spec, 4 Dev, 4 Test, 2 Rollout).

| Faktor 0,05 | Fehleralter | Rework-Anteil | Gesamtaufwand | Dauer |
|---|---|---|---|---|
| Fluss (1 Story) | 3 Tage | 15 % | 426 PT | 45 Tage |
| Batch 10 (Sprint) | 11 Tage | 22 % | 460 PT (+8 %) | 65 Tage |
| Batch 20 (Release) | 19 Tage | 28 % | 501 PT (+18 %) | 86 Tage |
| Batch 60 (ganzes Projekt) | 52 Tage | 42 % | 616 PT (+45 %) | 173 Tage |

Für dieselbe Arbeit braucht der Wasserfall also mehr Aufwand. Leerlauf ist darin nicht enthalten, gezählt werden nur geleistete Tage. Bei Faktor 0 ist der Aufwand für alle Batchgrößen gleich (425 PT). Der Unterschied kommt damit allein vom Alter der Fehler.

![Gesamtaufwand nach Batchgröße](images/Rework_costs.png)

**Bandbreiten:** Fehlerrate und Faktor sind Schätzwerte. Die Tabelle zeigt den Mehraufwand gegenüber dem Fluss bei Faktor 0,05, in Klammern bei Faktor 0,1. Die Basis sind 0,45 Fehler pro Story.

| Fehlerrate | Batch 10 | Batch 20 | Batch 60 |
|---|---|---|---|
| halb | +4 % (+8 %) | +9 % (+13 %) | +21 % (+43 %) |
| Basis | +8 % (+17 %) | +18 % (+29 %) | +45 % (+94 %) |
| doppelt | +17 % (+33 %) | +35 % (+64 %) | +92 % (+209 %) |

**Einschränkungen:**
*   **Die Annahme ist umstritten.** Dass alte Fehler teurer sind, steckt im Modell und wird von der Simulation nicht bewiesen. Sie zeigt nur, wie stark sich die Annahme auswirkt. Eine [Studie über 171 Projekte](https://arxiv.org/abs/1609.04886) fand dafür keine durchgängigen Belege.
*   **Nicht jede Phase muss teurer werden.** Mit `--rework-aging origin` verteuert das Alter nur die Phase, in der der Fehler entstand. Bei Batch 20 bleiben dann +7 % statt +18 %.
*   **Die Besetzung zählt.** Kann jeder im Team jede Aufgabe übernehmen, wartet weniger Arbeit und die Fehler werden nicht so alt. Bei Batch 20 sind es dann +7 %, zusammen mit `--rework-aging origin` nur noch +2 %.
*   **Rundung auf ganze Tage.** Bei Faktor 0,05 kostet das Alter erst ab etwa 10 Tagen etwas. Das begünstigt den Fluss. Ohne Rundung wären es bei Batch 20 überschlägig +13 % statt +18 %.
*   **Korrekturen haben Vorrang.** Eine Story mit gefundenem Fehler kommt in jeder Phase der Korrektur als Nächste dran, auch beim erneuten Test. Dafür warten ungetestete Storys länger, und ihre Fehler werden älter. Spürbar ist das vor allem bei Batch 60, weil dort alle Storys gleichzeitig vor dem Test stehen: Der letzte Ersttest liegt im Mittel an Tag 104. Müssten sich korrigierte Storys für den erneuten Test hinten anstellen, wäre es Tag 89. Batch 60 käme dann auf +39 % statt +45 % Mehraufwand und 161 statt 173 Tage. Für Batch 20 bliebe es bei +18 %, das Projekt würde aber 92 statt 86 Tage dauern.

**Nachrechnen:**
```bash
python examples/rework_costs/rework_costs.py results.csv
python examples/rework_costs/plot_rework_costs.py results.csv images/Rework_costs.png
```

## 2. Cost of Delay (Wert der Geschwindigkeit)
Aufwand allein sagt nicht, ob eine Lieferung zu spät kommt. Was eine Verspätung kostet, hängt von der Art des Projekts ab:
*   **Ertragsprojekt:** Jedes fertige Feature bringt ab seiner Fertigstellung Nutzen. Jeder Tag Verspätung kostet den Nutzen dieses Tages.
*   **Regulatorisches Projekt:** Es zählt nur, dass zum Termin alles fertig ist. Früher fertig zu sein bringt keinen Mehrwert.

**Im Modell:** Die Zusammenfassung am Ende jedes Laufs nennt den mittleren Liefertag der Features (`Mean feature delivery`). Ein Feature gilt als geliefert, wenn seine letzte Story fertig ist, denn eine einzelne Story bringt meist noch keinen Nutzen.

**Das Experiment:** Storys, Fehler, Team und Batches sind dieselben wie in Abschnitt 1 (Rework-Faktor 0,05, je 200 Läufe). Die 60 Storys gehören zu drei Features mit je 20 Storys, die nacheinander bearbeitet werden.

![Lieferung nach Batchgröße](images/Cost_of_delay.png)

### Ertragsprojekt
Der Nutzen ist als **Amortisationsdauer** angegeben: Nach so vielen Jahren hat das fertige Projekt den geplanten Aufwand von 360 PT wieder eingebracht. Der Standard sind 3 Jahre, gerechnet mit 250 Arbeitstagen pro Jahr. Die Bezugsgröße ist der Aufwand ohne Rework, sonst würde Mehraufwand als Mehrwert zählen. Alle Werte sind Nachteile gegenüber dem Fluss:

| | Verspätung | Entgangener Nutzen, 2 Jahre | **3 Jahre** | 5 Jahre | 10 Jahre | Zum Vergleich: Mehraufwand durch Rework |
|---|---|---|---|---|---|---|
| Batch 10 | 19 Tage | 14 PT | **9 PT** | 5 PT | 3 PT | 34 PT |
| Batch 20 | 38 Tage | 27 PT | **18 PT** | 11 PT | 5 PT | 75 PT |
| Batch 60 | 125 Tage | 90 PT | **60 PT** | 36 PT | 18 PT | 191 PT |

Bei 3 Jahren kostet die Verspätung rund ein Viertel bis ein Drittel dessen, was der Rework kostet. Gleichauf lägen beide erst, wenn sich das Projekt in weniger als einem Jahr amortisiert. Kosten alte Fehler nicht mehr als junge (Faktor 0), entfällt der Mehraufwand. Bei Batch 20 bleiben dann 27 Tage Verspätung und 13 PT entgangener Nutzen.

### Regulatorisches Projekt

| | Alles fertig (Median) | Zu 95 % sicher fertig | Termin an Tag 90 gehalten |
|---|---|---|---|
| Fluss | Tag 44 | Tag 49 | 100 % |
| Batch 10 | Tag 64 | Tag 74 | 100 % |
| Batch 20 | Tag 86 | Tag 99 | 79 % |
| Batch 60 | Tag 172 | Tag 198 | 0 % |

**Wie die 95 % berechnet sind:** Jede Variante läuft 200-mal, jedes Mal mit anderen zufälligen Fehlern. Für jeden Lauf steht fest, an welchem Tag die letzte Story fertig ist. Der 95-%-Tag ist der erste Tag, bis zu dem mindestens 190 der 200 Läufe fertig sind. Er ist also abgezählt und beruht auf keiner angenommenen Verteilung. Zufällig sind in der Simulation aber nur die Fehler. Schwankende Schätzungen, Krankheit oder geänderte Anforderungen kommen nicht vor. In einem echten Projekt ist die Unsicherheit daher größer, und der Termin braucht mehr Puffer.

### Einschränkungen
*   **Die Besetzung zählt am meisten.** Im festen Team warten Leute an den Gates, das verlängert das Projekt. Kann jeder jede Aufgabe übernehmen, schrumpft die Verspätung bei Batch 20 von 38 auf 10 Tage und der entgangene Nutzen auf 5 PT. Der 95-%-Tag liegt dann bei 58 statt 43 im Fluss.
*   **Wartende arbeiten hier an nichts anderem.** Helfen sie in anderen Projekten, entsteht dort Nutzen, der hier nicht mitzählt. Die Zahlen für das feste Team sind deshalb eher eine Obergrenze.
*   **Die Amortisationsdauer ist eine Annahme,** kein Messwert. Gemeint ist der Nutzen nach Abzug laufender Kosten.
*   **Alle Features sind gleich viel wert.** Wer das wertvollste zuerst liefert, gewinnt im Fluss vermutlich mehr.
*   **Randfall Nutzen je Story:** Bringt schon jede einzelne Story Nutzen, beträgt die Verspätung bei Batch 20 35 statt 38 Tage. Am Ergebnis ändert das wenig.

**Nachrechnen** (Amortisationsdauer und Termin lassen sich mit `--payback-years` und `--deadline` ändern):
```bash
python examples/cost_of_delay/cost_of_delay.py results.csv
python examples/cost_of_delay/plot_cost_of_delay.py results.csv images/Cost_of_delay.png
```

## 3. Context Switching (Rüstkosten)
Du sagtest: *"weil die nicht genutzten Ressourcen ja an anderen 'Bündeln' arbeiten können"*.
*   **Das Problem:** Wenn ein Entwickler zwischen Projekt A (wartet auf Spec) und Projekt B (ist gerade da) springt, entstehen **Context Switching Costs**.
*   Studien zeigen, dass bei 2 parallelen Projekten ca. 20% der Zeit durch den Wechsel verloren geht. Bei 3 Projekten sind es schon 40%.
*   **Im Modell:** Die Simulation nimmt an, dass Ressourcen zu 100% effizient sind, egal woran sie arbeiten. Würde man einen "Malus" für Context Switching einführen, wäre die "hohe Auslastung" im Wasserfall plötzlich sehr ineffizient.

## 4. Integration Hell
Im Wasserfall werden am Ende (Phase "Test" oder "Rollout") alle Komponenten zusammengeworfen.
*   **Realität:** Das Integrieren von 100 User Stories auf einmal führt oft zu chaotischen Fehlern, die schwer zu isolieren sind.
*   **Agile:** Man integriert kontinuierlich kleine Stücke.
*   **Im Modell:** Die Simulation behandelt jede Story isoliert. Es gibt keinen "Integrations-Aufwand", der mit der Menge der gleichzeitigen Änderungen wächst.

## Zusammenfassung
Die Simulation zeigt den **Flow-Efficiency**-Vorteil von Agile (schnelle Lead Time). Seit späte Fehlerbehebung im Modell teurer ist als frühe, zeigt sie auch einen Vorteil bei der **Produktivität**: Für dieselbe Arbeit braucht ein Batch von 20 Storys im Basisfall 18 % mehr Aufwand als kontinuierlicher Fluss (Abschnitt 1).

Wie groß dieser Vorteil ist, hängt an den Annahmen. Je nach Fehlerrate, Alterszuschlag und Teambesetzung reicht er bei Batch 20 von wenigen Prozent bis über 60 %. Kosten alte Fehler nicht mehr als junge, verschwindet er ganz.

Dazu kommt der **Wert der früheren Lieferung** (Abschnitt 2). Wie viel er ausmacht, hängt vom Projekt ab. Bei einem Ertragsprojekt mit 3 Jahren Amortisation kostet die Verspätung bei Batch 20 rund 18 PT Nutzen und damit deutlich weniger als der Rework. Bei einem regulatorischen Projekt ist der Vorteil groß, wenn der Termin knapp ist: Der Fluss ist an Tag 49 zu 95 % sicher fertig, Batch 20 erst an Tag 99. Liegt der Termin weit genug entfernt, bringt die frühere Lieferung nichts.

Noch nicht abgebildet sind Context Switching und der Integrationsaufwand großer Batches (Abschnitte 3 und 4). Beide dürften den Wasserfall zusätzlich Produktivität kosten.
