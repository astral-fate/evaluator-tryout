# AI usage disclosure

- **Building.** Claude (Anthropic, via Claude Code) wrote the data pipeline (`src/`, `experiments/`), the web app (`web/`), the figures and pitch deck (`src/figures/`, `slides/`), the voiceover script and the first draft of the README. I chose the project, set the scope and reviewed every number against the result files.
- **Inside the tool.** One baseline is an LLM: Qwen 3.8 27B, called through the Adaption inference API at temperature 0. It reads exactly what a human candidate reads and gives the same two probabilities. Its outputs are logged in `results/e2_test_baselines/llm_qwen3.8-27b.jsonl` and `results/e3_pool_baselines/llm_pool_qwen3.8-27b.jsonl`.
- **What the LLM does not do.** It does not score humans, write feedback or decide anything. All scoring is arithmetic (Brier score, calibration bins) against public Manifund outcomes.
- **Known risk.** The LLM may remember some well-known projects (for example Apollo Research or Neuronpedia) from training data. That would make its score better, not worse, so the "bar to beat" is if anything set too high.
