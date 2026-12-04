# Agent Skills

Each skill is a folder `skills/<skill-name>/` with a `SKILL.md` and a `scripts/` folder, as our SRS requires (SK-0)
and `scripts/ci/validate_skills.py` checks on every pull request. The folder name must equal the skill's `name`, so
the three second-brain skills sit directly in `skills/`, not in a `skills/brain/` subfolder:

| Group | Skill | SKILL.md | Requirement | Stage |
|---|---|---|---|---|
| Second brain | brain-ingest | [`brain-ingest/SKILL.md`](brain-ingest/SKILL.md) | SK-1 | 1 |
| Second brain | brain-refine | [`brain-refine/SKILL.md`](brain-refine/SKILL.md) | SK-2 | 2 |
| Second brain | brain-query | [`brain-query/SKILL.md`](brain-query/SKILL.md) | SK-3 | 2 |
| Common | local-check | [`local-check/SKILL.md`](local-check/SKILL.md) | SK-4 | 2 |
| Product | simulate-transfer | [`simulate-transfer/SKILL.md`](simulate-transfer/SKILL.md) | SK-5 | 3 |

How we write skills: `brain/resources/agent-skills-format.md`. Evaluation results: `docs/testing/skill-evaluations.md`.
