# v2.1 — latency, content delivery and frontier training (13 December 2026)

## Replaced: frontier-training model in `dga_network.py`
The v1.6 model held the global batch at 64M tokens for 1,371,395 GPUs (47 tokens per GPU per step). That made each
step's compute tiny, so the backbone all-reduce dominated and Digital Gardens appeared ~6x slower than a single
campus; the old output itself flagged the assumed MFU as unattainable. v2.1:
* **Hierarchical, data-parallel-outermost parallelism.** Tensor/expert/pipeline parallelism stay inside each node;
  only gradient synchronisation crosses the Spectrum-XGS backbone (intra-site reduce-scatter, then an 18-site ring).
* **Global batch scales with the fleet:** `tokens_per_gpu_step` = 1,000 (Llama-3.1-405B-scale practice).
* **Model sized to the fleet:** "DGA-scale MoE" fills 1.37M GPUs for 100 days (2.07e28 FLOP; 9.3T active,
  93T total parameters at 40 tokens per active parameter and 10x MoE sparsity). The 405B and 2T reference runs are
  kept. (Corrected in v2.2: the 1e27 2T run has ~607,654 optimizer steps at the fleet-scaled batch; the issue is its very large global batch, not too few steps.)
* **Overlap sensitivity:** optimistic (sync hidden behind half of each step; chunked multi-site overlap) and
  conservative (only the final of ~16 accumulation micro-batches hides the sync).
* **Spectrum-XGS** remains NVIDIA's claim (nearly 2x multi-site NCCL performance) applied as an effective-bandwidth
  ratio (90% of line rate vs ~47% for off-the-shelf Ethernet).
* **Hollow-core fibre (HCF):** 3.333 us/km vs 4.9 us/km (~47% faster propagation). New `dga_latency_matrix_hcf_ms.csv`.

## New files
* `training_v21.py`, `training_v21_parameters.json` -> `training_v21.csv`, `training_v21.json`: Stratos-type single
  campus (ideal upper bound), DGA (all configurations) and orbital (the same run pipelined across satellites with
  gradient sync over the constellation's cut bandwidth) on one framework.
* `latency_v21.py`, `latency_v21_parameters.json` -> `latency_v21.csv`: round trip, time to first token, full response
  and agent-task network time for seven US user locations.
* `figures_v21.py` -> `Fig4_latency_delivery_v21.(png|tiff)`, `Fig5_frontier_training_v21.(png|tiff)`.

## Unchanged
GPU count, fibre routes and every cost and carbon result: `run_v19.py` reproduces `headline_v19.csv` byte for byte.
