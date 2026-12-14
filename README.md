# Cognitive Upgrade Packets

A short, branching field guide one person writes for another after they notice a difference in how they solve a problem. The author makes a specific bet about a thinking move. The reader chooses the explanation that fits, tries a small change, or supplies a better account.

Start with one episode where two approaches led to different decisions. “I noticed both cameras needed the same battery before we promised a second kit” gives someone a move they can borrow. “I think more abstractly” gives them little to try. Write down something the other person caught as well. Sometimes the better outcome comes from their move, from access to different information, or from changing the setup.

## Try the book

Download the [fictional camera checkout book](examples/camera-checkout.html) and open it in a browser. It works offline. Three readers can enter at the same missed booking and come away with different next steps. One already knows exactly what to do.

## Make a packet

Python 3.10 or newer. From this directory:

```sh
python packet.py new ../my-local-case
python packet.py check ../my-local-case/packet.personal.json
python packet.py render ../my-local-case/packet.personal.json ../my-local-case/book.personal.html
```

1. **Capture the exchange.** Open `intake.md` in the new case folder. Rough notes are enough. Use each person's own words where you have them. Label remembered wording and guesses. Keep real case folders outside source control.
2. **Write the working assessment.** Fill in `packet.personal.json`. Record both moves, the observed result, why one approach may have helped, and a rival explanation that could overturn your read. The template contains blanks; the checker will name unfinished fields.
3. **Write it for the reader.** Give the reader two to four plausible accounts of the same moment. Each gets a distinct, doable move, an observable check, and somewhere to go if it fails. The book also gives them room to disagree or stop. Review the generated HTML before offering it. Only the `book` portion is rendered. Anything written into that portion is visible to its reader. For a revision, render to a new filename so you can compare it with what the reader originally saw.
4. **Find out whether it helped.** Keep the original packet. In the separate `follow-up.md`, record what the reader actually said, which exercise they tried, and what happened on a fresh task. A branch choice tells you where they wanted to start. A better decision on a fresh case is evidence of transfer. An untried idea stays open.

Use the [packet standard](STANDARD.md) when authoring by hand or with an assistant. The [fictional source packet](examples/camera-checkout.json) shows the author’s assessment alongside the material the reader receives. Run `python -m unittest discover -s tests` to check the implementation.

## Scope

The unit of assessment is one move, in one situation, under a stated goal. Another goal or a piece of information available to only one person can reverse the comparison. Three people agreeing with a packet tells you something about recognition. It takes observations of later decisions to find out whether the packet taught anything.
