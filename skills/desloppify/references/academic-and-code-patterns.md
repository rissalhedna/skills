# Desloppification Reference: Academic Prose & Code Patterns

Concrete Before/After transformations illustrating high-signal rewrites.

---

## 1. Academic Prose (ICML / NeurIPS / ICLR / ACL)

### Contrastive Negation + Participial Tail
- **Slop**:
  > Crucially, our experiments reveal that calibration training does not genuinely teach the model new self-knowledge; rather, it merely teaches the model to read out an existing correctness signal, underscoring the need for stronger baselines.
- **Clean**:
  > Across all eight public checkpoints, calibration training extracts a correctness signal already present in the base model rather than improving answer verification. Evaluating trained confidence therefore requires untrained same-answer baselines.

### Leaked Script Shorthand + Mixed Denominators
- **Slop**:
  > Against `ptrue_platt_xfit`, trained confidence wins 1/21, while conditioning on `open+R` drops Qwen-7B to +0.002 bits—demonstrating that `native_clean` and stated readouts add almost nothing.
- **Clean**:
  > Against 5-fold cross-fitted Platt scaling on the target domain, trained confidence improves Brier score in only 1 of 21 closed-book QA settings. Adding an untrained trace reader reduces Qwen-7B's out-of-domain conditional information to $+0.002$ bits ($95\%$ CI $[-0.002, +0.007]$).

### Em-Dash Overload & Slogan Repetition
- **Slop**:
  > Calibration RL reconnects stated confidence to the trace—mostly tracking question difficulty—while degrading math accuracy—confirming that coupling generation and calibration creates a fundamental tension that decoupling resolves.
- **Clean**:
  > Calibration RL aligns stated confidence with the reasoning trace, but the recovered signal tracks between-question difficulty ($0.82$ AUROC) far more than within-question correctness ($0.59$) and cuts GSM8K accuracy by $15.6$–$33.6$\,pp on two families. Training the generator for accuracy alone and fitting a separate trace readout avoids this trade-off.

---

## 2. Code & Analysis Scripts

### Silent Metric-Corrupting Imputation + Comment Slop
- **Slop**:
  ```python
  # Parse confidence from model response
  def get_conf(text: str) -> float:
      """Helper function to extract confidence float from text."""
      try:
          # Match the confidence tag
          m = re.search(r"<confidence>(.*?)</confidence>", text)
          return float(m.group(1))
      except Exception:
          # Fallback to 0.5 if parsing fails
          return 0.5
  ```
- **Clean**:
  ```python
  CONF_TAG_RE = re.compile(r"<confidence>\s*([0-9]*\.?[0-9]+)\s*</confidence>")

  def parse_confidence(text: str) -> float | None:
      match = CONF_TAG_RE.search(text)
      return float(match.group(1)) if match else None
  ```
  *(Callers explicitly log `n_missing` and either drop unparsed items paired across methods or report sensitivity to 0.5 imputation.)*
