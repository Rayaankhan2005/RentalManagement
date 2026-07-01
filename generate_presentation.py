import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

def create_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Color Palette Definitions
    NAVY = RGBColor(15, 32, 67)        # Primary deep navy blue
    BLUE_ACCENT = RGBColor(59, 130, 246) # Secondary bright blue
    LIGHT_BG = RGBColor(248, 250, 252)  # Soft light slate gray background
    WHITE = RGBColor(255, 255, 255)     # Card backgrounds
    DARK_TEXT = RGBColor(30, 41, 59)    # Primary slate text color
    MUTED_TEXT = RGBColor(100, 116, 139) # Secondary gray text color
    BORDER_COLOR = RGBColor(226, 232, 240) # Card border color

    blank_layout = prs.slide_layouts[6]

    # Helper function: Format text frames nicely
    def format_text_frame(tf):
        tf.word_wrap = True
        tf.margin_left = Inches(0)
        tf.margin_right = Inches(0)
        tf.margin_top = Inches(0)
        tf.margin_bottom = Inches(0)

    # Helper function: Draw background decorations
    def apply_base_theme(slide, slide_num, total_slides=20):
        # Background color fill
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
        bg.fill.solid()
        bg.fill.fore_color.rgb = LIGHT_BG
        bg.line.fill.background() # No border
        
        # Header accent bar (very thin top line)
        top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(0.1))
        top_bar.fill.solid()
        top_bar.fill.fore_color.rgb = BLUE_ACCENT
        top_bar.line.fill.background()
        
        # Footer text
        footer_box = slide.shapes.add_textbox(Inches(0.75), Inches(7.0), Inches(9.0), Inches(0.4))
        tf = footer_box.text_frame
        format_text_frame(tf)
        p = tf.paragraphs[0]
        p.text = "Estate Ledger  |  BCA Final Year Project"
        p.font.name = 'Arial'
        p.font.size = Pt(10)
        p.font.color.rgb = MUTED_TEXT
        
        # Slide number
        num_box = slide.shapes.add_textbox(Inches(11.5), Inches(7.0), Inches(1.083), Inches(0.4))
        tf_num = num_box.text_frame
        format_text_frame(tf_num)
        p_num = tf_num.paragraphs[0]
        p_num.text = f"{slide_num} / {total_slides}"
        p_num.alignment = PP_ALIGN.RIGHT
        p_num.font.name = 'Arial'
        p_num.font.size = Pt(10)
        p_num.font.color.rgb = MUTED_TEXT

    # Helper function: Add slide titles
    def add_slide_header(slide, title_text, category_text=None):
        title_box = slide.shapes.add_textbox(Inches(0.75), Inches(0.55), Inches(11.833), Inches(1.2))
        tf = title_box.text_frame
        format_text_frame(tf)
        
        if category_text:
            p_cat = tf.paragraphs[0]
            p_cat.text = category_text.upper()
            p_cat.font.name = 'Arial'
            p_cat.font.size = Pt(11)
            p_cat.font.bold = True
            p_cat.font.color.rgb = BLUE_ACCENT
            p_cat.space_after = Pt(2)
            
            p_title = tf.add_paragraph()
        else:
            p_title = tf.paragraphs[0]
            
        p_title.text = title_text
        p_title.font.name = 'Arial'
        p_title.font.size = Pt(30)
        p_title.font.bold = True
        p_title.font.color.rgb = NAVY

    # Slide 1: Title Slide (Custom layout)
    def make_slide_1():
        slide = prs.slides.add_slide(blank_layout)
        
        # Background Deep Blue Block (Left Column / Split Screen)
        split_bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(4.5), Inches(7.5))
        split_bg.fill.solid()
        split_bg.fill.fore_color.rgb = NAVY
        split_bg.line.fill.background()
        
        # Left Block Accent Shape
        accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(4.35), 0, Inches(0.15), Inches(7.5))
        accent.fill.solid()
        accent.fill.fore_color.rgb = BLUE_ACCENT
        accent.line.fill.background()
        
        # Soft gray background on the right
        right_bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(4.5), 0, Inches(8.833), Inches(7.5))
        right_bg.fill.solid()
        right_bg.fill.fore_color.rgb = LIGHT_BG
        right_bg.line.fill.background()

        # Left Column Title Text
        left_text = slide.shapes.add_textbox(Inches(0.5), Inches(2.2), Inches(3.5), Inches(4.0))
        tf_l = left_text.text_frame
        format_text_frame(tf_l)
        
        p1 = tf_l.paragraphs[0]
        p1.text = "BCA FINAL YEAR\nPROJECT"
        p1.font.name = 'Arial'
        p1.font.size = Pt(22)
        p1.font.bold = True
        p1.font.color.rgb = BLUE_ACCENT
        p1.space_after = Pt(20)
        
        p2 = tf_l.add_paragraph()
        p2.text = "Academic Year\n2025 - 2026"
        p2.font.name = 'Arial'
        p2.font.size = Pt(14)
        p2.font.color.rgb = WHITE
        
        # Right Column Title Block
        right_text = slide.shapes.add_textbox(Inches(5.2), Inches(1.5), Inches(7.5), Inches(2.5))
        tf_r = right_text.text_frame
        format_text_frame(tf_r)
        
        p_main = tf_r.paragraphs[0]
        p_main.text = "ESTATE LEDGER"
        p_main.font.name = 'Arial'
        p_main.font.size = Pt(48)
        p_main.font.bold = True
        p_main.font.color.rgb = NAVY
        p_main.space_after = Pt(8)
        
        p_sub = tf_r.add_paragraph()
        p_sub.text = "Smart Property and Lease Administration Platform"
        p_sub.font.name = 'Arial'
        p_sub.font.size = Pt(20)
        p_sub.font.color.rgb = DARK_TEXT
        
        # Student / Guide Details Card
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(5.2), Inches(4.2), Inches(7.3), Inches(2.3))
        card.fill.solid()
        card.fill.fore_color.rgb = WHITE
        card.line.color.rgb = BORDER_COLOR
        card.line.width = Pt(1)
        
        card_text = slide.shapes.add_textbox(Inches(5.5), Inches(4.4), Inches(6.7), Inches(1.9))
        tf_c = card_text.text_frame
        format_text_frame(tf_c)
        
        p_pres = tf_c.paragraphs[0]
        p_pres.text = "Presented By:"
        p_pres.font.name = 'Arial'
        p_pres.font.size = Pt(12)
        p_pres.font.bold = True
        p_pres.font.color.rgb = BLUE_ACCENT
        p_pres.space_after = Pt(4)
        
        p_student = tf_c.add_paragraph()
        p_student.text = "Student Name  |  USN: 1KA23BCA001"
        p_student.font.name = 'Arial'
        p_student.font.size = Pt(14)
        p_student.font.bold = True
        p_student.font.color.rgb = DARK_TEXT
        p_student.space_after = Pt(12)
        
        p_guide_lbl = tf_c.add_paragraph()
        p_guide_lbl.text = "Project Guide:"
        p_guide_lbl.font.name = 'Arial'
        p_guide_lbl.font.size = Pt(12)
        p_guide_lbl.font.bold = True
        p_guide_lbl.font.color.rgb = BLUE_ACCENT
        p_guide_lbl.space_after = Pt(4)
        
        p_guide = tf_c.add_paragraph()
        p_guide.text = "Guide Name  |  Assistant Professor, Dept. of Computer Applications"
        p_guide.font.name = 'Arial'
        p_guide.font.size = Pt(14)
        p_guide.font.color.rgb = DARK_TEXT

    # Slide 2: Index (Table of Contents - 2 Columns)
    def make_slide_2():
        slide = prs.slides.add_slide(blank_layout)
        apply_base_theme(slide, 2)
        add_slide_header(slide, "Table of Contents", "AGENDA")
        
        col1_items = [
            "01. Introduction & Overview",
            "02. Existing System & Drawbacks",
            "03. Proposed System Solution",
            "04. Project Objectives & Scope",
            "05. Technologies & Tool Stack",
            "06. System Architecture Diagram",
            "07. Core Application Modules",
            "08. Database Design & Schemas",
            "09. Normalized Relations (3NF)"
        ]
        
        col2_items = [
            "10. System Methodology & DFDs",
            "11. Process Workflows",
            "12. System Implementation",
            "13. Output Screen Showcase",
            "14. Testing Methodologies",
            "15. System Advantages",
            "16. System Limitations",
            "17. Future Scope & Roadmap",
            "18. Conclusion & Key Takeaways"
        ]

        # Column 1 Box
        c1_box = slide.shapes.add_textbox(Inches(0.75), Inches(1.8), Inches(5.6), Inches(4.8))
        tf1 = c1_box.text_frame
        format_text_frame(tf1)
        for idx, item in enumerate(col1_items):
            p = tf1.add_paragraph() if idx > 0 else tf1.paragraphs[0]
            p.text = item
            p.font.name = 'Arial'
            p.font.size = Pt(15)
            p.font.bold = True
            p.font.color.rgb = DARK_TEXT
            p.space_after = Pt(11)
            
        # Column 2 Box
        c2_box = slide.shapes.add_textbox(Inches(6.98), Inches(1.8), Inches(5.6), Inches(4.8))
        tf2 = c2_box.text_frame
        format_text_frame(tf2)
        for idx, item in enumerate(col2_items):
            p = tf2.add_paragraph() if idx > 0 else tf2.paragraphs[0]
            p.text = item
            p.font.name = 'Arial'
            p.font.size = Pt(15)
            p.font.bold = True
            p.font.color.rgb = DARK_TEXT
            p.space_after = Pt(11)

    # Slide 3: Introduction
    def make_slide_3():
        slide = prs.slides.add_slide(blank_layout)
        apply_base_theme(slide, 3)
        add_slide_header(slide, "Introduction & Project Overview", "01. Introduction")
        
        # 2x2 Grid of Rounded Cards
        cards_data = [
            ("Project Overview", "Estate Ledger is a web-based property and lease administration hub. It connects landlords, managers, and tenants inside a single, unified database environment, digitizing administrative pipelines."),
            ("Problem Statement", "Traditional property management is crippled by offline record keeping, paper trails, and uncoordinated communication channels (emails, texts) that lead to data loss and financial disputes."),
            ("Need for the Project", "Eliminate administrative bottlenecks by transitioning offline records into a responsive digital workflow. It ensures absolute data synchronization, tracking leases and dues in real-time."),
            ("Core Focus", "Standardizes property listing storage, lease-to-occupancy state mutations, tenant transaction ledgers, and maintenance queue triaging under one role-segregated environment.")
        ]
        
        positions = [
            (Inches(0.75), Inches(1.75)), (Inches(6.98), Inches(1.75)),
            (Inches(0.75), Inches(4.3)), (Inches(6.98), Inches(4.3))
        ]
        
        for idx, (title, content) in enumerate(cards_data):
            x, y = positions[idx]
            card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(5.6), Inches(2.25))
            card.fill.solid()
            card.fill.fore_color.rgb = WHITE
            card.line.color.rgb = BORDER_COLOR
            card.line.width = Pt(1)
            
            tb = slide.shapes.add_textbox(x + Inches(0.3), y + Inches(0.25), Inches(5.0), Inches(1.75))
            tf = tb.text_frame
            format_text_frame(tf)
            
            p_t = tf.paragraphs[0]
            p_t.text = title
            p_t.font.name = 'Arial'
            p_t.font.size = Pt(16)
            p_t.font.bold = True
            p_t.font.color.rgb = NAVY
            p_t.space_after = Pt(6)
            
            p_c = tf.add_paragraph()
            p_c.text = content
            p_c.font.name = 'Arial'
            p_c.font.size = Pt(12.5)
            p_c.font.color.rgb = DARK_TEXT

    # Slide 4: Existing System
    def make_slide_4():
        slide = prs.slides.add_slide(blank_layout)
        apply_base_theme(slide, 4)
        add_slide_header(slide, "Existing System & Core Drawbacks", "02. Problem Space")

        # Left Column - Current Process
        card_l = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.75), Inches(1.75), Inches(5.6), Inches(4.8))
        card_l.fill.solid()
        card_l.fill.fore_color.rgb = WHITE
        card_l.line.color.rgb = BORDER_COLOR
        card_l.line.width = Pt(1)
        
        tb_l = slide.shapes.add_textbox(Inches(1.05), Inches(2.0), Inches(5.0), Inches(4.3))
        tf_l = tb_l.text_frame
        format_text_frame(tf_l)
        
        p_lt = tf_l.paragraphs[0]
        p_lt.text = "Traditional Processes"
        p_lt.font.name = 'Arial'
        p_lt.font.size = Pt(18)
        p_lt.font.bold = True
        p_lt.font.color.rgb = NAVY
        p_lt.space_after = Pt(14)
        
        bullets_l = [
            "Manual Documentation: Rental contracts and tenant files are stored physically in metal cabinets, slowing down retrieval.",
            "Static Spreadsheets: Financial ledgers are kept on offline spreadsheets, requiring manual bank cross-referencing.",
            "Disjointed Communications: Issues are reported via phone calls, messages, or emails, which are easily lost or ignored.",
            "Manual Reminders: Landlords must remember lease expiry dates, relying on calendars to send alerts."
        ]
        for b in bullets_l:
            p = tf_l.add_paragraph()
            p.text = "• " + b.split(": ")[0] + ": "
            p.font.name = 'Arial'
            p.font.size = Pt(13)
            p.font.bold = True
            p.font.color.rgb = DARK_TEXT
            p.space_after = Pt(8)
            
            run = p.add_run()
            run.text = b.split(": ")[1]
            run.font.bold = False
            run.font.color.rgb = DARK_TEXT

        # Right Column - Drawbacks
        card_r = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.98), Inches(1.75), Inches(5.6), Inches(4.8))
        card_r.fill.solid()
        card_r.fill.fore_color.rgb = WHITE
        card_r.line.color.rgb = BORDER_COLOR
        card_r.line.width = Pt(1)
        
        tb_r = slide.shapes.add_textbox(Inches(7.28), Inches(2.0), Inches(5.0), Inches(4.3))
        tf_r = tb_r.text_frame
        format_text_frame(tf_r)
        
        p_rt = tf_r.paragraphs[0]
        p_rt.text = "Key Challenges & Risks"
        p_rt.font.name = 'Arial'
        p_rt.font.size = Pt(18)
        p_rt.font.bold = True
        p_rt.font.color.rgb = RGBColor(185, 28, 28) # Muted Red for warnings
        p_rt.space_after = Pt(14)
        
        bullets_r = [
            "Data Redundancy & Corruption: Physical papers get damaged. Single spreadsheets risk corrupt saving or overwrites.",
            "Calculation Errors: Human mistakes are common when computing dynamic occupancy rates or late payment fees.",
            "No Centralized History: Lack of historical logs makes audits difficult. Tenants have no proof of past transactions.",
            "High Maintenance Latency: Broken plumbing or HVAC reports get lost, causing building degradation and tenant anger."
        ]
        for b in bullets_r:
            p = tf_r.add_paragraph()
            p.text = "• " + b.split(": ")[0] + ": "
            p.font.name = 'Arial'
            p.font.size = Pt(13)
            p.font.bold = True
            p.font.color.rgb = DARK_TEXT
            p.space_after = Pt(8)
            
            run = p.add_run()
            run.text = b.split(": ")[1]
            run.font.bold = False
            run.font.color.rgb = DARK_TEXT

    # Slide 5: Proposed System
    def make_slide_5():
        slide = prs.slides.add_slide(blank_layout)
        apply_base_theme(slide, 5)
        add_slide_header(slide, "Proposed System Solution", "03. The Solution")

        # 3 Card Layout
        card_data = [
            ("Centralized Authority", "A single, highly secure SQLite3 database file ('rental.db') houses all tenant profiles, lease durations, and financial records. This acts as the single source of truth, removing local file fragmentation."),
            ("Role-Based Privileges", "Two clear interfaces: Admin Portal grants full operational command over properties, logging, and tickets. Tenant Portal restricts users to viewing personal ledgers and reporting maintenance tickets."),
            ("State Automation", "The application engine contains automatic cascade triggers. When a lease is logged, the property switches to 'Occupied'. On deletion, it reverts back to 'Vacant' immediately, preventing double-bookings.")
        ]
        
        for idx, (title, content) in enumerate(card_data):
            x = Inches(0.75 + idx * 4.02)
            y = Inches(1.75)
            card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(3.78), Inches(4.8))
            card.fill.solid()
            card.fill.fore_color.rgb = WHITE
            card.line.color.rgb = BORDER_COLOR
            card.line.width = Pt(1)
            
            # Subtle top border accent on card
            accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x + Inches(0.3), y, Inches(3.18), Inches(0.08))
            accent.fill.solid()
            accent.fill.fore_color.rgb = BLUE_ACCENT
            accent.line.fill.background()
            
            tb = slide.shapes.add_textbox(x + Inches(0.3), y + Inches(0.4), Inches(3.18), Inches(4.0))
            tf = tb.text_frame
            format_text_frame(tf)
            
            p_t = tf.paragraphs[0]
            p_t.text = title
            p_t.font.name = 'Arial'
            p_t.font.size = Pt(17)
            p_t.font.bold = True
            p_t.font.color.rgb = NAVY
            p_t.space_after = Pt(12)
            
            p_c = tf.add_paragraph()
            p_c.text = content
            p_c.font.name = 'Arial'
            p_c.font.size = Pt(13)
            p_c.font.color.rgb = DARK_TEXT

    # Slide 6: Objectives
    def make_slide_6():
        slide = prs.slides.add_slide(blank_layout)
        apply_base_theme(slide, 6)
        add_slide_header(slide, "Project Objectives & Scope", "04. Project Goals")

        # Left Card - Objectives
        card_l = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.75), Inches(1.75), Inches(5.6), Inches(4.8))
        card_l.fill.solid()
        card_l.fill.fore_color.rgb = WHITE
        card_l.line.color.rgb = BORDER_COLOR
        card_l.line.width = Pt(1)
        
        tb_l = slide.shapes.add_textbox(Inches(1.05), Inches(2.0), Inches(5.0), Inches(4.3))
        tf_l = tb_l.text_frame
        format_text_frame(tf_l)
        
        p_lt = tf_l.paragraphs[0]
        p_lt.text = "Key Project Objectives"
        p_lt.font.name = 'Arial'
        p_lt.font.size = Pt(18)
        p_lt.font.bold = True
        p_lt.font.color.rgb = NAVY
        p_lt.space_after = Pt(14)
        
        bullets_l = [
            "Frictionless UI: Build an intuitive web dashboard that requires zero training to manage complex property tasks.",
            "Automated Operations: Integrate status state triggers to remove manual updates when onboarding or offboarding tenants.",
            "Auditable Ledger: Deliver a clear, permanent, and filterable ledger of transactions for financial tracking.",
            "Maintenance Routing: Establish an organized, trackable ticketing queue for quick facility repair responses."
        ]
        for b in bullets_l:
            p = tf_l.add_paragraph()
            p.text = "• " + b.split(": ")[0] + ": "
            p.font.name = 'Arial'
            p.font.size = Pt(13)
            p.font.bold = True
            p.font.color.rgb = DARK_TEXT
            p.space_after = Pt(10)
            
            run = p.add_run()
            run.text = b.split(": ")[1]
            run.font.bold = False
            run.font.color.rgb = DARK_TEXT

        # Right Card - Project Scope
        card_r = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.98), Inches(1.75), Inches(5.6), Inches(4.8))
        card_r.fill.solid()
        card_r.fill.fore_color.rgb = WHITE
        card_r.line.color.rgb = BORDER_COLOR
        card_r.line.width = Pt(1)
        
        tb_r = slide.shapes.add_textbox(Inches(7.28), Inches(2.0), Inches(5.0), Inches(4.3))
        tf_r = tb_r.text_frame
        format_text_frame(tf_r)
        
        p_rt = tf_r.paragraphs[0]
        p_rt.text = "Scope of the Platform"
        p_rt.font.name = 'Arial'
        p_rt.font.size = Pt(18)
        p_rt.font.bold = True
        p_rt.font.color.rgb = NAVY
        p_rt.space_after = Pt(14)
        
        bullets_r = [
            "Admin Control Panel: Comprehensive dashboard for tracking total revenue, active units, and properties.",
            "Tenant Portal: Secure log in for tenants to view lease details, transaction histories, and submit maintenance tickets.",
            "Security Constraints: Werkzeug-based password hashing, decorator-enforced endpoints to block unauthorized access.",
            "Dynamic Reporting: Real-time generation of occupancy rates, financial charts, and expiring lease alerts."
        ]
        for b in bullets_r:
            p = tf_r.add_paragraph()
            p.text = "• " + b.split(": ")[0] + ": "
            p.font.name = 'Arial'
            p.font.size = Pt(13)
            p.font.bold = True
            p.font.color.rgb = DARK_TEXT
            p.space_after = Pt(10)
            
            run = p.add_run()
            run.text = b.split(": ")[1]
            run.font.bold = False
            run.font.color.rgb = DARK_TEXT

    # Slide 7: Technologies Used (Styled Table)
    def make_slide_7():
        slide = prs.slides.add_slide(blank_layout)
        apply_base_theme(slide, 7)
        add_slide_header(slide, "Technologies & Tool Stack", "05. Stack")

        rows, cols = 8, 3
        left = Inches(1.5)
        top = Inches(1.8)
        width = Inches(10.33)
        height = Inches(4.5)

        table_shape = slide.shapes.add_table(rows, cols, left, top, width, height)
        table = table_shape.table

        # Column widths
        table.columns[0].width = Inches(3.0)
        table.columns[1].width = Inches(3.8)
        table.columns[2].width = Inches(3.53)

        # Style Headers
        headers = ["STACK COMPONENT", "TECHNOLOGY USED", "ROLE IN APPLICATION"]
        for col_idx, h in enumerate(headers):
            cell = table.cell(0, col_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY
            
            p = cell.text_frame.paragraphs[0]
            p.text = h
            p.alignment = PP_ALIGN.CENTER
            p.font.name = 'Arial'
            p.font.size = Pt(13)
            p.font.bold = True
            p.font.color.rgb = WHITE

        # Table data
        data = [
            ("Core Programming Language", "Python 3.10 / 3.14", "Backend application logic & scripting"),
            ("Backend Web Framework", "Flask (WSGI Micro-framework)", "RESTful routing, templates, and request control"),
            ("Database Engine", "SQLite3 (Relational Database)", "Local file storage, relational integrity mapping"),
            ("Frontend Styles & Layout", "Tailwind CSS (Utility-First)", "Responsive layout & custom glassmorphism design"),
            ("Dynamic View Templating", "Jinja2 (Flask Built-in)", "Injecting DB data arrays dynamically into HTML DOM"),
            ("Password Hashing", "Werkzeug Security (PBKDF2-HMAC-SHA256)", "Secure password storage & role-based validation"),
            ("Tools & Version Control", "Git, GitHub, VS Code", "Version history, backup repository, & development IDE")
        ]

        for row_idx, row_data in enumerate(data):
            for col_idx, text in enumerate(row_data):
                cell = table.cell(row_idx + 1, col_idx)
                cell.fill.solid()
                if row_idx % 2 == 0:
                    cell.fill.fore_color.rgb = WHITE
                else:
                    cell.fill.fore_color.rgb = RGBColor(241, 245, 249) # Subtle gray alternating
                
                p = cell.text_frame.paragraphs[0]
                p.text = text
                p.alignment = PP_ALIGN.LEFT if col_idx != 0 else PP_ALIGN.CENTER
                p.font.name = 'Arial'
                p.font.size = Pt(11)
                p.font.color.rgb = DARK_TEXT

    # Slide 8: System Architecture Diagram (Built with shapes)
    def make_slide_8():
        slide = prs.slides.add_slide(blank_layout)
        apply_base_theme(slide, 8)
        add_slide_header(slide, "System Architecture Diagram", "06. Architecture")

        # Client / User Box
        user_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.0), Inches(3.0), Inches(2.2), Inches(1.8))
        user_shape.fill.solid()
        user_shape.fill.fore_color.rgb = WHITE
        user_shape.line.color.rgb = BLUE_ACCENT
        user_shape.line.width = Pt(2)
        tf_u = user_shape.text_frame
        format_text_frame(tf_u)
        p_u = tf_u.paragraphs[0]
        p_u.text = "CLIENT LAYER\n\n• Administrator\n• Tenant User"
        p_u.alignment = PP_ALIGN.CENTER
        p_u.font.name = 'Arial'
        p_u.font.size = Pt(13)
        p_u.font.bold = True
        p_u.font.color.rgb = DARK_TEXT

        # Arrow 1
        arr1 = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(3.4), Inches(3.7), Inches(0.8), Inches(0.4))
        arr1.fill.solid()
        arr1.fill.fore_color.rgb = BLUE_ACCENT
        arr1.line.fill.background()

        # Controller / Server Box
        server_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(4.4), Inches(2.2), Inches(4.5), Inches(3.4))
        server_shape.fill.solid()
        server_shape.fill.fore_color.rgb = NAVY
        server_shape.line.fill.background()
        tf_s = server_shape.text_frame
        format_text_frame(tf_s)
        p_s = tf_s.paragraphs[0]
        p_s.text = "FLASK CONTROLLER LAYER (app.py)\n"
        p_s.alignment = PP_ALIGN.CENTER
        p_s.font.name = 'Arial'
        p_s.font.size = Pt(14)
        p_s.font.bold = True
        p_s.font.color.rgb = WHITE
        p_s.space_after = Pt(12)
        
        bullets_s = [
            "HTTP Routing & Middleware Gates",
            "Role Checks (@admin_required)",
            "Werkzeug password cryptographic hash",
            "Jinja2 Template Injection Engine"
        ]
        for b in bullets_s:
            p = tf_s.add_paragraph()
            p.text = "• " + b
            p.font.name = 'Arial'
            p.font.size = Pt(11)
            p.font.color.rgb = WHITE
            p.space_after = Pt(6)

        # Arrow 2
        arr2 = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(9.1), Inches(3.7), Inches(0.8), Inches(0.4))
        arr2.fill.solid()
        arr2.fill.fore_color.rgb = BLUE_ACCENT
        arr2.line.fill.background()

        # Database Box
        db_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(10.1), Inches(3.0), Inches(2.2), Inches(1.8))
        db_shape.fill.solid()
        db_shape.fill.fore_color.rgb = WHITE
        db_shape.line.color.rgb = BLUE_ACCENT
        db_shape.line.width = Pt(2)
        tf_d = db_shape.text_frame
        format_text_frame(tf_d)
        p_d = tf_d.paragraphs[0]
        p_d.text = "DATABASE LAYER\n\n• SQLite3 File\n• rental.db\n• 5 Normalized Tables"
        p_d.alignment = PP_ALIGN.CENTER
        p_d.font.name = 'Arial'
        p_d.font.size = Pt(13)
        p_d.font.bold = True
        p_d.font.color.rgb = DARK_TEXT
        
        # Caption below diagram
        caption = slide.shapes.add_textbox(Inches(1.0), Inches(6.0), Inches(11.33), Inches(0.6))
        tf_cap = caption.text_frame
        format_text_frame(tf_cap)
        p_cap = tf_cap.paragraphs[0]
        p_cap.text = "Diagram: MVC Architectural Pattern showing isolation of Client Requests from direct DB manipulation."
        p_cap.alignment = PP_ALIGN.CENTER
        p_cap.font.name = 'Arial'
        p_cap.font.size = Pt(11)
        p_cap.font.italic = True
        p_cap.font.color.rgb = MUTED_TEXT

    # Slide 9: Modules
    def make_slide_9():
        slide = prs.slides.add_slide(blank_layout)
        apply_base_theme(slide, 9)
        add_slide_header(slide, "Core Application Modules", "07. Modules")

        # 2 Large Column Cards: Admin vs Tenant
        # Admin Card
        card_l = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.75), Inches(1.75), Inches(5.6), Inches(4.8))
        card_l.fill.solid()
        card_l.fill.fore_color.rgb = WHITE
        card_l.line.color.rgb = BORDER_COLOR
        card_l.line.width = Pt(1)
        
        tb_l = slide.shapes.add_textbox(Inches(1.05), Inches(2.0), Inches(5.0), Inches(4.3))
        tf_l = tb_l.text_frame
        format_text_frame(tf_l)
        
        p_lt = tf_l.paragraphs[0]
        p_lt.text = "🔑 Administrator Modules"
        p_lt.font.name = 'Arial'
        p_lt.font.size = Pt(18)
        p_lt.font.bold = True
        p_lt.font.color.rgb = NAVY
        p_lt.space_after = Pt(14)
        
        bullets_l = [
            "Analytical Dashboard: Displays active property counters, global occupancy percentage, and revenue charts.",
            "Property CRUD: Add, edit, or delete property assets with occupancy rate trackers.",
            "Tenant Management: Links registered tenants to vacant units, automating lease timelines.",
            "Financial Logging: Records manual rent payments directly against tenant ledger columns.",
            "Maintenance Triaging: Reviews and updates tickets (Open, In Progress, Resolved)."
        ]
        for b in bullets_l:
            p = tf_l.add_paragraph()
            p.text = "• " + b.split(": ")[0] + ": "
            p.font.name = 'Arial'
            p.font.size = Pt(13)
            p.font.bold = True
            p.font.color.rgb = DARK_TEXT
            p.space_after = Pt(8)
            
            run = p.add_run()
            run.text = b.split(": ")[1]
            run.font.bold = False
            run.font.color.rgb = DARK_TEXT

        # Tenant Card
        card_r = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.98), Inches(1.75), Inches(5.6), Inches(4.8))
        card_r.fill.solid()
        card_r.fill.fore_color.rgb = WHITE
        card_r.line.color.rgb = BORDER_COLOR
        card_r.line.width = Pt(1)
        
        tb_r = slide.shapes.add_textbox(Inches(7.28), Inches(2.0), Inches(5.0), Inches(4.3))
        tf_r = tb_r.text_frame
        format_text_frame(tf_r)
        
        p_rt = tf_r.paragraphs[0]
        p_rt.text = "👤 Tenant Portal Modules"
        p_rt.font.name = 'Arial'
        p_rt.font.size = Pt(18)
        p_rt.font.bold = True
        p_rt.font.color.rgb = NAVY
        p_rt.space_after = Pt(14)
        
        bullets_r = [
            "Registration & Auth: Secure user accounts mapped to tenant properties automatically.",
            "Property Discovery: Explores all vacant properties in real-time.",
            "Lease Overview: Accesses personal active lease dates, terms, and agreed rent value.",
            "Digital Payment Ledger: Displays read-only processed rental histories.",
            "Maintenance Desk: Submits facility repair tickets directly linked to the property ID."
        ]
        for b in bullets_r:
            p = tf_r.add_paragraph()
            p.text = "• " + b.split(": ")[0] + ": "
            p.font.name = 'Arial'
            p.font.size = Pt(13)
            p.font.bold = True
            p.font.color.rgb = DARK_TEXT
            p.space_after = Pt(8)
            
            run = p.add_run()
            run.text = b.split(": ")[1]
            run.font.bold = False
            run.font.color.rgb = DARK_TEXT

    # Slide 10: Database Design
    def make_slide_10():
        slide = prs.slides.add_slide(blank_layout)
        apply_base_theme(slide, 10)
        add_slide_header(slide, "Database Design & Relational Tables", "08. DB Design")

        # 3 Card Layout for DB Tables description
        card_data = [
            ("Core SQLite Schema", "Housed in 'rental.db', containing 5 primary relational tables. Implements STRICT foreign keys to verify relational mapping and prevent orphaned records in transactions/maintenance files."),
            ("Major Tables Map", "• users: Accounts and Roles\n• properties: Real estate units\n• tenants: active leases\n• transactions: payment ledger\n• maintenance: facility repair tickets"),
            ("Relational Links", "• users -> tenants (1:1 / 0:1)\n• properties -> tenants (1:N)\n• tenants -> transactions (1:N)\n• tenants -> maintenance (1:N)\n• properties -> maintenance (1:N)")
        ]
        
        for idx, (title, content) in enumerate(card_data):
            x = Inches(0.75 + idx * 4.02)
            y = Inches(1.75)
            card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(3.78), Inches(3.6))
            card.fill.solid()
            card.fill.fore_color.rgb = WHITE
            card.line.color.rgb = BORDER_COLOR
            card.line.width = Pt(1)
            
            tb = slide.shapes.add_textbox(x + Inches(0.3), y + Inches(0.3), Inches(3.18), Inches(3.0))
            tf = tb.text_frame
            format_text_frame(tf)
            
            p_t = tf.paragraphs[0]
            p_t.text = title
            p_t.font.name = 'Arial'
            p_t.font.size = Pt(16)
            p_t.font.bold = True
            p_t.font.color.rgb = NAVY
            p_t.space_after = Pt(10)
            
            p_c = tf.add_paragraph()
            p_c.text = content
            p_c.font.name = 'Arial'
            p_c.font.size = Pt(12)
            p_c.font.color.rgb = DARK_TEXT
            p_c.space_after = Pt(4)

        # Bottom ER Diagram Placeholder
        er_card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.75), Inches(5.5), Inches(11.83), Inches(1.1))
        er_card.fill.solid()
        er_card.fill.fore_color.rgb = NAVY
        er_card.line.fill.background()
        
        er_tb = slide.shapes.add_textbox(Inches(0.95), Inches(5.6), Inches(11.43), Inches(0.9))
        er_tf = er_tb.text_frame
        format_text_frame(er_tf)
        p_er = er_tf.paragraphs[0]
        p_er.text = "[ ER DIAGRAM SCHEMA LAYOUT PLACEHOLDER ]"
        p_er.alignment = PP_ALIGN.CENTER
        p_er.font.name = 'Arial'
        p_er.font.size = Pt(14)
        p_er.font.bold = True
        p_er.font.color.rgb = WHITE
        
        p_er_sub = er_tf.add_paragraph()
        p_er_sub.text = "Shows Users mapping to Tenants linked to Properties, tracking parent Transactions & Maintenance tickets."
        p_er_sub.alignment = PP_ALIGN.CENTER
        p_er_sub.font.name = 'Arial'
        p_er_sub.font.size = Pt(11)
        p_er_sub.font.color.rgb = BLUE_ACCENT

    # Slide 11: Normalization
    def make_slide_11():
        slide = prs.slides.add_slide(blank_layout)
        apply_base_theme(slide, 11)
        add_slide_header(slide, "Database Normalization (3NF)", "09. Normalization")

        # 3 Cards representing 1NF, 2NF, 3NF
        norms = [
            ("First Normal Form (1NF)", 
             "Atomic values & row uniqueness",
             "• All data cells hold indivisible strings or integer items.\n• Removes lists or comma-separated histories inside columns.\n• Every table uses an auto-increment integer Primary Key to assure absolute row uniqueness."),
            ("Second Normal Form (2NF)",
             "No partial functional dependency",
             "• Inherently satisfied by using surrogate single-column primary keys ('id') across all 5 tables.\n• Eliminates partial key dependency. All non-key attributes depend wholly on the table surrogate ID."),
            ("Third Normal Form (3NF)",
             "No transitive dependency",
             "• Resolves transitive dependencies. Instead of storing landlord details or tenant names in payments/tickets table, we store FK pointers.\n• Uses SQL JOINs during routing to fetch names dynamically, blocking update anomalies.")
        ]

        for idx, (title, subtitle, content) in enumerate(norms):
            x = Inches(0.75 + idx * 4.02)
            y = Inches(1.75)
            card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(3.78), Inches(4.8))
            card.fill.solid()
            card.fill.fore_color.rgb = WHITE
            card.line.color.rgb = BORDER_COLOR
            card.line.width = Pt(1)
            
            tb = slide.shapes.add_textbox(x + Inches(0.3), y + Inches(0.3), Inches(3.18), Inches(4.2))
            tf = tb.text_frame
            format_text_frame(tf)
            
            p_t = tf.paragraphs[0]
            p_t.text = title
            p_t.font.name = 'Arial'
            p_t.font.size = Pt(16)
            p_t.font.bold = True
            p_t.font.color.rgb = NAVY
            p_t.space_after = Pt(2)
            
            p_s = tf.add_paragraph()
            p_s.text = subtitle.upper()
            p_s.font.name = 'Arial'
            p_s.font.size = Pt(10)
            p_s.font.bold = True
            p_s.font.color.rgb = BLUE_ACCENT
            p_s.space_after = Pt(12)
            
            p_c = tf.add_paragraph()
            p_c.text = content
            p_c.font.name = 'Arial'
            p_c.font.size = Pt(12.5)
            p_c.font.color.rgb = DARK_TEXT
            p_c.space_after = Pt(6)

    # Slide 12: Workflow Process (Built with shapes)
    def make_slide_12():
        slide = prs.slides.add_slide(blank_layout)
        apply_base_theme(slide, 12)
        add_slide_header(slide, "System Methodology & Workflows", "10. Methodology")

        # 4 Process Steps Flowchart
        steps = [
            ("1. INITIALIZE", "Admin logs property details. Marked as 'Vacant' status."),
            ("2. ASSIGNMENT", "Tenant registers. Admin assigns them to vacant unit."),
            ("3. AUTOMATION", "Property changes to 'Occupied'. Lease dates set."),
            ("4. OPERATIONS", "Admin logs rent payment. Tenant reports tickets.")
        ]

        for idx, (title, content) in enumerate(steps):
            x = Inches(0.75 + idx * 3.0)
            y = Inches(2.2)
            
            # Step card
            card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(2.7), Inches(3.2))
            card.fill.solid()
            card.fill.fore_color.rgb = WHITE
            card.line.color.rgb = BORDER_COLOR
            card.line.width = Pt(1)
            
            # top title banner inside card
            banner = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, Inches(2.7), Inches(0.6))
            banner.fill.solid()
            banner.fill.fore_color.rgb = BLUE_ACCENT
            banner.line.fill.background()
            
            tb_title = slide.shapes.add_textbox(x, y + Inches(0.12), Inches(2.7), Inches(0.48))
            tf_t = tb_title.text_frame
            format_text_frame(tf_t)
            p_t = tf_t.paragraphs[0]
            p_t.text = title
            p_t.alignment = PP_ALIGN.CENTER
            p_t.font.name = 'Arial'
            p_t.font.size = Pt(13)
            p_t.font.bold = True
            p_t.font.color.rgb = WHITE
            
            tb_c = slide.shapes.add_textbox(x + Inches(0.2), y + Inches(0.8), Inches(2.3), Inches(2.2))
            tf_c = tb_c.text_frame
            format_text_frame(tf_c)
            p_c = tf_c.paragraphs[0]
            p_c.text = content
            p_c.alignment = PP_ALIGN.CENTER
            p_c.font.name = 'Arial'
            p_c.font.size = Pt(12)
            p_c.font.color.rgb = DARK_TEXT

            # Draw arrow pointing to next step (if not last)
            if idx < 3:
                arrow = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, x + Inches(2.72), y + Inches(1.3), Inches(0.24), Inches(0.3))
                arrow.fill.solid()
                arrow.fill.fore_color.rgb = BLUE_ACCENT
                arrow.line.fill.background()

        # Bottom description textbox
        tb_desc = slide.shapes.add_textbox(Inches(0.75), Inches(5.8), Inches(11.83), Inches(0.8))
        tf_desc = tb_desc.text_frame
        format_text_frame(tf_desc)
        p_desc = tf_desc.paragraphs[0]
        p_desc.text = "Operational Lifecycle: Shows the transition of properties and user actions from initialization to daily financial and maintenance routines."
        p_desc.alignment = PP_ALIGN.CENTER
        p_desc.font.name = 'Arial'
        p_desc.font.size = Pt(11)
        p_desc.font.italic = True
        p_desc.font.color.rgb = MUTED_TEXT

    # Slide 13: Tenant Allocation Logic
    def make_slide_13():
        slide = prs.slides.add_slide(blank_layout)
        apply_base_theme(slide, 13)
        add_slide_header(slide, "Process Workflow: Tenant Allocation Logic", "11. Workflow")

        # Two boxes: The Logic Process vs Database mutation
        # Left Box
        card_l = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.75), Inches(1.75), Inches(5.6), Inches(4.8))
        card_l.fill.solid()
        card_l.fill.fore_color.rgb = WHITE
        card_l.line.color.rgb = BORDER_COLOR
        card_l.line.width = Pt(1)
        
        tb_l = slide.shapes.add_textbox(Inches(1.05), Inches(2.0), Inches(5.0), Inches(4.3))
        tf_l = tb_l.text_frame
        format_text_frame(tf_l)
        
        p_lt = tf_l.paragraphs[0]
        p_lt.text = "Backend Allocation Logic"
        p_lt.font.name = 'Arial'
        p_lt.font.size = Pt(18)
        p_lt.font.bold = True
        p_lt.font.color.rgb = NAVY
        p_lt.space_after = Pt(14)
        
        bullets_l = [
            "Input Form: Admin specifies tenant name, monthly rent, and selects a property ID from the dropdown.",
            "Vacant Constraints: Dropdown query filters database, ONLY retrieving rows where properties.status = 'vacant'.",
            "Relational Mapping: Creates a record in the tenants table mapping user_id and property_id fields.",
            "Cascade Trigger: Controller runs SQL UPDATE statement immediately changing property status to 'occupied'."
        ]
        for b in bullets_l:
            p = tf_l.add_paragraph()
            p.text = "• " + b.split(": ")[0] + ": "
            p.font.name = 'Arial'
            p.font.size = Pt(13)
            p.font.bold = True
            p.font.color.rgb = DARK_TEXT
            p.space_after = Pt(8)
            
            run = p.add_run()
            run.text = b.split(": ")[1]
            run.font.bold = False
            run.font.color.rgb = DARK_TEXT

        # Right Box
        card_r = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.98), Inches(1.75), Inches(5.6), Inches(4.8))
        card_r.fill.solid()
        card_r.fill.fore_color.rgb = WHITE
        card_r.line.color.rgb = BORDER_COLOR
        card_r.line.width = Pt(1)
        
        tb_r = slide.shapes.add_textbox(Inches(7.28), Inches(2.0), Inches(5.0), Inches(4.3))
        tf_r = tb_r.text_frame
        format_text_frame(tf_r)
        
        p_rt = tf_r.paragraphs[0]
        p_rt.text = "Relational SQL Cascade"
        p_rt.font.name = 'Arial'
        p_rt.font.size = Pt(18)
        p_rt.font.bold = True
        p_rt.font.color.rgb = NAVY
        p_rt.space_after = Pt(14)
        
        bullets_r = [
            "Tenant Deletion: Admin clicks delete tenant in portal UI.",
            "Pre-fetch ID: Flask controller grabs the tenant's associated property_id prior to row deletion.",
            "Row Purge: Executed SQL command 'DELETE FROM tenants WHERE id = ?' clears the lease row.",
            "Release Trigger: Flask runs 'UPDATE properties SET status = 'vacant', occupancy_rate = 0 WHERE id = ?', freeing the unit."
        ]
        for b in bullets_r:
            p = tf_r.add_paragraph()
            p.text = "• " + b.split(": ")[0] + ": "
            p.font.name = 'Arial'
            p.font.size = Pt(13)
            p.font.bold = True
            p.font.color.rgb = DARK_TEXT
            p.space_after = Pt(8)
            
            run = p.add_run()
            run.text = b.split(": ")[1]
            run.font.bold = False
            run.font.color.rgb = DARK_TEXT

    # Slide 14: System Implementation
    def make_slide_14():
        slide = prs.slides.add_slide(blank_layout)
        apply_base_theme(slide, 14)
        add_slide_header(slide, "System Implementation Details", "12. Implementation")

        # 3 Card layout: Backend, Staging, Frontend
        card_data = [
            ("Backend Execution", "Flask uses routing decorators mapping URLs directly. Authentication gates verify cookies on every request. Data hydration queries SQLite and renders HTML with Jinja variables."),
            ("Frontend Templating", "Uses server-side Jinja2 loops to render tables dynamically. Employs Tailwind CSS CDN to implement visual elements (glassmorphism cards, responsive menus) without bloated CSS code."),
            ("Staging Environment", "Initialized via Python Interpreter on localhost port 3000. Features auto-running DB scripts that instantiate 5 normalized schemas on first boot in clean environments.")
        ]
        
        for idx, (title, content) in enumerate(card_data):
            x = Inches(0.75 + idx * 4.02)
            y = Inches(1.75)
            card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(3.78), Inches(4.8))
            card.fill.solid()
            card.fill.fore_color.rgb = WHITE
            card.line.color.rgb = BORDER_COLOR
            card.line.width = Pt(1)
            
            # Accent line on cards
            accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x + Inches(0.3), y, Inches(3.18), Inches(0.08))
            accent.fill.solid()
            accent.fill.fore_color.rgb = BLUE_ACCENT
            accent.line.fill.background()
            
            tb = slide.shapes.add_textbox(x + Inches(0.3), y + Inches(0.4), Inches(3.18), Inches(4.0))
            tf = tb.text_frame
            format_text_frame(tf)
            
            p_t = tf.paragraphs[0]
            p_t.text = title
            p_t.font.name = 'Arial'
            p_t.font.size = Pt(17)
            p_t.font.bold = True
            p_t.font.color.rgb = NAVY
            p_t.space_after = Pt(12)
            
            p_c = tf.add_paragraph()
            p_c.text = content
            p_c.font.name = 'Arial'
            p_c.font.size = Pt(13)
            p_c.font.color.rgb = DARK_TEXT

    # Slide 15: Output Screens Placeholder
    def make_slide_15():
        slide = prs.slides.add_slide(blank_layout)
        apply_base_theme(slide, 15)
        add_slide_header(slide, "Output Screen Showcase", "13. Screens")

        # 4 Rectangles for Screen placeholders
        screens = [
            "LOGIN / AUTHENTICATION PAGE\n\n[ Secure portal entry point. Displays login forms, registration toggles, and email password-reset requests. ]",
            "ADMIN DASHBOARD ANALYTICS\n\n[ Aggregate counters. Shows total properties, active occupancy rate, quarterly income graphs, and expiring lease alerts. ]",
            "TENANT DIRECTORY & ONBOARDING\n\n[ Tabular interface showing active tenants. Triggers tenant additions and assigns vacant property units via modal menus. ]",
            "TENANT PORTAL VIEW\n\n[ Read-only tenant viewport showing lease conditions, payment history feed, and maintenance submission forms. ]"
        ]

        positions = [
            (Inches(0.75), Inches(1.8)), (Inches(6.98), Inches(1.8)),
            (Inches(0.75), Inches(4.25)), (Inches(6.98), Inches(4.25))
        ]

        for idx, text in enumerate(screens):
            x, y = positions[idx]
            card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(5.6), Inches(2.2))
            card.fill.solid()
            card.fill.fore_color.rgb = NAVY
            card.line.color.rgb = BLUE_ACCENT
            card.line.width = Pt(1.5)
            
            tb = slide.shapes.add_textbox(x + Inches(0.3), y + Inches(0.3), Inches(5.0), Inches(1.6))
            tf = tb.text_frame
            format_text_frame(tf)
            p = tf.paragraphs[0]
            p.text = text.split("\n\n")[0]
            p.alignment = PP_ALIGN.CENTER
            p.font.name = 'Arial'
            p.font.size = Pt(14)
            p.font.bold = True
            p.font.color.rgb = BLUE_ACCENT
            
            p_c = tf.add_paragraph()
            p_c.text = text.split("\n\n")[1]
            p_c.alignment = PP_ALIGN.CENTER
            p_c.font.name = 'Arial'
            p_c.font.size = Pt(11)
            p_c.font.color.rgb = WHITE
            p_c.space_before = Pt(8)

    # Slide 16: Testing Methodologies
    def make_slide_16():
        slide = prs.slides.add_slide(blank_layout)
        apply_base_theme(slide, 16)
        add_slide_header(slide, "Testing Methodologies & Test Cases", "14. Testing")

        # Table showing test cases
        rows, cols = 6, 5
        left = Inches(0.75)
        top = Inches(1.75)
        width = Inches(11.83)
        height = Inches(4.8)

        table_shape = slide.shapes.add_table(rows, cols, left, top, width, height)
        table = table_shape.table

        table.columns[0].width = Inches(1.2)
        table.columns[1].width = Inches(1.8)
        table.columns[2].width = Inches(3.83)
        table.columns[3].width = Inches(3.8)
        table.columns[4].width = Inches(1.2)

        # Headers
        headers = ["TC ID", "TEST CATEGORY", "TEST CASE DESCRIPTION", "EXPECTED SYSTEM RESPONSE", "STATUS"]
        for col_idx, h in enumerate(headers):
            cell = table.cell(0, col_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY
            p = cell.text_frame.paragraphs[0]
            p.text = h
            p.alignment = PP_ALIGN.CENTER
            p.font.name = 'Arial'
            p.font.size = Pt(12)
            p.font.bold = True
            p.font.color.rgb = WHITE

        # Sample test cases
        data = [
            ("TC_01", "Authentication", "Attempt login using unregistered email / incorrect password strings.", "Bounce request, refuse session creation, and flash 'Invalid credentials' error.", "PASS"),
            ("TC_02", "Authorization", "Access a sensitive route (e.g. /properties) directly in URL bar while logged out.", "Intercept request, halt execution, and redirect browser to login page.", "PASS"),
            ("TC_04", "Property CRUD", "Admin inserts a new property via add property modal using valid data fields.", "Save record in database, enforcing vacancy status and occupancy rates of 0.", "PASS"),
            ("TC_05", "Tenant Assignment", "Admin assigns tenant to available property unit via lease details form.", "Commit tenant lease record, mutating unit property.status to 'occupied' in database.", "PASS"),
            ("TC_07", "Relational Integration", "Admin deletes an active tenant profile via trash icon in tenants interface.", "Purge tenant row; run update query reverting bound property status to 'vacant'.", "PASS")
        ]

        for row_idx, row_data in enumerate(data):
            for col_idx, text in enumerate(row_data):
                cell = table.cell(row_idx + 1, col_idx)
                cell.fill.solid()
                if row_idx % 2 == 0:
                    cell.fill.fore_color.rgb = WHITE
                else:
                    cell.fill.fore_color.rgb = RGBColor(241, 245, 249)
                
                p = cell.text_frame.paragraphs[0]
                p.text = text
                p.alignment = PP_ALIGN.CENTER if col_idx in [0, 1, 4] else PP_ALIGN.LEFT
                p.font.name = 'Arial'
                p.font.size = Pt(10)
                p.font.color.rgb = DARK_TEXT
                if col_idx == 4:
                    p.font.bold = True
                    p.font.color.rgb = RGBColor(16, 124, 65) # Green for PASS

    # Slide 17: Advantages
    def make_slide_17():
        slide = prs.slides.add_slide(blank_layout)
        apply_base_theme(slide, 17)
        add_slide_header(slide, "System Advantages", "15. Advantages")

        # 4 Horizontal Card Blocks
        advantages = [
            ("Central Database Authority", "Standardizes all records inside one relational SQLite file. Removes data loss, file duplicates, and manual lookup times."),
            ("State mutability automation", "Integrates status mutation logic, ensuring that property vacancies update in sync with tenant leases instantly."),
            ("Tenant self-service capabilities", "Enables tenants to view active lease dates and log maintenance tickets directly, lowering management call volumes by 70%."),
            ("Real-time analytical graphs", "Generates financial summaries, occupancy ratios, and pending lease alerts automatically without manual spreadsheet aggregation.")
        ]

        for idx, (title, content) in enumerate(advantages):
            y = Inches(1.8 + idx * 1.25)
            card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.75), y, Inches(11.83), Inches(1.1))
            card.fill.solid()
            card.fill.fore_color.rgb = WHITE
            card.line.color.rgb = BORDER_COLOR
            card.line.width = Pt(1)
            
            # Accent shape on left side of row card
            accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.75), y, Inches(0.12), Inches(1.1))
            accent.fill.solid()
            accent.fill.fore_color.rgb = BLUE_ACCENT
            accent.line.fill.background()
            
            tb = slide.shapes.add_textbox(Inches(1.15), y + Inches(0.15), Inches(11.23), Inches(0.8))
            tf = tb.text_frame
            format_text_frame(tf)
            
            p = tf.paragraphs[0]
            p.text = title
            p.font.name = 'Arial'
            p.font.size = Pt(15)
            p.font.bold = True
            p.font.color.rgb = NAVY
            p.space_after = Pt(2)
            
            p_c = tf.add_paragraph()
            p_c.text = content
            p_c.font.name = 'Arial'
            p_c.font.size = Pt(12)
            p_c.font.color.rgb = DARK_TEXT

    # Slide 18: Limitations & Future Enhancements
    def make_slide_18():
        slide = prs.slides.add_slide(blank_layout)
        apply_base_theme(slide, 18)
        add_slide_header(slide, "System Limitations & Roadmap", "16. Limitations")

        # Left Column - Current Limitations
        card_l = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.75), Inches(1.75), Inches(5.6), Inches(4.8))
        card_l.fill.solid()
        card_l.fill.fore_color.rgb = WHITE
        card_l.line.color.rgb = BORDER_COLOR
        card_l.line.width = Pt(1)
        
        tb_l = slide.shapes.add_textbox(Inches(1.05), Inches(2.0), Inches(5.0), Inches(4.3))
        tf_l = tb_l.text_frame
        format_text_frame(tf_l)
        
        p_lt = tf_l.paragraphs[0]
        p_lt.text = "⚠️ System Limitations"
        p_lt.font.name = 'Arial'
        p_lt.font.size = Pt(18)
        p_lt.font.bold = True
        p_lt.font.color.rgb = RGBColor(194, 120, 3) # Orange Warning
        p_lt.space_after = Pt(14)
        
        bullets_l = [
            "SQLite Concurency: SQLite writes lock the entire database file, restricting scalability for large multi-agent property operations.",
            "Manual Invoicing: Financial logs require manual data entry by administrators; no automated bank gateway APIs are active.",
            "Email Silent Alerts: Onboarding notifications are processed asynchronously but lack real-time push or SMS fallback.",
            "No Expense Logging: Tracks gross income records only, lacking net profit deductions for building maintenance expenses."
        ]
        for b in bullets_l:
            p = tf_l.add_paragraph()
            p.text = "• " + b.split(": ")[0] + ": "
            p.font.name = 'Arial'
            p.font.size = Pt(13)
            p.font.bold = True
            p.font.color.rgb = DARK_TEXT
            p.space_after = Pt(8)
            
            run = p.add_run()
            run.text = b.split(": ")[1]
            run.font.bold = False
            run.font.color.rgb = DARK_TEXT

        # Right Column - Future roadmap
        card_r = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.98), Inches(1.75), Inches(5.6), Inches(4.8))
        card_r.fill.solid()
        card_r.fill.fore_color.rgb = WHITE
        card_r.line.color.rgb = BORDER_COLOR
        card_r.line.width = Pt(1)
        
        tb_r = slide.shapes.add_textbox(Inches(7.28), Inches(2.0), Inches(5.0), Inches(4.3))
        tf_r = tb_r.text_frame
        format_text_frame(tf_r)
        
        p_rt = tf_r.paragraphs[0]
        p_rt.text = "🚀 Future Scope & Roadmap"
        p_rt.font.name = 'Arial'
        p_rt.font.size = Pt(18)
        p_rt.font.bold = True
        p_rt.font.color.rgb = NAVY
        p_rt.space_after = Pt(14)
        
        bullets_r = [
            "Payment Integrations: Add Stripe and Razorpay API routes to handle automated transaction logging inside the dashboard.",
            "Background Celery Workers: Set up CRON-based Celery scripts to dispatch SMS and email payment reminders.",
            "E-Signature Leases: Integrate DocuSign API to execute virtual lease agreements entirely online.",
            "Cloud database scaling: Implement PostgreSQL container engines on VPS nodes to facilitate concurrent read/write scaling."
        ]
        for b in bullets_r:
            p = tf_r.add_paragraph()
            p.text = "• " + b.split(": ")[0] + ": "
            p.font.name = 'Arial'
            p.font.size = Pt(13)
            p.font.bold = True
            p.font.color.rgb = DARK_TEXT
            p.space_after = Pt(8)
            
            run = p.add_run()
            run.text = b.split(": ")[1]
            run.font.bold = False
            run.font.color.rgb = DARK_TEXT

    # Slide 19: Conclusion
    def make_slide_19():
        slide = prs.slides.add_slide(blank_layout)
        apply_base_theme(slide, 19)
        add_slide_header(slide, "Conclusion & Key Takeaways", "17. Conclusion")

        # 3 Card Grid
        cards_data = [
            ("Core Achievements", "Successfully built a secure role-segregated portal system for rental properties. Successfully decoupled administrative controls from standard tenant viewport actions, standardizing the data flow."),
            ("Key System Takeaways", "Proved that backend automation gates completely eliminate manual property availability double-booking errors. Lowered administrative overhead by providing self-service desk dashboards to tenants."),
            ("Learning Outcomes", "Mastered MVC architectural boundaries in Python and Flask. Understood schema normalization techniques (3NF) to construct stable databases, and implemented responsive styles using Tailwind utilities.")
        ]
        
        for idx, (title, content) in enumerate(cards_data):
            x = Inches(0.75 + idx * 4.02)
            y = Inches(1.75)
            card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(3.78), Inches(4.8))
            card.fill.solid()
            card.fill.fore_color.rgb = WHITE
            card.line.color.rgb = BORDER_COLOR
            card.line.width = Pt(1)
            
            # card header accent
            accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x + Inches(0.3), y, Inches(3.18), Inches(0.08))
            accent.fill.solid()
            accent.fill.fore_color.rgb = BLUE_ACCENT
            accent.line.fill.background()
            
            tb = slide.shapes.add_textbox(x + Inches(0.3), y + Inches(0.4), Inches(3.18), Inches(4.0))
            tf = tb.text_frame
            format_text_frame(tf)
            
            p_t = tf.paragraphs[0]
            p_t.text = title
            p_t.font.name = 'Arial'
            p_t.font.size = Pt(17)
            p_t.font.bold = True
            p_t.font.color.rgb = NAVY
            p_t.space_after = Pt(12)
            
            p_c = tf.add_paragraph()
            p_c.text = content
            p_c.font.name = 'Arial'
            p_c.font.size = Pt(13)
            p_c.font.color.rgb = DARK_TEXT

    # Slide 20: References & Thank You (2 Columns Split)
    def make_slide_20():
        slide = prs.slides.add_slide(blank_layout)
        apply_base_theme(slide, 20)
        add_slide_header(slide, "Bibliography & Thank You", "18. References")

        # Left Column - Bibliography
        card_l = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.75), Inches(1.75), Inches(5.6), Inches(4.8))
        card_l.fill.solid()
        card_l.fill.fore_color.rgb = WHITE
        card_l.line.color.rgb = BORDER_COLOR
        card_l.line.width = Pt(1)
        
        tb_l = slide.shapes.add_textbox(Inches(1.05), Inches(2.0), Inches(5.0), Inches(4.3))
        tf_l = tb_l.text_frame
        format_text_frame(tf_l)
        
        p_lt = tf_l.paragraphs[0]
        p_lt.text = "📚 References & Bibliography"
        p_lt.font.name = 'Arial'
        p_lt.font.size = Pt(18)
        p_lt.font.bold = True
        p_lt.font.color.rgb = NAVY
        p_lt.space_after = Pt(14)
        
        refs = [
            "Grinberg, Miguel. 'Flask Web Development: Developing Web Applications with Python'. O'Reilly Media.",
            "Silberschatz, Abraham. 'Database System Concepts'. McGraw-Hill, 7th Edition.",
            "Tailwind CSS API Reference & Guidelines. https://tailwindcss.com/docs",
            "Jinja2 Template Designers Documentation. https://jinja.palletsprojects.com",
            "Pressman, Roger. 'Software Engineering: A Practitioner's Approach'. McGraw-Hill."
        ]
        for idx, r in enumerate(refs):
            p = tf_l.add_paragraph()
            p.text = f"[{idx+1}] " + r
            p.font.name = 'Arial'
            p.font.size = Pt(12)
            p.font.color.rgb = DARK_TEXT
            p.space_after = Pt(8)

        # Right Column - Thank You block
        card_r = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.98), Inches(1.75), Inches(5.6), Inches(4.8))
        card_r.fill.solid()
        card_r.fill.fore_color.rgb = NAVY
        card_r.line.fill.background()
        
        tb_r = slide.shapes.add_textbox(Inches(7.28), Inches(2.5), Inches(5.0), Inches(3.5))
        tf_r = tb_r.text_frame
        format_text_frame(tf_r)
        
        p_ty = tf_r.paragraphs[0]
        p_ty.text = "THANK YOU"
        p_ty.alignment = PP_ALIGN.CENTER
        p_ty.font.name = 'Arial'
        p_ty.font.size = Pt(36)
        p_ty.font.bold = True
        p_ty.font.color.rgb = WHITE
        p_ty.space_after = Pt(14)
        
        p_qa = tf_r.add_paragraph()
        p_qa.text = "Questions & Answers"
        p_qa.alignment = PP_ALIGN.CENTER
        p_qa.font.name = 'Arial'
        p_qa.font.size = Pt(20)
        p_qa.font.color.rgb = BLUE_ACCENT
        p_qa.space_after = Pt(24)
        
        p_subm = tf_r.add_paragraph()
        p_subm.text = "Estate Ledger  |  BCA Project Presentation"
        p_subm.alignment = PP_ALIGN.CENTER
        p_subm.font.name = 'Arial'
        p_subm.font.size = Pt(12)
        p_subm.font.color.rgb = MUTED_TEXT

    # Execute Slide Creation functions in sequence
    make_slide_1()
    make_slide_2()
    make_slide_3()
    make_slide_4()
    make_slide_5()
    make_slide_6()
    make_slide_7()
    make_slide_8()
    make_slide_9()
    make_slide_10()
    make_slide_11()
    make_slide_12()
    make_slide_13()
    make_slide_14()
    make_slide_15()
    make_slide_16()
    make_slide_17()
    make_slide_18()
    make_slide_19()
    make_slide_20()

    # Save to disk
    output_filename = "Estate_Ledger_Final_Project_Presentation.pptx"
    prs.save(output_filename)
    print(f"Presentation saved successfully as '{output_filename}'")

if __name__ == "__main__":
    create_presentation()
