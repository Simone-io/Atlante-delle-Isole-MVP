"""Persistenza JSON con schema v2.0.0 per Atlante delle Isole (Issue #15/#02).

Fonte di verità: docs/product-spec.md v2.0.0, requisito #11 "Salvataggio"
(schema D10, issue #27). Ogni file salvato include: version, settings,
current_turn, islands e turn_history (senza obstacles statici).
"""
