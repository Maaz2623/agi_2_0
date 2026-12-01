# Experiment E0009: Context-conditioned reward prediction for delayed local credit

## Status and metadata

- Status: preregistered (protocol amendment A1); first engineering pilot completed; confirmatory run blocked pending policy-readout repair
- Date: 2026-12-01
- Milestone: 4 — Credit assignment and delayed learning
- Code revision: pending implementation commit; this protocol is committed before the confirmatory run

## Research question and prior work

**Question:** On a seed-randomized contextual reward task, does a learned context-conditioned reward prediction error improve online local eligibility learning when scalar outcomes are delayed and distractor activity intervenes, compared with raw global reward, reward-time-only local activity, and a conventional policy-gradient learner?

Izhikevich (2007) modeled how a synaptic trace of recent spike timing could remain eligible for seconds and be modulated by later dopamine-like signals. This motivates a local eligibility trace, but does not establish that one exponential trace works under arbitrary activity or tasks. [Primary study](https://doi.org/10.1093/cercor/bhl152). Frémaux, Sprekeler, and Gerstner (2010) analyze conditions for reward-modulated STDP to support behavior across stimuli, including the role of reward-prediction baselines. This motivates testing a learned context value rather than assuming raw scalar reward is informative. [Primary study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6634722/). Williams (1992) derives REINFORCE-style updates whose expected direction follows expected reinforcement gradients for stated conditions, providing a conventional stochastic policy-gradient comparison. [Primary study](https://doi.org/10.1007/BF00992696). Bellec et al. (2019/2020) separate forward-computed local synaptic eligibility from a neuron-specific learning signal in e-prop, motivating future comparisons of learning-signal pathways; E0009 tests a scalar reward-prediction-error signal first and does not claim to implement e-prop. [Primary paper](https://arxiv.org/abs/1901.09049).

**Known:** E0006 learned a scripted four-event task with explicit reward labels, but the same-data table tied it. E0008's reward-modulated eligibility stayed near chance on a harder online association task; it used a scalar outcome without a learned context-conditioned value baseline or intervening distractor events. **Uncertain:** Whether a learned baseline makes reward modulation informative in a stochastic choice task; whether local eligibility protects credit assignment from intervening activity and longer delays; how its sample efficiency, stability, and scaling compare with a conventional policy-gradient baseline. **Hypotheses:** (1) local eligibility with context-conditioned reward prediction error exceeds raw-reward local eligibility by ≥0.10 held-out optimal-action accuracy at a 1,000 ms delay for at least two population sizes; (2) at 1,000 ms, that method loses ≤0.10 accuracy relative to its zero-delay condition at at least two sizes; (3) it exceeds reward-time-only local learning by ≥0.10 at 1,000 ms for at least two sizes; (4) the conventional policy-gradient comparison is within 0.10 accuracy of local context-RPE eligibility at zero delay, with efficiency and cost reported independently. Thresholds are frozen before the confirmatory sweep.

## Method

- **Task:** For each confirmatory seed, generate eight contexts and four actions. Randomly assign one optimal action per context. The hidden reward map is independent by seed. The optimal action yields reward +1 with probability 0.8 and −1 otherwise; each other action yields +1 with probability 0.2 and −1 otherwise. Every learner chooses actions and receives only its sampled scalar reward; the hidden map and optimal-action labels are never passed to the learner. Evaluation reports optimal-action selection and reward on independent outcome draws.
- **Training and held-out evaluation:** 256 training choices per seed and method, followed by 16 independent held-out action probes per context (128 total). Methods share the seed-specific reward map and task schedule; held-out probes do not update model parameters or critic values. Training episodes per optimal-action context, reward trajectory, and held-out performance are all reported. This finite synthetic task is a controlled credit-assignment test, not language or broad representation evaluation.
- **Delay/interference:** Reward arrives after 0, 250, or 1,000 ms. For nonzero delays, four randomly selected distractor-context pulses drive the network before the outcome. Eligibility decays according to elapsed simulated time; intervening distractor spikes can create competing eligibility. Time between events is advanced analytically rather than integrating every idle millisecond. Only one outcome is pending at once, so overlapping reward queues are outside this experiment.
- **Mechanisms:** (a) no-learning/random policy control; (b) online local reward-modulated spike eligibility with raw ±1 reward; (c) the same local eligibility gated by reward minus a learned context-conditioned value baseline; (d) local reward-time activity without a retained eligibility trace; (e) REINFORCE-style policy gradient with a context value baseline; and (f) a tabular context-action reward-mean baseline. Neural methods use the same sparse 80/20 E/I LIF populations and action readout. During response windows, all action populations receive an equal bias drive so they produce measurable activity; only context-dependent recurrent input and subsequent plasticity can separate choices. The policy-gradient and table baselines receive the same task maps, episode budgets, and delay schedule; they are run once per seed/delay rather than redundantly for each neural population size.
- **Scale and seeds:** 10k/50k/100k neural populations, out-degree 32, five confirmatory seeds [4109, 4211, 4327, 4421, 4523], 256 training choices and 128 held-out probes per seed. CPU only. The confirmatory matrix is 180 neural conditions (four neural methods × three sizes × three delays × five seeds) plus 30 non-neural baseline conditions (two methods × three delays × five seeds), 210 conditions total. Twelve event groups use 2.5% of excitatory neurons each.
- **Controls:** Same random reward map and episode budget per seed across methods; initialization, action sampling, distractors, and reward outcomes use declared deterministic substreams. Each method samples its own actions and receives outcomes for those actions; no method is forced to replay another learner's actions. No hidden labels, grammar, action answer map, or hand-authored stimulus-response behavior is provided to any learner. The evaluator alone uses the hidden optimal-action map to score generalization.
- **Primary outcomes:** Held-out optimal-action accuracy and realized reward; learning curves; training choices to 60% optimal-action accuracy if reached; reward-modulator / baseline errors; eligibility magnitude and decay; weight-bound fractions; finite-state failures; firing rates/recruitment; parameter counts; neuron-steps; wall time; throughput; and peak RSS. Report every seed, size, method, and delay. Compare neural and non-neural methods at identical experience counts and clearly distinguish compute costs.
- **Decision rule:** Assess only the frozen thresholds above. Report any failures, floor effects, or baseline advantages; do not tune on held-out outcomes. A positive result is evidence for this synthetic stochastic task only.

## Reproduction

- Exact confirmatory command: `agi-lab run configs/credit_assignment_contextual_reward.toml`
- Planned engineering: focused component tests, full project test suite, and a separate non-confirmatory runner smoke configuration before the confirmatory run.
- Data: generated per-seed stochastic reward maps and sampled reward outcomes; no external dataset or license. Persist the generation configuration and seeds, not learner-visible hidden maps in training artifacts.
- Confirmatory results and environment: pending.
- **Protocol amendment A1 (before implementation or outcomes):** Reduced held-out probes from 128 per context (1,024 total) to 16 per context (128 total). A resource estimate showed that repeated 100k-neuron LIF evaluation across 210 planned conditions would dominate CPU cost while adding repeated measurements of the same eight hidden context-action assignments. The revised 128 held-out probes preserve independent reward draws across all contexts and match the per-condition evaluation scale used by E0008. No training data, seeds, hypotheses, or decision thresholds changed. This amendment is recorded before the confirmatory run.

## Results

### Non-confirmatory engineering pilot (2026-12-01)

- Command: `agi-lab run configs/credit_assignment_contextual_reward_development.toml`
- Configuration: one 10k population, seed 9917, 256 training choices, 128 held-out probes, 0/250/1,000 ms delays, four distractor pulses for delayed rewards; 18 neural and 6 baseline conditions.
- Run artifact: `runs/E0009_contextual_reward_credit_assignment_development-20261201T112645-fe674adf/` (local, ignored by Git).
- All 18 conditions completed with zero numerical failures. Runtime was 82.76 s; 2.08896B neuron-steps; peak RSS 43.6 MB.
- Neural held-out optimal-action accuracy was 0.2266 for no-learning, raw-reward eligibility, context-RPE eligibility, and reward-time-only learning at every tested delay. Eligibility updates and weight changes occurred, but the learned neural policies did not change held-out choices relative to no-learning. On an identical-seed diagnostic probe, no-learning and both eligibility methods selected exactly the same 128 held-out actions.
- The policy-gradient baseline reached 0.875–1.000 and the tabular baseline 1.000 across these pilot conditions. These results are development-only, from one seed and one size, and are not confirmatory evidence.
- Follow-up readout scale probes (same task seed, 10k, zero delay) varied action bias, learning rate, and recurrent coupling. Accuracy stayed between 0.1328 and 0.2188; stronger coupling caused action imbalance but did not produce useful context accuracy. This rules out a simple global gain adjustment as a sufficient fix.
- A subsequent global out-degree sweep (64/128) did not return within several minutes and was stopped before any result was emitted. It is excluded from the performance evidence and demonstrates that increasing every neuron's fan-out is not an acceptable CPU scaling fix.

**Interpretation:** The neural circuit is currently crediting synapses without converting those changes into context-dependent action selection. The primary issue appears to be the context-to-action pathway/readout and its connectivity scale, not whether eligibility updates execute. Confirmation must wait while this causal path is instrumented and repaired using development conditions only.

**Protocol amendment A2 (engineering topology, before further pilot):** Keep the 10k/50k/100k sizes, seed set, task, training and held-out schedules, methods, delay conditions, hypotheses, and decision thresholds fixed. For context-input neurons only, replace their outgoing random recurrent edges with a balanced, seeded-random projection of eight edges to each action population; all contexts project to all actions with equal fan-out. This changes no learner-visible labels and encodes no correct-action mapping. The change isolates the context-to-action pathway and avoids increasing the full recurrent graph's degree. Pilot results after this amendment remain non-confirmatory; freeze the implementation and its configuration before the E0009 confirmatory sweep.

**Protocol amendment A3 (engineering readout, before multi-delay pilot):** The A2 projection alone left action probabilities uniform. The readout now combines measured action-population activity with the mean learned synaptic-weight change in the currently cued context-to-action projection. The same operation is used at training and evaluation; it consults only current context input and learned synapse values, never the evaluator's map. The equal random projections and hidden map remain as specified. This is a population-level synaptic readout, added to test whether learned local weight changes can influence policy output. It changes implementation, not the task, evaluation, hypotheses, thresholds, or confirmation matrix. All further results remain engineering-only until the implementation is frozen.

**Next engineering check:** Run the same 10k development matrix with five development-only seeds [9917, 10007, 10009, 10037, 10039] before touching the reserved confirmatory seeds. This tests whether the observed improvement is reproducible at one size; it is not a hypothesis test or a substitute for the preregistered confirmation.

### Second non-confirmatory engineering pilot (2026-12-01)

- Command: `python -m agi_lab.cli run configs/credit_assignment_contextual_reward_development.toml` with `PYTHONPATH=src`.
- Run artifact: `runs/E0009_contextual_reward_credit_assignment_development-20261201T115039-e57fccbe/` (local, ignored by Git).
- One 10k population and seed 9917; 256 choices and 128 held-out probes; 0/250/1,000 ms delays; 18/18 conditions completed with no numerical failures.
- Runtime 106.83 s, 2.08896B neuron-steps, peak RSS 45.4 MB.
- Held-out accuracy by delay (single seed):

| Method | 0 ms | 250 ms | 1,000 ms |
|---|---:|---:|---:|
| No learning | 0.227 | 0.227 | 0.227 |
| Raw reward eligibility | 0.336 | 0.313 | 0.281 |
| Context-RPE eligibility | 0.359 | 0.305 | 0.273 |
| Reward-time activity, no trace | 0.203 | 0.211 | 0.227 |
| REINFORCE with context baseline | 1.000 | 0.875 | 1.000 |
| Tabular context/action value | 1.000 | 1.000 | 1.000 |

The balanced projection alone did not improve accuracy. Adding a context-conditioned synaptic-population readout made learned weights affect action probabilities and yielded above-chance held-out performance for both eligibility variants. At 1,000 ms, context-RPE was 0.008 below raw eligibility and only 0.047 above reward-time-only learning, so pilot hypotheses 1 and 3 are not supported at this point; it lost 0.086 from immediate to 1,000 ms, provisionally within hypothesis 2's tolerance. It was 0.641 below REINFORCE at zero delay, so hypothesis 4 is not supported. These are single-seed development results, not hypothesis decisions. Larger seeds and populations are required, and the policy-gradient/table advantage is substantial.

### Five-seed 10k engineering validation (2026-12-01)

- Command: `python -m agi_lab.cli run configs/credit_assignment_contextual_reward_development.toml` with `PYTHONPATH=src`.
- Development seeds: 9917, 10007, 10009, 10037, 10039; all reserved confirmatory seeds remain untouched.
- 90/90 conditions completed with zero numerical failures. Runtime 560.22 s; peak RSS 47.1 MB.
- Held-out optimal-action accuracy, mean ± sample standard deviation across five seeds:

| Method | 0 ms | 250 ms | 1,000 ms |
|---|---:|---:|---:|
| No learning | 0.244 ± 0.045 | 0.244 ± 0.045 | 0.244 ± 0.045 |
| Raw reward eligibility | 0.361 ± 0.053 | 0.338 ± 0.035 | 0.295 ± 0.044 |
| Context-RPE eligibility | 0.384 ± 0.055 | 0.336 ± 0.053 | 0.300 ± 0.043 |
| Reward-time activity, no trace | 0.238 ± 0.030 | 0.233 ± 0.046 | 0.242 ± 0.047 |
| REINFORCE with context baseline | 1.000 ± 0.000 | 0.975 ± 0.056 | 1.000 ± 0.000 |
| Tabular context/action value | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.975 ± 0.056 |

RPE eligibility stayed 0.084 below its immediate condition at 1 s (within the 0.10 tolerance at this one size), but beat raw reward by only 0.005 at 1 s and beat reward-time-only learning by 0.058. It remained 0.616 below REINFORCE at zero delay. Thus the development data do not support hypotheses 1, 3, or 4; hypothesis 2 has preliminary support at 10k only. These are development seeds, so this is not a confirmatory decision.

**Stability and cost:** No finite-state failures occurred. Plastic weights reached neither bound in this run; mean absolute weight change across plastic methods/conditions was 0.049. Correct firing-rate calculation from raw spikes and active integration time gives about 5.21 Hz excitatory at zero delay and 8.19 Hz with the four distractor pulses (all neural conditions). The previous metric divided by full simulated delay, incorrectly lowering reported delayed-condition firing rates; that reporting bug is fixed in the current source. Total activity was 10.44B neuron-steps across 90 conditions. The five-seed 10k check establishes reproducible above-chance local learning but also a large quality and learning-efficiency gap to conventional baselines. It does not test scaling beyond 10k.

## Limitations and next decision

The controlled eight-context/four-action task isolates delayed credit assignment but is much narrower than language or open-ended behavior. The policy-gradient baseline has a different, much smaller parameterization than the LIF populations; report sizes and compute rather than imply parameter-matched equivalence. Only one reward may be pending, so the experiment does not test overlapping temporal assignments. The scalar reward distribution and random map are synthetic. The current engineering pilot shows that plastic weight changes do not influence held-out action choices. Keep confirmatory outcomes uninspected until the implementation has a working causal credit-to-policy path; if the task/protocol changes, record a new amendment before confirmation.
