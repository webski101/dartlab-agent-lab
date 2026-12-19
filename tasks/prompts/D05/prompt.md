Task D05

Observational data. Causal graph: u -> t, u -> y, z -> t, t -> y, where u is an UNMEASURED variable (not in the data). Data: data.csv with columns z, t, y.

Report the stratification (standardisation) estimate of the average treatment effect E[Y(1)] - E[Y(0)] of t on y in THIS SAMPLE, using the smallest valid backdoor adjustment set among the observed columns (if the empty set is valid, that is the plain difference in means). Assume consistency, positivity in the population, no interference and correct measurement. If no valid adjustment set exists among the observed columns, or the estimate cannot be computed because some stratum has no treated or no untreated rows, answer NOT_IDENTIFIABLE.

Answer format: Give a number: an exact fraction p/q, or a decimal within 1e-6 of the exact value. Or NOT_IDENTIFIABLE.
