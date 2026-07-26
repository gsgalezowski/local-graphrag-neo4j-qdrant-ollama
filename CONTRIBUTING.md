# Współpraca

Projekt jest małym laboratorium edukacyjnym. Najbardziej wartościowe usprawnienia to:

- lepsza ekstrakcja encji,
- zamiana demonstracyjnego `embed()` na lokalny model embeddingowy,
- dodatkowe zapytania Cypher,
- testy regresji dla liczby dokumentów, encji i relacji,
- prosty interfejs WWW do przeglądania dowodów.

Przed zgłoszeniem zmian uruchom:

```bash
tools/vm_validate.sh
```

Wynik powinien nadal zawierać:

```text
Neo4j: 8 dokumenty, 8 fragmenty, 24 encji, 171 relacji
```
