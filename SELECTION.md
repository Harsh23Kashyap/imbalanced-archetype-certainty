# Paper selection

Speed-first rule for this package: at most 2 candidates, take the first that passes the gate (pip code, public data, primary experiment under about 15 minutes on a CPU per run, so under 30 minutes with a clean rerun). Candidate 1 failed, candidate 2 passed, so no further candidates were looked at. Checked 2026-12-02.

## Candidate 1: Unlearning-based sliding window for continual learning under concept drift

- Venue and year: arXiv preprint 2603.14484v1, 15 March 2026 (cs.LG), 14 pages
- Authors (arXiv metadata): Michal Wozniak, Marek Klonowski, Maciej Maczynski, Bartosz Krawczyk. Krawczyk is 4th of 4 (last author).
- Open access: https://arxiv.org/abs/2603.14484 (CC BY 4.0 per the arXiv HTML page)
- Code: https://anonymous.4open.science/r/MUNDataStream-60F3. The site API returned `{"error":"repository_expired"}` on 2026-12-02, so no code and no license could be read.
- Data: MNIST and Fashion-MNIST streams built by the authors (public base data).
- Gate
  - Authorship: pass (last author).
  - Access: pass.
  - Artifact: fail (code expired, license unknown).
  - Data: pass (public base sets; stream construction would be rebuilt from the text).
  - Compute fit: fail. Every experiment uses ResNet18 with Certified Data Removal (Hessian-vector products) and sliding-window retraining from scratch; the stream length and window size are not stated in the text.
  - Kind of result: the headline result in Table 1 is wall-clock seconds per batch (SW 6.27 to 6.67 s, UIL 2.04 to 2.19 s), a timing study, which this package avoids.
- Result: fails the gate.
- Substance scores (out of 100): scientific value 22/30, centrality 22/25, headroom 14/20, scale invariance 6/15, application and fit 6/10 = 70.

## Candidate 2: Understanding imbalanced data: XAI & interpretable ML framework

- Venue and year: Machine Learning (Springer), published online 2024-01-16, DOI https://doi.org/10.1007/s10994-023-06414-w
- Authors (paper author block and OpenAlex): Damien Dablain (University of Notre Dame), Colin Bellinger (National Research Council of Canada), Bartosz Krawczyk (Virginia Commonwealth University at the time), David W. Aha (US Naval Research Laboratory), Nitesh V. Chawla (University of Notre Dame). Krawczyk is 3rd of 5. The paper predates his RIT appointment; his affiliation in it is VCU.
- Open access: CC BY 4.0 (paper's Open Access statement). Copy used: NRC Publications Archive PDF, https://nrc-publications.canada.ca/eng/view/ft/?id=cde6bf62-f377-4001-9c10-9451233cc9c7 (Springer's PDF link returned a bot challenge page).
- Code: https://github.com/dd1github/XAI_for_Imbalanced_Learning at commit 9496e71972a604c1f09a123367c52bf5daf9d36e. LICENSE file read: MIT License, Copyright (c) 2022 dd1github.
- Data: CIFAR-10 (public). The repository also ships extracted CIFAR-10 feature embeddings (`data/CE_cifar10_train.csv`) and a Google Drive link to a pre-trained model.
- Gate
  - Authorship: pass (co-author, verified in the paper's author block).
  - Access: pass.
  - Artifact: pass (MIT code; the archetype step is scikit-learn NearestNeighbors with K = 5).
  - Data: pass (CIFAR-10, imbalanced subset built by `imbalance_cifar.py`).
  - Compute fit: pass, estimated. The archetype and nearest-adversary analyses run on 12,046 x 64 embeddings with scikit-learn, which takes seconds. A fresh embedding needs a ResNet-32 on 12,046 training images; the paper trains 200 epochs on one NVIDIA 3070, which does not fit, so a fresh model would be trained for far fewer epochs on CPU, or the released model would be used. This estimate is not measured yet.
  - Scale: the CIFAR-10 row is the smallest of the 5 datasets in Table 1 and is the one the released code targets.
  - Not a timing study: the result is a KL divergence (Table 2) and per-archetype true-positive rates (Fig. 2).
- Result: passes the gate.
- Substance scores (out of 100): scientific value 20/30, centrality 18/25, headroom 15/20, scale invariance 11/15, application and fit 8/10 = 72.

## Chosen paper

Chosen paper: Understanding imbalanced data: XAI & interpretable ML framework (Dablain, Bellinger, Krawczyk, Aha, Chawla; Machine Learning 2024).

Why it won: it is the first of the 2 candidates that passes the gate. The code is MIT licensed, the data is public, and the reproduced result (CIFAR-10 row of Table 2, nearest-adversary KLD 0.5561 against random 4.535, and the CIFAR-10 panel of Fig. 2) comes from a scikit-learn nearest-neighbour analysis that fits on a CPU. Candidate 1 failed on expired code, ResNet18 retraining cost and a wall-clock headline result.

## Risks for the next stage

- The code that computes Table 2 (KLD for NNB, FDR and random) was not found in the repository by a text search for "KLD", "kl_div" and "entropy"; it may need to be written from the paper's description.
- The pre-trained model is on Google Drive, probably as a PyTorch pickle; it must follow the weights_only conversion rule, or a fresh shorter-trained model is used instead.
