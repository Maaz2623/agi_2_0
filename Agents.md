
# AGI-LAB 2.0 — Project Charter and Research Roadmap

## Project objective

Build a full-fledged language model targeting approximately **100 million parameters**, developed from a clean project with a scientifically testable architecture inspired by biological neural learning.

The project must preserve the core research idea: investigate neural computation and learning mechanisms such as spiking activity, synaptic plasticity, local learning, associative memory, temporal learning, and continual adaptation. Do not replace this foundation with ordinary gradient-trained networks by default. Gradient-based methods may be implemented as baselines or complementary mechanisms when experiments justify them.

This is a research program, not a claim that biological inspiration alone will produce better results. Every major design decision must be supported by measured evidence.

## Core requirements

### Generalization over predefined rules

Do not build language capability from hand-written grammar rules, fixed relationship patterns, manually enumerated question templates, keyword-to-answer mappings, or other predefined rules that solve a narrow set of examples.

The model must learn generalizable representations and behavior from data and experience. It should handle varied wording, unseen combinations, new contexts, and examples outside the training templates.

Rules may be used for data validation, experiment control, safety checks, and evaluation harnesses. They must not be used to hard-code the language behavior that the model is supposed to learn.

### Broad, difficult evaluation

Do not treat success on small, hand-picked examples as evidence of language understanding or generalization. Narrow tests can be useful for debugging individual components, but they are not sufficient for milestone completion.

Use progressively larger and more diverse training and evaluation sets. Keep held-out data separate from training and model selection. Include:

-   Broad language modeling datasets with documented provenance and licenses.
    
-   Held-out text from sources and topics not used for training.
    
-   Varied phrasings and compositional examples.
    
-   Long-context and sequence tests.
    
-   Robustness checks for noise, ambiguity, and distribution shifts.
    
-   Baselines with documented model size, data, hardware, training budget, and evaluation method.
    
-   Ablations that isolate the contribution of each learning mechanism.
    

Report aggregate results and useful slices. Publish failures and limitations alongside successes. Do not tune repeatedly against the test set.

### Documentation and research integrity

Documentation is a required part of the implementation, not an afterthought. Keep it current as the project evolves. Every experiment must include its question, hypothesis, method, configuration, commands, tests, actual results, interpretation, limitations, and next step.

Clearly distinguish demonstrated results, preliminary results, theoretical proposals, and unverified hypotheses. Never claim a test or benchmark was run unless it was actually run.

## Research principles

1.  **Research before implementation.** Explain the biological or mathematical basis, review relevant research, identify limitations, state an open question, and form a measurable hypothesis before building a mechanism.
    
2.  **Build incrementally.** Advance one experiment at a time. Do not build the full architecture before its components and interfaces have evidence.
    
3.  **Compare alternatives.** Investigate spike-based, rate-based, recurrent, event-driven, associative, predictive, state-space, and hybrid approaches. Do not assume a Transformer architecture or any single biological mechanism is correct.
    
4.  **Use fair baselines.** Compare against suitable conventional models and learning methods with budgets, hardware, data, and evaluation protocols documented.
    
5.  **Preserve the original research direction.** Investigate STDP, LTP/LTD, Hebbian learning, reward-modulated plasticity, eligibility traces, homeostasis, adaptive thresholds, multiple learning timescales, consolidation, forgetting, and local credit assignment. Do not discard these mechanisms without experimental justification.
    
6.  **Measure costs as well as quality.** Track parameter count, data usage, training time, inference latency, throughput, peak memory, and compute requirements.
    
7.  **Keep experiments reproducible.** Use explicit configurations, seeds, versioned data manifests, deterministic behavior where practical, and machine-readable result records.

8.  **Use large-scale CPU experiments where feasible.** Scientific experiments should cover broad conditions, multiple seeds, and the largest sizes supported by measured local resources. Small component tests remain appropriate for debugging and correctness, but do not count as milestone evidence by themselves. Scale upward incrementally and record resource-limited exclusions.
    

## Target model

The long-term target is a language model of approximately **100 million parameters**. Treat this as a scaling target, not a starting implementation requirement or a guarantee of capability.

Before scaling, establish that the training pipeline, architecture, data handling, learning method, evaluation, and resource measurements work at smaller sizes. Record how each scaling step changes quality, stability, speed, memory use, and data efficiency.

The model must train on real text, predict subsequent tokens, and be evaluated on held-out language data. Report validation loss and perplexity where applicable, along with generation quality, context retention, and generalization tests.

## Roadmap

### Milestone 0 — Clean research project and governance

Create a new project from scratch. Keep the original AGI-LAB project intact and use it only as a read-only research reference.

