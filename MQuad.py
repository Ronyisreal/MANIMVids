#Created By Rounak Mukherjee - MIQUEL POINT OF A QUAD MODULE!

import numpy as np
from math import sqrt, pi
from manim import *

# Define PI and TAU for angle calculations
PI = np.pi
TAU = 2 * np.pi

def P(x, y): 
    return np.array([x, y, 0.0])

def on_segment(u, v, t): 
    return u * (1 - t) + v * t

def circle_from_3pts(a, b, c):
    ax, ay = a[:2]; bx, by = b[:2]; cx, cy = c[:2]
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(d) < 1e-9: 
        return P(1e6, 1e6), 1e9
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
    c0 = P(ux, uy); r = np.linalg.norm(c0 - a); 
    return c0, r

def circle_intersections(c1, r1, c2, r2):
    p0 = c1[:2]; p1 = c2[:2]; d = np.linalg.norm(p1 - p0)
    if d < 1e-9 or d > r1 + r2 + 1e-9 or d < abs(r1 - r2) - 1e-9: 
        return []
    a = (r1 * r1 - r2 * r2 + d * d) / (2 * d)
    h_sq = max(r1 * r1 - a * a, 0); h = sqrt(h_sq)
    p2 = p0 + a * (p1 - p0) / d
    rx = -(p1 - p0)[1] * (h / d); ry = (p1 - p0)[0] * (h / d)
    i1 = P(p2[0] + rx, p2[1] + ry); i2 = P(p2[0] - rx, p2[1] - ry)  # Fixed: -ry not +ry
    return [i1, i2]

def create_angle_arc(vertex, point1, point2, radius=0.3, color=YELLOW, label=None):
    """Create an angle arc between two rays from a vertex"""
    # Calculate vectors from vertex to each point
    v1 = point1 - vertex
    v2 = point2 - vertex
    
    # Calculate angles
    angle1 = np.arctan2(v1[1], v1[0])
    angle2 = np.arctan2(v2[1], v2[0])
    
    # Ensure we take the smaller angle
    if angle2 - angle1 > PI:
        angle2 -= TAU
    elif angle1 - angle2 > PI:
        angle1 -= TAU
    # Create the arc with thicker stroke for visibility
    arc = Arc(
        start_angle=min(angle1, angle2),
        angle=abs(angle2 - angle1),
        radius=radius,
        arc_center=vertex,
        color=color,
        stroke_width=3.5  # Thicker for better visibility
    )
    
    # Add label if provided
    if label:
        mid_angle = (angle1 + angle2) / 2
        # Position label further out to avoid overlaps
        label_pos = vertex + (radius + 0.25) * np.array([np.cos(mid_angle), np.sin(mid_angle), 0])
        label_text = Text(label, font_size=14, color=color).move_to(label_pos)
        return VGroup(arc, label_text)
    
    return arc

