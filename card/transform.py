import math


class Transform:
    def __init__(self, affine):
        self.affine = affine

    @classmethod
    def new(cls, scale: float=1.0, rotation: float=0.0, tx: float=0.0, ty: float=0.0):
        rad = math.radians(rotation)
        cos_r = math.cos(rad) * scale
        sin_r = math.sin(rad) * scale
        affine = [
            [cos_r, -sin_r, tx],
            [sin_r, cos_r, ty],
            [0, 0, 1]
        ]
        return cls(affine)
    
    def translate(self, dx: float, dy: float):
        translation = [
            [1, 0, dx],
            [0, 1, dy],
            [0, 0, 1]
        ]
        self.affine = self._matrix_mult(translation)
    
    def scale(self, factor: float):
        scaling = [
            [factor, 0, 0],
            [0, factor, 0],
            [0, 0, 1]
        ]
        self.affine = self._matrix_mult(scaling)
    
    def rotate(self, angle: float):
        rad = math.radians(angle)
        cos_r = math.cos(rad)
        sin_r = math.sin(rad)
        rotation = [
            [cos_r, -sin_r, 0],
            [sin_r, cos_r, 0],
            [0, 0, 1]
        ]
        self.affine = self._matrix_mult(rotation)
    
    def _matrix_mult(self, other):
        result = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
        for i in range(3):
            for j in range(3):
                result[i][j] = sum(other[i][k] * self.affine[k][j] for k in range(3))
        return result

    def apply_to_point(self, x, y):
        new_x = self.affine[0][0] * x + self.affine[0][1] * y + self.affine[0][2]
        new_y = self.affine[1][0] * x + self.affine[1][1] * y + self.affine[1][2]
        return new_x, new_y

    def inverse(self):
        a, b, c = self.affine[0]
        d, e, f = self.affine[1]
        det = a * e - b * d
        if det == 0:
            raise ValueError("Non-invertible transform")
        inv_a = e / det
        inv_b = -b / det
        inv_c = (b * f - c * e) / det
        inv_d = -d / det
        inv_e = a / det
        inv_f = (c * d - a * f) / det
        inv_affine = [
            [inv_a, inv_b, inv_c],
            [inv_d, inv_e, inv_f],
            [0, 0, 1]
        ]
        return Transform(inv_affine)
