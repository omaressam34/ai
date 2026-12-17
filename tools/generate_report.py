"""Generate the AI course project report PDF from the project assets."""

from pathlib import Path

from PIL import Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image as ReportImage,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "AI_Project_Report.pdf"
SCREENSHOT = ROOT / "docs" / "screenshots" / "gameplay.png"

NAVY = colors.HexColor("#102033")
BLUE = colors.HexColor("#0EA5E9")
PALE = colors.HexColor("#EAF4FA")
INK = colors.HexColor("#172333")
MUTED = colors.HexColor("#566579")
GRID = colors.HexColor("#D6E0EA")


def make_styles():
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="CoverTitle",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=27,
            leading=34,
            textColor=NAVY,
            alignment=TA_CENTER,
            spaceAfter=12,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CoverSubtitle",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=13,
            leading=19,
            textColor=MUTED,
            alignment=TA_CENTER,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Section",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=17,
            leading=22,
            textColor=NAVY,
            spaceBefore=8,
            spaceAfter=9,
            keepWithNext=True,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Subsection",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=11.5,
            leading=15,
            textColor=BLUE,
            spaceBefore=7,
            spaceAfter=4,
            keepWithNext=True,
        )
    )
    styles.add(
        ParagraphStyle(
            name="BodyTextCustom",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=9.3,
            leading=14,
            textColor=INK,
            spaceAfter=6,
            alignment=TA_LEFT,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Small",
            parent=styles["BodyTextCustom"],
            fontSize=8,
            leading=11,
            textColor=MUTED,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Cell",
            parent=styles["BodyTextCustom"],
            fontSize=8.2,
            leading=11,
            spaceAfter=0,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CellHeader",
            parent=styles["Cell"],
            fontName="Helvetica-Bold",
            textColor=colors.white,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CellLabel",
            parent=styles["Cell"],
            fontName="Helvetica-Bold",
            textColor=NAVY,
        )
    )
    return styles


def para(text, style):
    return Paragraph(text, style)


