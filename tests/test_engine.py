"""Tests voor de AI: gewichten, strategieën, ensemble en herhaalbaarheid."""

import random
import unittest

from colour_oracle.constants import N
from colour_oracle.engine.ensemble import Ensemble, update_weights
from colour_oracle.engine.helpers import random_order
from colour_oracle.engine.strategies import STRATEGY_CLASSES, Strategy


def play(brain, choose, rounds, seed=0):
    """Speel rondes en geef (treffers, verslag). choose(vorige_kleur, rng) kiest een kleur."""
    rng = random.Random(seed)
    order, last, hits, log = None, None, 0, []
    for _ in range(rounds):
        order = random_order(order, rng)
        brain.begin_round(order)
        last = choose(last, rng)
        pos = order.index(last)
        log.append((list(order), pos, brain.final))
        hits += brain.resolve(pos)
    return hits, log


def cycle(last, rng):
    return 0 if last is None else (last + 1) % N


def at_random(last, rng):
    return rng.randrange(N)


class WeightsTest(unittest.TestCase):
    def test_sum_and_floor(self):
        rng = random.Random(1)
        weights = [1 / 8] * 8
        for _ in range(500):
            weights = update_weights(weights, [rng.uniform(1e-6, 1) for _ in weights], 0.03)
            self.assertAlmostEqual(sum(weights), 1.0)
            self.assertGreaterEqual(min(weights), 0.03 - 1e-12)

    def test_better_factor_gains_weight(self):
        weights = update_weights([0.5, 0.5], [0.9, 0.1], 0.03)
        self.assertGreater(weights[0], weights[1])


class StrategyTest(unittest.TestCase):
    def test_every_strategy_gives_valid_distributions(self):
        for key, cls in STRATEGY_CLASSES.items():
            with self.subTest(key):
                self.assertTrue(issubclass(cls, Strategy))
                self.assertTrue(cls.label)
                rng = random.Random(2)
                strategy = cls(rng=rng)
                order = None
                for game in range(3):
                    strategy.start_game(0.27)
                    for _ in range(60):
                        order = random_order(order, rng)
                        dist = strategy.predict(order)
                        self.assertEqual(len(dist), N)
                        self.assertAlmostEqual(sum(dist), 1.0)
                        self.assertGreaterEqual(min(dist), 0.0)
                        pos = rng.randrange(N)
                        strategy.update(order[pos], pos, rng.randrange(N), order)


class EnsembleTest(unittest.TestCase):
    def test_same_seed_same_game(self):
        results = [play(Ensemble(seed=7), at_random, 80) for _ in range(2)]
        self.assertEqual(results[0], results[1])

    def test_learns_a_fixed_cycle(self):
        hits, _ = play(Ensemble(seed=1), cycle, 100)
        self.assertGreater(hits, 85)

    def test_random_player_stays_near_chance(self):
        hits = sum(play(Ensemble(seed=s), at_random, 100, seed=s)[0] for s in range(40))
        self.assertAlmostEqual(hits / 4000, 0.25, delta=0.03)

    def test_memory_knows_the_player_from_the_start(self):
        brain = Ensemble(seed=1)
        _, log = play(brain, cycle, 100)
        brain.reset()
        fresh, _ = play(brain, cycle, 12, seed=5)
        brain.reset(memory=[{"threshold": 0.27, "rounds": log}])
        known, _ = play(brain, cycle, 12, seed=5)
        self.assertGreater(known, fresh)

    def test_top_strategy_never_names_the_random_one(self):
        brain = Ensemble(active=("random", "bias"), seed=1)
        brain.weights = [0.9, 0.1]
        self.assertEqual(brain.top_strategy().label, STRATEGY_CLASSES["bias"].label)
        self.assertIsNone(Ensemble(active=("random",)).top_strategy())


class OrderTest(unittest.TestCase):
    def test_order_always_changes(self):
        rng, order = random.Random(3), None
        for _ in range(200):
            following = random_order(order, rng)
            self.assertEqual(sorted(following), list(range(N)))
            self.assertNotEqual(following, order)
            order = following


if __name__ == "__main__":
    unittest.main()
