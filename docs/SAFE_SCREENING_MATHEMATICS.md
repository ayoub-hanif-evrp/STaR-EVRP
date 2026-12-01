
# Fixed-plan screening mathematics

Let (w) be the vector of nonnegative waits on a deterministically feasible explicit route. Each timing step applies travel, a ready-time floor, the assigned station wait if present, and service or charging duration. Its clock is coordinatewise nondecreasing in (w). Therefore a successful vector remains feasible when every component except (j) is set to zero. If (	au_j) is the feasible isolated breakpoint, route success implies all (W_jleq	au_j). The statement also holds with upper caps (c_jgeq	au_j).

For arbitrary dependence take the minimum of the marginal probabilities (F_j(c_j)). Under visit independence the intersection probability factors, so
(R(p)leq prod_j F_j(c_j)leq min_j F_j(c_j)).
Both empty aggregates are one. A single visit yields the same value. Repeat visits at the same station have separate normal slots under the search law. Shared station attributes do not imply a shared random wait. Under copula stress the minimum remains valid and the product is disabled.

## Meaning of the competitive cap

The competitive `RouteTiming.isolated_caps` scans backwards. It first imposes the step end deadline plus tolerance; subtracts service or charging duration to recover a latest feasible start; imposes any service-start deadline plus tolerance; then subtracts travel to recover a predecessor's latest departure. Temporarily removing downstream ready-time floors can only make a fixed arrival earlier, so the resulting bound on the departure at the isolated station is an upper bound. For a feasible zero-wait path every relevant floor is itself compatible with the downstream deadline. Subtract the station's actual zero-wait departure and add the existing cushion (10^{-10} nmax(1,|L|,|D_0|)), with (n) timing steps and (L,D_0) the latest and actual departures. This also accommodates the one-ulp discrepancy between deadline-plus-tolerance arithmetic and the customer test based on subtraction. Clamp the resulting tolerance below by zero. An unbounded downstream horizon yields an infinite cap.

The earlier bisection description did not describe the published optimizer. The prototype's current `risk_bounds.py` deliberately returns the infeasible **upper** bisection endpoint. Returning the largest known feasible lower endpoint generally understates the CDF and cannot establish a safe upper bound. This documentation correction changes no historical implementation or outcome.

The competitive vector uses normal CDFs of ((log c_j-mu_j)/sigma_j) and the point-mass CDF at (exp(mu_j)) for zero variance. The product mode reuses it, validates its probability domain and sums log probabilities with `math.fsum`. Infinite caps, exact zero and exact one are handled without invalid logarithms. For the registered high cutoffs, underflow denotes a product many orders of magnitude below any rejection threshold. A rejection near the cutoff can only involve high CDFs, and the product of CDFs in ([0,1]) propagates their absolute errors at most additively. At benchmark route lengths ordinary double-precision rounding is below the retained 1e-12 absolute margin. An invalid vector bypasses rejection. Default minimum screening and ranking use their original values.

## Separate empirical bounds

Even a correct model upper bound can fall below an observed 512-draw proportion. Product and minimum screening are heuristic filters of the empirical objective, applied only with an empirically attaining incumbent. Neither certifies target attainment. In contrast, the progressive score uses an exact upper success count of prefix wins plus remaining draws, and a lower full-return sum of prefix completions plus remaining draws times the zero-wait return, with the frozen 1e-8 numerical cushion. Compare this optimistic tuple against the same incumbent using the same tape. If it cannot strictly improve, the completed score cannot strictly improve. Binding work or wall guards may still change subsequent search and the selected plan.
