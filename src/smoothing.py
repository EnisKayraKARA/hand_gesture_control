"""Jitter filtreleme: One Euro Filter.

Durgun elde guclu yumusatma yapar (siçrama azalir), hizli hareket sirasinda
yumusatmayi azaltir (lag hissi olusmaz). Bkz. Casiez et al. "1-Euro Filter".
"""
import math
import time


def _smoothing_factor(t_e, cutoff):
    r = 2 * math.pi * cutoff * t_e
    return r / (r + 1)


def _exponential_smoothing(a, x, x_prev):
    return a * x + (1 - a) * x_prev


class _OneEuroAxis:
    def __init__(self, min_cutoff, beta, d_cutoff):
        self.min_cutoff = min_cutoff
        self.beta = beta
        self.d_cutoff = d_cutoff
        self.x_prev = None
        self.dx_prev = 0.0
        self.t_prev = None

    def update(self, t, x):
        if self.x_prev is None:
            self.x_prev = x
            self.t_prev = t
            return x

        t_e = max(t - self.t_prev, 1e-6)

        a_d = _smoothing_factor(t_e, self.d_cutoff)
        dx = (x - self.x_prev) / t_e
        dx_hat = _exponential_smoothing(a_d, dx, self.dx_prev)

        cutoff = self.min_cutoff + self.beta * abs(dx_hat)
        a = _smoothing_factor(t_e, cutoff)
        x_hat = _exponential_smoothing(a, x, self.x_prev)

        self.x_prev = x_hat
        self.dx_prev = dx_hat
        self.t_prev = t
        return x_hat


class OneEuroSmoother:
    """Iki eksen (x, y) icin One Euro Filter."""

    def __init__(self, min_cutoff=1.0, beta=2.0, d_cutoff=1.0):
        self._min_cutoff = min_cutoff
        self._beta = beta
        self._d_cutoff = d_cutoff
        self._x_axis = None
        self._y_axis = None

    def update(self, x, y):
        if self._x_axis is None:
            self._x_axis = _OneEuroAxis(self._min_cutoff, self._beta, self._d_cutoff)
            self._y_axis = _OneEuroAxis(self._min_cutoff, self._beta, self._d_cutoff)

        t = time.time()
        return self._x_axis.update(t, x), self._y_axis.update(t, y)

    def reset(self):
        self._x_axis = None
        self._y_axis = None
