#!/usr/bin/env python3
"""Check the published D4 mortality arithmetic without patient records or a model refit."""

import argparse
import json
import math
from pathlib import Path
from statistics import NormalDist
import sys

REVEAL = Path(__file__).resolve().parents[1] / "electrical-body-clock/results/act1_ecg/reveal"
FILES = ("reveal_result.json", "CLAIMS_LEDGER_populated.json", "REVEAL_LOG_populated.json")
COHORTS = {"primary": "full_primary_75063", "oos": "OOS_predictor_robustness_39744"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate field {key}")
        result[key] = value
    return result


def number(value, name, low=-math.inf, high=math.inf):
    require(type(value) in (int, float) and math.isfinite(value) and low <= value <= high,
            f"{name} is outside its numeric domain")
    return value


def same(actual, expected, name):
    require(math.isclose(number(actual, name), expected, rel_tol=1e-9, abs_tol=1e-12),
            f"{name} reports {actual}, computed {expected}")


def concordance(values, recorded, suffix=""):
    """Compare two C indices from the same estimation procedure."""
    first, second, change = [x + suffix for x in ("C_M1", "C_M2", "delta_C")]
    delta = number(values[second], second, 0, 1) - number(values[first], first, 0, 1)
    same(values[change], delta, change)
    for key in (first, second, change):
        same(recorded[key], values[key] if suffix else round(values[key], 4), f"ledger {key}")
    return delta


def association(hr, lrt_p):
    # The frozen single-endpoint rule uses the LRT, never the Wald p-value.
    return hr > 1.0 and lrt_p < 0.05


def cohort(result, ledger, group, label):
    fit = result[group]
    require(fit["label"] == label, "unexpected cohort label")
    require(fit["failed_models"] == [], "incomplete model fits require manual review")
    recorded = ledger[label]
    prediction = result["prediction"][label]
    frozen = ledger["prediction_metrics_frozen_no_refit"][label]
    n, deaths = fit["n_complete_case_fit"], fit["n_events"]
    require(type(n) is int and type(deaths) is int and 0 < deaths < n, "invalid counts")
    require(type(fit["n_input"]) is int and n <= fit["n_input"], "invalid input count")
    require(n == recorded["n_complete_case_fit"] == prediction["n"] == frozen["n"],
            "complete cases disagree across the release")
    require(deaths == recorded["n_events"] == prediction["events"] == frozen["events"],
            "deaths disagree across the release")

    d4 = fit["D4"]
    hr = number(d4["HR"], "D4.HR")
    lo, hi = [number(x, "D4.CI") for x in d4["CI"]]
    require(0 < lo < hr < hi, "invalid 95% hazard ratio interval")
    # The Cox Wald interval is symmetric on the log-hazard scale.
    same(math.log(hr), (math.log(lo) + math.log(hi)) / 2, "log HR midpoint")
    se = (math.log(hi) - math.log(lo)) / (2 * NormalDist().inv_cdf(0.975))
    p_wald = math.erfc(abs(math.log(hr)) / (math.sqrt(2) * se))
    # A chi-square variable on one degree of freedom is a squared normal.
    p_lrt = math.erfc(math.sqrt(number(d4["LRT_chi2"], "D4.LRT_chi2", 0) / 2))
    same(number(d4["LRT_p"], "D4.LRT_p", 0, 1), p_lrt, "D4.LRT_p")
    same(number(d4["p_wald"], "D4.p_wald", 0, 1), p_wald, "D4.p_wald")
    success = association(hr, p_lrt)
    require(d4["success"] is success, "incorrect D4 success flag")
    same(recorded["D4_HR"], round(hr, 4), "ledger D4_HR")
    same(recorded["D4_LRT_p"], round(p_lrt, 4), "ledger D4_LRT_p")
    require(recorded["D4_CI"] == [round(lo, 4), round(hi, 4)], "incorrect ledger D4_CI")

    refit = concordance(fit, recorded)
    no_refit = concordance(prediction, frozen, "_frozen")
    lower, upper = [number(x, "delta_C_CI", -1, 1) for x in fit["delta_C_CI"]]
    require(lower <= upper, "reversed delta_C interval")
    require(recorded["delta_C_CI"] == [round(lower, 4), round(upper, 4)],
            "incorrect ledger delta_C_CI")
    return dict(n=n, events=deaths, hr=hr, ci=[lo, hi], p_wald=p_wald, p_lrt=p_lrt,
                success=success, refit_delta_c=refit, refit_delta_c_ci=[lower, upper],
                frozen_delta_c=no_refit)


def primary_branch(primary):
    """RC2.3 rule for complete fits. Robustness results cannot change this decision."""
    if not primary["success"]:
        return "null"
    return "mixed" if primary["refit_delta_c_ci"][0] <= 0 else "positive"


def audit(result, ledger, log):
    """Cross-check released aggregates. The source data and model fits remain unverified."""
    require(ledger["schema"] == "CLAIMS_LEDGER_populated" and
            log["schema"] == "REVEAL_LOG_populated", "unexpected ledger or log schema")
    report = {}
    for group, label in COHORTS.items():
        try:
            report[group] = cohort(result, ledger, group, label)
        except (ValueError, KeyError, TypeError, ArithmeticError) as exc:
            raise ValueError(f"{group} aggregate check failed on {exc}") from exc
    eligible = ledger["eligible_pool_N"]
    n = report["primary"]["n"]
    require(eligible == log["eligible_pool_N"] == 75063 and n <= eligible,
            "eligible pool differs from locked cohort")
    require(n == ledger["fitted_complete_case_N"] == log["fitted_complete_case_N"],
            "primary complete cases disagree with log")
    require(report["oos"]["n"] == log["oos_n"] == 39744, "robustness sample size mismatch")
    branch = primary_branch(report["primary"])
    require(branch == result["branch"] == ledger["selected_branch"] == log["branch"],
            f"primary-only decision should be {branch}")
    report.update(eligible=eligible, branch=branch, scope="released aggregates only, no refit")
    return report


def read_release(directory):
    return [json.loads((directory / name).read_text(encoding="utf-8"), object_pairs_hook=unique)
            for name in FILES]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reveal", type=Path, default=REVEAL, help="folder of three release JSON files")
    parser.add_argument("--json", action="store_true", help="emit the computed values as JSON")
    args = parser.parse_args(argv)
    try:
        report = audit(*read_release(args.reveal))
    except (OSError, KeyError, ValueError, TypeError, ArithmeticError) as exc:
        print(f"[FAIL] ECG audit. {exc}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(report, indent=2, allow_nan=False))
        return 0
    print(f"Eligible pool {report['eligible']:,}. Only primary D4 determines the result.")
    for group, title in (("primary", "Primary"), ("oos", "Robustness")):
        row = report[group]
        print(f"{title}  {row['n']:,} complete cases, {row['events']:,} deaths")
        print(f"  HR {row['hr']:.4f}  95% CI [{row['ci'][0]:.4f}, {row['ci'][1]:.4f}]"
              f"  LRT p={row['p_lrt']:.6f}  Wald p={row['p_wald']:.6f}")
        print(f"  Change in concordance  refit {row['refit_delta_c']:+.8f}"
              f"  frozen {row['frozen_delta_c']:+.8f}")
    print(f"[PASS] D4 decision = {report['branch']} ({report['scope']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