def make_table(rows, widths, header=True):
    table = Table(rows, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.45, GRID),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]
    if header:
        commands += [
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ]
        if len(rows) > 1:
            commands.append(("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE]))
    table.setStyle(TableStyle(commands))
    return table


def add_page_chrome(canvas, doc):
    canvas.saveState()
    width, height = A4
    canvas.setFillColor(NAVY)
    canvas.rect(0, height - 0.18 * inch, width, 0.18 * inch, fill=1, stroke=0)
    if doc.page > 1:
        canvas.setStrokeColor(GRID)
        canvas.line(doc.leftMargin, 0.48 * inch, width - doc.rightMargin, 0.48 * inch)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(MUTED)
        canvas.drawString(doc.leftMargin, 0.31 * inch, "EELU Artificial Intelligence Project")
        canvas.drawRightString(width - doc.rightMargin, 0.31 * inch, f"Page {doc.page}")
    canvas.restoreState()


def build_report():
    if not SCREENSHOT.exists():
        raise FileNotFoundError(f"Gameplay screenshot not found: {SCREENSHOT}")

    styles = make_styles()
    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        rightMargin=0.68 * inch,
        leftMargin=0.68 * inch,
        topMargin=0.58 * inch,
        bottomMargin=0.68 * inch,
        title="Thief and Police AI Course Project",
        author="EELU AI Project Team",
    )
    story = []

    story += [Spacer(1, 0.75 * inch), para("EELU Artificial Intelligence Project", styles["CoverSubtitle"])]
    story += [Spacer(1, 0.35 * inch), para("Thief and Police", styles["CoverTitle"])]
    story += [para("A Grid Chase Game Using A* Search", styles["CoverSubtitle"])]
    story += [Spacer(1, 0.5 * inch)]
    cover_info = [
        [para("Course", styles["CellLabel"]), para("Artificial Intelligence", styles["Cell"])],
        [para("Term", styles["CellLabel"]), para("Fall 2026-2027", styles["Cell"])],
        [para("Team", styles["CellLabel"]), para("Complete the member names and roles before submission.", styles["Cell"])],
        [para("Application", styles["CellLabel"]), para("Python 3.10+ with Tkinter", styles["Cell"])],
    ]
    story.append(make_table(cover_info, [1.35 * inch, 4.9 * inch], header=False))
    story += [Spacer(1, 0.42 * inch)]
    story.append(
        para(
            "This report describes the game objective, A* search, system design, operation, sample interactions, and verification results.",
            styles["CoverSubtitle"],
        )
    )
    story.append(PageBreak())

    story.append(para("1. Project Idea and Objective", styles["Section"]))
    story.append(
        para(
            "Thief and Police is a small graphical game built to demonstrate an informed search algorithm in an interactive application. The player moves around a randomly generated grid, collects eight coins, and avoids two police officers. The officers use A* to plan routes toward the player and an interception point.",
            styles["BodyTextCustom"],
        )
    )
    story.append(para("Game rules", styles["Subsection"]))
    for text in [
        "The player starts at the upper-left corner of a 15 by 21 grid.",
        "Two officers start at fixed positions on the right side of the board.",
        "The player uses the arrow keys to collect all eight coins and win.",
        "The police begin moving after the player's first valid move. Collision with an officer ends the game.",
        "Each new game creates a different wall layout while keeping all open cells reachable.",
    ]:
        story.append(para(f"- {text}", styles["BodyTextCustom"]))

    story.append(para("2. Algorithms Used", styles["Section"]))
    story.append(
        para(
            "A* is a best-first graph search algorithm. For each candidate cell n, it evaluates f(n) = g(n) + h(n), where g(n) is the number of steps from the officer's start and h(n) is the Manhattan-distance estimate to the target. On this four-direction grid, Manhattan distance is admissible because it never exceeds the number of moves required when walls are ignored.",
            styles["BodyTextCustom"],
        )
    )
    story.append(
        para(
            "The implementation stores candidate cells in a min-priority queue, tracks the best known cost to each cell, and records predecessor links to reconstruct the shortest path. Walls are excluded from the graph. In the worst case, the search explores much of the finite grid; with a binary heap its upper bound is O((V + E) log V) time and O(V) auxiliary space, where V is the number of walkable cells and E is the number of adjacent-cell connections.",
            styles["BodyTextCustom"],
        )
    )
    story.append(para("Two pursuit targets", styles["Subsection"]))
    story.append(
        para(
            "Officer 1 targets the player's current cell. Officer 2 targets a point up to four walkable steps ahead in the player's last movement direction. Both officers independently compute a path with A*. This is simple pursuit behavior; the officers do not coordinate to avoid each other or guarantee a capture.",
            styles["BodyTextCustom"],
        )
    )

    story.append(para("3. System Design", styles["Section"]))
    design_rows = [
        [para("Component", styles["CellHeader"]), para("Responsibility", styles["CellHeader"])],
        [para("Tkinter GUI", styles["Cell"]), para("Displays the board, status, difficulty options, and controls; receives keyboard input.", styles["Cell"])],
        [para("Map generator", styles["Cell"]), para("Places random walls and checks connectivity before accepting a map.", styles["Cell"])],
        [para("Game controller", styles["Cell"]), para("Moves the player, collects coins, schedules police turns, and checks win/loss conditions.", styles["Cell"])],
        [para("A* pathfinder", styles["Cell"]), para("Finds a shortest path from each officer to its current target, avoiding walls.", styles["Cell"])],
        [para("Renderer", styles["Cell"]), para("Draws cells, walls, coins, characters, and the officers' planned paths.", styles["Cell"])],
    ]
    story.append(make_table(design_rows, [1.45 * inch, 4.8 * inch]))
    story.append(Spacer(1, 7))
    story.append(
        para(
            "Main loop: keyboard input -> validate player move -> collect a coin -> update game state -> schedule police turn -> run A* for each officer -> move officers one step -> redraw the board.",
            styles["BodyTextCustom"],
        )
    )

    story.append(para("4. Implementation and Requirements", styles["Section"]))
    impl_rows = [
        [para("Item", styles["CellHeader"]), para("Details", styles["CellHeader"])],
        [para("Language", styles["Cell"]), para("Python 3.10 or later.", styles["Cell"])],
        [para("GUI", styles["Cell"]), para("Tkinter (Tcl/Tk), included with the standard Python installer on Windows when selected.", styles["Cell"])],
        [para("Other packages", styles["Cell"]), para("None required by the game. heapq, random, itertools, and typing are Python standard-library modules.", styles["Cell"])],
        [para("Source", styles["Cell"]), para("main.py contains the GUI, game controller, map generator, and pathfinding implementation.", styles["Cell"])],
    ]
    story.append(make_table(impl_rows, [1.45 * inch, 4.8 * inch]))
    story.append(para("Run instructions", styles["Subsection"]))
    story.append(
        para(
            "1. Install Python 3.10+ with Tcl/Tk support.<br/>2. Open a terminal in the project directory.<br/>3. Run: <font name='Courier'>python main.py</font><br/>4. Use the arrow keys to move, select a chase speed, and press New Game to restart.",
            styles["BodyTextCustom"],
        )
    )

    story.append(para("5. Input and Output Samples", styles["Section"]))
    sample_rows = [
        [para("Input / event", styles["CellHeader"]), para("Expected output", styles["CellHeader"])],
        [para("Press Right when the cell is open.", styles["Cell"]), para("The player moves one cell right; a coin is removed if present; the police chase is scheduled.", styles["Cell"])],
        [para("Press an arrow toward a wall or outside the grid.", styles["Cell"]), para("The move is ignored and the game state stays unchanged.", styles["Cell"])],
        [para("Select Hard.", styles["Cell"]), para("The police movement interval becomes 220 ms (Easy: 450 ms; Medium: 320 ms).", styles["Cell"])],
        [para("Collect the eighth coin.", styles["Cell"]), para("The status displays: 'You escaped with all the coins!'", styles["Cell"])],
        [para("An officer reaches the player's cell.", styles["Cell"]), para("The status displays: 'Caught! The police got you.'", styles["Cell"])],
    ]
    story.append(make_table(sample_rows, [2.15 * inch, 4.1 * inch]))
    story.append(para("6. Testing Results", styles["Section"]))
    story.append(
        para(
            "The project includes a repeatable unittest suite. The recorded run completed six tests successfully: shortest valid A* route, start-equals-goal, unreachable target, connectivity of 20 seeded random maps, interception target stopping at a wall, and difficulty-level ordering. The game source also passed Python bytecode compilation. These checks cover core logic; they are not a substitute for a team demonstration of interactive gameplay on the submission computer.",
            styles["BodyTextCustom"],
        )
    )
    result_rows = [
        [para("Check", styles["CellHeader"]), para("Result", styles["CellHeader"])],
        [para("Python compile check", styles["Cell"]), para("Passed", styles["Cell"])],
        [para("Unit tests", styles["Cell"]), para("6 passed, 0 failed", styles["Cell"])],
        [para("Random-map connectivity", styles["Cell"]), para("20 deterministic seeds passed", styles["Cell"])],
        [para("GUI screenshot", styles["Cell"]), para("Captured from a live game window after player movement and one police update.", styles["Cell"])],
    ]
    story.append(make_table(result_rows, [2.0 * inch, 4.25 * inch]))

    story.append(PageBreak())
    story.append(para("7. Gameplay Screenshot", styles["Section"]))
    story.append(
        para(
            "The screenshot shows the English interface, randomized board, coin counter, collected-coin state, and the current A* paths of both police officers.",
            styles["BodyTextCustom"],
        )
    )
    with Image.open(SCREENSHOT) as image:
        pixel_width, pixel_height = image.size
    available_width = A4[0] - doc.leftMargin - doc.rightMargin
    max_height = 7.9 * inch
    scale = min(available_width / pixel_width, max_height / pixel_height)
    story.append(ReportImage(str(SCREENSHOT), width=pixel_width * scale, height=pixel_height * scale))
    story.append(Spacer(1, 5))
    story.append(para("Figure 1. Live gameplay after the player moved and the officers advanced along their planned paths.", styles["Small"]))

    story.append(PageBreak())
    story.append(para("8. Team Members and Contributions", styles["Section"]))
    story.append(
        para(
            "The course allows teams of three to five students and requires each member's actual role to be listed. Complete this table with the real team information and make sure each member can explain their contribution during the oral questions.",
            styles["BodyTextCustom"],
        )
    )
    member_rows = [[para("Student name", styles["CellHeader"]), para("Actual contribution", styles["CellHeader"])]]
    for _ in range(5):
        member_rows.append([para(" ", styles["Cell"]), para(" ", styles["Cell"])])
    member_table = Table(
        member_rows,
        colWidths=[2.1 * inch, 4.15 * inch],
        rowHeights=[0.32 * inch] + [0.46 * inch] * 5,
        repeatRows=1,
        hAlign="LEFT",
    )
    member_table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("GRID", (0, 0), (-1, -1), 0.45, GRID),
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE]),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    story.append(member_table)

    story.append(para("9. Limitations and Conclusion", styles["Section"]))
    story.append(
        para(
            "The game is a local educational application. It does not use networking or persist scores. The officers plan independently and do not coordinate their movement. A* returns a shortest path to each officer's current target, but the player's future movement can change that target on the next turn. The interface and search routine are intentionally small enough to explain during the course demonstration.",
            styles["BodyTextCustom"],
        )
    )
    story.append(
        para(
            "The project demonstrates how state-space search can drive visible agent behavior in a working game. Before submission, the team should fill in its names and contributions, run the application on the final packaging computer, and create the RAR archive with the complete source and this report.",
            styles["BodyTextCustom"],
        )
    )

    doc.build(story, onFirstPage=add_page_chrome, onLaterPages=add_page_chrome)
    print(f"Created {OUTPUT}")


if __name__ == "__main__":
    build_report()
