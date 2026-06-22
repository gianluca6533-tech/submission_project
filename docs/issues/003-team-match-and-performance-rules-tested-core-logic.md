# Team Match and Performance Rules as Tested Core Logic

Status: done

## Parent

[Weather, Environment, and Performance PRD](../PRD.md)

## Goal

Implement the core Team Match and Performance Pattern rules with small controlled test cases before applying them to real match data.

## Work

- Create small test fixtures for home wins, away wins, draws, neutral-site matches, high-score matches, low-score matches, and clear Underdog results.
- Implement reusable logic for Regulation Points.
- Implement reusable logic for goal difference, total goals, result category, and draw flag.
- Implement reusable logic for creating home-team and away-team perspectives.
- Implement simple Favorite, balanced, and Underdog grouping from Elo Difference.
- Implement Upset context as an Underdog win or draw against a stronger opponent.
- Add tests for the expected output of each controlled case.
- Add `notebooks/003_team_match_core_rules.ipynb` demonstrating the core rules on controlled examples.

## Done when

- [x] Regulation Points are correct for wins, draws, and losses.
- [x] Goal difference is calculated from the Team Match perspective.
- [x] Total goals and draw flag are correct.
- [x] Each controlled match can be represented from both teams' perspectives.
- [x] Favorite, balanced, and Underdog grouping is covered by tests.
- [x] Upset context is covered for Underdog win, Underdog draw, and no-upset cases.
- [x] The core logic can be imported from notebooks and later pipeline code.
- [x] `notebooks/003_team_match_core_rules.ipynb` shows the controlled examples and their calculated outputs.

## Depends on

- [Runnable Project Environment](001-runnable-project-environment.md)

## Comments

- Added tested Team Match construction that creates home and away perspectives for each match.
- Added Regulation Points, goal difference, total goals, result category, draw flag, Elo Difference, Favorite/Balanced/Underdog grouping, and Upset context.
- Added `notebooks/003_team_match_core_rules.ipynb` with controlled examples and calculated outputs.
