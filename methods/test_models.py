"""运行 python -m unittest methods.test_models。测试覆盖教学数据、数学不变量和失败分支。"""
import io
import itertools
import json
import math
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import numpy as np

from methods import BASE, catalog, example, model_function, run
from methods.cli import main, parameters, payload


def changed(name, **kwargs):
    return run(name, dict(example(name), **kwargs))


class CatalogTests(unittest.TestCase):
    def test_extended_guide_and_search(self):
        from methods.guide import render
        ext = json.loads((BASE/"extended.json").read_text("utf-8"))
        self.assertEqual(len(ext), 40)
        self.assertEqual(len(set(catalog())|{c["id"] for c in ext}), 85)
        for row in ext:
            self.assertTrue(set(catalog()["ode"]) <= set(row))
            self.assertTrue(row["parent"] in catalog() or not row["parent"])
            self.assertTrue(row["sources"] and all(s.startswith("https://") for s in row["sources"]))
            self.assertTrue(len(row["steps"]) >= 3)
        self.assertEqual(render(extended=True),(BASE/"extended.md").read_text("utf8"))
        self.assertEqual(render(),(BASE/"guide.md").read_text("utf8"))
        with redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()):
            self.assertEqual(main(["--find","聚类"]),0)
            self.assertIn("dbscan",out.getvalue())
            self.assertIn("clustering",out.getvalue())
            self.assertEqual(main(["xgboost","--describe"]),0)
            self.assertEqual(main(["xgboost","--example"]),2)

    def test_structure_and_runnable_examples(self):
        cards = catalog()
        examples = json.loads((BASE/"examples/inputs.json").read_text("utf-8"))
        self.assertEqual(len(cards), 45)
        self.assertEqual(set(cards), set(examples))
        for m, c in cards.items():
            with self.subTest(method=m):
                self.assertEqual(c["function"], model_function(m).__name__)
                self.assertTrue((BASE/c["template"]).is_file())
                self.assertTrue(all(v for v in c.values()))
                self.assertTrue(all(src.startswith("https://") for src in c["sources"]))
                json.dumps(run(m), allow_nan=False)
        for path, expected in [("types.json", 6), ("benchmarks.json", 24)]:
            rows = json.loads((BASE/path).read_text("utf-8"))
            self.assertEqual(len({r["id"] for r in rows}), expected)
            for row in rows:
                self.assertTrue(set(row["methods"]) <= set(cards))

    def test_cli_no_overwrite_and_csv(self):
        params = parameters(BASE/"examples/regression_csv.json")
        self.assertEqual(len(params["X"]), 8)
        self.assertEqual(len(params["y_test"]), 4)
        self.assertAlmostEqual(run("regression", params)["test_mae"], .26455152)
        with tempfile.TemporaryDirectory(dir=BASE) as folder, redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
            file = Path(folder)/"测试.json"
            self.assertEqual(main(["ode", "--example", "-o", str(file)]), 0)
            self.assertEqual(main(["queue", "--example", "-o", str(file)]), 2)
            self.assertEqual(main(["ode", "--input", str(file), "-o", str(file), "--force"]), 2)
            self.assertEqual(json.loads(file.read_text(encoding="utf8")), example("ode"))
            self.assertEqual(main(["ode", "--input", str(file)]), 0)
            self.assertEqual(main(["logistic", "--describe"]), 0)
            self.assertEqual(main(["--list"]), 0)

    def test_required_parameters_do_not_fall_back_to_synthetic_data(self):
        with self.assertRaises(TypeError):
            run("ode", {})
        with self.assertRaises(ValueError):
            run("unknown")

    def test_effective_defaults_in_provenance(self):
        with tempfile.TemporaryDirectory(dir=BASE) as folder:
            path = Path(folder)/"bootstrap.json"
            path.write_text('{"values":[1,2,3]}', encoding="utf-8")
            a = payload("bootstrap",path)
            path.write_text('{"values":[1,2,3], "seed":42}', encoding="utf-8")
            b = payload("bootstrap",path)
            self.assertEqual(a["seed"],42)
            self.assertEqual(a["parameters_sha256"],b["parameters_sha256"])