class MiquelPointQuadrilateral(Scene):
    def construct(self):
        # Set up camera 
        self.camera.frame_width = 14
        self.camera.frame_height = 7.875
        
        # Helper functions
        def P(x, y):
            """Create a 3D point from 2D coordinates."""
            return np.array([x, y, 0.0])
        
        def circle_from_3pts(A, B, C):
            """Find center and radius of circle through 3 points."""
            try:
                # Convert to 2D
                A2 = A[:2]
                B2 = B[:2] 
                C2 = C[:2]
                
                # Calculate circumcenter
                D = 2 * (A2[0] * (B2[1] - C2[1]) + B2[0] * (C2[1] - A2[1]) + C2[0] * (A2[1] - B2[1]))
                if abs(D) < 1e-10:
                    return np.array([0, 0, 0]), 1.0
                    
                ux = ((A2[0]**2 + A2[1]**2) * (B2[1] - C2[1]) + (B2[0]**2 + B2[1]**2) * (C2[1] - A2[1]) + (C2[0]**2 + C2[1]**2) * (A2[1] - B2[1])) / D
                uy = ((A2[0]**2 + A2[1]**2) * (C2[0] - B2[0]) + (B2[0]**2 + B2[1]**2) * (A2[0] - C2[0]) + (C2[0]**2 + C2[1]**2) * (B2[0] - A2[0])) / D
                
                center = np.array([ux, uy, 0])
                radius = np.linalg.norm(A - center)
                return center, radius
            except:
                return np.array([0, 0, 0]), 1.0
        
        def circle_intersections(center1, radius1, center2, radius2):
            """Find intersection points of two circles."""
            try:
                d = np.linalg.norm(center2[:2] - center1[:2])
                if d > radius1 + radius2 or d < abs(radius1 - radius2) or d == 0:
                    return []
                
                a = (radius1**2 - radius2**2 + d**2) / (2 * d)
                h = np.sqrt(radius1**2 - a**2)
                
                P2 = center1[:2] + a * (center2[:2] - center1[:2]) / d
                
                intersection1 = np.array([P2[0] + h * (center2[1] - center1[1]) / d, 
                                        P2[1] - h * (center2[0] - center1[0]) / d, 0])
                intersection2 = np.array([P2[0] - h * (center2[1] - center1[1]) / d, 
                                        P2[1] + h * (center2[0] - center1[0]) / d, 0])
                
                return [intersection1, intersection2]
            except:
                return []
        
        def line_intersection(P1, P2, Q1, Q2):
            """Intersection of infinite lines P1P2 and Q1Q2 (returns 3D point)."""
            A = np.array([P1[0], P1[1]])
            B = np.array([P2[0], P2[1]])
            C = np.array([Q1[0], Q1[1]])
            D = np.array([Q2[0], Q2[1]])
            BA = B - A
            DC = D - C
            M = np.array([[BA[0], -DC[0]], [BA[1], -DC[1]]])
            rhs = C - A
            t, s = np.linalg.solve(M, rhs)
            X = A + t * BA
            return np.array([X[0], X[1], 0.0])
        
        def create_dashed_line_with_arrows(P1, P2, extension=2.2, color=WHITE, width=2):
            """Create an extended dashed line with arrowheads at both ends, ensuring proper intersection."""
            direction = (P2 - P1) / np.linalg.norm(P2 - P1)
            start = P1 - extension * direction
            end = P2 + extension * direction
            
            # Create dashed line without clipping to ensure full intersection
            line = DashedLine(start, end, 
                            color=color, 
                            stroke_width=width,
                            dash_length=0.15,
                            dashed_ratio=0.6)
            
            # Add arrowheads
            line.add_tip(tip_length=0.2, tip_width=0.15)
            line.add_tip(at_start=True, tip_length=0.2, tip_width=0.15)
            
            return line
        
        def place_label_near(dot_mobj, txt, color=YELLOW, buff=0.08):
            """Place a tiny label near a dot, nudged toward the scene center to avoid drifting far away."""
            label = Text(txt, font_size=18, color=color)
            # direction from the dot toward the origin (keeps it 'closer' to the picture)
            direction = (ORIGIN - dot_mobj.get_center())
            if np.linalg.norm(direction) < 1e-6:
                direction = UP
            direction = direction / np.linalg.norm(direction)
            return label.next_to(dot_mobj, direction, buff=buff)
        
        # Show title first in center with proper spacing
        title_part1 = Text("Miquel Point", font_size=36, color=YELLOW)
        title_part2 = Text("of a Complete Quadrilateral", font_size=36, color=WHITE)
        main_title = VGroup(title_part1, title_part2).arrange(RIGHT, buff=0.1)  # Added buffer for proper spacing
        main_title.move_to(ORIGIN)
        self.play(Write(main_title), run_time=2.0)
        self.wait(2.0)
        self.play(FadeOut(main_title), run_time=1.0)
        
        # Create explanation steps header with increased font size and underline
        steps_title = Text("Explanation Steps:", font_size=27, color=ORANGE)
        steps_title.to_edge(LEFT, buff=1.0).shift(UP*3.0)
        
        # Add underline with gap and stopping before colon
        steps_text_only = Text("Explanation Steps", font_size=27, color=ORANGE)  # Without colon for underline length
        steps_text_only.to_edge(LEFT, buff=1.0).shift(UP*3.0)
        
        underline = Line(
            steps_text_only.get_left() + DOWN*0.25,  # Increased gap
            steps_text_only.get_right() + DOWN*0.25,  # Stops before colon
            color=ORANGE, stroke_width=2
        )
        
        self.play(Write(steps_title), Create(underline), run_time=1.0)
        
        # Container for progressive steps
        current_steps = VGroup()
        
        # Helper function to add new step with increased font size
        def add_step(step_text, color=WHITE):
            new_step = Text(f"{len(current_steps) + 1}. {step_text}", font_size=18, color=color)  # Reduced from 20 to 18
            if len(current_steps) == 0:
                new_step.next_to(steps_title, DOWN, buff=0.4).align_to(steps_title, LEFT)
            else:
                new_step.next_to(current_steps[-1], DOWN, buff=0.3).align_to(current_steps[-1], LEFT)
            current_steps.add(new_step)
            self.play(Write(new_step), run_time=0.8)
            return new_step
        
        # Circumcircle function with size limits
        def circumcircle(P, Q, R, color=BLUE):
            try:
                circle = Circle.from_three_points(P, Q, R, color=color, stroke_width=2, stroke_opacity=0.8)
                # Check if circle is too large and constrain it
                if circle.radius > 2.5:  # Limit circle size
                    center, radius = circle_from_3pts(P, Q, R)
                    return Circle(radius=min(radius, 2.5), color=color, stroke_width=2, stroke_opacity=0.8).move_to(center)
                return circle
            except:
                center, radius = circle_from_3pts(P, Q, R)
                return Circle(radius=min(radius, 2.0), color=color, stroke_width=2, stroke_opacity=0.8).move_to(center)
        
        # ADJUSTED COORDINATES with proper tilts for visible intersections
        scale = 0.6
        offset = P(2.0, 0)
        
        # Coordinates designed to create visible intersections within frame
        A = scale * P(-0.8, 1.5) + offset    # Moved up and right
        D = scale * P(1.5, 2.0) + offset     # Higher position
        C = scale * P(2.2, -0.5) + offset    # Moved to create better CB slope
        B = scale * P(-1.5, -0.3) + offset   # Lower left for CB intersection
        
        # Additional tilting to ensure proper intersection
        A = A + 0.1*DOWN + 0.2*RIGHT         # Adjust A for better AD slope
        B = B + 0.3*LEFT + 0.1*UP            # Adjust B for better CB slope
        
        # 1) CREATE ABCD QUAD
        step1 = add_step("Create a quadrilateral ABCD", YELLOW, font="Times New Roman")  # Added "a"
        
        # Place points A,D,C,B (corrected labeling)
        dots_ABCD = VGroup(
            Dot(A, color=WHITE, radius=0.06),
            Dot(D, color=WHITE, radius=0.06), 
            Dot(C, color=WHITE, radius=0.06),
            Dot(B, color=WHITE, radius=0.06)
        )
        labels_ABCD = VGroup(
            Text("A", font_size=18, color=YELLOW).next_to(A, UP, buff=0.2),
            Text("D", font_size=19, color=YELLOW).next_to(D, UP + RIGHT, buff=0.1),
            Text("C", font_size=19, color=YELLOW).next_to(C, DOWN, buff=0.2),
            Text("B", font_size=19, color=YELLOW).next_to(B, DOWN, buff=0.2)
        )
        self.play(Create(dots_ABCD), Write(labels_ABCD), run_time=1.5)
        
        # Draw segments AD, DC, CB, BA to suggest the quadrilateral with light blue fill and bolder lines
        quadrilateral_filled = Polygon(A, B, C, D, 
                              color=BLUE, 
                              stroke_width=3,  # Made bolder
                              stroke_opacity=0.9,
                              fill_color="#87CEEB",  # Light blue color
                              fill_opacity=0.4)   # Slightly more opaque
        segments = quadrilateral_filled
        self.play(Create(segments), run_time=1.5)
        step1.set_color(WHITE)
        self.wait(1.8)
        
        # 2) CONSTRUCT LINES AD AND CB; SHOW E = AD ∩ CB
        step2 = add_step("Extend AD and CB to intersect at point E", YELLOW)
        
        # Draw extended dashed lines with arrows - proper extension to stay within canvas
        line_AD_extended = create_dashed_line_with_arrows(A, D, extension=3.5, color=WHITE, width=2)
        line_CB_extended = create_dashed_line_with_arrows(C, B, extension=2.5, color=WHITE, width=2)
        
        self.play(Create(line_AD_extended), Create(line_CB_extended), run_time=1.5)
        
        # Highlight the intersecting lines in orange
        self.play(
            line_AD_extended.animate.set_stroke(color=ORANGE, width=4),
            line_CB_extended.animate.set_stroke(color=ORANGE, width=4),
            run_time=1.2
        )
        self.wait(0.8)
        
        # Reset line colors
        self.play(
            line_AD_extended.animate.set_stroke(color=WHITE, width=2),
            line_CB_extended.animate.set_stroke(color=WHITE, width=2),
            run_time=0.8
        )
        
        # Calculate intersection E properly
        E = line_intersection(A, D, C, B)
        
        # Show intersection point E with label positioned a bit above
        E_dot = Dot(E, color=YELLOW, radius=0.08)
        E_label = Text("E", font_size=19, color=WHITE).next_to(E, UP, buff=0.2)  # Increased buff for better positioning
        self.play(Create(E_dot), Write(E_label), run_time=1.0)
        self.play(Flash(E_dot, color=YELLOW, line_length=0.3))
        step2.set_color(WHITE)
        self.wait(1.5)
        
        # 3) CONSTRUCT LINES DC AND BA; SHOW F = DC ∩ BA
        step3 = add_step("Extend DC and BA to intersect at point F", YELLOW)
        
        # Draw extended dashed lines with arrows - proper extension to stay within canvas
        line_DC_extended = create_dashed_line_with_arrows(D, C, extension=2.5, color=WHITE, width=2)
        line_BA_extended = create_dashed_line_with_arrows(B, A, extension=2.5, color=WHITE, width=2)
        
        self.play(Create(line_DC_extended), Create(line_BA_extended), run_time=1.5)
        
        # Highlight the intersecting lines in orange
        self.play(
            line_DC_extended.animate.set_stroke(color=ORANGE, width=4),
            line_BA_extended.animate.set_stroke(color=ORANGE, width=4),
            run_time=1.2
        )
        self.wait(0.8)
        
        # Reset line colors
        self.play(
            line_DC_extended.animate.set_stroke(color=WHITE, width=2),
            line_BA_extended.animate.set_stroke(color=WHITE, width=2),
            run_time=0.8
        )
        
        # Calculate intersection F properly
        F = line_intersection(D, C, B, A)
        
        # Show intersection point F with label positioned to the left
        F_dot = Dot(F, color=YELLOW, radius=0.08)
        F_label = Text("F", font_size=18, color=WHITE).next_to(F, LEFT, buff=0.18)  # Increased buff for better positioning
        self.play(Create(F_dot), Write(F_label), run_time=1.0)
        self.play(Flash(F_dot, color=YELLOW, line_length=0.3))
        step3.set_color(WHITE)
        self.wait(1.5)
        
        # Place line labels at the end of extended lines
        extension = 2.5  # Updated to match the actual line extension

        # ℓ1 (AD line): end point of line_AD_extended
        AD_direction = (D - A) / np.linalg.norm(D - A)
        AD_end = D + extension * AD_direction
        ℓ1_label = Text("ℓ₁", font_size=20, color=WHITE, weight=BOLD).next_to(AD_end, RIGHT, buff=0.8)

        # ℓ2 (CB line): end point of line_CB_extended  
        CB_direction = (B - C) / np.linalg.norm(B - C)
        CB_end = B + extension * CB_direction
        ℓ2_label = Text("ℓ₂", font_size=20, color=WHITE, weight=BOLD).next_to(CB_end, LEFT, buff=0.15)

        # ℓ3 (BA line): end point of line_BA_extended
        BA_direction = (A - B) / np.linalg.norm(A - B)
        BA_end = A + extension * BA_direction
        ℓ3_label = Text("ℓ₃", font_size=20, color=WHITE, weight=BOLD).next_to(BA_end, UP, buff=0.15)

        # ℓ4 (DC line): end point of line_DC_extended
        DC_direction = (C - D) / np.linalg.norm(C - D)
        DC_end = C + extension * DC_direction
        ℓ4_label = Text("ℓ₄", font_size=20, color=WHITE, weight=BOLD).next_to(DC_end, DOWN, buff=0.15)
        
        line_labels = VGroup(ℓ1_label, ℓ2_label, ℓ3_label, ℓ4_label)
        self.play(Write(line_labels), run_time=1.2)

        # Add statement under the diagram
        lines_text = Text("lines = ℓ₁, ℓ₂, ℓ₃ & ℓ₄", font_size=22, color=YELLOW)
        text_width = lines_text.get_width()
        lines_box = Rectangle(width=text_width + 0.2, height=0.4, color=YELLOW, fill_color=YELLOW, fill_opacity=0.0)
        lines_statement = VGroup(lines_box, lines_text)
        lines_statement.move_to(offset + P(0, -2.5))  # Position below the diagram
        self.play(Write(lines_statement), run_time=1.0)
        
        # Sequential highlighting - use the correctly named extended lines
        all_lines = VGroup(line_AD_extended, line_CB_extended,line_BA_extended, line_DC_extended)
        colors = [RED, YELLOW, "#87CEEB", "#FF69B4"]  # RED,YELLOW, LIGHT_BLUE, PINK
        label_indices = [0, 1, 2, 3]  # ℓ1, ℓ2, ℓ3, ℓ4 corresponding to AD, DC, CB, BA lines
        
        for i, (line, color) in enumerate(zip(all_lines, colors)):
            # Highlight both line and its corresponding label
            self.play(
                line.animate.set_stroke(color=color, width=4),
                line_labels[label_indices[i]].animate.set_color(color),
                run_time=1.0
            )
            self.play(
                line.animate.set_stroke(color=GRAY, width=2),
                line_labels[label_indices[i]].animate.set_color(WHITE),
                run_time=0.6
            )
        
        self.wait(1.2)
        
        # Fade away steps 1-4 before starting step 5
        self.play(FadeOut(current_steps), run_time=1.0)
        
        # Reset current_steps for new numbering starting from step 5
        current_steps = VGroup()

        # Add assumption statement before step 5 - broken into multiple lines
        assumption_line1 = Text("Assumption: (ℓ₂,ℓ₃,ℓ₄) = γ1 & (ℓ₁,ℓ₃,ℓ₄) = γ2", font_size=18, color=WHITE)
        assumption_line2 = Text("(ℓ₁,ℓ₂,ℓ₄) = γ3 & (ℓ₁,ℓ₂,ℓ₃) = γ4", font_size=18, color=WHITE)
        assumption_line3 = Text("which forms four circles", font_size=18, color=WHITE)
        
        assumption_statement = VGroup(assumption_line1, assumption_line2, assumption_line3).arrange(DOWN, buff=0.15)
        assumption_statement.next_to(steps_title, DOWN, buff=0.4).align_to(steps_title, LEFT)
        assumption_statement.shift(RIGHT * 0.2)  # Slight right shift to avoid edge

        self.play(Write(assumption_statement), run_time=2.0)
        self.wait(3.0)
        self.play(FadeOut(assumption_statement), run_time=1.0)

        # FIRST CIRCLE γ1 (now starts as step 1 in new position)
        step5 = add_step("Draw circle γ₁ using lines ℓ₂,ℓ₃ & ℓ₄", YELLOW)
        
        # Triangle vertices from lines (ℓ2,ℓ3,ℓ4) = (DC,CB,BA)
        # Intersections: DC∩CB=C, CB∩BA=B, BA∩DC=F
        γ1 = circumcircle(C, B, F, color=RED)
        self.play(Create(γ1), run_time=1.5)
        
        γ1_label = Text("γ₁", font_size=18, color=RED).move_to(C + P(0.4, 0.2))
        self.play(Write(γ1_label), run_time=1.0)
        step5.set_color(WHITE)
        self.wait(1.2)
        
        # STEP 2: γ2
        step6 = add_step("Draw circle γ₂ using lines ℓ₁,ℓ₃ & ℓ₄", YELLOW)

        # γ2 from (ℓ1,ℓ3,ℓ4) = (AD,BA,DC) → intersections: AD∩BA=A, BA∩DC=F, DC∩AD=D
        γ2 = circumcircle(A, F, D, color=GREEN)
        self.play(Create(γ2), run_time=1.5)
        γ2_label = Text("γ₂", font_size=18, color=GREEN).move_to(A + P(-0.4, 0.2))
        self.play(Write(γ2_label), run_time=1.0)
        step6.set_color(WHITE)
        self.wait(0.8)

        # STEP 3: γ3
        step7 = add_step("Draw circle γ₃ using lines ℓ₁,ℓ₂ & ℓ₄", YELLOW)

        # γ3 from (ℓ1,ℓ2,ℓ4) = (AD,CB,DC) → intersections: AD∩CB=E, CB∩DC=C, DC∩AD=D
        γ3 = circumcircle(E, C, D, color=BLUE)
        self.play(Create(γ3), run_time=1.5)
        γ3_label = Text("γ₃", font_size=18, color=BLUE).move_to(D + P(0.2, -2.5))
        self.play(Write(γ3_label), run_time=1.0)
        step7.set_color(WHITE)
        self.wait(0.8)

        # STEP 4: γ4
        step8 = add_step("Draw circle γ₄ using lines ℓ₁,ℓ₂ & ℓ₃", YELLOW)

        # γ4 from (ℓ1,ℓ2,ℓ3) = (AD,CB,BA) → intersections: AD∩CB=E, CB∩BA=B, BA∩AD=A
        γ4 = circumcircle(E, B, A, color=PURPLE)
        self.play(Create(γ4), run_time=1.5)
        γ4_label = Text("γ₄", font_size=18, color=PURPLE).move_to(E + P(-0.2, 1.4))
        self.play(Write(γ4_label), run_time=1.0)
        step8.set_color(WHITE)
        self.wait(0.8)
        
        # MIQUEL POINT (now step 5)
        step9 = add_step("Look for the Miquel point M", YELLOW)
        
        # Find M as intersection of γ1 and γ2 (excluding shared vertex F)
        center1, radius1 = circle_from_3pts(C, B, F)
        center2, radius2 = circle_from_3pts(A, F, D)
        intersections = circle_intersections(center1, radius1, center2, radius2)

        M = None
        if intersections:
            for pt in intersections:
                if np.linalg.norm(pt - F) > 0.3:  # Not the shared vertex F
                    M = pt
                    break
        
        if M is None:
            M = offset + P(0, 0)
        
        # Show M with emphasis
        M_dot = Dot(M, color="#FF6B9D", radius=0.1)
        M_label = place_label_near(M_dot, "M", color="#FF6B9D", buff=0.08)
        
        self.play(Create(M_dot), Write(M_label), run_time=1.2)
        self.play(M_dot.animate.scale(1.6), run_time=0.8)
        self.play(M_dot.animate.scale(1/1.6), run_time=0.8)
        
        step9.set_color(WHITE)

        # Fade away all steps, title and underline after step 5
        steps_and_title = VGroup(current_steps, steps_title, underline)
        self.play(FadeOut(steps_and_title), run_time=1.0)

        # Add final statement in place of steps
        statement_line1 = Text("Statement: All four circles (FBC), (FAD), (CED), (EAB)", font_size=16, color=WHITE)
        statement_line2 = Text("meet at a single point M; this common intersection M is", font_size=16, color=WHITE) 

        # Create line 3 with "Miquel point" highlighted
        line3_part1 = Text("the ", font_size=16, color=WHITE)
        line3_part1 = Text(" ", font_size=16, color=WHITE)

        miquel_text = Text("Miquel point", font_size=16, color=YELLOW)
        miquel_underline = Line(
            miquel_text.get_left() + DOWN*0.1,
            miquel_text.get_right() + DOWN*0.1,
            color=YELLOW, stroke_width=2
        )
        miquel_with_underline = VGroup(miquel_text, miquel_underline)
        line3_part2 = Text(" of the complete quadrilateral ABCD,", font_size=16, color=WHITE)
        statement_line3 = VGroup(line3_part1, miquel_with_underline, line3_part2).arrange(RIGHT, buff=0.05)

        final_statement = VGroup(statement_line1, statement_line2, statement_line3).arrange(DOWN, buff=0.15)
        final_statement.to_edge(LEFT, buff=1.0).shift(UP*3.0)
        self.play(Write(final_statement), run_time=2.0)

        # Highlight the four circles mentioned in statement in order γ1, γ2, γ3, γ4
        circle_labels = ["(FBC)", "(FAD)", "(CED)", "(EAB)"]
        all_circles = VGroup(γ1, γ2, γ3, γ4)  # In order γ1, γ2, γ3, γ4
        circle_colors = [RED, GREEN, BLUE, PURPLE]

        for i, (circle, color, label) in enumerate(zip(all_circles, circle_colors, circle_labels)):
            # Create temporary label for highlighting
            temp_label = Text(label, font_size=16, color=color).next_to(circle, UP, buff=0.3)
            self.play(
                circle.animate.set_stroke(color=WHITE, width=4),
                Write(temp_label),
                run_time=0.8
            )
            self.play(
                circle.animate.set_stroke(color=color, width=2),
                FadeOut(temp_label),
                run_time=0.6
            )

        self.wait(1.5)

          # Final emphasis on M
        self.play(M_dot.animate.scale(1.4), run_time=0.8)
        self.play(M_dot.animate.scale(1/1.4), run_time=0.8)
        self.wait(3.0)

        # Fade circles,M and statement
        circles_and_labels = VGroup(γ1, γ2, γ3, γ4, γ1_label, γ2_label, γ3_label, γ4_label, final_statement, M_dot, M_label)
        self.play(FadeOut(circles_and_labels), run_time=1.5)

        # Add proof title with underline
        proof_title = Text("Proof:", font_size=27, color=ORANGE)
        proof_title.to_edge(LEFT, buff=1.0).shift(UP*3.0)

        # Add underline stopping before colon
        proof_text_only = Text("Proof", font_size=27, color=ORANGE)
        proof_text_only.to_edge(LEFT, buff=1.0).shift(UP*3.0)

        proof_underline = Line(
            proof_text_only.get_left() + DOWN*0.25,
            proof_text_only.get_right() + DOWN*0.25,
            color=ORANGE, stroke_width=2
        )

        self.play(Write(proof_title), Create(proof_underline), run_time=1.0)

        # Add proof statement
        proof_statement = Text("Indicating △FBC where points E, A and D lie", font_size=18, color=WHITE)
        proof_statement2 = Text("on lines BC, FB and FC respectively", font_size=18, color=WHITE)
        proof_text = VGroup(proof_statement, proof_statement2).arrange(DOWN, buff=0.1)
        proof_text.next_to(proof_title, DOWN, buff=0.4).align_to(proof_title, LEFT)

        self.play(Write(proof_text), run_time=2.0)

        # Highlight triangle FBC with thick white lines
        triangle_FB = Line(F, B, color=WHITE, stroke_width=4)
        triangle_BC = Line(B, C, color=WHITE, stroke_width=4) 
        triangle_CF = Line(C, F, color=WHITE, stroke_width=4)

        triangle_FBC = VGroup(triangle_FB, triangle_BC, triangle_CF)
        self.play(Create(triangle_FBC), run_time=1.5)

        # Highlight the triangle by making it flash
        self.play(triangle_FBC.animate.set_stroke(color=YELLOW, width=6), run_time=0.8)
        self.play(triangle_FBC.animate.set_stroke(color=WHITE, width=4), run_time=0.8)

        # Highlight points E, A, D on their respective sides
        # Point E on side BC
        E_highlight = Dot(E, color=YELLOW, radius=0.12)
        self.play(Create(E_highlight), run_time=0.8)
        self.play(Flash(E_highlight, color=YELLOW, line_length=0.4))

        # Point A on side FB  
        A_highlight = Dot(A, color=YELLOW, radius=0.12)
        self.play(Create(A_highlight), run_time=0.8)
        self.play(Flash(A_highlight, color=YELLOW, line_length=0.4))

        # Point D on side FC (D is already a vertex, so highlight it)
        D_highlight = Dot(D, color=YELLOW, radius=0.12)
        self.play(Create(D_highlight), run_time=0.8)
        self.play(Flash(D_highlight, color=YELLOW, line_length=0.4))

        self.wait(3.0)

        # Safe way to fade B_highlight if it exists
        try:
            if 'B_highlight' in locals():
                self.play(FadeOut(B_highlight), run_time=0.5)
        except NameError:
            pass

        #Helper function for bottom-center captions
        def caption(text, duration=3.0):
            cap = Text(text, font_size=20, color=WHITE)
            cap.to_edge(DOWN, buff=0.5)
            self.play(Write(cap), run_time=0.5)
            self.wait(duration)
            self.play(FadeOut(cap), run_time=0.5)

        # 1. Focus triangle FBC
        triangle_FB = Line(F, B, color=WHITE, stroke_width=3, stroke_opacity=0.7)
        triangle_BC = Line(B, C, color=WHITE, stroke_width=3, stroke_opacity=0.7) 
        triangle_CF = Line(C, F, color=WHITE, stroke_width=3, stroke_opacity=0.7)
        triangle_FBC = VGroup(triangle_FB, triangle_BC, triangle_CF)

        # Add orange fill
        triangle_fill = Polygon(F, B, C, fill_color=ORANGE, fill_opacity=0.3, stroke_width=0)
        self.play(Create(triangle_fill), Create(triangle_FBC), run_time=1.5)

        caption("Apply Miquel Theorem to △FBC with points D ∈ FC, A ∈ FB, E ∈ BC.")

        # 2. Pulse the three side points
        D_pulse = Dot(D, color=YELLOW, radius=0.15)
        A_pulse = Dot(A, color=YELLOW, radius=0.15) 
        E_pulse = Dot(E, color=YELLOW, radius=0.15)

        self.play(Create(D_pulse), Create(A_pulse), Create(E_pulse), run_time=0.8)
        self.play(D_pulse.animate.scale(1.5), A_pulse.animate.scale(1.5), E_pulse.animate.scale(1.5), run_time=0.5)
        self.play(FadeOut(D_pulse), FadeOut(A_pulse), FadeOut(E_pulse), run_time=0.5)

        caption("Chosen points on the sides: D on FC, A on FB, E on BC.")

        # 3. First circle: γ₄ = (EAB)
        E_highlight = Dot(E, color=YELLOW, radius=0.10)
        A_highlight = Dot(A, color=YELLOW, radius=0.10)
        B_highlight = Dot(B, color=YELLOW, radius=0.10)

        caption("Draw γ₄ = (EAB).")

        self.play(Create(E_highlight), Create(A_highlight), Create(B_highlight), run_time=0.8)
        γ4_new = circumcircle(E, A, B, color=PURPLE)
        self.play(Create(γ4_new), run_time=1.5)
        γ4_label_new = Text("γ₄ (EAB)", font_size=16, color=PURPLE).move_to(E + P(-1.2, 0.7))
        self.play(Write(γ4_label_new), run_time=1.0)
        self.play(FadeOut(E_highlight), FadeOut(A_highlight), FadeOut(B_highlight), run_time=0.5)



        # 4. Second circle: γ₂ = (FAD) & define M
        F_highlight = Dot(F, color=YELLOW, radius=0.10)
        A_highlight2 = Dot(A, color=YELLOW, radius=0.10)
        D_highlight = Dot(D, color=YELLOW, radius=0.10)

        self.play(Create(F_highlight), Create(A_highlight2), Create(D_highlight), run_time=0.8)
        γ2_new = circumcircle(F, A, D, color=GREEN)
        self.play(Create(γ2_new), run_time=1.5)
        γ2_label_new = Text("γ₂ (FAD)", font_size=16, color=GREEN, weight=BOLD).move_to(F + P(-0.3, -1.4))
        self.play(Write(γ2_label_new), run_time=1.0)
        self.play(FadeOut(F_highlight), FadeOut(A_highlight2), FadeOut(D_highlight), run_time=0.5)

        # Find M as intersection of γ₄ and γ₂ (excluding A)
        center1, radius1 = circle_from_3pts(E, A, B)
        center2, radius2 = circle_from_3pts(F, A, D)
        intersections = circle_intersections(center1, radius1, center2, radius2)

        M_new = None
        if intersections:
            for pt in intersections:
                if np.linalg.norm(pt - A) > 0.15:  # Not the shared vertex A
                    M_new = pt
                    break

        if M_new is None:
            M_new = offset + P(0.5, 0.5)  # fallback position

        # Place M in magenta with pulse
        M_dot_new = Dot(M_new, color="#FF00FF", radius=0.12)
        M_label_new = Text("M", font_size=18, color="#FF00FF").next_to(M_new, UP, buff=0.15)

        self.play(Create(M_dot_new), Write(M_label_new), run_time=1.2)
        self.play(M_dot_new.animate.scale(1.4), run_time=0.6)
        self.play(M_dot_new.animate.scale(1/1.4), run_time=0.6)

        caption("γ₄ and γ₂ meet again at M (the intersection other than A).")

        # 5. Third circle: γ₃ = (CED) passes through M
        C_highlight = Dot(C, color=YELLOW, radius=0.10)
        E_highlight2 = Dot(E, color=YELLOW, radius=0.10)
        D_highlight2 = Dot(D, color=YELLOW, radius=0.10)

        self.play(Create(C_highlight), Create(E_highlight2), Create(D_highlight2), run_time=0.8)
        γ3_new = circumcircle(C, E, D, color=BLUE)
        self.play(Create(γ3_new), run_time=1.5)
        γ3_label_new = Text("γ₃ (CED)", font_size=16, color=BLUE).move_to(D + P(-0.8, -2.5))
        self.play(Write(γ3_label_new), run_time=1.0)
        self.play(FadeOut(C_highlight), FadeOut(E_highlight2), FadeOut(D_highlight2), run_time=0.5)

        # Pulse M to show it's on γ₃
        self.play(M_dot_new.animate.scale(1.3), run_time=0.5)
        self.play(M_dot_new.animate.scale(1/1.3), run_time=0.5)

        caption("By Miquel theorem on △FBC, the three circles\nγ₄(EAB), γ₂(FAD), γ₃(CED) concur at M.")

        # 6. Concurrency emphasis - sequential indication
        self.play(γ4_new.animate.set_stroke(color=WHITE, width=4), run_time=0.8)
        self.play(γ4_new.animate.set_stroke(color=PURPLE, width=2), run_time=0.6)
        self.play(M_dot_new.animate.scale(1.2), run_time=0.3)
        self.play(M_dot_new.animate.scale(1/1.2), run_time=0.3)

        self.play(γ2_new.animate.set_stroke(color=WHITE, width=4), run_time=0.8)
        self.play(γ2_new.animate.set_stroke(color=GREEN, width=2), run_time=0.6)
        self.play(M_dot_new.animate.scale(1.2), run_time=0.3)
        self.play(M_dot_new.animate.scale(1/1.2), run_time=0.3)

        self.play(γ3_new.animate.set_stroke(color=WHITE, width=4), run_time=0.8)
        self.play(γ3_new.animate.set_stroke(color=BLUE, width=2), run_time=0.6)
        self.play(M_dot_new.animate.scale(1.2), run_time=0.3)
        self.play(M_dot_new.animate.scale(1/1.2), run_time=0.3)

        caption("Hence γ₄, γ₂, γ₃ are concurrent at M.")

        #7. Optional cleanup - fade circles but keep M
        circles_to_fade = VGroup(γ4_new, γ2_new, γ3_new, γ4_label_new, γ2_label_new, γ3_label_new, triangle_fill, triangle_FBC, M_dot_new, M_label_new)
        self.play(FadeOut(circles_to_fade), run_time=1.5)

        caption("We will use M again with another triangle next.")

        self.wait(3.0)

        # 8. Erase current text and replace with new question
        self.play(FadeOut(proof_text), run_time=1)

        question_text = Text("Now how to prove that γ₁ also passes through M?", 
                    font_size=18, color=WHITE).to_edge(LEFT, buff=0.5).shift(UP*2.5)

        hint_text = Text("HINT -> Which △ should be chosen for applying\nthe Miquel Point Theorem?", 
                font_size=16, color=YELLOW).next_to(question_text, DOWN, buff=1.2).align_to(question_text, LEFT)

        self.play(Write(question_text), run_time=1.5)
        self.wait(1)
        self.play(Write(hint_text), run_time=1.5)
        self.wait(2)

        # Add THINK! text with space
        think_text = Text("THINK!", font_size=32, color=ORANGE, weight=BOLD)
        think_text.next_to(hint_text, DOWN, buff=1.0).align_to(hint_text, LEFT)
        self.play(Write(think_text), run_time=1.0)
        self.wait(2)


        # Highlight triangle EDC with thick purple lines
        triangle_ED = Line(E, D, color=PURPLE, stroke_width=4)
        triangle_DC = Line(D, C, color=PURPLE, stroke_width=4) 
        triangle_CE = Line(C, E, color=PURPLE, stroke_width=4)

        triangle_EDC = VGroup(triangle_ED, triangle_DC, triangle_CE)
        self.play(Create(triangle_EDC), run_time=1.5)

        # Add very light purple fill for triangle EDC
        triangle_EDC_fill = Polygon(E, D, C, fill_color=PURPLE, fill_opacity=0.7, stroke_width=0)
        self.play(Create(triangle_EDC_fill), run_time=1.0)

        # Highlight the triangle by making it flash
        self.play(triangle_EDC.animate.set_stroke(color=YELLOW, width=6), run_time=0.8)
        self.play(triangle_EDC.animate.set_stroke(color=PURPLE, width=4), run_time=0.8)

        # Highlight points E, D, C forming the triangle
        E_triangle_highlight = Dot(E, color=YELLOW, radius=0.12)
        D_triangle_highlight = Dot(D, color=YELLOW, radius=0.12)
        C_triangle_highlight = Dot(C, color=YELLOW, radius=0.12)
        
        self.play(Create(E_triangle_highlight), Create(D_triangle_highlight), Create(C_triangle_highlight), run_time=0.8)
        self.play(Flash(E_triangle_highlight, color=YELLOW, line_length=0.4))
        self.play(Flash(D_triangle_highlight, color=YELLOW, line_length=0.4))
        self.play(Flash(C_triangle_highlight, color=YELLOW, line_length=0.4))
        self.wait(1)
        
        self.play(FadeOut(VGroup(E_triangle_highlight, D_triangle_highlight, C_triangle_highlight)), run_time=0.5)

        caption("Triangle EDC with points A ∈ ED, F ∈ DC, B ∈ CE")

        # Show points on the sides of triangle EDC
        # Point F on side ED (extended line)
        F_on_ED = Dot(F, color=YELLOW, radius=0.12)
        self.play(Create(F_on_ED), run_time=0.8)
        self.play(Flash(F_on_ED, color=YELLOW, line_length=0.4))
        caption("Point F lies on line DC")
        
        # Point A on side DC (extended line) 
        A_on_DC = Dot(A, color=YELLOW, radius=0.12)
        self.play(Create(A_on_DC), run_time=0.8)
        self.play(Flash(A_on_DC, color=YELLOW, line_length=0.4))
        caption("Point A lies on line ED")
        
        # Point B on side EC (extended line)
        B_on_EC = Dot(B, color=YELLOW, radius=0.12)
        self.play(Create(B_on_EC), run_time=0.8)
        self.play(Flash(B_on_EC, color=YELLOW, line_length=0.4))
        caption("Point B lies on line CE")
        
        self.play(FadeOut(VGroup(F_on_ED, A_on_DC, B_on_EC)), run_time=0.5)

        # Apply Miquel theorem to triangle EDC
        # The three circumcircles are:
        # 1. γ₂ = (FAD) - through F (on ED), A (on DC), and vertex D
        # 2. γ₄ = (EAB) - through A (on DC), B (on EC), and vertex E  
        # 3. γ₁ = (FCB) - through F (on ED), B (on EC), and vertex C

        caption("Applying Miquel theorem: three circles γ₂(FAD), γ₄(EAB), γ₁(FCB).")

        # Show γ₂ = (FAD) 
        F_highlight = Dot(F, color=YELLOW, radius=0.10)
        A_highlight = Dot(A, color=YELLOW, radius=0.10)
        D_highlight = Dot(D, color=YELLOW, radius=0.10)

        self.play(Create(F_highlight), Create(A_highlight), Create(D_highlight), run_time=0.8)
        γ2_EDC = circumcircle(F, A, D, color=GREEN)
        self.play(Create(γ2_EDC), run_time=1.5)
        γ2_EDC_label = Text("γ₂ (FAD)", font_size=16, color=GREEN).move_to(F + P(-0.3, -1.5))
        self.play(Write(γ2_EDC_label), run_time=1.0)
        self.play(FadeOut(VGroup(F_highlight, A_highlight, D_highlight)), run_time=0.5)

        # Show γ₄ = (EAB)
        E_highlight = Dot(E, color=YELLOW, radius=0.10)
        A_highlight2 = Dot(A, color=YELLOW, radius=0.10)
        B_highlight = Dot(B, color=YELLOW, radius=0.10)

        self.play(Create(E_highlight), Create(A_highlight2), Create(B_highlight), run_time=0.8)
        γ4_EDC = circumcircle(E, A, B, color=PURPLE)
        self.play(Create(γ4_EDC), run_time=1.5)
        γ4_EDC_label = Text("γ₄ (EAB)", font_size=16, color=PURPLE).move_to(E + P(-1.2, 0.7))
        self.play(Write(γ4_EDC_label), run_time=1.0)
        self.play(FadeOut(VGroup(E_highlight, A_highlight2, B_highlight)), run_time=0.5)

        # Find intersection M of γ₂ and γ₄ (other than A)
        center1, radius1 = circle_from_3pts(F, A, D)
        center2, radius2 = circle_from_3pts(E, A, B)
        intersections = circle_intersections(center1, radius1, center2, radius2)

        M_EDC = None
        if intersections:
            for pt in intersections:
                if np.linalg.norm(pt - A) > 0.15:  # Not the shared vertex A
                    M_EDC = pt
                    break

        if M_EDC is None:
            M_EDC = M_new  # Use the previously found M point

        # Show M as intersection of γ₂ and γ₄
        M_dot_EDC = Dot(M_EDC, color="#FF00FF", radius=0.12)
        M_label_EDC = Text("M", font_size=18, color="#FF00FF").next_to(M_EDC, UP, buff=0.15)
        
        self.play(Create(M_dot_EDC), Write(M_label_EDC), run_time=1.2)
        self.play(M_dot_EDC.animate.scale(1.4), run_time=0.6)
        self.play(M_dot_EDC.animate.scale(1/1.4), run_time=0.6)

        caption("γ₂ and γ₄ intersect at points M and A.")

        # Highlight points M and A in white
        M_white_highlight = Dot(M_EDC, color=WHITE, radius=0.15)
        A_white_highlight = Dot(A, color=WHITE, radius=0.15)

        self.play(Create(M_white_highlight), Create(A_white_highlight), run_time=0.8)
        self.play(Flash(M_white_highlight, color=WHITE, line_length=0.4))
        self.play(Flash(A_white_highlight, color=WHITE, line_length=0.4))
        self.wait(1)
        self.play(FadeOut(VGroup(M_white_highlight, A_white_highlight)), run_time=0.5)

        # Show γ₁ = (FCB) - this should pass through M by Miquel theorem
        F_highlight2 = Dot(F, color=YELLOW, radius=0.10)
        C_highlight = Dot(C, color=YELLOW, radius=0.10)
        B_highlight2 = Dot(B, color=YELLOW, radius=0.10)

        self.play(Create(F_highlight2), Create(C_highlight), Create(B_highlight2), run_time=0.8)
        γ1_EDC = circumcircle(F, C, B, color=RED)
        self.play(Create(γ1_EDC), run_time=1.5)
        γ1_EDC_label = Text("γ₁ (FCB)", font_size=16, color=RED).move_to(C + P(0.6, 0.2))
        self.play(Write(γ1_EDC_label), run_time=1.0)
        self.play(FadeOut(VGroup(F_highlight2, C_highlight, B_highlight2)), run_time=0.5)

        # Pulse M to show it's on γ₁
        self.play(M_dot_EDC.animate.scale(1.3), run_time=0.5)
        self.play(M_dot_EDC.animate.scale(1/1.3), run_time=0.5)

        caption("By Miquel theorem on △EDC: γ₁(FCB) must also pass through M!")

        # Verification emphasis - show that γ₁ passes through M but not through A
        # Highlight that γ₁ intersects line l₃ at F and B
        self.play(γ1_EDC.animate.set_stroke(color=WHITE, width=4), run_time=0.8)
        self.play(γ1_EDC.animate.set_stroke(color=RED, width=2), run_time=0.8)
        
        caption("γ₁ intersects line ℓ₃ at F & B, not at A, so it must pass through M")

        # Clean up triangle EDC visualization but keep the circles
        self.play(FadeOut(VGroup(triangle_EDC, triangle_EDC_fill)), run_time=1.0)

        # 9. Fade away gamma 1 EDC circle
        self.play(FadeOut(γ1_EDC, γ1_EDC_label), run_time=1)
        self.wait(1)

        # 10. Fade away both texts and replace with instruction
        self.play(FadeOut(VGroup(question_text, hint_text,think_text)), run_time=1)

        # 11. Show that γ1 must pass through M
        # Create γ1 again to show it passes through M
        γ1_miquel = Circle().from_three_points(F, C, B).set_color(RED).set_stroke(width=3)
        self.play(Create(γ1_miquel), run_time=1.5)

        γ1_EDC_label = Text("γ₁ (FCB)", font_size=16, color=RED).move_to(C + P(0.6, 0.2))
        self.play(Write(γ1_EDC_label), run_time=1.0)



        # 12. Add yellow box with conclusion (zero opacity background, yellow text)
        conclusion_box = Rectangle(width=4.5, height=2.2).set_fill(YELLOW, opacity=0).set_stroke(YELLOW, width=2).to_edge(LEFT, buff=0.2).shift(UP*0.5)

        conclusion_text = Text("Therefore, γ₁, γ₂, γ₃, γ₄ concur at M.", 
               font_size=20, color=YELLOW).move_to(conclusion_box.get_center())

        self.play(Create(conclusion_box), Write(conclusion_text), run_time=2)
        self.wait(2)

        # Optional: Highlight point M to emphasize concurrency
        self.play(M_dot_new.animate.scale(1.5).set_color(YELLOW), run_time=0.5)
        self.play(M_dot_new.animate.scale(1/1.5).set_color("#FF00FF"), run_time=0.5)

        self.wait(2)





        # ADD THE CURIOUS QUESTION HERE:
        # Fade away everything and show CURIOUS QUESTION?
        
        self.play(FadeOut(*self.mobjects), run_time=2.0)

        # Show "CURIOUS QUESTION?" in yellow in the middle of canvas
        curious_question = Text("CURIOUS QUESTION?", font_size=48, color=YELLOW, weight=BOLD)
        curious_question.move_to(ORIGIN)
        self.play(FadeOut(curious_question), run_time=1.5)
        self.wait(1.0)

        