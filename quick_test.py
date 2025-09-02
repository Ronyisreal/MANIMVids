from manim import *
import numpy as np

class QuickMiquelTest(Scene):
    def construct(self):
        # Quick test to verify everything works
        title = Text("MANIM + LaTeX Test", font_size=36, color=BLUE)
        self.play(Write(title))
        self.wait(1)
        self.play(FadeOut(title))
        
        # Test basic shapes
        A = np.array([-2, 1, 0])
        B = np.array([2, 1, 0])
        C = np.array([2, -1, 0])
        D = np.array([-2, -1, 0])
        
        quad = Polygon(A, B, C, D, color=WHITE)
        self.play(Create(quad))
        
        vertices = VGroup(*[Dot(p, color=RED) for p in [A, B, C, D]])
        self.play(Create(vertices))
        
        # Test LaTeX/MathTex
        labels = VGroup(
            MathTex("A").next_to(A, LEFT),
            MathTex("B").next_to(B, RIGHT),
            MathTex("C").next_to(C, RIGHT),
            MathTex("D").next_to(D, LEFT)
        )
        self.play(Write(labels))
        
        # Test mathematical expression
        formula = MathTex(r"\text{Miquel Point: } \angle A + \angle C = 180°", color=GREEN).to_edge(UP)
        self.play(Write(formula))
        
        # Success message
        success = Text("Ready for Miquel Point Animation!", font_size=20, color=GREEN).to_edge(DOWN)
        self.play(Write(success))
        self.wait(2)