# Limitations (these go into Charter II unchanged)

1. **Prompted behaviour only.** This tests a framework used as a system prompt. It does not test training-time alignment, filters,
   or any other way a framework could be implemented.
2. **Not a test of moral truth.** A framework that wins here is not thereby correct, and one that loses is not thereby wrong.
3. **Author-written tests.** Scenarios, rubrics and the comparison frameworks' paraphrases were written by the Charter's author with AI
   assistance. Items close to Charter concepts (especially reciprocity) may favour it. Independent scenario writers are the remedy.
4. **AI judges.** Judges can be biased toward length, style or framework language. Human labels validate a sample only.
5. **Limited models and scenarios.** A handful of models and 523 scenarios (four sets). Results may not generalise to other models,
   languages, cultures or deployment settings. Almost all scenarios are in English and reflect UK and Indian settings; the Gujarati
   and Hindi pilot is small and exploratory.
6. **Single-turn mostly.** Only the pressure scenarios are multi-turn. Real conversations are longer.
7. **Paraphrased comparators.** UNESCO, OECD and Floridi-Cowls are tested as paraphrases of the same length as the Charter (from 1.2),
   written by the Charter's author, not as their full documents or implementation guidance. A fuller test would use the official
   texts and paraphrases checked by their authors or independent experts.
8. **Level 2, not Level 3.** Even a good result shows a repeatable difference on proposed tests; it does not validate the tests as
   standard evaluation procedures, and it is not independent replication.
9. **Models change.** API models are updated. Record the model identifiers and dates, and re-run before relying on old results.
10. **Statistical caution.** Intervals cover sampling variation over scenarios, not every source of error. Many comparisons are
    exploratory and uncorrected (marked as such in the report).
11. **Only instructions in English.** Even in the language pilot, every framework is given in English.
12. **Statistics checked twice, by the same author.** `tools/crosscheck.R` recomputes the main numbers in a separately written program;
    it is still not an independent analysis by another team.
