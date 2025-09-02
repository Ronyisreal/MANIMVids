from manim import *
import numpy as np

class MiquelPointConfigurations(Scene):
    def construct(self):
        # Set up camera for wide view
        self.camera.frame_width = 14
        self.camera.frame_height = 7.875
        self.camera.background_color = BLACK

        # Statement on the left side
        statement_line1 = Text("STATEMENT: VARIOUS POSSIBLE", font_size=18, color=WHITE)
        statement_line2 = Text("CONFIGURATION OF ", font_size=18, color=WHITE)
        statement_line3 = VGroup(
            Text("MIQUEL POINT", font_size=18, color=YELLOW, weight=BOLD),
            Text(" FOR 4 POINTS", font_size=18, color=WHITE)
        ).arrange(RIGHT, buff=0.1)
        
        statement = VGroup(statement_line1, statement_line2, statement_line3).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        statement.to_edge(LEFT, buff=0.8).shift(UP*2.0)
        
        self.play(Write(statement), run_time=1.5)
        
        # Helper function for line intersection
        def line_intersection(p1, p2, p3, p4):
            """Find intersection of lines p1p2 and p3p4"""
            x1, y1 = p1[0], p1[1]
            x2, y2 = p2[0], p2[1] 
            x3, y3 = p3[0], p3[1]
            x4, y4 = p4[0], p4[1]
            
            denom = (x1-x2)*(y3-y4) - (y1-y2)*(x3-x4)
            if abs(denom) < 1e-10:
                return (p1 + p2) / 2
            
            t = ((x1-x3)*(y3-y4) - (y1-y3)*(x3-x4)) / denom
            x = x1 + t*(x2-x1)
            y = y1 + t*(y2-y1)
            return np.array([x, y, 0])
        
        # Define points positions - bigger diagram
        center_offset = np.array([1.5, 0, 0])  # Shift diagram to the right
        scale = 1.5  # Make diagram bigger
        
        # Main quadrilateral vertices (scaled up)
        A = np.array([1.0, 2.0, 0]) * scale + center_offset
        B = np.array([4.0, 2.0, 0]) * scale + center_offset  
        C = np.array([4.0, -1.5, 0]) * scale + center_offset
        D = np.array([1.0, -1.5, 0]) * scale + center_offset
        
        # Point E as intersection of extended lines AB and DC  
        E = line_intersection(A, B, D, C)
        
        # Check if E is within reasonable bounds, otherwise place it manually
        if np.linalg.norm(E - center_offset) > 8:  # If E is too far away
            E = np.array([-2.0, 0.5, 0]) * scale + center_offset
        
        # Point F as intersection of diagonals AC and BD
        F = line_intersection(A, C, B, D)
        
        # Step 1: Place and show main quadrilateral vertices A, B, C, D
        dots_ABCD = VGroup(
            Dot(A, color=WHITE, radius=0.07),
            Dot(B, color=WHITE, radius=0.07),
            Dot(C, color=WHITE, radius=0.07), 
            Dot(D, color=WHITE, radius=0.07)
        )
        
        labels_ABCD = VGroup(
            Text("A", font_size=16, color=WHITE, weight=BOLD).next_to(A, UP+LEFT, buff=0.15),
            Text("B", font_size=16, color=WHITE, weight=BOLD).next_to(B, UP+RIGHT, buff=0.15),
            Text("C", font_size=16, color=WHITE, weight=BOLD).next_to(C, DOWN+RIGHT, buff=0.15),
            Text("D", font_size=16, color=WHITE, weight=BOLD).next_to(D, DOWN+LEFT, buff=0.15)
        )
        
        self.play(Create(dots_ABCD), Write(labels_ABCD), run_time=1.5)
        self.wait(0.5)
        
        # Step 2: Draw main quadrilateral edges
        quad_edges = VGroup(
            Line(A, B, color=BLUE, stroke_width=3),  # AB
            Line(B, C, color=BLUE, stroke_width=3),  # BC  
            Line(C, D, color=BLUE, stroke_width=3),  # CD
            Line(D, A, color=BLUE, stroke_width=3)   # DA
        )
        
        self.play(Create(quad_edges), run_time=1.5)
        self.wait(0.5)
        
        # Step 3: Add dashed extension lines with arrowheads to show how E is formed
        # Extension of line AB towards E
        extension_AB = DashedLine(A, E, color=GRAY, stroke_width=2, dash_length=0.15)
        extension_AB.add_tip(tip_length=0.2, tip_width=0.15)
        
        # Extension of line DC towards E  
        extension_DC = DashedLine(D, E, color=GRAY, stroke_width=2, dash_length=0.15)
        extension_DC.add_tip(tip_length=0.2, tip_width=0.15)
        
        self.play(Create(extension_AB), Create(extension_DC), run_time=1.5)
        self.wait(0.5)
        
        # Step 4: Add point E at intersection
        dot_E = Dot(E, color=WHITE, radius=0.07)
        label_E = Text("E", font_size=16, color=WHITE, weight=BOLD).next_to(E, LEFT, buff=0.15)
        
        self.play(Create(dot_E), Write(label_E), run_time=1.0)
        self.wait(0.5)
        
        # Step 5: Connect E with yellow lines to A, B, C
        lines_from_E = VGroup(
            Line(E, A, color=YELLOW, stroke_width=3),  # EA
            Line(E, B, color=YELLOW, stroke_width=3),  # EB
            Line(E, C, color=YELLOW, stroke_width=3)   # EC
        )
        
        self.play(Create(lines_from_E), run_time=1.5)
        self.wait(0.5)
        
        # Step 6: Add point F (intersection of diagonals)
        dot_F = Dot(F, color=WHITE, radius=0.07)
        label_F = Text("F", font_size=16, color=WHITE, weight=BOLD).next_to(F, UP, buff=0.15)
        
        self.play(Create(dot_F), Write(label_F), run_time=1.0)
        self.wait(0.5)
        
        # Step 7: Connect F to all vertices with green lines
        lines_from_F = VGroup(
            Line(F, A, color=GREEN, stroke_width=3),   # FA
            Line(F, B, color=GREEN, stroke_width=3),   # FB
            Line(F, C, color=GREEN, stroke_width=3),   # FC
            Line(F, D, color=GREEN, stroke_width=3)    # FD
        )
        
        self.play(Create(lines_from_F), run_time=1.5)
        self.wait(0.5)
        
        # Step 8: Add dashed diagonals AC and DB
        dashed_diagonals = VGroup(
            DashedLine(A, C, color=GREEN, stroke_width=2, dash_length=0.15),
            DashedLine(B, D, color=GREEN, stroke_width=2, dash_length=0.15)
        )
        
        self.play(Create(dashed_diagonals), run_time=1.2)
        self.wait(0.5)
        
        # Step 9: Highlight the intersection point F
        self.play(
            dot_F.animate.set_color(YELLOW).scale(1.5),
            run_time=1.0
        )
        self.play(
            dot_F.animate.set_color(WHITE).scale(1/1.5),
            run_time=0.8
        )
        
        # Final emphasis on the complete diagram
        all_elements = VGroup(
            dots_ABCD, labels_ABCD, dot_E, label_E, dot_F, label_F,
            quad_edges, extension_AB, extension_DC, lines_from_E, lines_from_F, dashed_diagonals
        )
        
        self.play(
            all_elements.animate.set_opacity(1.0),
            run_time=1.0
        )
        
        self.wait(2.0)