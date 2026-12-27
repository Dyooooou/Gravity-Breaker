"""Positions and velocities use complex numbers: real = x, imaginary = y."""


def energy(duration, n, simpson):
    h = duration / n
    total = 0
    for i in range(n + 1):
        weight = 1 if i in (0, n) else 4 if simpson and i % 2 else 2
        total += weight * (8 + 6 * (i * h) ** 2)
    return total * h / (3 if simpson else 2)


def richardson_energy(duration, n):
    """Cancel the leading O(h^2) error of the composite trapezoid rule."""
    return (4*energy(duration, 2*n, False)-energy(duration, n, False))/3


def implicit_decay(rate, h):
    return 1/(1+rate*h)


def smooth_fraction(t):
    return t*t*(3-2*t)


class Field:
    def __init__(self, centers=(), radius=175, k=16):
        self.centers = list(centers)
        self.radius = radius
        self.k = k

    def pull(self, p):
        a = 0j
        for center in self.centers:
            if abs(center - p) <= self.radius:
                a += (center - p) * self.k
        return a

    def integrate(self, p, v, h, rk4):
        if not self.centers:
            return p + h * v, v
        a = self.pull(p)
        if not rk4:
            return p + h * v, v + h * a
        v2 = v + a * h / 2
        b = self.pull(p + v * h / 2)
        v3 = v + b * h / 2
        c = self.pull(p + v2 * h / 2)
        v4 = v + c * h
        d = self.pull(p + v3 * h)
        return p + (v + 2*v2 + 2*v3 + v4)*h/6, v + (a + 2*b + 2*c + d)*h/6


def trial(steps, rk4):
    field = Field([0j], 180)
    p, v = 50+0j, 0j
    for _ in range(steps):
        p, v = field.integrate(p, v, 1/steps, rk4)
    return p.real
