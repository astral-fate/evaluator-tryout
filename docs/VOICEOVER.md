# Voiceover: Evaluator Tryout (read over the 15-slide deck)

About 650 words: roughly 4 min 30 s at a calm pace (145 words a minute). Times are running totals.
Every number below matches `results/summary.json` and the slides. If you run long, drop the lines in [brackets].

---

**Slide 1 · Title** (0:00–0:20)
Who can we trust to give away AI safety money? Evaluator Tryout is a one-sitting test. Candidates forecast real
grant proposals from the past, whose outcomes are already known, and get scored against a recalibrated language model.
That gives a funder a signal in an hour, years before a live track record could exist.

**Slide 2 · The setup and the twist** (0:20–0:45)
About thirty to sixty people do AI safety grantmaking full time, while funding passes a billion dollars a year.
Plenty of people would help evaluate. The problem is that a funder has no quick way to trust a new one.
Here is the twist: the answers to thousands of past calls are already public. This Apollo Research proposal from
2023 asked for six hundred thousand dollars, raised about three hundred and forty thousand, and was completed.
Nobody uses records like this to test people.

**Slide 3 · The discovery** (0:45–1:05)
I took 189 AI safety and governance grants from Manifund, posted between 2023 and May 2025, all with known outcomes.
A language model reading the full text ranks funded proposals above unfunded ones eighty percent of the time,
so the text holds real signal. Proposal length holds none.

**Slide 4 · The solution** (1:05–1:25)
So the tool is simple. Everyone gets the same proposals and the same two questions: did it reach its minimum
funding, and was it later completed? Scores are compared against four baselines on the same items.
It is a static web app, no accounts, no server, and it is live now.

**Slide 5 · The dataset** (1:25–1:45)
Every number traces to one public source: 2,287 projects from the Manifund API, narrowed to 189 resolved grants,
a 24-item tryout set, and four experiments. The code, the data and the results are public, and the QR codes take
you there.

**Slide 6 · Demo step 1, open** (1:45–2:00)
Here is the live site. Before you start, the bar is on screen: on these 24 proposals the base rate scores 0.207,
and the recalibrated model scores 0.135. Lower is better. I pick the quick tryout: eight proposals, about
fifteen minutes.

**Slide 7 · Demo step 2, read** (2:00–2:15)
Each proposal appears exactly as it was posted: the date, the goal and the minimum ask, and the full text.
The outcome stays hidden. On the right are the two fixed questions and the historical base rates.

**Slide 8 · Demo step 3, forecast** (2:15–2:30)
I drag two probabilities, here eighty-five percent funded and forty-five percent completed, and leave one line
on why. [Completion can never be higher than funding.] To show the flow, these demo answers are the model's own
forecasts, not a person's.

**Slide 9 · Demo step 4, score** (2:30–2:45)
The score comes back at once: a Brier score of 0.097, beating the base rate and the raw model, and level with the
recalibrated model on the same eight proposals.

**Slide 10 · Demo step 5, calibration** (2:45–3:00)
Next comes calibration: when you said seventy percent, how often did it happen? "Too confident" is the newcomer's
usual mistake. Then every proposal is revealed with its real outcome.

**Slide 11 · Demo step 6, card** (3:00–3:15)
Finally the candidate downloads a calibration card, a small file with their score, the baselines and every
forecast. A funder lines these cards up side by side and tries the best people on live applications.

**Slide 12 · Proof 1: the bar** (3:15–3:40)
Why a recalibrated model? Raw, the model is overconfident: it scores 0.210, no better than guessing the base rate,
0.211, every time. Corrected for overconfidence on other proposals, it scores 0.175, seventeen percent lower error.
So a person who beats 0.175 is adding judgement a machine does not have.

**Slide 13 · Proof 2: what it catches** (3:40–4:05)
It also shows the trap. When the raw model said a project would finish, on average eighty-four percent, only
thirty-eight percent did. The tryout shows each candidate that same picture of their own calls. [It has limits.
Funding and completion are proxies, not impact. Twenty-four items only catch big gaps. And public answers can be
looked up, so real screening should use a funder's private archive.]

**Slide 14 · Takeaways** (4:05–4:25)
Three things a funder can do this month. Screen would-be evaluators with the eight-item tryout. Swap in your own
past applications. And set the pass line first: a thirty-person pilot that passes if grantmakers beat the base
rate by at least ten percent.

**Slide 15 · Thank you** (4:25–4:35)
Who can we trust to give away AI safety money? Ask them to forecast the past. Know in an hour, not in two years.
Thank you.
