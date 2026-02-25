class PlateauRotator:
    def __init__(self):
        self.rotation = 0

    def rotate(self):
        self.rotation = (self.rotation + 1) % 6

    def rotate_tile_coords(self, q, r):
        s = -q - r

        for _ in range(self.rotation):
            q, r, s = -s, -q, -r

        return q, r, s

    def get_rotation(self):
        return self.rotation * 60
