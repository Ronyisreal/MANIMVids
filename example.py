from manim import *

class SquareToCircle(Scene):
    def construct(self):
        s = Square()
        self.play(Create(s))
        self.play(Transform(s, Circle()))
        self.play(FadeOut(s))
