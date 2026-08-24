from __future__ import annotations

from dataclasses import dataclass
import numpy as np
from scipy.special import ndtr


def _normal_pdf(x: np.ndarray, mean: float, std: float) -> np.ndarray:
    z = (x - mean) / std
    return np.exp(-0.5 * z * z) / (std * np.sqrt(2.0 * np.pi))


@dataclass
class GridBelief:
    """Discrete posterior over a fixed grid of latent fair values."""

    values: np.ndarray
    weights: np.ndarray

    @classmethod
    def gaussian_prior(cls, mean: float, std: float, grid_size: int = 401, width_in_std: float = 5.0) -> "GridBelief":
        if std <= 0:
            raise ValueError("prior std must be positive")
        if grid_size < 51:
            raise ValueError("grid_size should be at least 51")
        values = np.linspace(mean - width_in_std * std, mean + width_in_std * std, grid_size)
        weights = _normal_pdf(values, mean, std)
        weights /= weights.sum()
        return cls(values=values, weights=weights)

    @property
    def mean(self) -> float:
        return float(np.dot(self.values, self.weights))

    @property
    def variance(self) -> float:
        m = self.mean
        return float(np.dot((self.values - m) ** 2, self.weights))

    @property
    def std(self) -> float:
        return float(np.sqrt(max(self.variance, 0.0)))

    def _apply_likelihood(self, likelihood: np.ndarray) -> None:
        posterior = self.weights * np.clip(np.asarray(likelihood, dtype=float), 1e-300, None)
        total = posterior.sum()
        if not np.isfinite(total) or total <= 0:
            raise FloatingPointError("posterior normalization failed")
        self.weights = posterior / total

    def update_signal(self, signal: float, signal_std: float) -> None:
        if signal_std <= 0:
            raise ValueError("signal_std must be positive")
        self._apply_likelihood(_normal_pdf(self.values, signal, signal_std))

    def action_probabilities(self, bid: float, ask: float, informed_probability: float, informed_observation_std: float, noise_trade_probability: float, noise_spread_scale: float = 2.0, threshold: float = 0.0) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        p_i = informed_probability
        p_n_base = noise_trade_probability
        if not (0.0 <= p_i <= 1.0 and 0.0 <= p_n_base <= 1.0):
            raise ValueError("probabilities must be in [0, 1]")
        if informed_observation_std <= 0 or noise_spread_scale <= 0:
            raise ValueError("standard deviations/scales must be positive")

        spread = max(ask - bid, 0.0)
        p_n = p_n_base * np.exp(-spread / noise_spread_scale)
        v = self.values
        sigma = informed_observation_std
        p_buy_i = 1.0 - ndtr((ask + threshold - v) / sigma)
        p_sell_i = ndtr((bid - threshold - v) / sigma)
        p_none_i = np.clip(1.0 - p_buy_i - p_sell_i, 0.0, 1.0)

        p_buy = p_i * p_buy_i + (1.0 - p_i) * (0.5 * p_n)
        p_sell = p_i * p_sell_i + (1.0 - p_i) * (0.5 * p_n)
        p_none = p_i * p_none_i + (1.0 - p_i) * (1.0 - p_n)
        return p_buy, p_sell, p_none

    def update_order_flow(self, action: str, bid: float, ask: float, informed_probability: float, informed_observation_std: float, noise_trade_probability: float, noise_spread_scale: float = 2.0, threshold: float = 0.0) -> None:
        p_buy, p_sell, p_none = self.action_probabilities(
            bid, ask, informed_probability, informed_observation_std, noise_trade_probability, noise_spread_scale, threshold
        )
        likelihoods = {"BUY": p_buy, "SELL": p_sell, "NONE": p_none}
        if action not in likelihoods:
            raise ValueError("action must be BUY, SELL, or NONE")
        self._apply_likelihood(likelihoods[action])
