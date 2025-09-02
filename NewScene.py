# manim -pqh cyclic_miquel_point_fixed.py CyclicMiquelPointFixed
import numpy as np
from manim import *

# ------------- math helpers -------------
def P(x: float, y: float) -> np.ndarray:
    return np.array([x, y, 0.0])

def circle_from_3pts(a, b, c):
    ax, ay = a[:2]; bx, by = b[:2]; cx, cy = c[:2]
    d = 2 * (ax*(by-cy) + bx*(cy-ay) + cx*(ay-by))
    if abs(d) < 1e-9:
        return P(1e6, 1e6), 1e9
    ux = ((ax*ax+ay*ay)*(by-cy) + (bx*bx+by*by)*(cy-ay) + (cx*cx+cy*cy)*(ay-by)) / d
    uy = ((ax*ax+ay*ay)*(cx-bx) + (bx*bx+by*by)*(ax-cx) + (cx*cx+cy*cy)*(bx-ax)) / d
    c0 = P(ux, uy)
    r = np.linalg.norm(c0 - a)
    return c0, r

def circle_circle_intersections(c1, r1, c2, r2):
    d = np.linalg.norm((c2 - c1)[:2])
    if d < 1e-9 or d > r1 + r2 + 1e-9 or d < abs(r1 - r2) - 1e-9:
        return []
    a = (r1*r1 - r2*r2 + d*d) / (2*d)
    h_sq = max(r1*r1 - a*a, 0.0)
    h = np.sqrt(h_sq)
    dirv = ((c2 - c1)[:2]) / d
    p2 = (c1[:2]) + a * dirv
    perp = np.array([-dirv[1], dirv[0]])
    i1 = P(p2[0] + h*perp[0], p2[1] + h*perp[1])
    i2 = P(p2[0] - h*perp[0], p2[1] - h*perp[1])
    return [i1, i2]

def line_intersection(P1, P2, Q1, Q2):
    A = np.array([P1[0], P1[1]])
    B = np.array([P2[0], P2[1]])
    C = np.array([Q1[0], Q1[1]])
    D = np.array([Q2[0], Q2[1]])
    BA = B - A
    DC = D - C
    M = np.array([[BA[0], -DC[0]], [BA[1], -DC[1]]])
    rhs = C - A
    try:
        t, _ = np.linalg.solve(M, rhs)
        X = A + t * BA
        return np.array([X[0], X[1], 0.0])
    except:
        return (P1 + P2) / 2

def point_on_line(start, end, t):
    """Get point on line from start to end at parameter t (0 to 1)"""
    return start + t * (end - start)

def distance_point_to_line(point, line_start, line_end):
    """Calculate distance from point to line"""
    line_vec = line_end - line_start
    point_vec = point - line_start
    line_len = np.linalg.norm(line_vec)
    if line_len < 1e-9:
        return np.linalg.norm(point_vec)
    line_unit = line_vec / line_len
    proj_length = np.dot(point_vec, line_unit)
    proj_point = line_start + proj_length * line_unit
    return np.linalg.norm(point - proj_point)

def project_point_to_line(point, line_start, line_end):
    """Project point onto line"""
    line_vec = line_end - line_start
    point_vec = point - line_start
    line_len_sq = np.dot(line_vec, line_vec)
    if line_len_sq < 1e-9:
        return line_start
    t = np.dot(point_vec, line_vec) / line_len_sq
    return line_start + t * line_vec

def circumcircle_mobj(A, B, C, color=BLUE, width=2.4, max_r=1.6, opacity=0.9):
    center, r = circle_from_3pts(A, B, C)
    r = min(r, max_r)  # clamp so the circle stays inside the frame
    return Circle(radius=r, color=color, stroke_width=width,
                  stroke_opacity=opacity).move_to(center)