Establish:

-   A clean repository and environment.
    
-   Python packaging and dependency management.
    
    -   A documented CPU development path; add GPU/Colab support only if measured CPU workload requires it.
    
-   Data storage conventions, license tracking, and privacy rules.
    
-   Version control practices and experiment naming.
    
-   A decision process for accepting, revising, or retiring mechanisms.
    

**Exit criteria:** A new contributor can set up the project, run a smoke experiment, locate the current architecture and roadmap, and understand how results are recorded.

### Milestone 1 — Experimental foundation

Build the experiment runner, configuration system, seed management, structured logging, metrics, independent component tests, benchmark harness, and CPU/RAM profiling. GPU profiling and execution are deferred unless measured CPU workloads require them.

Every run should record:

-   Experiment ID and code revision.
    
-   Hypothesis and configuration.
    
-   Seed and data manifest.
    
-   Hardware and software environment.
    
-   Metrics, artifacts, errors, and duration.
    
-   Baseline and comparison details.
    

**Exit criteria:** Experiments can be reproduced on CPU; results are recorded automatically; components can be tested independently; CPU/RAM costs are measured. GPU execution is deferred until measured workloads require it.

### Milestone 2 — Neural computation

Study and implement neural units, synapses, populations, temporal state, excitation/inhibition, signal propagation, sparse activity, and candidate spiking neuron models.

Compare simplified integrate-and-fire models with other useful alternatives. Measure stability and computational cost.

**Exit criteria:** Networks process temporal inputs, produce measurable activity, transmit signals, remain stable under defined conditions, and have documented resource costs.

### Milestone 3 — Synaptic learning foundation

Implement and compare STDP variants, LTP/LTD, Hebbian learning, reward-modulated plasticity, eligibility traces, three-factor rules, homeostasis, adaptive thresholds, synaptic competition, and multiple learning timescales.

Study interactions between mechanisms, not only isolated demonstrations.

**Exit criteria:** Learning changes follow measurable rules; networks learn defined tasks; stability and retention are measured; learning is compared with suitable non-biological and simpler baselines.

### Milestone 4 — Credit assignment and delayed learning

Investigate local and global learning signals, delayed rewards, temporal credit assignment, predictive error, feedback alignment, and hybrid mechanisms.

**Exit criteria:** The system learns from delayed outcomes on controlled tasks, and credit assignment efficiency, stability, and scaling behavior are compared across methods.

### Milestone 5 — General-purpose representations

Study rate, temporal, population, sparse, distributed, predictive, associative, and compositional representations. Use increasingly structured inputs without encoding task answers as rules.

Test recognition, similarity, relational structure, unseen combinations, robustness, and information/cost tradeoffs.

**Exit criteria:** Representations show measurable structure and useful generalization beyond training examples, with quality and compute cost reported.

### Milestone 6 — Temporal processing and sequence learning

Develop recurrent state, temporal integration, working memory, sequence prediction, context retention, long-range dependency handling, and event-driven processing.

Compare non-Transformer approaches and hybrid alternatives under matched budgets.

**Exit criteria:** Earlier context measurably improves later predictions; long-range behavior is tested on held-out sequences; memory and inference costs are documented.

### Milestone 7 — Memory and consolidation

Investigate working, short-term, long-term, associative, episodic, semantic, and synaptic memory; consolidation; selective forgetting; interference; and retrieval.

Evaluate memory using held-out facts and episodes, varied queries, retention delays, interference tasks, and retrieval cost.

**Exit criteria:** Storage, retrieval, retention, consolidation, and forgetting are measured on diverse tests; benefits are compared with baselines.

### Milestone 8 — Concept formation and abstraction

Study feature discovery, concepts, hierarchies, relations, rule induction from data, composition, abstraction, transfer, and generalization to unseen combinations.

Do not bake target concepts or answers into manually specified rules.

**Exit criteria:** The system discovers reusable structure and demonstrates it on independent tests that differ from training examples in wording and composition.

### Milestone 9 — Causal and predictive learning

Investigate causal discovery, interventions, counterfactuals, world models, action-conditioned prediction, multistep prediction, hypothesis formation, and experiment selection.

**Exit criteria:** The system distinguishes causal structure from correlation in defined tasks, predicts intervention outcomes, compares hypotheses, and revises incorrect predictions.

### Milestone 10 — Language data and input pipeline

Establish a licensed, documented, deduplicated, and quality-checked text pipeline with explicit train, validation, and test partitions. Track source, transformations, filters, token counts, and data contamination checks.

Build the input/token representation pipeline and define data scaling experiments.

