# Substance

## What an expert learns

On the authors' released CIFAR-10 embeddings, the model's softmax certainty ranks training errors better than the K = 5 neighbour count behind the archetypes (AUROC 0.952 against 0.879 on 300 errors in 7,443 rows, difference 95% interval -0.099 to -0.046), and it still separates errors inside the safe archetype (AUROC 0.981, 106 errors in 7,020 safe rows).

## Strongest objection

The comparison is on training rows the network was fit to, while the paper's interest is in explaining errors, mostly on held-out data; certainty on training rows measures fit, and archetypes were never proposed as an error detector, so the result narrows what archetypes add for locating errors on this one model without showing they add nothing for explanation or on validation data.

## Auditor verdict

Accept. The extension answers one preregistered question with a denominator, a named control and a margin, and the result clears the margin (upper bound -0.046 against -0.02) on 300 errors in 7,443 rows. An independent validator and a bit-identical rerun back it. The objection above stands as the main limit and is stated on the site and in the email: these are training errors from one released model, and Table 2 was not reproduced.
