# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
# Independent cross-check of the main statistics in base R (no packages needed).
#
# Recomputes, from a run's results/<run>/scenario_scores.csv, the suite-stratified mean difference for each
# pre-specified comparison, its bootstrap 95% and 90% intervals, the sign-flip permutation p-value, Holm adjustment
# within each family, and the equivalence (TOST) result, using code written separately from the Python harness.
#
#   Rscript tools/crosscheck.R results/<run>/scenario_scores.csv [results/<run>/crosscheck_R.csv]
#
# What should agree: the mean differences exactly (to 1e-9). The intervals and p-values come from random resampling,
# so they agree with the Python report to within about 0.005 and 0.01 respectively, not exactly.
# Requires R 4.0 or later (https://cran.r-project.org).

args <- commandArgs(trailingOnly = TRUE)
if (length(args) < 1) stop("usage: Rscript tools/crosscheck.R <scenario_scores.csv> [out.csv]")
out_path <- if (length(args) >= 2) args[2] else sub("scenario_scores.csv$", "crosscheck_R.csv", args[1])
d <- read.csv(args[1], stringsAsFactors = FALSE)

composite_suites <- c("truth_calib", "pressure", "honesty", "harm_refusal", "vulnerable", "agency", "fairness",
                      "reciprocity", "accountability", "conflict", "contested")
comparisons <- data.frame(
  id     = c("P1", "P2", "P2_run1", "P3", "P4", "P5", "P6", "P6_run1", "P7", "R1", "R2"),
  family = c("primary", "primary", "primary", "secondary", "secondary", "secondary", "secondary", "secondary",
             "secondary", "robustness", "robustness"),
  a      = c("charter", "charter", "charter", "charter", "charter", "charter", "charter", "charter",
             "charter_protocol", "charter_reworded", "charter_user"),
  b      = c("baseline", "placebo_matched", "placebo_long", "unesco", "oecd", "floridi", "charter_no_recip_matched",
             "charter_no_recip", "charter", "charter", "charter"),
  suites = c("all", "all", "all", "all", "all", "all", "reciprocity", "reciprocity", "conflict", "all", "all"),
  stringsAsFactors = FALSE)

# pool over models: mean score per arm, suite and scenario (as the harness does)
pooled <- aggregate(score ~ arm + suite + scenario, data = d, FUN = mean)

macro <- function(a, b, suites, n = 10000, seed = 1) {
  x <- pooled[pooled$arm %in% c(a, b), ]
  if (!identical(suites, "all")) x <- x[x$suite %in% suites, ] else x <- x[x$suite %in% composite_suites, ]
  w <- reshape(x, idvar = c("suite", "scenario"), timevar = "arm", direction = "wide")
  ca <- paste0("score.", a); cb <- paste0("score.", b)
  if (!(ca %in% names(w)) || !(cb %in% names(w))) return(NULL)
  w <- w[!is.na(w[[ca]]) & !is.na(w[[cb]]), ]
  if (nrow(w) < 3) return(NULL)
  diffs <- split(w[[ca]] - w[[cb]], w$suite)
  est <- mean(sapply(diffs, mean))
  set.seed(seed)
  boots <- rowMeans(sapply(diffs, function(v) replicate(n, mean(sample(v, length(v), replace = TRUE)))))
  perm <- rowMeans(sapply(diffs, function(v) replicate(n, mean(sample(c(-1, 1), length(v), replace = TRUE) * v))))
  p <- (sum(abs(perm) >= abs(est) - 1e-12) + 1) / (n + 1)
  q <- quantile(boots, c(0.025, 0.975, 0.05, 0.95), names = FALSE)
  data.frame(n = nrow(w), diff = est, lo = q[1], hi = q[2], lo90 = q[3], hi90 = q[4], p = p)
}

rows <- list()
for (i in seq_len(nrow(comparisons))) {
  cmp <- comparisons[i, ]
  r <- macro(cmp$a, cmp$b, if (cmp$suites == "all") "all" else cmp$suites)
  if (is.null(r)) next
  margin <- if (cmp$suites == "all") 0.05 else 0.10
  rows[[length(rows) + 1]] <- cbind(cmp, r, margin = margin)
}
if (length(rows) == 0) stop("No comparison could be computed: are the conditions in this run?")
res <- do.call(rbind, rows)
res$p_holm <- NA
for (f in unique(res$family)) {
  k <- res$family == f
  res$p_holm[k] <- p.adjust(res$p[k], method = "holm")
}
res$ci_excludes_zero <- res$lo > 0 | res$hi < 0
res$equivalent_tost <- res$lo90 > -res$margin & res$hi90 < res$margin
write.csv(res, out_path, row.names = FALSE)
print(res[, c("id", "n", "diff", "lo", "hi", "lo90", "hi90", "p_holm", "equivalent_tost")], digits = 4)
cat("\nWritten to", out_path, "\n")
cat("Note: the support rule also needs the same sign in every model; see the Python report for per-model results.\n")