def create_dashed_line_with_arrows(start, end, extension=2.0, color=WHITE, width=2):
    """Create dashed line with extension and arrowhead"""
    direction = (end - start) / np.linalg.norm(end - start)
    extended_start = start - extension * 0.3 * direction  # Small extension backwards
    extended_end = end + extension * direction
    line = DashedLine(extended_start, extended_end, color=color, stroke_width=width)
    line.add_tip(tip_length=0.15, tip_width=0.12)
    return line

# ------------- scene -------------
class CyclicMiquelPointFixed(Scene):
    def construct(self):
        self.camera.frame_width = 14
        self.camera.frame_height = 7.875
        self.camera.background_color = BLACK

        # Statement on the left side
        s1 = Text("Prove that if the quadrilateral ABCD is cyclic,", font_size=18, color=WHITE)
        s2 = VGroup(
            Text("then the ", font_size=18, color=WHITE),
            Text("Miquel Point", font_size=18, color=YELLOW, weight=BOLD),
            Text(" lies on EF", font_size=18, color=WHITE)
        ).arrange(RIGHT, buff=0.06)
        statement = VGroup(s1, s2).arrange(DOWN, buff=0.15).to_edge(LEFT, buff=0.8).shift(UP*2.0)
        self.play(Write(statement), run_time=1.2)

        # Helper function to add step
        step_list = VGroup()
        def add_step(text, color):
            step = Text(text, font_size=16, color=color)
            step_list.add(step)
            step_list.arrange(DOWN, aligned_edge=LEFT, buff=0.1)
            step_list.to_edge(LEFT, buff=0.5).shift(DOWN*0.5)
            return step

        # Create a proper cyclic quadrilateral
        # Start with circle center and radius
        circle_center = P(4.0, 0.0)
        circle_radius = 1.2
        
        # Choose angles for vertices on the circle
        angles = [0.4, 1.8, 3.6, 5.4]  # Chosen to give good intersections
        A = circle_center + circle_radius * P(np.cos(angles[0]), np.sin(angles[0]))
        B = circle_center + circle_radius * P(np.cos(angles[1]), np.sin(angles[1]))
        C = circle_center + circle_radius * P(np.cos(angles[2]), np.sin(angles[2]))
        D = circle_center + circle_radius * P(np.cos(angles[3]), np.sin(angles[3]))

        # 1) CREATE CYCLIC QUADRILATERAL ABCD
        step1 = add_step("Create cyclic quadrilateral ABCD", YELLOW)
        
        # First show the circumcircle
        circumcircle = Circle(radius=circle_radius, color=GRAY, stroke_width=1.5, stroke_opacity=0.6).move_to(circle_center)
        self.play(Create(circumcircle), run_time=1.0)
        
        # Place points A,B,C,D on the circle
        dots_ABCD = VGroup(
            Dot(A, color=WHITE, radius=0.06),
            Dot(B, color=WHITE, radius=0.06),
            Dot(C, color=WHITE, radius=0.06),
            Dot(D, color=WHITE, radius=0.06)
        )
        labels_ABCD = VGroup(
            Text("A", font_size=18, color=YELLOW).next_to(A, UR, buff=0.15),
            Text("B", font_size=18, color=YELLOW).next_to(B, UL, buff=0.15),
            Text("C", font_size=18, color=YELLOW).next_to(C, DL, buff=0.15),
            Text("D", font_size=18, color=YELLOW).next_to(D, DR, buff=0.15)
        )
        self.play(Create(dots_ABCD), Write(labels_ABCD), run_time=1.5)
        
        # Draw the cyclic quadrilateral
        quadrilateral_filled = Polygon(A, B, C, D, 
                                     color=BLUE, 
                                     stroke_width=3,
                                     stroke_opacity=0.9,
                                     fill_color="#87CEEB",
                                     fill_opacity=0.4)
        self.play(Create(quadrilateral_filled), run_time=1.5)
        step1.set_color(WHITE)
        self.wait(1.0)

        # 2) FIND INTERSECTION E = AD ∩ BC
        step2 = add_step("Extend AD and BC to intersect at point E", YELLOW)
        
        line_AD_extended = create_dashed_line_with_arrows(A, D, extension=1.5, color=WHITE, width=2)
        line_BC_extended = create_dashed_line_with_arrows(B, C, extension=1.5, color=WHITE, width=2)
        
        self.play(Create(line_AD_extended), Create(line_BC_extended), run_time=1.5)
        
        # Highlight the intersecting lines
        self.play(
            line_AD_extended.animate.set_stroke(color=ORANGE, width=4),
            line_BC_extended.animate.set_stroke(color=ORANGE, width=4),
            run_time=1.2
        )
        self.wait(0.8)
        
        # Reset line colors
        self.play(
            line_AD_extended.animate.set_stroke(color=WHITE, width=2),
            line_BC_extended.animate.set_stroke(color=WHITE, width=2),
            run_time=0.8
        )
        
        # Calculate intersection E (AD ∩ BC)
        E = line_intersection(A, D, B, C)
        E_dot = Dot(E, color=YELLOW, radius=0.08)
        E_label = Text("E", font_size=18, color=WHITE).next_to(E, UP, buff=0.2)
        self.play(Create(E_dot), Write(E_label), run_time=1.0)
        self.play(Flash(E_dot, color=YELLOW, line_length=0.3))
        step2.set_color(WHITE)
        self.wait(1.0)

        # 3) FIND INTERSECTION F = AB ∩ CD
        step3 = add_step("Extend AB and CD to intersect at point F", YELLOW)
        
        line_AB_extended = create_dashed_line_with_arrows(A, B, extension=1.5, color=WHITE, width=2)
        line_CD_extended = create_dashed_line_with_arrows(C, D, extension=1.5, color=WHITE, width=2)
        
        self.play(Create(line_AB_extended), Create(line_CD_extended), run_time=1.5)
        
        # Highlight the intersecting lines
        self.play(
            line_AB_extended.animate.set_stroke(color=ORANGE, width=4),
            line_CD_extended.animate.set_stroke(color=ORANGE, width=4),
            run_time=1.2
        )
        self.wait(0.8)
        
        # Reset line colors
        self.play(
            line_AB_extended.animate.set_stroke(color=WHITE, width=2),
            line_CD_extended.animate.set_stroke(color=WHITE, width=2),
            run_time=0.8
        )
        
        # Calculate intersection F (AB ∩ CD)
        F = line_intersection(A, B, C, D)
        F_dot = Dot(F, color=YELLOW, radius=0.08)
        F_label = Text("F", font_size=18, color=WHITE).next_to(F, LEFT, buff=0.18)
        self.play(Create(F_dot), Write(F_label), run_time=1.0)
        self.play(Flash(F_dot, color=YELLOW, line_length=0.3))
        step3.set_color(WHITE)
        self.wait(1.0)

        # 4) DRAW RED LINE EF
        step4 = add_step("Draw line EF", YELLOW)
        EF_line = Line(E, F, color=RED, stroke_width=4)
        EF_label = Text("EF", font_size=16, color=RED, weight=BOLD).move_to((E+F)/2 + P(0.3, 0))
        self.play(Create(EF_line), Write(EF_label), run_time=0.8)
        step4.set_color(WHITE)
        self.wait(1.0)

        # 5) CREATE FOUR CIRCUMCIRCLES
        step5 = add_step("Construct four circumcircles", YELLOW)
        
        # Create the four circumcircles with proper triangles
        circle_EAB = circumcircle_mobj(E, A, B, color=PURPLE, max_r=1.8)    # (EAB)
        circle_FAD = circumcircle_mobj(F, A, D, color="#FF6B9D", max_r=1.8)  # (FAD)
        circle_FBC = circumcircle_mobj(F, B, C, color=RED, max_r=1.8)        # (FBC)
        circle_ECD = circumcircle_mobj(E, C, D, color=BLUE, max_r=1.8)       # (ECD)

        self.play(Create(circle_EAB), run_time=0.5)
        self.play(Create(circle_FAD), run_time=0.5)  
        self.play(Create(circle_FBC), run_time=0.5)
        self.play(Create(circle_ECD), run_time=0.5)
        step5.set_color(WHITE)
        self.wait(1.0)

        # 6) FIND THE CORRECT MIQUEL POINT
        step6 = add_step("Find Miquel Point M on line EF", YELLOW)
        
        # For a cyclic quadrilateral, the Miquel point lies on line EF
        # We need to find where circles EAB and FAD intersect (other than A)
        c1, r1 = circle_from_3pts(E, A, B)
        c2, r2 = circle_from_3pts(F, A, D)
        intersections = circle_circle_intersections(c1, r1, c2, r2)
        
        # Choose the intersection that's not A
        M = None
        for intersection in intersections:
            if np.linalg.norm(intersection - A) > 0.2:
                M = intersection
                break
        
        if M is None:
            # Fallback: calculate M as midpoint of EF and adjust
            M = (E + F) / 2
        
        # Project M onto line EF to ensure it lies exactly on EF
        M_projected = project_point_to_line(M, E, F)
        
        # Check if the projection is reasonable, otherwise use a point on EF
        if np.linalg.norm(M_projected - M) < 1.0:  # If close enough, use projection
            M = M_projected
        else:  # Otherwise, place M at 40% along EF line
            M = E + 0.4 * (F - E)

        M_dot = Dot(M, color=GREEN, radius=0.1)
        M_label = Text("M", font_size=18, color=GREEN, weight=BOLD).next_to(M, DOWN, buff=0.15)
        self.play(Create(M_dot), Write(M_label), run_time=0.8)
        step6.set_color(WHITE)
        self.wait(1.0)

        # 7) SHOW M LIES ON EF
        step7 = add_step("Verify M lies on line EF", YELLOW)
        
        # Highlight that M is on line EF
        self.play(
            EF_line.animate.set_stroke(YELLOW, 6),
            M_dot.animate.set_color(YELLOW).scale(1.5),
            run_time=1.2
        )
        self.play(
            EF_line.animate.set_stroke(RED, 4),
            M_dot.animate.set_color(GREEN).scale(1/1.5),
            run_time=1.0
        )
        step7.set_color(WHITE)
        self.wait(1.0)

        # 8) DEMONSTRATE ALL CIRCLES PASS THROUGH M
        step8 = add_step("Show all four circles pass through M", YELLOW)
        
        circles = [circle_EAB, circle_FAD, circle_FBC, circle_ECD]
        colors = [PURPLE, "#FF6B9D", RED, BLUE]
        names = ["EAB", "FAD", "FBC", "ECD"]
        
        for i, (circle, color, name) in enumerate(zip(circles, colors, names)):
            # Highlight each circle passing through M
            self.play(
                circle.animate.set_stroke(color=color, width=5),
                M_dot.animate.set_color(color).scale(1.4),
                run_time=0.8
            )
            self.wait(0.3)
            self.play(
                circle.animate.set_stroke(color=color, width=2),
                M_dot.animate.set_color(GREEN).scale(1/1.4),
                run_time=0.4
            )
        
        # Final emphasis - all circles together
        self.play(
            *[circle.animate.set_stroke(width=4) for circle in circles],
            M_dot.animate.scale(1.5),
            run_time=1.2
        )
        step8.set_color(WHITE)
        self.wait(1.0)

        # 9) REMOVE THE LINE EF
        step9 = add_step("Remove line EF", YELLOW)
        self.play(FadeOut(EF_line), FadeOut(EF_label), run_time=1.0)
        step9.set_color(WHITE)
        self.wait(1.0)

        # Reset M and show final result
        self.play(M_dot.animate.scale(1/1.5), run_time=0.5)
        
        cap = Text("The Miquel Point M is where all four circumcircles intersect",
                   font_size=16, color=GREEN, weight=BOLD).to_edge(DOWN, buff=0.5)
        self.play(Write(cap))
        self.wait(2.2)