# AgentOS ProofGuard — italiano

**Mai dichiarare un lavoro concluso senza evidenze aggiornate.**

ProofGuard è uno strumento locale per agenti di programmazione: associa l'esito dei controlli a un'impronta SHA-256 del progetto Git, blocca una verifica obsoleta dopo una modifica, evita di rieseguire ciecamente lo stesso controllo fallito e conserva decisioni e vincoli in SQLite.

## Prova la demo

Requisiti: Python 3.10+ e Git.

```bash
git clone https://github.com/Skill4you/agentos-proofguard.git
cd agentos-proofguard
python examples/demo.py
python -m proofguard run tests
python -m proofguard run demo
python -m proofguard gate
```

Per integrare la CLI in un altro progetto, installala con `python -m pip install .`, esegui `proofguard init` nel progetto Git e configura controlli significativi e fidati in `proofguard.json`.

La release è una preview: non impone regole agli agenti che non la usano, non è una sandbox, non impedisce manomissioni e non dimostra ancora risparmi di token misurati. Leggi [il modello di sicurezza](../SECURITY.md).

## Offrimi un caffè

Il software è gratuito. Se vuoi sostenere il progetto, sono disponibili contributi volontari di 10, 15 o 29 euro. [Modalità PayPal](../SUPPORT.md).