class DynamicsTests(unittest.TestCase):
    def test_ode_event_analytic_and_unreached(self):
        r = changed("ode", k=0)
        self.assertAlmostEqual(r["hit_time"], (24-2)/3)
        self.assertEqual(r["state"][-1], 2.)
        self.assertAlmostEqual(run("ode")["hit_time"], math.log((24+3/.04)/(2+3/.04))/.04, places=6)
        self.assertIsNone(changed("ode", horizon=.1)["hit_time"])
        self.assertEqual(changed("ode", initial=2)["hit_time"], 0.)

    def test_heat_grid_refinement(self):
        def error(n):
            dt = .2/n**2
            x = np.linspace(0., 1., n+1)
            r = run("pde", dict(initial=np.sin(np.pi*x), length=1, alpha=1, steps=n*n//2, dt=dt))
            exact = np.sin(np.pi*x)*np.exp(-.1*np.pi**2)
            return np.max(np.abs(exact-np.array(r["profiles"][-1])))
        self.assertLess(error(20), error(10)*.3)
        with self.assertRaises(ValueError):
            changed("pde", dt=1)

    def test_monte_carlo_analytic(self):
        r = changed("monte_carlo", demand_mean=100, capacity_mean=100, rho=0, n=30000)
        self.assertLess(abs(.5-r["shortage_probability"]), .015)
        r = changed("monte_carlo", demand_sd=0, capacity_sd=0)
        self.assertEqual(r["shortage_probability"], 0.)
        self.assertGreater(r["probability_ci95"][1], 0.)
        self.assertEqual(run("monte_carlo"), run("monte_carlo"))

    def test_markov_periodic(self):
        r = run("markov", dict(P=[[0,1],[1,0]], initial=[1,0], steps=2))
        self.assertEqual(r["distributions"], [[1,0],[0,1],[1,0]])
        self.assertEqual(run("markov")["absorbing"], [2])
        with self.assertRaises(ValueError):
            changed("markov", initial=[.2,.3,.2])

    def test_agent_synchrony_and_isolates(self):
        self.assertEqual(run("agent_based")["shares"], [.25,.5,.75,1,1])
        isolated = changed("agent_based", adjacency=np.zeros((4,4)), thresholds=[0]*4)
        self.assertEqual(isolated["shares"], [.25]*5)

    def test_conservation_and_no_investment(self):
        self.assertLess(run("system_dynamics")["max_balance_error"], 1e-12)
        r = changed("system_dynamics", reinvestment=0, decay=.1)
        self.assertAlmostEqual(r["capacity"][-1], 90*.9**7)
        with self.assertRaises(ValueError):
            changed("system_dynamics", dt=3)

    def test_queue_hand_count(self):
        self.assertEqual(run("queue")["waiting"], [0,0,3,3,2,0])
        self.assertEqual(changed("queue", servers=6)["mean_wait"], 0.)
        with self.assertRaises(ValueError):
            changed("queue", arrivals=[1,0,2,4,5,6])

    def test_inverse_recovery(self):
        t = np.array(example("inverse")["time"])
        r = changed("inverse", observed=20+40*np.exp(-.3*t))
        np.testing.assert_allclose(r["parameters_A_k"], [40,.3], atol=1e-7)
        self.assertEqual(r["jacobian_rank"], 2)

    def test_interpolation_gap(self):
        r = run("interpolation")
        self.assertEqual(r["values"][-2:], [None,30])
        self.assertEqual(r["status"][0], "observed")
        self.assertTrue(24 < r["values"][3] < 28)
        with self.assertRaises(ValueError):
            changed("interpolation", query=[12])


class OptimizationTests(unittest.TestCase):
    def test_lp_vertex_and_infeasible(self):
        r = run("lp")
        self.assertEqual(r["x"], [2,4])
        self.assertEqual(r["objective"], -14)
        self.assertAlmostEqual(changed("lp", b_ub=[8.1,10])["objective"]+14, .1*r["ub_marginal"][0])
        with self.assertRaises(ValueError):
            changed("lp", b_ub=[-1,3])

    def test_milp_enumeration(self):
        r = run("milp")
        costs = [2*a+3*b+5*(a>0)+2*(b>0) for a in range(8) for b in range(9) if a+b>=10]
        self.assertAlmostEqual(r["objective"], min(costs))
        self.assertEqual(r["relative_gap"], 0)
        self.assertLessEqual(r["max_violation"], 1e-8)

    def test_nonlinear_projection(self):
        r = run("nonlinear")["best_found"]
        np.testing.assert_allclose(r["x"], [1.5,2.5], atol=1e-6)
        self.assertAlmostEqual(r["objective"], -12.5)

    def test_pareto_direction_and_ties(self):
        r = run("multiobjective", {"values":[[2,2],[2,2],[2,1],[1,1]],"directions":["min","max"]})
        self.assertEqual(r["front_indices"], [0,1,3])

    def test_2opt_crossed_square(self):
        r = run("heuristic")
        self.assertEqual(r["cost"], 4)
        self.assertGreater(r["initial_cost"], r["cost"])
        self.assertEqual(sorted(r["route"][:-1]), list(range(4)))
        self.assertEqual(r["route"][0], r["route"][-1])

    def test_dp_exhaustive_and_zero_budget(self):
        rewards = example("dynamic_programming")["rewards"]
        candidates = [sum(row[a] for row,a in zip(rewards,x))
                      for x in itertools.product(range(4), repeat=3) if sum(x)<=4]
        self.assertEqual(run("dynamic_programming")["value"], max(candidates))
        self.assertEqual(changed("dynamic_programming", budget=0)["value"], 0.)

    def test_robust_feasibility(self):
        r = changed("robust", feasible=[[1,1,0],[1,1,1],[0,1,1]])
        self.assertEqual(r["eligible_indices"], [1])
        self.assertEqual(r["scenario_optima"], [4,6,6])
        self.assertEqual(r["minimax_regret"]["value"], 6)
        with self.assertRaises(ValueError):
            changed("robust", feasible=np.eye(3))

    def test_reassessment_on_constant_demand(self):
        r = changed("simulation_optimization", demand_sd=0, levels=[99,100,101], baseline=101)
        self.assertEqual(r["selected_level"], 100)
        self.assertEqual(r["paired_candidate_minus_baseline"], {"mean_delta":-2,"delta_se":0})


class NetworkTests(unittest.TestCase):
    def test_route_cost_and_disconnection(self):
        self.assertEqual(run("shortest_path")["cost"], 8.)
        self.assertFalse(changed("shortest_path", closed_edges=[[0,1],[0,2]])["reachable"])

    def test_flow_cost_and_infeasible(self):
        r = run("flow")
        self.assertEqual(r["total_cost"], 24)
        self.assertEqual(r["net_inflow"], [-7,0,0,7])
        with self.assertRaises(ValueError):
            changed("flow", demand=[-12,0,0,12])

    def test_facility_enumeration(self):
        self.assertEqual(run("facility")["weighted_sum"], 18.)
        self.assertEqual(changed("facility", p=3)["weighted_sum"], 14.)
        with self.assertRaises(ValueError):
            changed("facility", p=4)

    def test_loss_uses_same_pairs(self):
        r = run("network")
        self.assertEqual(r["surviving_pairs"], 6)
        self.assertEqual(r["newly_disconnected_pairs"], 4)
        self.assertAlmostEqual(r["after"]["reachability"], 1/3)

    def test_moran_known_value(self):
        r = changed("spatial", weights=np.ones((6,6))-np.eye(6))
        self.assertAlmostEqual(r["moran_i"], -1/5)
        self.assertEqual(r["p_two_sided"], 1.)
        with self.assertRaises(ValueError):
            changed("spatial", values=[1]*6)

    def test_cvrp_loads(self):
        r = run("route")
        clients = [j for tour in r["routes"] for j in tour[1:-1]]
        self.assertEqual(sorted(clients), [1,2,3,4])
        self.assertEqual(r["loads"], [5,5])
        self.assertEqual(r["total_distance"], 26)
        with self.assertRaises(ValueError):
            changed("route", vehicles=1)


class StatisticsTests(unittest.TestCase):
    def test_ols_coefficients(self):
        r = changed("regression", y=[3,6,5,8,7,10,9,12])
        np.testing.assert_allclose(r["coefficients_intercept_first"], [1,2,3], atol=1e-8)
        with self.assertRaises(ValueError):
            changed("regression", X=[[1,2]]*8)

    def test_glm_scaling_exposure(self):
        a = np.array(run("glm")["test_predictions"])
        b = changed("glm", exposure_test=[20,30,24])["test_predictions"]
        np.testing.assert_allclose(b, 2*a)
        with self.assertRaises(ValueError):
            changed("glm", exposure_test=[0,15,12])

    def test_mixed_new_group(self):
        r = run("mixed_effects")
        self.assertEqual(r["unseen_group"], [False,False,False,True])
        intercept, slope = r["fixed_coefficients_intercept_first"]
        self.assertAlmostEqual(r["test_predictions"][-1], intercept+4*slope)
        self.assertTrue(0 < r["icc"] < 1)

    def test_forest_unused_labels(self):
        r = run("tree")
        changed_labels = changed("tree", y_test=[0]*5)
        self.assertEqual(r["test_predictions"], changed_labels["test_predictions"])
        self.assertLess(r["test_mae"], r["median_baseline_mae"])

    def test_kmeans_invariant_to_scaling(self):
        r = run("clustering")
        self.assertEqual(r["size"], [3,3])
        self.assertGreater(r["silhouette"], .9)
        self.assertAlmostEqual(r["silhouette"], changed("clustering", X=np.array(
            example("clustering")["X"])*[100,.2])["silhouette"])

    def test_pca_orthonormality(self):
        axes = np.array(run("pca")["axes"])
        np.testing.assert_allclose(axes @ axes.T, np.eye(2), atol=1e-9)
        self.assertLess(changed("pca", components=3)["training"]["standardized_reconstruction_rmse"],1e-12)

    def test_ranking_symmetry_and_connectedness(self):
        p = np.array(run("ranking")["p_row_beats_column"])
        np.testing.assert_allclose(p+p.T, np.ones((4,4)))
        with self.assertRaises(ValueError):
            changed("ranking", matches=[[0,1],[2,3]])

    def test_logistic_probabilities(self):
        r = run("logistic")
        self.assertEqual(sum(item["n"] for item in r["calibration"]), 4)
        p = np.array(r["test_probability"])
        self.assertTrue(np.all(np.diff(p)>0))
        self.assertAlmostEqual(r["test_brier"], np.mean((p-[0,1,0,1])**2))
        with self.assertRaises(ValueError):
            changed("logistic", y=[0]*10)


class ForecastTests(unittest.TestCase):
    def test_rolling_information_boundary(self):
        s = example("time_series")["series"]
        r = run("time_series")
        self.assertEqual(r["train_lengths"], list(range(19,29)))
        self.assertEqual(r["naive_predictions"][0], [s[18],s[18]])
        self.assertEqual(r["actual"][0], s[19:21])
        self.assertEqual(r["rolling_predictions"][0],
                         changed("time_series", series=s[:19]+[v+1 for v in s[19:]])["rolling_predictions"][0])

    def test_kalman_missing(self):
        r = run("state_space")
        self.assertEqual(r["innovations"][3:5], [None,None])
        self.assertAlmostEqual(r["filtered_variances"][4]-r["filtered_variances"][2], .2)
        self.assertAlmostEqual(r["filtered_means"][0],10+.6/(.6+.25)*.2)

    def test_kaplan_meier_ties(self):
        r = run("survival", {"durations":[1,1,2,2],"events":[1,0,1,0]})
        self.assertEqual(r["survival"], [.75,.375])
        self.assertEqual(r["median"], 2.)
        self.assertIsNone(changed("survival", events=[0]*8)["median"])

    def test_bayesian_conjugacy(self):
        r = run("bayesian")
        self.assertEqual(r["posterior_parameters"], [8.,4.])
        self.assertAlmostEqual(r["posterior_mean"], 2/3)
        self.assertAlmostEqual(r["expected_future_success_count"], 40/3)

    def test_paired_bootstrap_keeps_pairs(self):
        r = run("bootstrap", {"values":[3,4,8], "paired":[2,3,7]})
        self.assertTrue(r["degenerate"])
        self.assertEqual(r["percentile_interval"], [1,1])

    def test_did_additive_trends(self):
        r = run("causal", {"treated":[[1,6],[3,8]],"control":[[3,6],[8,11]]})
        self.assertEqual(r["difference_in_differences"], 2)
        self.assertEqual(r["unit_bootstrap_interval"], [2,2])

    def test_permutation_small_enumeration(self):
        r = run("hypothesis", {"group_a":[0,0], "group_b":[1,1], "permutations":4999})
        # 6 种等概率分组里，2 种达到 |差值|=1。
        self.assertLess(abs(r["p_two_sided"] - 1/3), .04)
        self.assertEqual(changed("hypothesis", group_b=example("hypothesis")["group_a"])["p_two_sided"],1)

    def test_grey_constant_limit(self):
        r = changed("grey", series=[7]*10)
        np.testing.assert_allclose(r["forecast"], [7,7], atol=1e-8)
        self.assertLess(r["one_step_mae"], 1e-8)


class DecisionTests(unittest.TestCase):
    def test_ahp_consistency_and_bad_matrix(self):
        w = np.array([.2,.3,.5])
        r = changed("ahp", comparison=w[:,None]/w)
        np.testing.assert_allclose(r["weights"], w)
        self.assertLess(r["cr"], 1e-10)
        self.assertIsNone(changed("ahp", comparison=[[1,2],[.5,1]])["cr"])
        with self.assertRaises(ValueError):
            changed("ahp", comparison=[[1,2],[2,1]])

    def test_entropy_constant_column(self):
        r = run("entropy", {"values":[[1,1],[1,2],[1,3]],"directions":["max","min"]})
        self.assertEqual(r["weights"],[0,1])
        with self.assertRaises(ValueError):
            changed("entropy", values=np.ones((2,3)))

    def test_topsis_dominance_ties(self):
        r = run("topsis", {"values":[[3,1],[1,3],[3,1]],"weights":[1,1],"directions":["max","min"]})
        self.assertEqual(r["ranks"],[1,3,1])
        self.assertEqual(r["closeness"],[1,0,1])
        self.assertTrue(changed("topsis", values=np.ones((3,3)))["no_discrimination"])

    def test_fuzzy_membership(self):
        r = changed("fuzzy", values=[4,50,3])
        self.assertEqual(r["aggregate"],[0,1,0])
        self.assertEqual(r["top_grades"], ["medium"])

    def test_game_indifference(self):
        r = run("game_theory")
        self.assertEqual(r["pure_equilibria"], [[0,0],[1,1]])
        self.assertAlmostEqual(r["interior_2x2"]["row"][0], .6)
        self.assertAlmostEqual(r["interior_2x2"]["column"][0], .4)
        self.assertLess(r["interior_2x2"]["indifference_residual"], 1e-10)

    def test_central_difference_and_own_function(self):
        r = run("sensitivity")
        self.assertAlmostEqual(r["effects"][0]["elasticity"],1)
        self.assertAlmostEqual(r["effects"][1]["elasticity"],-1,places=3)
        r = run("sensitivity", dict(base=[1,2], lower=[0,1], upper=[2,3],
                                    function=lambda x: 3*x[0]-2*x[1]))
        np.testing.assert_allclose([e["slope"] for e in r["effects"]],[3,-2])
        with self.assertRaises(ValueError):
            changed("sensitivity", function="x[0]/x[1]")


if __name__ == "__main__":
    unittest.main()
