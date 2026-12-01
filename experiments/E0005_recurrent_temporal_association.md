# Experiment E0005: Recurrent temporal association with local plasticity

## Status and metadata
- Status: proposed; preregistration draft, not implemented or run
- Date: 2026-12-01
- Code revision: pending
- Owner: AGI-LAB 2.0

## Research question and prior work

**Question:** In a small recurrent spiking network, does local pair-STDP learn an event association that can be retrieved from a cue, remain stable, and tolerate held-out pairing intervals better than matched no-learning and order-insensitive controls?

Bi and Poo (1998) measured asymmetric timing-dependent LTP/LTD in cultured hippocampal neurons and found dependence on initial synaptic strength and postsynaptic cell type. This supports testing the rule under bounded weights and varied timing, while cautioning against treating one exponential window as universal. [Primary study](https://www.gatsby.ucl.ac.uk/~pel/course_wuhan/papers/bi.poo_1998.pdf)

Song, Miller, and Abbott (2000) showed that network competition and synaptic balance affect what pair-STDP does in a recurrent model. E0003 also found very high activity under strong coupling with weak inhibition, so network stability must be measured alongside retrieval. [Primary study](https://www.nature.com/articles/nn0900_919)

Vogels et al. (2011) modeled inhibitory plasticity as a homeostatic mechanism for balancing network activity and supporting synaptic memories. This motivates measuring activity and treating inhibitory plasticity as a later ablation, not silently adding it to the first experiment. [Primary study](https://pubmed.ncbi.nlm.nih.gov/22075724/)

**Known:** E0004's update separated assigned order groups in isolated synthetic synapses, but saturated at low noise and did not validly test held-out timing. E0003 supplies a fixed sparse E/I propagation baseline, not a learning baseline. **Uncertain:** Whether local timing updates in a recurrent network create cue-retrievable associations, whether an association survives interference, and whether activity stays in a useful range. **Hypothesis:** With four competing target populations, pair-STDP will achieve at least 0.50 mean cue-to-target accuracy on held-out lags (chance is 0.25), exceed both controls by at least 0.15 accuracy points across five seeds, and retain at least 0.40 accuracy after the preregistered delay. These thresholds are proposed before implementation and must not be revised after seeing evaluation results.

## Method (preregister before implementation)

- **Task:** Generate seeded episodes pairing each cue population with one of four target populations. During training, activate the cue and assigned target with a controlled pre/post lag. A seed-specific random assignment chooses the target. At recall, present the cue alone and score which target population responds most. The task generator defines pairings and scoring only; the network receives spikes, not answer templates.
- **Network:** Small sparse recurrent E/I LIF network derived from the tested E0003 implementation. Preserve matched topology and input subsets across mechanisms. Make only the designated cue-to-target excitatory synapses plastic; keep recurrent background weights fixed for the first comparison. Bounds and update rates are declared before evaluation.
- **Mechanisms:** Pair-STDP; order-insensitive co-activity Hebbian update; and fixed-weight/no-learning control. Same initial weights, topology, episodes, training count, and compute budget by seed.
- **Training/evaluation separation:** Train on seeded cue-target associations at lag centers of 5, 15, and 25 ms. Evaluate those same learned associations at 8, 18, and 32 ms, which are excluded from training. Evaluation cue presentations do not update weights. Reserve a fixed test-seed list before running; do not tune against its outcomes.
- **Interference/retention:** Evaluate immediately after training, after a fixed no-update interval, and after a separately defined interference phase that presents competing associations. Report original and newly acquired association retrieval separately.
- **Primary outcomes:** held-out cue-to-target accuracy and target-response margin; retention ratio from immediate to delayed recall; change in old/new association accuracy after interference; bound fractions; firing rates, recruited fraction, numerical failures; wall time, updates/second, process RAM, and per-seed results.
- **Ablations:** no-plasticity and symmetric-Hebbian controls are mandatory. An inhibitory-plasticity or homeostatic condition is explicitly deferred until the core comparison is stable and interpretable.
- **Seeds and scale:** at least 5 independent topology/task seeds for the first small network; exact population size, edge count, episode count, timing centers, and weight bounds to be frozen in the TOML config before test evaluation. Start with a size that runs comfortably on CPU, then increase only after the component case is stable.
- **Decision rule:** the preregistered minimum is mean held-out accuracy ≥0.50, at least 0.15 above each control across five seeds, and ≥0.40 after the delay condition. Report seed-level intervals and all slices, including null or negative outcomes. Held-out lag performance must come from actual cue-only network responses. Do not claim broad temporal generalization from this synthetic task.

## Reproduction

- Exact commands: pending implementation and preregistration commit.
- Configuration: planned `configs/plasticity_recurrent_association.toml`; values must be finalized before the experiment runs.
- Tests: pending; component tests must cover timing sign, weight bounds, no-update evaluation, deterministic seeding, task split integrity, and run-record integration.
- Data: generated synthetic episodes only; no external dataset or license applies. Store generator version, seed, train/evaluation split IDs, and split fingerprint in each run record.
- Environment: CPU baseline; GPU/Colab foundation is not yet available and is not required for the initial small task.

## Results

Not run. No implementation, tests, or benchmark result is claimed.

## Limitations and next decision

This is a minimal controlled association task, not language learning or evidence of semantic memory. A teacher signal is not planned; any implementation that requires answer-coded plasticity must be treated as a protocol revision and documented before evaluation. The task's synthetic event vocabulary, small number of associations, and chosen LIF/STDP parameters restrict external validity. The E0004 run remains unchanged and cannot count as E0005 evidence.

Before implementation, resolve the Milestone 0–1 GPU/Colab requirement from the charter or document an explicit project-level scope change. Then commit this preregistration, freeze the config and tests, and implement/run E0005 under a new code revision.
