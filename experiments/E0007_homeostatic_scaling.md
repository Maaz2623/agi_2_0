# Experiment E0007: Homeostatic scaling during reward-modulated learning

## Status and metadata

- Status: completed; preregistered saturation and retention criteria supported on the synthetic task
- Date: 2026-12-01
- Run revision: base commit `563a05c70e24a961a7bb2f7662e13751c39f470e`, dirty working tree. The source and result documentation were committed afterward in `734f8b33421bb640c1ad6f27d8f5df0f1b6c0451` and merged to `main` at `ef4b7aebfcfffe72b448836548e1727ff60143bf`. The original run record does not contain a source-tree hash, so it cannot prove byte-for-byte identity with the later commit.
- Milestone: 3 — Synaptic learning foundation

## Research question and basis

**Question:** Can a slow postsynaptic homeostatic mechanism reduce weight-bound saturation during reward-modulated eligibility learning without erasing cue-retrievable sequence associations?

Hebbian and reward-modulated plasticity can change activity and synaptic strength in a way that risks runaway or quiescent states. Turrigiano and Nelson review homeostatic plasticity and multiplicative synaptic scaling as mechanisms that regulate activity while tending to preserve relative synaptic strengths. [Turrigiano & Nelson (2004), primary review](https://doi.org/10.1038/nrn1327). Oja derived a normalized Hebbian update that constrains weight growth and links the constrained rule to principal-component extraction; this supports normalization as a mathematical comparison, not a biological identity claim. [Oja (1982), primary study](https://hasler.ece.gatech.edu/Courses/MachineLearning/FoundationalPapers/Oja_1982.pdf).

**Known:** E0006 achieved 1.00 successor accuracy across 0–2 s reward delays, but approximately 25% of task-specific edges reached each bound at 0/250 ms. Its transition-table baseline also scored 1.00, and its training used scripted event-order updates rather than online training-time spikes. **Uncertain:** Whether slow postsynaptic scaling can regulate task-specific input strength during continued reward learning while preserving recall, especially as the exposure budget doubles. **Hypothesis:** Per-neuron multiplicative normalization of incoming event-to-event excitatory weights toward each neuron's initial total will reduce the fraction of those weights at either bound by at least 50% relative to eligibility-only training, while keeping cue-successor accuracy at or above 0.75 at 0 and 1,000 ms, at all three network sizes. Thresholds are frozen before implementation.

## Method

- **Task:** Reuse the randomized four-event cycle and balanced forward (+1)/reverse (−1) rewards. Double training to 100 forward/reverse episode pairs to test continued accumulation and saturation.
- **Conditions:** Reward eligibility alone vs. reward eligibility plus homeostatic scaling, each at reward delays 0, 250, and 1,000 ms. Cross with 10k, 50k, and 100k cells and five new seeds [1201, 1301, 1409, 1511, 1601] for 90 conditions. The transition-frequency table is retained as an exact task reference.
- **Scaling rule:** After each rewarded episode, for each postsynaptic event neuron, multiply its incoming event-to-event excitatory weights by a common factor so their sum approaches that neuron's initial sum, with a slow exponential correction time constant of 20 episodes. Clip to the same [0.05, 0.70] bounds. This is a synaptic normalization/scaling comparison; it does not use observed firing rate as a control signal, and must not be described as a validated firing-rate homeostat.
- **Evaluation:** Reuse E0006 cue-only recall (40 ms cue, 60 ms readout), with no plasticity during recall. Report every seed and size.
- **Primary outcomes:** Successor accuracy, response margin, bound fractions, total event-edge strength by postsynaptic neuron, transition-weight separation, E/I rates, recruitment, CV², numerical failures, wall time, throughput, and peak RSS. Report the transition table baseline and all seed-level data.
- **Decision rule:** Support requires at least 50% relative reduction in total bound fraction and accuracy ≥0.75 at 0/1,000 ms for every size. If scaling preserves accuracy but fails to lower saturation, or lowers saturation while harming accuracy, report the trade-off and do not claim success.
- **Compute:** CPU-only; run the complete 90-condition grid at 10k/50k/100k cells. GPU is deferred unless measured CPU memory/runtime blocks completion.

## Reproduction

- Exact command: `agi-lab run configs/plasticity_homeostatic_scaling.toml`
- Implementation: `src/agi_lab/neural/reward_eligibility.py` (optional scaling path) and `src/agi_lab/neural/homeostatic_scaling_experiment.py`.
- Tests: `python -m pytest tests/test_reward_eligibility.py -q` — 6 passed; `python -m pytest -q` — 37 passed. E0007 smoke command completed 4/4 expected conditions.
- Exact confirmatory command: `agi-lab run configs/plasticity_homeostatic_scaling.toml`.
- Data: synthetic, seed-generated sequence events; no external dataset/license applies.

## Results

- Run: `runs/E0007_homeostatic_scaling-20261201T085519-722d8b4a/`; status completed; 90/90 conditions; 0 numeric failures; 1.92B neuron-steps; 475.58 s wall time; peak RSS 47,398,912 bytes (45.2 MiB); CPU only. Run sampling recorded 85 CPU samples and 12.65% peak CPU use of system capacity.
- Eligibility-only scored 1.00 accuracy at all sizes and delays. Mean total task-edge bound fraction was approximately 0.50 (about 25% at each bound).
- Eligibility plus scaling scored 1.00 at all sizes and delays. Mean total bound fraction was about 0.14 across delay conditions, a 70%+ reduction versus eligibility-only. At 0 ms, the average lower/upper bound fractions were approximately 0.092/0.054. At 250 ms they were 0.092/0.054; at 1,000 ms they were 0.092/0.043. Scaling therefore met the preregistered ≥50% saturation reduction and ≥0.75 accuracy thresholds at all sizes and at 0/1,000 ms.
- Mean absolute per-neuron event-input-sum error fell from about 0.065 with eligibility-only to 0.011–0.012 with scaling, confirming the normalization acted on its target quantity.
- The transition-frequency reference scored 1.00 for all conditions. The neural system did not outperform the exact table baseline.
- Scaling reduced the 0 ms response margin (approximately 0.35–0.39 Hz vs. 0.47–0.49 Hz eligibility-only), while margins at 250 and 1,000 ms were around 0.47–0.51 Hz. Accuracy remained at ceiling. No numerical failures occurred.

The preregistered saturation/accuracy hypothesis was supported on this synthetic task, with a lower response-margin trade-off at immediate reward. Full per-seed results are in `metrics.jsonl`; the machine record is `run.json`.

## Limitations and next decision

This mechanism controls task-specific synaptic sums rather than measured neuronal firing rates. Training event timing remains scripted, so online interactions between spiking and plasticity are not tested. The four-event task and exact transition table baseline limit generalization claims. Follow with activity-dependent rate homeostasis and online spiking-driven learning, plus broader held-out sequence compositions. Do not infer language capability or advantage over the lookup baseline.
