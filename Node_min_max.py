class Node:
    def __init__(self, value, fils=None):
        self.value = value
        self.fils = fils if fils is not None else []
        