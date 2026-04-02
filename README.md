# Pokus

Jednoduchý prototyp **aplikace pro adaptivní učení a diagnostiku**.

## Co umí
- Klade otázky z více oblastí (Matematika, Čeština, Angličtina).
- Průběžně odhaduje úroveň žáka pro každé téma.
- Adaptivně vybírá další otázku podle aktuální odhadované úrovně.
- Na konci vygeneruje stručnou diagnostiku a doporučení pro další učení.

## Spuštění webové verze (doporučeno)
```bash
python3 -m http.server 8000
```
Pak otevři v prohlížeči: `http://localhost:8000`.

## Spuštění CLI verze
```bash
python3 app.py
```

### Rychlá ukázka bez psaní odpovědí
```bash
python3 app.py --demo
```

## Jak funguje adaptace
- Každé téma začíná na úrovni `2.0` (škála 1-5).
- Za správnou odpověď se úroveň zvyšuje, za chybnou snižuje.
- Další otázka se vybírá tak, aby svou obtížností byla co nejblíže odhadované úrovni.

Tento projekt je záměrně malý MVP, které jde snadno rozšířit (GUI, databáze výsledků, více předmětů, personalizované studijní plány).
