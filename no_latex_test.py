from manim import *
import numpy as np

class NoLatexTest(Scene):
    def construct(self):
        title = Text("MANIM Animation Test", font_size=36, color=BLUE)
        self.play(Write(title))
        self.wait(1)
        self.play(FadeOut(title))
        
        A = np.array([-2, 1, 0])
        B = np.array([2, 1, 0])
        C = np.array([2, -1, 0])
        D = np.array([-2, -1, 0])
        
        quad = Polygon(A, B, C, D, color=WHITE)
        self.play(Create(quad))
        
        vertices = VGroup(*[Dot(p, color=RED) for p in [A, B, C, D]])
        self.play(Create(vertices))
        
        labels = VGroup(
            Text("A", color=RED).next_to(A, LEFT),
            Text("B", color=RED).next_to(B, RIGHT),
            Text("C", color=RED).next_to(C, RIGHT),
            Text("D", color=RED).next_to(D, LEFT)
        )
        self.play(Write(labels))
        
        circle = Circle(radius=1.5, color=YELLOW).move_to(ORIGIN)
        self.play(Create(circle))
        
        success = Text("MANIM Working!", font_size=20, color=GREEN).to_edge(DOWN)
        self.play(Write(success))
        self.wait(2)
