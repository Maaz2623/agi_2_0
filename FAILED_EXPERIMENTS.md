# Failed experiments

# Negative and inconclusive results

No experiment has a recorded runtime failure. E0004 completed, but its claimed held-out timing probe is inconclusive because the scalar metric does not evaluate task performance separately at the held-out intervals. This is a validity limitation, not a failed run. See [E0004](experiments/E0004_pair_stdp_order_learning.md) for exact setup, recorded results, diagnosis, and follow-up. Preserve failed and inconclusive findings rather than removing or replacing their records.

E0008's run completed without numeric failures, but the preregistered useful-learning hypothesis for reward-modulated eligibility was not supported on the online random-association task: immediate and 1-second delayed reward conditions stayed near chance across 10k–100k cells. Pair-STDP learned above no-learning but remained below the same-data frequency-table learner. These are negative scientific outcomes, not runtime failures; keep their full protocols and metrics in [E0008](experiments/E0008_online_spike_learning.md).

E0009's first engineering pilot completed without numerical failures, but all neural methods stayed at chance (0.2266) despite synaptic weight changes; identical-seed no-learning and eligibility learners selected the same held-out choices. Global drive, coupling, and learning-rate probes did not fix the readout. Balanced seeded context-to-action projections plus a synaptic-population readout led to above-chance performance in a later five-seed 10k development matrix, though it remained far below conventional baselines. Preserve both stages in the [E0009 record](experiments/E0009_contextual_reward_credit_assignment.md); neither is confirmatory evidence.
