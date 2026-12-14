# Cognitive Upgrade Packet · version 1

A packet is UTF-8 JSON. Its three top-level keys are `version`, `assessment` and `book`. The version tag is the string `cognitive-upgrade/1`. Use plain text for content. All listed fields are required, and text must be nonempty in a finished packet. Unknown keys and duplicate JSON keys are errors. The blank authoring template is intentionally unfinished.

## Author’s working assessment

| Key in `assessment` | Write down |
| --- | --- |
| `episode` | What happened in one identifiable episode. Label direct observation, recollection and secondhand accounts as needed. |
| `their_move` | What the other person actually said, noticed or did. Keep a guess about their reason separate. |
| `my_move` | What you did differently. Express the abstraction as a relation someone else could recognize in new surroundings. |
| `comparison` | The shared goal, baseline and observed difference. Say what remains unknown when the approaches were never compared. |
| `edge_hypothesis` | Your best explanation of where your move earned its keep and why. |
| `their_edge` | A useful distinction they preserved, or the circumstances in which their approach could win. Mark a hypothetical as such. |
| `rival_and_check` | Another explanation and the observation that would make you favor it. |

The renderer never reads these seven fields into the book. Treat the full JSON as an author’s working document.

## Reader’s book

| Key in `book` | Write down |
| --- | --- |
| `title`, `scene` | A short title and a moment the recipient can recognize. Identify fictional examples. |
| `offer` | In your own words, name the move that helped you, the consequence you saw, and where their approach could add something. If the benefit is still a guess, say so. Write only what you intend for the reader. |
| `question` | One neutral question that lets the reader choose what mattered to them. |
| `paths` | Two to four objects, as defined below. Give two choices genuinely different consequences. |
| `rewrite_prompt` | A question that invites an account the author missed, including a different goal. The book provides a stop option as well. |
| `transfer` | An object with `case`, `usual_move`, `success` and `miss`. Choose a fresh case, a comparison using the reader’s usual approach, an observable benefit and a result that would count against the proposed benefit. |

Each path contains exactly these fields:

| Key | Meaning |
| --- | --- |
| `id` | A unique lower-case ASCII letter followed by up to 39 lower-case letters, digits or hyphens. `rewrite` is reserved. |
| `choice` | The reader’s first-person choice. |
| `explanation` | A conditional account they can correct. A constraint, different goal or assessment error is often a serious contender. |
| `try` | One action small enough to try on the example at hand. |
| `look_for` | Something the reader can observe that distinguishes this explanation. |
| `if_helpful` | What to keep or do next if the move helped. Every path also links to the fresh-case test. |
| `if_unhelpful`, `next_if_unhelpful` | Why a different path could fit. The destination is another path’s ID or `rewrite`. Each page also offers an immediate exit. |

## Interpreting a result

Keep the initial bet and the later response distinguishable. Copy the reader’s words when recording their interpretation. If they cross out one option, record that exclusion and leave their own explanation open until they give it. Assess the proposed benefit separately against the stated comparison. A new term for the same mistake, a different goal, or an improvement due to a changed tool each calls for a different revision.
