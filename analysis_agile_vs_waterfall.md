# Analyse: Agilität vs. Wasserfall in DevCycleSim

Du hast absolut recht mit deiner Beobachtung: In der aktuellen Simulation zeigt sich der Vorteil von Agilität primär in der **Lead Time** (Durchlaufzeit), während die **Produktivität** (Durchsatz pro Ressource) oft gleich bleibt oder sogar sinkt, da im Wasserfall-Modell die Ressourcen durch die großen "Batches" (Losgrößen) ständig ausgelastet sind ("Resource Efficiency").

Hier sind die Effekte, die für die *wirtschaftliche* Überlegenheit von Agilität sprechen. Der erste ist inzwischen in der Simulation abgebildet, die übrigen fehlen noch:

## 1. Die Kosten von Rework (Feedback-Loops)
Je länger ein Fehler unentdeckt bleibt, desto mühsamer wird die Korrektur, weil der Kontext verloren geht ("Was habe ich da damals programmiert?"). Große Batches lassen Fehler altern: Die Story wartet am Gate, bis der ganze Batch fertig ist, und erst danach findet der Test den Fehler.

**Im Modell:** Jede Korrekturphase kostet `1 + Alter × Faktor` Tage, gerundet auf ganze Tage. Das Alter zählt vom Entstehen bis zum Entdecken des Fehlers. Den Faktor legt `--rework-factor` fest (Standard 0,05, also ein zusätzlicher Tag je Korrekturphase pro 20 Tage Alter). Das gilt für Fehler, die mit `defect_discovery_phase` modelliert sind. Rework, der wie in Example 5 fest als Task in der Story steht, kostet immer gleich viel.

**Das Experiment:** 60 kleine Storys (360 Personentage) laufen mit identischen Fehlern durch den Prozess. Verschieden ist nur, wie viele Storys gemeinsam durch die Gates nach Spec, Dev und Test gehen. Alle Zahlen sind Mittelwerte aus 200 Läufen mit jeweils anderen Fehlern. Das Team ist fest besetzt (2 Spec, 4 Dev, 4 Test, 2 Rollout).

| Faktor 0,05 | Fehleralter | Rework-Anteil | Gesamtaufwand | Dauer |
|---|---|---|---|---|
| Fluss (1 Story) | 3 Tage | 16 % | 426 PT | 45 Tage |
| Batch 10 (Sprint) | 12 Tage | 23 % | 466 PT (+9 %) | 70 Tage |
| Batch 20 (Release) | 20 Tage | 29 % | 504 PT (+18 %) | 92 Tage |
| Batch 60 (ganzes Projekt) | 47 Tage | 39 % | 592 PT (+39 %) | 161 Tage |

Für dieselbe Arbeit braucht der Wasserfall also mehr Aufwand. Leerlauf ist darin nicht enthalten, gezählt werden nur geleistete Tage. Bei Faktor 0 ist der Aufwand für alle Batchgrößen gleich (425 PT). Der Unterschied kommt damit allein vom Alter der Fehler.

![Gesamtaufwand nach Batchgröße](images/Rework_costs.png)

**Bandbreiten:** Fehlerrate und Faktor sind Schätzwerte. Die Tabelle zeigt den Mehraufwand gegenüber dem Fluss bei Faktor 0,05, in Klammern bei Faktor 0,1. Die Basis sind 0,45 Fehler pro Story.

| Fehlerrate | Batch 10 | Batch 20 | Batch 60 |
|---|---|---|---|
| halb | +4 % (+9 %) | +9 % (+15 %) | +20 % (+41 %) |
| Basis | +9 % (+18 %) | +18 % (+31 %) | +39 % (+82 %) |
| doppelt | +19 % (+37 %) | +34 % (+63 %) | +74 % (+165 %) |

**Einschränkungen:**
*   **Die Annahme ist umstritten.** Dass alte Fehler teurer sind, steckt im Modell und wird von der Simulation nicht bewiesen. Sie zeigt nur, wie stark sich die Annahme auswirkt. Eine [Studie über 171 Projekte](https://arxiv.org/abs/1609.04886) fand dafür keine durchgängigen Belege.
*   **Nicht jede Phase muss teurer werden.** Mit `--rework-aging origin` verteuert das Alter nur die Phase, in der der Fehler entstand. Bei Batch 20 bleiben dann +7 % statt +18 %.
*   **Die Besetzung zählt.** Kann jeder im Team jede Aufgabe übernehmen, wartet weniger Arbeit und die Fehler werden nicht so alt. Bei Batch 20 sind es dann +7 %, zusammen mit `--rework-aging origin` nur noch +2 %.
*   **Rundung auf ganze Tage.** Bei Faktor 0,05 kostet das Alter erst ab etwa 10 Tagen etwas. Das begünstigt den Fluss. Ohne Rundung wären es bei Batch 20 überschlägig +14 % statt +18 %.

**Nachrechnen:**
```bash
python examples/rework_costs/rework_costs.py results.csv
python examples/rework_costs/plot_rework_costs.py results.csv images/Rework_costs.png
```

## 2. Cost of Delay (Wert der Geschwindigkeit)
Die Simulation misst "Produktivität" als "erledigte Tasks pro Zeit". Das ist eine rein technische Sicht ("Output").
*   **Agile Sicht (Outcome):** 10 Features, die heute geliefert werden, sind wertvoller als 10 Features, die in 6 Monaten geliefert werden.
*   Wenn du Features früher lieferst, kannst du früher Umsatz generieren oder Feedback einholen.
*   **Missing Link:** Die Simulation gewichtet alle Storys gleich. Wenn man den "Business Value" über die Zeit integrieren würde, wäre Agile weit vorne, auch wenn die Entwickler zwischendurch mal "Leerlauf" haben.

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

Noch nicht abgebildet sind Cost of Delay, Context Switching und der Integrationsaufwand großer Batches (Abschnitte 2 bis 4). Context Switching und Integrationsaufwand dürften den Wasserfall zusätzlich Produktivität kosten. Cost of Delay betrifft dagegen den Wert der Lieferung, nicht den Aufwand.