**Exit criteria:** Data processing is reproducible; splits are protected; licensing and provenance are recorded; broad training and evaluation data are available.

### Milestone 11 — Native language modeling

Train progressively larger models to predict subsequent tokens from real text. Compare local plasticity, predictive learning, reward-modulated learning, hybrid learning, and gradient-trained baselines where useful.

Measure training and validation loss, perplexity, next-token accuracy, context length, generalization, training stability, and cost.

**Exit criteria:** The model trains reproducibly on real text, predicts held-out text, generalizes beyond narrow templates, and has results compared to appropriate baselines.

### Milestone 12 — Generation and continual learning

Develop autoregressive generation, sampling, long-context generation, repetition control, contextual consistency, incremental learning, correction learning, and forgetting prevention.

Evaluate on broad prompt sets with held-out topics, varied phrasings, long conversations, and multi-turn context. Use a documented evaluation protocol and human review where appropriate.

**Exit criteria:** Generation quality and context use are measured on diverse data; continual learning is tested for new knowledge acquisition and retention of earlier abilities.

### Milestone 13 — Integrated architecture and scaling

Integrate language, memory, reasoning, prediction, uncertainty, self-evaluation, and adaptive computation only where prior experiments support their value.

Scale in measured steps toward approximately 100 million parameters. At each step, record quality, stability, throughput, latency, memory, data efficiency, and compute cost. Compare with appropriately sized language-model baselines, including Transformer and other relevant open architectures.

**Exit criteria:** The integrated model trains and runs reproducibly; language modeling, generation, memory, continual learning, and reasoning are evaluated; scaling results and limitations are documented.

## Required project documentation

Maintain and update these documents:

-   `README.md` — project purpose, setup, current capabilities, and quick start.
    
-   `ROADMAP.md` — milestone state, exit criteria, blockers, and evidence.
    
-   `ARCHITECTURE.md` — current design, interfaces, data flow, and alternatives considered.
    
-   `RESEARCH_LOG.md` — research summaries and open questions.
    
-   `EXPERIMENT_INDEX.md` — experiment IDs, hypotheses, status, and result links.
    
-   `BENCHMARKS.md` — protocols, datasets, baselines, and measured results.
    
-   `DECISIONS.md` — architecture decisions and their evidence.
    
-   `KNOWN_LIMITATIONS.md` — current failure modes and uncertainty.
    
-   `FAILED_EXPERIMENTS.md` — negative results and lessons.
    
-   `RESEARCH_REGISTER.md` — unresolved research problems and planned experiments.
    
-   `DATA.md` — dataset sources, licenses, processing, splits, and contamination checks.
    
-   `REPRODUCIBILITY.md` — environments, seeds, commands, and artifact conventions.
    
-   `CHANGELOG.md` — meaningful project changes.
    

Each experiment should have a self-contained record containing its research question, hypothesis, prior work, implementation, exact commands, configuration, tests, actual results, baseline comparison, limitations, and next decision.

## Required experiment workflow

For every experiment:

1.  Explain the scientific problem and relevant prior approaches.
    
2.  State what is known, uncertain, and hypothesized.
    
3.  Define a measurable hypothesis and controlled protocol.
    
4.  Select broad enough training and held-out evaluation data for the claim.
    
5.  Implement the complete experiment and automated tests.
    
6.  Run appropriate baselines and ablations.
    
7.  Record the exact environment, data, configuration, commands, and actual outputs.
    
8.  Analyze both positive and negative results.
    
9.  Update the experiment index and relevant project documentation.
    
10.  Advance only when the milestone exit criteria have evidence.
    

## Current project continuation

Milestones 0–3 are evidence complete for the current CPU-first research foundation; Milestone 4 is in progress on `work/m4-e0009-confirmation`. E0009's confirmatory CPU run is complete: 210/210 conditions across five seeds and 10k/50k/100k populations, with H2 supported and H1/H3/H4 not supported. Preserve the hidden random reward map and report the negative comparison results. E0009 addresses one pending reward only; implement and run E0010's overlapping-delay feedback-signal comparison next. For new exploratory population-scaling comparisons, use 10k/15k/20k as the default, keeping all other conditions fixed; retain already preregistered sizes and use larger populations when the research question explicitly requires them. Do not claim Milestone 4 complete until delayed learning, efficiency, stability, and scaling have comparative evidence. The measured E0009 runtime was about 2 h 54 m on CPU; GPU acceleration is not currently required.

Do not begin implementing the 100-million-parameter model yet. Do not jump to language modeling before the experimental foundation and preceding learning mechanisms have been tested. Keep the original AGI-LAB untouched and use it as a reference library for ideas that must be reproduced and verified.
