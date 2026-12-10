# iCAPP 2.0 | Model and system card

## Intended use
US postsecondary discovery, comparable institution exploration, historical academic award research and human review. Educational research prototype for ITAI 2372. Not admissions, licensing, scholarship or transfer-credit determination. Do not enter identifying data.

## Data and provenance
- NCES IPEDS HD2024 and C2024_A: 5,912 institutions across 50 states and DC; 194,504 positive first-major institution/CIP/credential records, 1,549 fields and 5,693 institutions.
- IC2023_AY: historical tuition; 3,426 complete feature records, 2,486 missing tuition, 11 at least one zero tuition value. Published tuition is not net price.
- Dataset fingerprints in scorecard_catalog.json and program_index.json; trained model fingerprint in real_model.json. Source verification is required for current requirements.
- Nursing awards are historical and not accreditation or board approval.

## Trained model
K Means, k=4, seed 2372, 20 initializations; eight features (two log-transformed standardized tuition values and six one-hot institutional level/ownership indicators). Training-only scaler, stratified 80/20 split, 2,740 training and 686 holdout institutions. Exact Euclidean nearest-neighbor retrieval uses the same transform; no supervised labels. Similarity does not measure quality, admission likelihood or individualized suitability.

## Measured evaluation
Held-out silhouette 0.394929; Davies-Bouldin 0.82619; 686/686 holdout cluster inference agreements with scikit-learn. One small zero-tuition cluster requires investigation. Neither silhouette nor inference agreement measures student outcomes or recommendation relevance. Coverage: 2,366/2,770 four-year-or-above; 1,013/1,484 two-to-under-four; 47/1,658 less-than-two. No demographic fairness or independent relevance study. The synthetic model is a separate classroom demonstration.

## AI fit and human authority
K Means discovers patterns, nearest neighbors retrieve comparable features, deterministic search filters academic evidence and budgets, and humans verify current requirements and decide whether to pursue options. Optional OpenAI Responses generation is disabled by default; evidence retrieval is deterministic and free of external model calls. Citation ID checks do not establish entailment. No automated submissions.

## Controls and monitoring
On-demand quality snapshot, matching source/model fingerprints, bounded input validation, missing values disclosed, local human review history and export. Local browser history is not authenticated, immutable or synchronized. No continuous drift surveillance or regulatory compliance certification. Model card metrics refer to the existing fitted artifact, not new training in 2.0.

## Reproduction
See train_real.py, real_ml.py, program_intelligence.py, import_scorecard.py and README. Training evidence: https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48665737430 . Academic program evidence: https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48666846969 . Governance evidence: https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48669585873 . Verify the current 2.0 workflow runs independently.

## Release boundary
The 2.0 release integrates the validated engines through a responsive guided journey and saved workspace. It does not upgrade the model or activate external generation. No claim of global competitive performance, external accessibility certification or production validation.
