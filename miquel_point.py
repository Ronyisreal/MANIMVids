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

class CompleteQuadrilateralMiquel(Scene):
    def construct(self):
        # Set up camera - wider frame to accommodate circle going out
        self.camera.frame_width = 14
        self.camera.frame_height = 7.875
        
        # PREREQUISITE SECTION
        # Show "Prerequisite 1"
        prereq_title = Text("Prerequisite 1", font_size=48, color=WHITE)
        prereq_title.move_to(ORIGIN)
        self.play(Write(prereq_title))
        self.wait(1.5)
        self.play(FadeOut(prereq_title))
        self.wait(0.5)
        
        # Show question about cyclic quadrilateral
        question_text = Text("Do you know a property of a cyclic quadrilateral?", 
                           font_size=32, color=WHITE)
        question_text.to_edge(LEFT, buff=0.8).shift(UP*2.2)
        self.play(Write(question_text))
        self.wait(1)
        
        # Create cyclic quadrilateral on the right side
        radius = 2.0
        margin = 0.22  # smaller margin => closer to the text
        safe_x = question_text.get_right()[0] + margin + radius
        quad_center = np.array([safe_x + 0.02, 0, 0])
        
        # Define vertices of cyclic quadrilateral (switching B and D as requested)
        A_quad = quad_center + radius * np.array([np.cos(0.2 * PI), np.sin(0.2 * PI), 0]) 
        B_quad = quad_center + radius * np.array([np.cos(1.7 * PI), np.sin(1.7 * PI), 0])  
        C_quad = quad_center + radius * np.array([np.cos(1.1 * PI), np.sin(1.1 * PI), 0])
        D_quad = quad_center + radius * np.array([np.cos(0.6 * PI), np.sin(0.6 * PI), 0]) 

        # Create the circle
        circle_quad = Circle(radius=radius, color=BLUE, stroke_width=2).move_to(quad_center)
        self.play(Create(circle_quad))
        
        # Create the quadrilateral
        quadrilateral = Polygon(A_quad, D_quad, C_quad, B_quad, 
                               color=WHITE, stroke_width=3, fill_opacity=0.1, fill_color=BLUE)
        self.play(Create(quadrilateral))
        
        # Add vertices and labels
        quad_dots = VGroup(
            Dot(A_quad, color=WHITE, radius=0.06),
            Dot(D_quad, color=WHITE, radius=0.06),
            Dot(C_quad, color=WHITE, radius=0.06),
            Dot(B_quad, color=WHITE, radius=0.06)
        )
        quad_labels = VGroup(
            Text("A", font_size=24, color=WHITE).next_to(A_quad, RIGHT, buff=0.15),
            Text("B", font_size=24, color=WHITE).next_to(D_quad, UP, buff=0.15),
            Text("C", font_size=24, color=WHITE).next_to(C_quad, LEFT, buff=0.15),
            Text("D", font_size=24, color=WHITE).next_to(B_quad, DOWN, buff=0.15)
        )
        
        self.play(Create(quad_dots), Write(quad_labels))
        self.wait(1)
        
        # Animate the property: opposite angles are supplementary
        # --- A: draw θ at A (one time) ---
        angle_A_arc = create_angle_arc(A_quad, B_quad, D_quad, radius=0.42, color=YELLOW)
        v1 = B_quad - A_quad; v2 = D_quad - A_quad
        mid_dir = (v1/np.linalg.norm(v1) + v2/np.linalg.norm(v2)); mid_dir /= np.linalg.norm(mid_dir)
        angle_A_label = Text("θ", font_size=28, color=YELLOW).move_to(A_quad + mid_dir*(0.42 + 0.18))
        self.play(Create(angle_A_arc), Write(angle_A_label)); self.wait(0.4)

        # Left-column: A = θ (sits above C-line)
        angle_A_text = Text("A = θ", font_size=30, color=YELLOW)
        angle_A_text.to_edge(LEFT, buff=0.8).shift(DOWN*1.5)
        self.play(Write(angle_A_text)); self.wait(0.4)

        # --- B: prepare C arc/label (do NOT show yet) ---
        v1c = D_quad - C_quad; v2c = B_quad - C_quad
        mid_dir_C = (v1c/np.linalg.norm(v1c) + v2c/np.linalg.norm(v2c)); mid_dir_C /= np.linalg.norm(mid_dir_C)
        angle_C_arc = create_angle_arc(C_quad, D_quad, B_quad, radius=0.45, color=ORANGE).set_z_index(5)
        angle_C_label = Text("180° - θ", font_size=28, color=ORANGE).move_to(
        C_quad + mid_dir_C*(0.45 + 0.30)   # inside the quad, outside the arc
    ).shift(RIGHT*0.45).set_z_index(6)     # nudge right so it never overlaps the arc

        # --- C: reveal C = 180° − θ AND show C arc + label exactly now ---
        angle_C_calc1 = Text("C = ?", font_size=30, color=ORANGE).to_edge(LEFT, buff=0.8).shift(DOWN*2.2)
        self.play(Write(angle_C_calc1)); self.wait(0.4)

        angle_C_calc2 = Text("C = 180° - θ", font_size=30, color=ORANGE).to_edge(LEFT, buff=0.8).shift(DOWN*2.2)
        self.play(
        Transform(angle_C_calc1, angle_C_calc2),
        Create(angle_C_arc),
        FadeIn(angle_C_label),
        run_time=1.6
    )
        self.wait(0.4)

        # --- D: sum line (no angle symbols) ---
        sum_text = Text("A + C = θ + (180° - θ) = 180°", font_size=28, color=GREEN)
        sum_text.to_edge(LEFT, buff=0.8).shift(DOWN*3.0)
        self.play(Write(sum_text)); self.wait(0.8)

        # Extra conclusion line (third image caption)
        conclusion_line = Text(
        "Opposite angles in a cyclic quadrilateral are always supplementary.",
        font_size=24, color=WHITE
    )
        conclusion_line.to_edge(LEFT, buff=0.8).shift(DOWN*3.8)
        self.play(Write(conclusion_line)); self.wait(0.8)

        # --- E: stronger green emphasis on both arcs and the sum ---
        self.play(
        Indicate(angle_A_arc, color=WHITE, scale_factor=1.18),
        Indicate(angle_C_arc, color=WHITE, scale_factor=1.18),
        Indicate(sum_text,   color=WHITE, scale_factor=1.06),
        run_time=3.0
    )
        # brief stroke "pop" + vertex flashes
        self.play(
        angle_A_arc.animate.set_stroke(color=WHITE, width=6),
        angle_C_arc.animate.set_stroke(color=WHITE, width=6),
        Flash(A_quad, color=WHITE, line_length=0.25),
        Flash(C_quad, color=WHITE, line_length=0.25),
        run_time=0.6
    )
        self.play(
        angle_A_arc.animate.set_stroke(color=YELLOW, width=3.5),
        angle_C_arc.animate.set_stroke(color=ORANGE, width=3.5),
        run_time=0.6
    )

        # --- F: fade EVERYTHING from this frame (including A-line) ---
        all_quad_elements = VGroup(
        circle_quad, quadrilateral, quad_dots, quad_labels,
        angle_A_arc, angle_A_label,
        angle_C_arc, angle_C_label,
        angle_A_text,
        angle_C_calc1,            # (this object now shows "C = 180° - θ")
        sum_text, question_text, conclusion_line
    )
        self.play(FadeOut(all_quad_elements)); self.wait(0.5)
        
        # --- Transition text (unchanged) ---
        transition_text = Text(
            "We will use this property of a cyclic quadrilateral\nin our next prerequisite which is\nthe Proof of the Miquel Theorem.",
            font_size=32, color=WHITE, line_spacing=1.2
        ).move_to(ORIGIN)
        
        # NEW: supportive yellow line beneath it
        trust_line = Text(
        "Trust me! We will need this to understand the concept of the Miquel Point in a Cyclic Quadrilateral",
        font_size=25, color=YELLOW
    ).next_to(transition_text, DOWN, buff=0.5)
        
        self.play(Succession(
        Write(transition_text, run_time=1.6),
        Wait(2.0),                      # 2-second pause
        Write(trust_line, run_time=1.2)
    ))
        self.wait(2.5)
        self.play(FadeOut(VGroup(transition_text, trust_line)), run_time=0.8)

        # PREREQUISITE SECTION
        # Show "Prerequisite 2"
        prereq_title = Text("Prerequisite 2", font_size=48, color=WHITE)
        prereq_title.move_to(ORIGIN)
        self.play(Write(prereq_title))
        self.wait(1.5)
        self.play(FadeOut(prereq_title))
        self.wait(0.5)

        # INTRODUCTION TEXT (ORIGINAL CONTENT STARTS HERE)
        intro_text = VGroup(
            Text("In order to understand the Miquel Point", font_size=36, color=WHITE),
            Text("of a complete Quadrilateral,", font_size=36, color=WHITE),
            Text("we need to understand the", font_size=36, color=WHITE),
            Text("Miquel Theorem and its Proof.", font_size=36, color=YELLOW)
        ).arrange(DOWN, buff=0.3)
        intro_text.move_to(ORIGIN)
        
        self.play(Write(intro_text))
        self.wait(3)
        self.play(FadeOut(intro_text))
        self.wait(1)

        # Main title
        title = Text("Miquel Theorem: Step-by-Step Construction", font_size=40, color=WHITE)
        title.to_edge(UP, buff=0.3)
        self.play(Write(title))
        self.wait(1)
        
        # Position geometry on the right
        geometry_center = np.array([3.5, 0, 0])
        
        # Define coordinates
        A = geometry_center + P(-1.5, 1.2)   # top-left
        C = geometry_center + P(2.0, -1.0)   # bottom-right  
        B = geometry_center + P(-1.8, -1.0)  # bottom-left
        
        # STEP 1: Draw triangle ABC
        step1_text = Text("Step 1: Start with triangle ABC", font_size=32, color=YELLOW)
        step1_text.to_edge(LEFT, buff=0.5).shift(UP * 2.5)
        self.play(Write(step1_text))
        
        triangle = Polygon(A, B, C, color=BLUE, stroke_width=3, fill_opacity=0.15, fill_color=BLUE)
        self.play(Create(triangle))
        
        vertex_dots = VGroup(
            Dot(A, color=BLUE, radius=0.06),
            Dot(B, color=BLUE, radius=0.06),
            Dot(C, color=BLUE, radius=0.06)
        )
        vertex_labels = VGroup(
            Text("A", font_size=24, color=BLUE).next_to(A, UL, buff=0.1),
            Text("B", font_size=24, color=BLUE).next_to(B, DR, buff=0.1),
            Text("C", font_size=24, color=BLUE).next_to(C, DL, buff=0.1)
        )
        
        self.play(Create(vertex_dots))
        self.play(Write(vertex_labels))
        self.wait(1.5)
        
        # STEP 2: Add points on sides
        step2_text = Text("Step 2: Choose points P ∈ BC, Q ∈ AC, R ∈ AB", font_size=28, color=YELLOW)
        step2_text.to_edge(LEFT, buff=0.5).shift(UP * 1.8)
        self.play(Write(step2_text))
        
        # P moved closer to center (from 0.3 to 0.45)
        P_point = on_segment(B, C, 0.45)      # closer to center
        Q_point = on_segment(C, A, 0.3)       # closer to C  
        R_point = on_segment(A, B, 0.25)      # closer to A
        
        side_dots = VGroup(
            Dot(P_point, color=YELLOW, radius=0.06),
            Dot(Q_point, color=YELLOW, radius=0.06),
            Dot(R_point, color=YELLOW, radius=0.06)
        )
        side_labels = VGroup(
            Text("P", font_size=24, color=YELLOW).next_to(P_point, DOWN, buff=0.1),
            Text("Q", font_size=24, color=YELLOW).next_to(Q_point, LEFT, buff=0.1),
            Text("R", font_size=24, color=YELLOW).next_to(R_point, UP, buff=0.1)
        )
        
        # Animate each point individually
        self.play(Create(side_dots[0]), Write(side_labels[0]))  # P
        self.wait(0.5)
        self.play(Create(side_dots[1]), Write(side_labels[1]))  # Q
        self.wait(0.5)
        self.play(Create(side_dots[2]), Write(side_labels[2]))  # R
        self.wait(1.5)
        
        # STEP 3: First circle (AQR)
        step3_text = Text("Step 3: Draw circumcircle (AQR)", font_size=28, color=GREEN)
        step3_text.to_edge(LEFT, buff=0.5).shift(UP * 1.1)
        self.play(Write(step3_text))
        
        circle1 = Circle.from_three_points(A, Q_point, R_point, color=RED, stroke_width=3, stroke_opacity=0.8)
        
        # Position (AQR) label closer to the circle
        center1, radius1 = circle_from_3pts(A, Q_point, R_point)
        # Place label just outside the circle on the left side
        label_pos1 = center1 + P(-radius1 * 0.5, radius1 * 0.5)
        circle1_label = Text("(AQR)", font_size=16, color=RED).move_to(label_pos1)
        
        # Highlight the three points that define this circle
        highlight1 = VGroup(
            vertex_dots[0].copy().set_color(RED).scale(1.5),  # A
            side_dots[1].copy().set_color(RED).scale(1.5),    # Q
            side_dots[2].copy().set_color(RED).scale(1.5)     # R
        )
        self.play(Create(highlight1))
        self.wait(0.5)
        self.play(Create(circle1))
        self.play(Write(circle1_label))
        self.play(FadeOut(highlight1))
        self.wait(1)
        
        # STEP 4: Second circle (BRP) - will be larger to go out of frame
        step4_text = Text("Step 4: Draw circumcircle (BRP)", font_size=28, color=GREEN)
        step4_text.to_edge(LEFT, buff=0.5).shift(UP * 0.4)
        self.play(Write(step4_text))
        
        # BPR circle in RED color
        circle2 = Circle.from_three_points(B, P_point, R_point, color=RED, stroke_width=3, stroke_opacity=0.8)
        
        # Position (BRP) label in red, shifted more to the left
        center2, radius2 = circle_from_3pts(B, P_point, R_point)
        # Place label more to the left to avoid crowding
        label_pos2 = center2 + P(radius2 * 0.1, radius2 * 0.5)
        circle2_label = Text("(BRP)", font_size=16, color=RED).move_to(label_pos2)
        
        # Highlight the three points
        highlight2 = VGroup(
            vertex_dots[1].copy().set_color(RED).scale(1.5),  # B
            side_dots[0].copy().set_color(RED).scale(1.5),    # P
            side_dots[2].copy().set_color(RED).scale(1.5)     # R
        )
        self.play(Create(highlight2))
        self.wait(0.5)
        self.play(Create(circle2))
        self.play(Write(circle2_label))
        self.play(FadeOut(highlight2))
        self.wait(1)
        
        # STEP 5: Find intersection point M - adjusted position
        step5_text = Text("Step 5: Circles (AQR) and (BRP) intersect at M", font_size=26, color=RED)
        step5_text.to_edge(LEFT, buff=0.5).shift(DOWN * 0.3)
        self.play(Write(step5_text))
        
        # Calculate the true Miquel point using proper algorithm
        center1, radius1 = circle_from_3pts(A, Q_point, R_point)
        center2, radius2 = circle_from_3pts(B, P_point, R_point)
        
        intersections = circle_intersections(center1, radius1, center2, radius2)
        
        # Choose the correct intersection point (not R)
        M = None
        if len(intersections) > 0:
            for pt in intersections:
                # Choose the point that is not R (R is already on both circles)
                if np.linalg.norm(pt - R_point) > 0.1:
                    M = pt
                    break
        
        if M is not None:
            # Pulse the intersection area
            intersection_indicator = Circle(radius=0.2, color=WHITE).move_to(M)
            self.play(Create(intersection_indicator))
            self.play(intersection_indicator.animate.scale(0.1))
            
            M_dot = Dot(M, color=WHITE, radius=0.08)
            M_label = Text("M", font_size=24, color=WHITE).next_to(M, RIGHT, buff=0.15)
            
            self.play(ReplacementTransform(intersection_indicator, M_dot))
            self.play(Write(M_label))
            self.wait(1.5)
        
        # STEP 6: Third circle (CPQ) - must pass through M
        step6_text = Text("Step 6: Does circle (CPQ) also pass through M?", font_size=26, color=PURPLE)
        step6_text.to_edge(LEFT, buff=0.5).shift(DOWN * 1.0)
        self.play(Write(step6_text))
        
        # For the theorem to work, we should use the actual circumcircle through C, P, Q
        # which mathematically MUST pass through M (that's the theorem!)
        # But for visualization, we'll create it properly
        circle3 = Circle.from_three_points(C, P_point, Q_point, color=RED, stroke_width=3, stroke_opacity=0.8)
        
        # Position (CPQ) label in red, closer to the circle
        center3, radius3 = circle_from_3pts(C, P_point, Q_point)
        # Place label just below the circle
        label_pos3 = center3 + P(0, radius3 * 0.6)
        circle3_label = Text("(CPQ)", font_size=16, color=RED).move_to(label_pos3)
        
        # Highlight the three points
        highlight3 = VGroup(
            vertex_dots[2].copy().set_color(RED).scale(1.5),  # C
            side_dots[0].copy().set_color(RED).scale(1.5),    # P
            side_dots[1].copy().set_color(RED).scale(1.5)     # Q
        )
        self.play(Create(highlight3))
        self.wait(0.5)
        self.play(Create(circle3))
        self.play(Write(circle3_label))
        self.play(FadeOut(highlight3))
        
        # Dramatic reveal that M lies on the third circle
        if M is not None:
            self.play(Indicate(M_dot, scale_factor=2, color=YELLOW))
        
        success_text = Text("YES! All three circles pass through M", font_size=24, color=YELLOW)
        success_text.to_edge(LEFT, buff=0.5).shift(DOWN * 1.7)
        self.play(Write(success_text))
        self.wait(2)
        
        # STEP 7: Clear explanatory text and show proof
        self.play(FadeOut(VGroup(step1_text, step2_text, step3_text, step4_text, step5_text, step6_text, success_text)))
        
        proof_title = Text("Proof using cyclic quadrilateral properties:", font_size=28, color=ORANGE)
        proof_title.to_edge(LEFT, buff=0.5).shift(UP * 2.5)
        self.play(Write(proof_title))
        
        # Proof steps with visual highlights and angle displays
        proof_steps = [
            "Since A,R,M,Q are concyclic: ∠RMQ = 180° - ∠RAQ",
            "                               ∠RMQ = 180° - A",
            "Since C,P,M,Q are concyclic: ∠QMP = 180° - ∠QCP",
            "                               ∠QMP = 180° - C", 
            "Therefore: ∠RMP = 360° - (∠RMQ + ∠QMP)",
            "            ∠RMP = 360° - (180° - A + 180° - C)",
            "            ∠RMP = A + C = 180° - B",
            "Since ∠RBP = B, we have ∠RMP + ∠RBP = 180°",
            "Hence R,B,P,M are concyclic, so M ∈ (BPR)✓"
        ]
        
        current_y = 1.8
        angle_arcs = []  # Store angle arcs to remove them later
        proof_step_texts = VGroup()  # Store proof step text objects to fade them out later
        
        for i, step in enumerate(proof_steps):
            step_text = Text(f"{i+1}. {step}", font_size=22, color=WHITE)
            step_text.to_edge(LEFT, buff=0.5).shift(UP * current_y)
            self.play(Write(step_text))
            proof_step_texts.add(step_text)  # Store the text object using VGroup's add method
            
            # Remove previous angles if any
            if angle_arcs:
                self.play(FadeOut(VGroup(*angle_arcs)))
                angle_arcs = []
            
            # Visual highlights and angle displays for each step
            if i == 0:  # Show ∠QMR and ∠QAR
                self.play(Indicate(circle1, scale_factor=1.1, color=GREEN))
                
                # Create and show angle at M (∠QMR) with larger arc
                if M is not None:
                    angle_QMR = create_angle_arc(M, Q_point, R_point, radius=0.4, color=ORANGE, label="∠QMR")
                    # Adjust label position to avoid overlap with M
                    if angle_QMR[1]:  # If label exists
                        angle_QMR[1].shift(LEFT * 0.2)
                    self.play(Create(angle_QMR))
                    angle_arcs.append(angle_QMR)
                
                # Create and show angle at A (∠QAR) with larger arc
                angle_QAR = create_angle_arc(A, Q_point, R_point, radius=0.4, color=ORANGE, label="∠A")
                self.play(Create(angle_QAR))
                angle_arcs.append(angle_QAR)
                
                # Highlight that they are equal
                if M is not None:
                    self.play(Indicate(angle_QMR, color=GREEN_A), Indicate(angle_QAR, color=GREEN_A))
                
            elif i == 1:  # Show ∠RMP and ∠RBP
                self.play(Indicate(circle2, scale_factor=1.1, color=GREEN))
                
                # Create and show angle at M (∠RMP) with larger arc and better color
                if M is not None:
                    angle_RMP = create_angle_arc(M, R_point, P_point, radius=0.4, color=PURPLE_B, label="∠RMP")
                    # Adjust label position to avoid overlap
                    if angle_RMP[1]:
                        angle_RMP[1].shift(DOWN * 0.2 + LEFT * 0.1)
                    self.play(Create(angle_RMP))
                    angle_arcs.append(angle_RMP)
                
                # Create and show angle at B (∠RBP) with larger arc
                angle_RBP = create_angle_arc(B, R_point, P_point, radius=0.4, color=PURPLE_B, label="∠B")
                self.play(Create(angle_RBP))
                angle_arcs.append(angle_RBP)
                
                # Highlight that they are equal
                if M is not None:
                    self.play(Indicate(angle_RMP, color=GREEN_A), Indicate(angle_RBP, color=GREEN_A))
                
            elif i == 2:  # Show ∠QMP (sum of previous angles) and ∠C
                # Create and show the full angle at M (∠QMP) with larger arc
                if M is not None:
                    angle_QMP = create_angle_arc(M, Q_point, P_point, radius=0.5, color=TEAL_C, label="∠QMP")
                    self.play(Create(angle_QMP))
                    angle_arcs.append(angle_QMP)
                
                # Show angle at C with distinct color
                angle_C = create_angle_arc(C, A, B, radius=0.4, color=PINK, label="∠C")
                self.play(Create(angle_C))
                angle_arcs.append(angle_C)
                
                # Indicate the relationship
                self.play(Indicate(vertex_labels[2], scale_factor=1.5, color=GREEN))
                
            elif i == 3:  # Show ∠QCP and highlight the supplementary relationship
                # Create and show angle at C (∠QCP) with larger arc
                angle_QCP = create_angle_arc(C, Q_point, P_point, radius=0.45, color=MAROON_C, label="∠QCP")
                self.play(Create(angle_QCP))
                angle_arcs.append(angle_QCP)
                
                # Recreate ∠QMP to show they are supplementary
                if M is not None:
                    angle_QMP = create_angle_arc(M, Q_point, P_point, radius=0.5, color=TEAL_C, label="∠QMP")
                    self.play(Create(angle_QMP))
                    angle_arcs.append(angle_QMP)
                
                # Highlight the supplementary angles
                self.play(
                    Indicate(angle_QCP, color=GREEN_A),
                    Indicate(angle_QMP, color=GREEN_A) if M is not None else Wait(0)
                )
                
            elif i == 4:  # Final highlight of circle 3 and point M
                self.play(Indicate(circle3, scale_factor=1.1, color=YELLOW))
                if M is not None:
                    self.play(Indicate(M_dot, scale_factor=2, color=YELLOW))
                    
                    # Show all four points C, P, Q, M are concyclic
                    concyclic_dots = VGroup(
                        Dot(C, color=GREEN_A, radius=0.08),
                        Dot(P_point, color=GREEN_A, radius=0.08),
                        Dot(Q_point, color=GREEN_A, radius=0.08),
                        Dot(M, color=GREEN_A, radius=0.08)
                    )
                    self.play(Create(concyclic_dots))
                    self.play(FadeOut(concyclic_dots))
            
            current_y -= 0.35
            self.wait(1.5)
        
        # Remove remaining angles
        if angle_arcs:
            self.play(FadeOut(VGroup(*angle_arcs)))
        
        # Final conclusion
        conclusion = Text("Miquel Point Theorem: All three circles are concurrent!", 
                         font_size=24, color=YELLOW)
        conclusion.to_edge(DOWN, buff=0.5)
        self.play(Write(conclusion))
        
        # Final dramatic effect - pulse all circles and the Miquel point
        if M is not None:
            final_highlight = VGroup(circle1, circle2, circle3, M_dot)
            self.play(Indicate(final_highlight, scale_factor=1.2, color=YELLOW))
        
        self.wait(3)
        self.play(FadeOut(VGroup(
    triangle, vertex_dots, vertex_labels,
    side_dots, side_labels,
    circle1, circle1_label,
    circle2, circle2_label,
    circle3, circle3_label,
    M_dot, M_label if M is not None else VGroup(),
    proof_title, conclusion, title,
    proof_step_texts
))) 
        self.wait(1)


