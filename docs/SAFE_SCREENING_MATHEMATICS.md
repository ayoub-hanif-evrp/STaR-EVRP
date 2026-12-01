
# Fixed-plan screening mathematics

Let **w** be the vector of nonnegative waits on a deterministically feasible explicit route. Each timing step applies travel, a ready-time floor, the station wait if present, and service or charging duration. Its clock is coordinatewise nondecreasing in **w**. A successful vector therefore remains feasible when every component except j is set to zero. If τⱼ is the feasible isolated breakpoint, route success implies Wⱼ ≤ τⱼ for every visit. The statement also holds with upper caps cⱼ ≥ τⱼ.

For arbitrary dependence, the intersection probability is at most the smallest marginal probability Fⱼ(cⱼ). Under visit independence it factors, giving

**R(p) ≤ ∏ⱼ Fⱼ(cⱼ) ≤ minⱼ Fⱼ(cⱼ).**

Both empty aggregates are one, and a single visit yields the same value. Repeat station visits have separate normal slots under the search law. Shared station attributes still give independent waits. With dependent waits, including copula stress, the minimum remains an upper bound and product screening is disabled.

## Competitive reverse scan

The competitive `RouteTiming.isolated_caps` starts at the downstream end and scans backwards. It imposes the step end deadline plus tolerance, subtracts service or charging duration to bound the latest feasible start, imposes any service-start deadline plus tolerance, then subtracts travel to bound the predecessor's departure. Removing downstream ready-time floors can only make a fixed arrival earlier, so this procedure gives an upper bound on the allowed departure at the isolated station. A feasible zero-wait path ensures that each floor by itself is compatible with the downstream constraints. The calculation uses the actual zero-wait station departure, which captures ready-time absorption.

From that latest departure L, subtract the actual departure D₀ and add the frozen cushion `1e-10 × number of timing steps × max(1, |L|, |D₀|)`. Clamp the result below by zero. This cushion covers ordinary floating-point differences between deadline addition and the customer service-start test based on subtraction at the benchmark scales. An unbounded downstream horizon yields an infinite cap.

The earlier bisection description did not describe the published optimizer. The prototype's current `risk_bounds.py` deliberately returns the infeasible **upper** bisection endpoint. A known feasible lower endpoint generally understates the CDF and cannot establish a safe upper reliability bound. This documentation correction changes no historical algorithm or outcome.

The competitive vector evaluates the normal CDF at `(log(cⱼ) − μⱼ) / σⱼ`, with the point-mass CDF at `exp(μⱼ)` for zero variance. Product mode validates the original probability vector and sums logs with `math.fsum`. Infinite caps and exact zeros and ones have defined behavior. At the registered high cutoffs, a rounded tail zero or product underflow is far below the rejection threshold. Near the cutoffs every factor must be high and the absolute errors in factors in [0, 1] propagate at most additively in their product. The benchmark route lengths and ordinary double-precision rounding fit within the retained 1e-12 threshold margin. An invalid probability vector bypasses rejection. Default minimum screening and ranking use the original vector.

## Empirical search scores

A valid model bound can be below an observed 512-draw proportion. Product and minimum screening are heuristic filters of the empirical objective. They apply only when the incumbent's empirical score attains the target. Neither certifies true target attainment.

Progressive evaluation uses a different bound. If the prefix has k draws and s successes on an S-draw tape, the largest possible full success count is s + S − k. Each remaining completion is at least the zero-wait return because the recurrence is monotone. The lower full-return mean is the prefix sum plus (S − k) times zero-wait return, divided by S, with the frozen 1e-8 numerical cushion subtracted. The optimistic tuple uses the same lexicographic target policy and incumbent. If it cannot strictly improve, the complete score cannot strictly improve on that tape. Binding work or wall guards may still change subsequent search and the selected plan.
