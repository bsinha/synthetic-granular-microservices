#!/usr/bin/env python3
"""Generate synthetic business, technical design, and SRE documents."""

from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "landscape-manifest.yaml"
DISCOVERY = ROOT / "discovery-pack.yaml"
OUT = ROOT / "docs" / "generated"


def bullets(items):
    return "\n".join(f"- {item}" for item in items) if items else "- None declared"


def markdown_table(headers, rows):
    def cell(value):
        return str(value).replace("|", "\\|").replace("\n", "<br>")
    lines = ["| " + " | ".join(cell(value) for value in headers) + " |",
             "| " + " | ".join("---" for _ in headers) + " |"]
    lines.extend("| " + " | ".join(cell(value) for value in row) + " |" for row in rows)
    return "\n".join(lines)


PALETTE = {
    "ink": "#183247", "muted": "#5E7485", "paper": "#F7FAFC", "white": "#FFFFFF",
    "border": "#CBD8E1", "blue": "#DCEBFA", "blue_edge": "#3973A5",
    "teal": "#D8F0EA", "teal_edge": "#28806D", "violet": "#E9E2F6",
    "violet_edge": "#7356A5", "amber": "#F9E9CB", "amber_edge": "#A86B16",
    "rose": "#F7E0E2", "rose_edge": "#AB5861", "line": "#718798",
}


def load_font(size, bold=False):
    font_name = "arialbd.ttf" if bold else "arial.ttf"
    font_path = Path("C:/Windows/Fonts") / font_name
    if font_path.exists():
        return ImageFont.truetype(str(font_path), size)
    return ImageFont.load_default()


def draw_arrow(draw, start, end, color, width=4, dashed=False):
    x1, y1 = start
    x2, y2 = end
    if dashed:
        import math
        length = math.hypot(x2 - x1, y2 - y1)
        if length == 0:
            return
        ux, uy = (x2 - x1) / length, (y2 - y1) / length
        position = 0
        while position < max(0, length - 18):
            finish = min(position + 12, length - 18)
            draw.line((x1 + ux * position, y1 + uy * position, x1 + ux * finish, y1 + uy * finish), fill=color, width=width)
            position += 20
    else:
        draw.line((x1, y1, x2, y2), fill=color, width=width)
    import math
    angle = math.atan2(y2 - y1, x2 - x1)
    size = 15
    left = (x2 - size * math.cos(angle - 0.48), y2 - size * math.sin(angle - 0.48))
    right = (x2 - size * math.cos(angle + 0.48), y2 - size * math.sin(angle + 0.48))
    draw.polygon([(x2, y2), left, right], fill=color)


def rectangle_edge_points(source_box, target_box):
    sx, sy = (source_box[0] + source_box[2]) / 2, (source_box[1] + source_box[3]) / 2
    tx, ty = (target_box[0] + target_box[2]) / 2, (target_box[1] + target_box[3]) / 2
    dx, dy = tx - sx, ty - sy
    source_scale = min((source_box[2] - source_box[0]) / (2 * abs(dx)) if dx else float("inf"),
                       (source_box[3] - source_box[1]) / (2 * abs(dy)) if dy else float("inf"))
    target_scale = min((target_box[2] - target_box[0]) / (2 * abs(dx)) if dx else float("inf"),
                       (target_box[3] - target_box[1]) / (2 * abs(dy)) if dy else float("inf"))
    return (sx + dx * source_scale, sy + dy * source_scale), (tx - dx * target_scale, ty - dy * target_scale)


def draw_routed_arrow(draw, points, color, width=3):
    for start, end in zip(points, points[1:-1]):
        draw.line((*start, *end), fill=color, width=width)
    draw_arrow(draw, points[-2], points[-1], color, width=width)


def draw_service_card(draw, box, service, font, small_font, fill=None, outline=None):
    x1, y1, x2, y2 = box
    draw.rounded_rectangle(box, radius=17, fill=fill or PALETTE["blue"], outline=outline or PALETTE["blue_edge"], width=3)
    draw.text((x1 + 16, y1 + 13), service["id"], font=font, fill=PALETTE["ink"])
    detail = f"HTTP :{service['port']}    |    {service['database']}"
    draw.text((x1 + 16, y1 + 49), detail, font=small_font, fill=PALETTE["muted"])


def render_diagrams(landscape, output_dir):
    """Render logical and local physical architecture views as PNG images."""
    output_dir.mkdir(parents=True, exist_ok=True)
    services = landscape["services"]
    by_id = {service["id"]: service for service in services}
    contexts = list(landscape.get("target_bounded_contexts", []))
    assigned = {sid for context in contexts for sid in context["services"]}
    unassigned = [service["id"] for service in services if service["id"] not in assigned]
    if unassigned:
        contexts.append({"name": "Supporting Capabilities", "services": unassigned})
    fills = ["blue", "teal", "violet", "amber", "rose"]
    outlines = ["blue_edge", "teal_edge", "violet_edge", "amber_edge", "rose_edge"]
    title_font, context_font = load_font(44, True), load_font(24, True)
    card_font, body_font, small_font = load_font(21, True), load_font(19), load_font(17)

    # Logical view: bounded-context lanes with directed, declared call relationships.
    lane_w, margin, gap = 440, 65, 30
    logical_w = margin * 2 + len(contexts) * lane_w + (len(contexts) - 1) * gap
    max_services = max(len(context["services"]) for context in contexts)
    logical_h = max(440, 185 + max_services * 132 + 80)
    logical = Image.new("RGB", (logical_w, logical_h), PALETTE["paper"])
    ld = ImageDraw.Draw(logical)
    ld.text((margin, 35), "Logical architecture", font=title_font, fill=PALETTE["ink"])
    ld.text((margin, 100), "Service boundaries grouped by target bounded context  |  arrows show caller → declared dependency", font=body_font, fill=PALETTE["muted"])
    positions = {}
    for index, context in enumerate(contexts):
        x = margin + index * (lane_w + gap)
        y1, y2 = 155, logical_h - 38
        ld.rounded_rectangle((x, y1, x + lane_w, y2), radius=22, fill=PALETTE[fills[index % len(fills)]], outline=PALETTE[outlines[index % len(outlines)]], width=3)
        ld.text((x + 20, y1 + 18), context["name"], font=context_font, fill=PALETTE["ink"])
        for row, service_id in enumerate(context["services"]):
            card = (x + 24, y1 + 65 + row * 132, x + lane_w - 24, y1 + 65 + row * 132 + 92)
            positions[service_id] = card
    # Place connections behind nodes so service boxes remain legible.
    for service in services:
        target_box = positions[service["id"]]
        for dependency in service.get("depends_on", []):
            if dependency not in positions:
                continue
            dependency_box = positions[dependency]
            source, target = rectangle_edge_points(target_box, dependency_box)
            draw_arrow(ld, source, target, PALETTE["line"], width=3)
    for context in contexts:
        for service_id in context["services"]:
            draw_service_card(ld, positions[service_id], by_id[service_id], card_font, small_font)
    logical_path = output_dir / "logical-architecture.png"
    logical.save(logical_path, optimize=True)

    # Physical view: one local Spring Boot process per configured port and a
    # shared MySQL endpoint containing the manifest's named databases.
    physical_w, physical_h = 2220, 1800
    physical = Image.new("RGB", (physical_w, physical_h), PALETTE["paper"])
    pd = ImageDraw.Draw(physical)
    pd.text((65, 35), "Physical topology — local configuration", font=title_font, fill=PALETTE["ink"])
    pd.text((65, 100), "Declared local processes and JDBC targets; production hosting topology is not present in the source data", font=body_font, fill=PALETTE["muted"])
    pd.rounded_rectangle((55, 155, 1625, 1710), radius=26, fill="#EEF3F7", outline=PALETTE["border"], width=4)
    pd.text((85, 175), "Developer host / local runtime", font=context_font, fill=PALETTE["ink"])
    # Context bands, two cards per row.
    service_positions = {}
    current_y = 230
    card_w, card_h, row_gap = 600, 82, 18
    for index, context in enumerate(contexts):
        count = len(context["services"])
        rows = (count + 1) // 2
        panel_h = 56 + rows * (card_h + row_gap) + 12
        pd.rounded_rectangle((82, current_y, 1595, current_y + panel_h), radius=16, fill=PALETTE[fills[index % len(fills)]], outline=PALETTE[outlines[index % len(outlines)]], width=2)
        pd.text((102, current_y + 12), context["name"], font=load_font(20, True), fill=PALETTE["ink"])
        for position, service_id in enumerate(context["services"]):
            col, row = position % 2, position // 2
            x = 105 + col * 735
            y = current_y + 48 + row * (card_h + row_gap)
            service_positions[service_id] = (x, y, x + card_w, y + card_h)
        current_y += panel_h + 15
    # MySQL endpoint and database nodes on the right.
    database_services = {}
    for service in services:
        database_services.setdefault(service["database"], []).append(service["id"])
    db_x1, db_x2 = 1690, 2160
    pd.rounded_rectangle((1660, 155, 2190, 1710), radius=26, fill=PALETTE["white"], outline=PALETTE["teal_edge"], width=4)
    pd.text((1695, 180), "MySQL endpoint", font=context_font, fill=PALETTE["ink"])
    pd.text((1695, 220), "localhost:3306", font=body_font, fill=PALETTE["muted"])
    db_positions = {}
    db_top, db_gap, db_h = 290, 178, 105
    for index, (database, owners) in enumerate(database_services.items()):
        y1 = db_top + index * db_gap
        y2 = y1 + db_h
        db_positions[database] = (db_x1, y1, db_x2, y2)
        pd.rounded_rectangle((db_x1, y1, db_x2, y2), radius=17, fill=PALETTE["teal"], outline=PALETTE["teal_edge"], width=3)
        pd.text((db_x1 + 18, y1 + 15), database, font=load_font(22, True), fill=PALETTE["ink"])
        table_count = sum(len(by_id[sid]["tables"]) for sid in owners)
        service_word = "service" if len(owners) == 1 else "services"
        table_word = "table" if table_count == 1 else "tables"
        pd.text((db_x1 + 18, y1 + 53), f"{len(owners)} {service_word} · {table_count} declared {table_word}", font=small_font, fill=PALETTE["muted"])
    for service in services:
        box = service_positions[service["id"]]
        target_box = db_positions[service["database"]]
        start = (box[2], (box[1] + box[3]) // 2)
        end = (target_box[0], (target_box[1] + target_box[3]) // 2)
        draw_arrow(pd, start, end, PALETTE["teal_edge"], width=3)
    for context in contexts:
        context_index = contexts.index(context)
        for service_id in context["services"]:
            draw_service_card(pd, service_positions[service_id], by_id[service_id], card_font, small_font,
                              PALETTE[fills[context_index % len(fills)]], PALETTE[outlines[context_index % len(outlines)]])
    # Arrow labels are kept in a dedicated legend instead of on top of links.
    pd.line((90, 1750, 155, 1750), fill=PALETTE["teal_edge"], width=4)
    pd.polygon([(155, 1750), (140, 1742), (140, 1758)], fill=PALETTE["teal_edge"])
    pd.text((170, 1733), "JDBC connection; multiple services may use the same database", font=body_font, fill=PALETTE["muted"])
    physical_path = output_dir / "physical-topology.png"
    physical.save(physical_path, optimize=True)
    return logical_path, physical_path


def wrap_for_width(draw, text, font, width):
    words = text.split()
    lines, current = [], ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if current and draw.textlength(candidate, font=font) > width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def draw_wrapped(draw, text, box, font, fill, line_spacing=5):
    x, y, width, height = box
    lines = wrap_for_width(draw, text, font, width)
    line_height = font.size + line_spacing
    max_lines = max(1, height // line_height)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip(" .,;:") + "…"
    draw.multiline_text((x, y), "\n".join(lines), font=font, fill=fill, spacing=line_spacing)


def render_business_architecture(landscape, business, output_path):
    """Render a layered business architecture from synthetic discovery inputs."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    services = landscape["services"]
    capability_members = {item["id"]: item["services"] for item in business["capabilities"]}
    domains = [
        {"id": "customer-management", "title": "Customer Management", "fill": "blue", "edge": "blue_edge",
         "functions": "Identity & KYC · Address · Contact · Preferences · Status"},
        {"id": "account-management", "title": "Account Management", "fill": "teal", "edge": "teal_edge",
         "functions": "Account servicing · Rules & limits · Lifecycle"},
        {"id": "payments", "title": "Payments", "fill": "violet", "edge": "violet_edge",
         "functions": "Initiation · Validation · Execution · Status · Ledger"},
        {"id": "risk-and-compliance", "title": "Risk & Compliance", "fill": "amber", "edge": "amber_edge",
         "functions": "Risk scoring · Compliance checks · FICA records"},
        {"id": "customer-notifications", "title": "Customer Notifications", "fill": "rose", "edge": "rose_edge",
         "functions": "Customer contact · Payment status communications"},
    ]
    for domain in domains:
        domain["services"] = capability_members.get(domain["id"], [])
        if domain["id"] == "customer-notifications":
            domain["services"] = [service["id"] for service in services if service["id"] == "notification-service"]
        domain["tables"] = [table for service in services if service["id"] in domain["services"] for table in service["tables"]]

    width, height = 2400, 2220
    image = Image.new("RGB", (width, height), PALETTE["paper"])
    draw = ImageDraw.Draw(image)
    title_font, band_font = load_font(44, True), load_font(24, True)
    card_font, body_font, small_font = load_font(21, True), load_font(18), load_font(15)
    draw.text((62, 34), "Logical business architecture", font=title_font, fill=PALETTE["ink"])
    draw.text((64, 99), "EuroSA Bank · synthetic scenario · user needs connected to value streams, capabilities, information and service realization", font=body_font, fill=PALETTE["muted"])

    # Layer 1 — stakeholder and engagement boundary.
    draw.rounded_rectangle((52, 150, 2348, 390), radius=22, fill=PALETTE["white"], outline=PALETTE["border"], width=3)
    draw.text((76, 165), "1  STAKEHOLDERS & ENGAGEMENT", font=band_font, fill=PALETTE["ink"])
    actor_boxes = [(88, 222, 648, 294), (1752, 222, 2312, 294)]
    for box, label, desc in zip(actor_boxes,
                                ["Retail customer", "Bank operations / compliance staff"],
                                ["Initiates onboarding and payment journeys", "Supports onboarding review and compliance work"]):
        draw.rounded_rectangle(box, radius=14, fill="#F1F5F8", outline=PALETTE["border"], width=2)
        draw.text((box[0] + 15, box[1] + 10), label, font=card_font, fill=PALETTE["ink"])
        draw.text((box[0] + 15, box[1] + 43), desc, font=small_font, fill=PALETTE["muted"])
    # Render channel touchpoints as assumptions, using dashed outlines to distinguish them from discovered components.
    def dashed_outline(box, color):
        x1, y1, x2, y2 = box
        for x in range(x1, x2, 18):
            draw.line((x, y1, min(x + 10, x2), y1), fill=color, width=2)
            draw.line((x, y2, min(x + 10, x2), y2), fill=color, width=2)
        for y in range(y1, y2, 18):
            draw.line((x1, y, x1, min(y + 10, y2)), fill=color, width=2)
            draw.line((x2, y, x2, min(y + 10, y2)), fill=color, width=2)
    # Two distinct conceptual channels; actual channels are not described in source data.
    channel_boxes = [(760, 222, 1490, 294), (910, 308, 1640, 370)]
    for box, label in zip(channel_boxes, ["Customer digital channel†", "Internal operations interface†"]):
        draw.rounded_rectangle(box, radius=14, fill="#FBFCFD")
        dashed_outline(box, PALETTE["muted"])
        draw.text((box[0] + 17, box[1] + 20), label, font=card_font, fill=PALETTE["ink"])
    draw_arrow(draw, (648, 258), (760, 258), PALETTE["line"], 3)
    draw_arrow(draw, (1752, 258), (1640, 339), PALETTE["line"], 3)

    # Layer 2 — value streams and business journeys.
    draw.rounded_rectangle((52, 415, 2348, 805), radius=22, fill=PALETTE["white"], outline=PALETTE["border"], width=3)
    draw.text((76, 430), "2  VALUE STREAMS & BUSINESS JOURNEYS", font=band_font, fill=PALETTE["ink"])
    draw_routed_arrow(draw, [(790, 294), (790, 405), (1050, 470)], PALETTE["line"])
    draw_routed_arrow(draw, [(1490, 260), (1680, 260), (1680, 405), (2080, 470)], PALETTE["line"])
    draw_routed_arrow(draw, [(1640, 339), (1690, 390), (1880, 470)], PALETTE["muted"])
    journey_boxes = [(78, 480, 1168, 770), (1232, 480, 2322, 770)]
    journeys = business["journeys"]
    journey_titles = {"customer-onboarding": "Customer onboarding", "domestic-payment": "Domestic payment"}
    journey_steps = {
        "customer-onboarding": ["Capture identity", "Capture address & contact", "Assess compliance", "Record customer status"],
        "domestic-payment": ["Submit payment", "Validate request", "Check account rules", "Execute payment", "Post ledger entry", "Update status", "Notify customer"],
    }
    journey_domain_map = {"customer-onboarding": [0, 3], "domestic-payment": [1, 2, 4]}
    for journey, box in zip(journeys, journey_boxes):
        x1, y1, x2, y2 = box
        draw.rounded_rectangle(box, radius=18, fill="#F9FBFD", outline=PALETTE["blue_edge"], width=2)
        draw.text((x1 + 18, y1 + 14), journey_titles.get(journey["id"], journey["id"].title()), font=card_font, fill=PALETTE["ink"])
        draw.text((x1 + 18, y1 + 49), journey["outcome"], font=small_font, fill=PALETTE["muted"])
        steps = journey_steps[journey["id"]]
        gap = 10
        inner_w = x2 - x1 - 36
        step_w = (inner_w - gap * (len(steps) - 1)) // len(steps)
        sy1, sy2 = y1 + 96, y1 + 204
        for index, step in enumerate(steps):
            sx1 = x1 + 18 + index * (step_w + gap)
            sx2 = sx1 + step_w
            draw.rounded_rectangle((sx1, sy1, sx2, sy2), radius=11, fill=PALETTE["blue"], outline=PALETTE["blue_edge"], width=2)
            draw.text((sx1 + 8, sy1 + 8), f"{index + 1:02d}", font=small_font, fill=PALETTE["blue_edge"])
            draw_wrapped(draw, step, (sx1 + 8, sy1 + 32, step_w - 16, 66), small_font, PALETTE["ink"])
        supported_domains = " · ".join(domains[index]["title"] for index in journey_domain_map[journey["id"]])
        draw.text((x1 + 18, y1 + 222), "Capabilities: " + supported_domains, font=small_font, fill=PALETTE["muted"])

    # Layer 3 — capability domains; service group membership is declared, sub-capability labels are inferred.
    domain_left, domain_gap = 68, 16
    domain_w = (2264 - 4 * domain_gap) // 5
    cap_top, cap_bottom = 850, 1210
    for index, domain in enumerate(domains):
        x1 = domain_left + index * (domain_w + domain_gap)
        x2 = x1 + domain_w
        domain["x1"], domain["x2"] = x1, x2
        draw.rounded_rectangle((x1, cap_top, x2, cap_bottom), radius=18, fill=PALETTE[domain["fill"]], outline=PALETTE[domain["edge"]], width=3)
        draw.text((x1 + 16, cap_top + 17), domain["title"], font=card_font, fill=PALETTE["ink"])
        draw_wrapped(draw, domain["functions"], (x1 + 16, cap_top + 62, domain_w - 32, 85), body_font, PALETTE["ink"])
        service_word = "service" if len(domain["services"]) == 1 else "services"
        count_text = f"{len(domain['services'])} realizing {service_word}"
        draw.text((x1 + 16, cap_bottom - 42), count_text, font=small_font, fill=PALETTE["muted"])
    draw.text((72, 816), "3  BUSINESS CAPABILITY DOMAINS", font=band_font, fill=PALETTE["ink"])

    # Layer 4 — business information represented in the landscape's declared table names.
    draw.rounded_rectangle((52, 1230, 2348, 1420), radius=22, fill=PALETTE["white"], outline=PALETTE["border"], width=3)
    draw.text((76, 1244), "4  BUSINESS INFORMATION (CONCEPTS DERIVED FROM DECLARED TABLES)", font=band_font, fill=PALETTE["ink"])
    for domain in domains:
        x1, x2 = domain["x1"], domain["x2"]
        draw.rounded_rectangle((x1, 1292, x2, 1394), radius=13, fill="#FBFCFD", outline=PALETTE[domain["edge"]], width=2)
        draw.text((x1 + 12, 1299), domain["title"], font=load_font(14, True), fill=PALETTE[domain["edge"]])
        draw_wrapped(draw, " · ".join(table.replace("_", " ").title() for table in domain["tables"]),
                     (x1 + 12, 1324, domain_w - 24, 60), small_font, PALETTE["ink"])

    # Layer 5 — service realization, grouped under the same business domains.
    draw.rounded_rectangle((52, 1440, 2348, 1952), radius=22, fill=PALETTE["white"], outline=PALETTE["border"], width=3)
    draw.text((76, 1453), "5  APPLICATION SERVICE REALIZATION (MAPPINGS INFERRED FROM SERVICE NAMES)", font=band_font, fill=PALETTE["ink"])
    service_title = {
        "customer-identity-service": "Identity & KYC records", "customer-address-service": "Customer address data",
        "customer-contact-service": "Customer contact details", "customer-preference-service": "Customer preferences",
        "customer-status-service": "Customer lifecycle status", "account-service": "Account records",
        "account-rules-service": "Account rules & overdraft limits", "account-lifecycle-service": "Account lifecycle events",
        "payment-initiation-service": "Payment request capture", "payment-validation-service": "Payment validation results",
        "payment-execution-service": "Payment execution records", "payment-status-service": "Payment status records",
        "ledger-service": "Ledger entries", "risk-assessment-service": "Risk scores",
        "compliance-service": "Compliance checks & FICA", "notification-service": "Customer notifications",
    }
    for domain in domains:
        x1, x2 = domain["x1"], domain["x2"]
        draw.rounded_rectangle((x1, 1500, x2, 1925), radius=16, fill=PALETTE[domain["fill"]], outline=PALETTE[domain["edge"]], width=2)
        draw.text((x1 + 14, 1505), domain["title"], font=load_font(15, True), fill=PALETTE[domain["edge"]])
        service_ids = domain["services"]
        card_h, gap = 65, 7
        for row, service_id in enumerate(service_ids):
            y1 = 1532 + row * (card_h + gap)
            svc = next(service for service in services if service["id"] == service_id)
            draw.rounded_rectangle((x1 + 10, y1, x2 - 10, y1 + card_h), radius=10, fill=PALETTE["white"], outline=PALETTE["border"], width=1)
            draw.text((x1 + 19, y1 + 7), service_id, font=small_font, fill=PALETTE["ink"])
            draw_wrapped(draw, service_title.get(service_id, "Business service"), (x1 + 19, y1 + 32, domain_w - 38, 25), load_font(14), PALETTE["muted"])
    # Domain alignment and the capability-to-information arrows encode traceability.
    for domain in domains:
        cx = (domain["x1"] + domain["x2"]) // 2
        draw_arrow(draw, (cx, cap_bottom + 4), (cx, 1288), PALETTE[domain["edge"]], width=3)

    # Layer 6 — outcomes and contextual constraints.
    draw.rounded_rectangle((52, 1972, 2348, 2170), radius=22, fill="#183247", outline="#183247", width=2)
    draw.text((76, 1987), "6  BUSINESS OUTCOMES & CONTEXT", font=band_font, fill=PALETTE["white"])
    outcomes = [
        "Customer can be onboarded with identity, contact and regional checks recorded",
        "Payment journey is validated, executed, ledger-recorded and status-tracked",
        "Customer receives payment status communication; EU / ZA and EUR / ZAR define scenario scope",
    ]
    out_gap = 20
    out_w = (2240 - 2 * out_gap) // 3
    for index, outcome in enumerate(outcomes):
        x1 = 80 + index * (out_w + out_gap)
        draw.rounded_rectangle((x1, 2040, x1 + out_w, 2140), radius=13, fill="#29475D", outline="#7795A8", width=2)
        draw_wrapped(draw, outcome, (x1 + 15, 2057, out_w - 30, 70), body_font, PALETTE["white"])
    draw.text((70, 2180), "Inputs: service inventory, capability membership and tables. Assumptions: stakeholder roles, † channels, expanded journey stages, sub-capabilities, risks, measures and service responsibilities.", font=small_font, fill=PALETTE["muted"])
    image.save(output_path, optimize=True)
    return output_path


def main():
    landscape = yaml.safe_load(MANIFEST.read_text(encoding="utf-8"))
    discovery = yaml.safe_load(DISCOVERY.read_text(encoding="utf-8"))["discovery_stages"]
    services = landscape["services"]
    bank = landscape["bank"]

    business = discovery["business_discovery"]
    service_by_id = {service["id"]: service for service in services}
    stakeholder_rows = [
        (actor["name"], actor["interest"])
        for actor in business["stakeholder_model"]["actors"]
    ]
    capability_rows = []
    information_rows = []
    for detail in business["capability_details"]:
        capability = next(item for item in business["capabilities"] if item["id"] == detail["id"])
        teams = sorted({service_by_id[sid].get("team", "Unassigned") for sid in capability["services"]})
        capability_rows.append((
            detail["id"].replace("-", " ").title(), detail["description"], detail["business_value"],
            detail["accountable_team"], ", ".join(f"`{sid}`" for sid in capability["services"]),
            ", ".join(teams),
        ))
        table_names = [table for sid in capability["services"] for table in service_by_id[sid]["tables"]]
        information_rows.append((
            detail["id"].replace("-", " ").title(), ", ".join(f"`{table}`" for table in table_names),
            ", ".join(sorted({service_by_id[sid]["database"] for sid in capability["services"]})),
        ))
    journey_sections = []
    for journey in business["journeys"]:
        detail = business["journey_details"][journey["id"]]
        stage_rows = [
            (index, stage["name"], stage["capability"].replace("-", " ").title(),
             f"`{stage['service']}`", stage["business_output"], stage["exception"])
            for index, stage in enumerate(detail["stages"], start=1)
        ]
        journey_sections.append(f"""### {journey['id'].replace('-', ' ').title()}

**Customer/business outcome:** {journey['outcome']}

| Journey attribute | Description |
|---|---|
| Trigger | {detail['trigger']} |
| Preconditions | {detail['preconditions']} |
| Completion | {detail['completion']} |

**Modeled stage sequence:** {' → '.join(f"`{stage['service']}`" for stage in detail['stages'])}

{markdown_table(['#', 'Business stage', 'Capability', 'Service realization', 'Business output', 'Exception / unresolved policy'], stage_rows)}

**Candidate measures:** {', '.join(detail['measures'])}. Definitions, baseline, target, and accountable owner are not yet agreed.
""")
    measure_rows = [
        (measure["name"], measure["definition"], measure["business_use"], "TBD", "TBD")
        for measure in business["business_measures"]["candidates"]
    ]
    risk_rows = [(risk["observation"], risk["impact"], risk["response"]) for risk in business["business_risks"]]
    question_rows = [(item["area"].replace("-", " ").title(), item["question"]) for item in business["assumptions_and_open_questions"]]
    database_groups = {}
    for service in services:
        database_groups.setdefault(service["database"], []).append(service["id"])
    footprint_rows = [(", ".join(bank["regions"]), ", ".join(bank["currencies"]), "Region-to-currency mapping not specified")]
    render_business_architecture(
        landscape, business, OUT / "business" / "diagrams" / "logical-business-architecture.png"
    )
    business_doc = f"""# Business Overview — {bank['name']}

> **Document status:** {business['document_status']}. This is a synthetic, assumption-led business architecture baseline, not a description of a real bank, approved product policy, or compliance position.

## 1. Executive summary

{business['executive_summary']}

### Business purpose

{business['purpose']}

### Value proposition

- **For customers:** {business['value_proposition']['customer']}
- **For the bank:** {business['value_proposition']['bank']}

### Business objectives

{bullets(business['business_objectives'])}

### Scenario footprint

{markdown_table(['Regions listed', 'Currencies listed', 'Relationship in source data'], footprint_rows)}

The repository lists the regions and currencies independently. It does not define which currency is valid in each region or specify product availability.

## 2. Logical business architecture

The diagram traces the modeled stakeholder needs through user journeys, capability domains, business information, and service realization. The source inputs identify the service inventory and high-level journeys; stakeholder roles, channels, sub-capability labels, and the mapping of business responsibility to each service are hypotheses for review.

![Layered logical business architecture](diagrams/logical-business-architecture.png)

[Open full-size logical business architecture diagram](diagrams/logical-business-architecture.png)

## 3. Stakeholders and engagement model

The following roles form an illustrative stakeholder model for the two journeys. They are not confirmed users, organizational roles, personas, or access-control groups.

{markdown_table(['Stakeholder', 'Primary interest in the modeled service'], stakeholder_rows)}

**Conceptual channel touchpoints:** {', '.join(business['stakeholder_model']['channels']['items'])}. {business['stakeholder_model']['channels']['status']}

### Intended service experience

The customer-facing thread connects customer profile capture with a comprehensible payment outcome. The internal operating thread supports evidence review, exception investigation, and payment reconciliation. The current service inventory does not define screens, workflow queues, accessibility requirements, customer support procedures, or staff permissions for either thread.

## 4. Scope and boundaries

### In scope

{bullets(business['scope']['in_scope'])}

### Out of scope

{bullets(business['scope']['out_of_scope'])}

## 5. Value streams and business journeys

The journeys below describe intended business progression. Service references show proposed technical realization from the synthetic discovery inputs; they do not mean that the code implements the business step.

{chr(10).join(journey_sections)}

### Cross-journey handoffs

- Customer identity and contact context are reused by account, risk/compliance, and notification scenarios.
- Account data and rules inform the payment validation path.
- Payment execution, ledger recording, status tracking, and customer communication form a single customer outcome, even though the technical responsibilities are distributed.
- No explicit business handoff contract, escalation SLA, customer remediation path, or system-of-record rule is supplied.

## 6. Business capability architecture and accountability

Capability ownership below is proposed from the synthetic service-team mapping. Service membership is declared in the discovery pack; capability descriptions and business value are curated scenario content.

{markdown_table(['Capability', 'Business responsibility', 'Business value', 'Proposed accountable team', 'Realizing services', 'Teams in manifest'], capability_rows)}

## 7. Business operating model

{business['operating_model']['statement']}

### Cross-capability responsibilities

{bullets(business['operating_model']['cross_capability_responsibilities'])}

### Proposed accountability boundaries

- **Customer squad:** customer identity, KYC, address, contact, preference, and lifecycle records.
- **Account squad:** account representation, account rules and limits, and lifecycle events.
- **Payments squad:** payment request/validation/execution/status plus ledger record responsibilities.
- **Risk squad:** risk assessment and compliance record responsibilities, including the synthetic ZA FICA scenario.
- **Platform squad:** customer notification capability; its business delivery policy and channel contracts remain undefined.

Team names come from the manifest; capability membership comes from the discovery pack. Responsibility summaries are inferred and require product, operations, and control-owner agreement.

## 8. Business information and stewardship

The following concepts are inferred from the synthetic table inventory. This inventory does not establish authoritative ownership, retention, data quality, or permitted use.

{markdown_table(['Capability area', 'Declared tables represented as business information', 'Configured databases'], information_rows)}

### Data-sharing implications

{chr(10).join(f"- **`{database}`** is shared by {len(owners)} service(s): " + ", ".join(f"`{owner}`" for owner in owners) + "." for database, owners in database_groups.items() if len(owners) > 1) or '- No shared database is declared.'}

The landscape intentionally shares customer, account, and payment databases across multiple services. Business decisions are still needed for record authority, stewardship, correction rights, auditability, retention, privacy classification, and downstream propagation when a record changes.

## 9. Business policy and regional context

### Declared scenario constraints

{bullets(business['business_rules']['declared_scenario_constraints'])}

### Policy questions requiring owners

{bullets(business['business_rules']['proposed_policy_questions'])}

EU/ZA and FICA references are discovery prompts only. They do not establish regulatory applicability, compliance, data residency, screening requirements, or legally sufficient controls.

## 10. Business outcomes and candidate measures

Candidate measures provide a starting point for business agreement. The source material includes no event definitions, baseline, target, reporting cadence, or accountable metric owner.

{markdown_table(['Candidate measure', 'Proposed definition', 'Decision it could inform', 'Baseline', 'Target'], measure_rows)}

## 11. Business risks and implications

{markdown_table(['Observed landscape signal', 'Potential business impact', 'Proposed response for discovery'], risk_rows)}

Impacts are reasoned implications of the synthetic architecture, not observed incidents or quantified losses.

## 12. Assumptions, dependencies, and open decisions

{markdown_table(['Area', 'Question to resolve'], question_rows)}

### Material dependencies

- Business policy must define onboarding evidence, customer status transitions, payment eligibility, limits, and exception outcomes.
- Operations must define who handles incomplete onboarding, uncertain payment execution, ledger mismatches, and customer complaints.
- Compliance and legal stakeholders must confirm regional obligations and evidence retention before any real-world interpretation.
- Product owners must define supported channels, customer segments, service expectations, and customer-facing status language.
- Data owners must define source-of-truth boundaries across shared databases and agree record access and change responsibilities.

## 13. Evidence, confidence, and limitations

| Content | Basis | Confidence |
|---|---|---|
| Service names, teams, dependencies, ports, databases, and table names | `landscape-manifest.yaml` | Declared synthetic inventory |
| High-level journeys, outcomes, regions, and currencies | `discovery-pack.yaml` | Synthetic scenario inputs |
| Business roles, channels, sub-capabilities, measures, and operating responsibilities | Curated assumptions in `discovery-pack.yaml` | Proposed; requires business validation |
| Service-level behavior and policy execution | Generated service stubs | Not evidenced; controllers and data models are scaffolding |

All example people, records, payments, and outcomes must remain fabricated. This document supports architecture exploration and does not constitute a product specification, operational procedure, legal opinion, or compliance attestation.
"""

    service_rows = ["| Service | Capability team | Port | Database / tables | Dependencies |", "|---|---|---:|---|---|"]
    for svc in services:
        service_rows.append(
            f"| `{svc['id']}` | {svc.get('team', 'Unassigned')} | {svc['port']} | `{svc['database']}` / {', '.join(f'`{t}`' for t in svc['tables'])} | {', '.join(f'`{d}`' for d in svc.get('depends_on', [])) or '—'} |"
        )
    database_rows = ["| Database | Services | Tables |", "|---|---|---|"]
    grouped = {}
    for svc in services:
        row = grouped.setdefault(svc["database"], {"services": [], "tables": []})
        row["services"].append(svc["id"])
        row["tables"].extend(svc["tables"])
    for database, values in grouped.items():
        database_rows.append(f"| `{database}` | {', '.join(f'`{s}`' for s in values['services'])} | {', '.join(f'`{t}`' for t in values['tables'])} |")
    app = discovery["application_discovery"]
    code = discovery["code_discovery"]
    integration = discovery["integration_discovery"]
    diagram_dir = OUT / "technical-design" / "diagrams"
    logical_path, physical_path = render_diagrams(landscape, diagram_dir)
    logical_diagram = "![Logical architecture grouped by bounded context](diagrams/logical-architecture.png)\n\n[Open full-size logical architecture diagram](diagrams/logical-architecture.png)"
    physical_diagram = "![Physical topology showing local service processes and MySQL databases](diagrams/physical-topology.png)\n\n[Open full-size physical topology diagram](diagrams/physical-topology.png)"
    interface_rows = ["| Interface | Contract / address | Notes |", "|---|---|---|"]
    for service in services:
        interface_rows.append(f"| `{service['id']}` | HTTP :{service['port']}; `{code['api_contract_pattern']}` | Health: `{app['service_defaults']['health_path']}` |")
    smell_rows = [f"- `{service['id']}`: {', '.join(f'`{smell}`' for smell in service.get('smells', []))}" for service in services if service.get("smells")]
    capability_by_service = {}
    for capability in business["capabilities"]:
        for service_id in capability["services"]:
            capability_by_service[service_id] = capability["id"].replace("-", " ").title()
    component_rows = []
    data_detail_rows = []
    downstream_rows = []
    for service in services:
        service_id = service["id"]
        dependencies = service.get("depends_on", [])
        component_rows.append((
            f"`{service_id}`", capability_by_service.get(service_id, "Supporting"),
            service.get("team", "Unassigned"), str(service["port"]),
            ", ".join(f"`{item}`" for item in dependencies) or "—",
            f"`{service['database']}`",
        ))
        downstream_rows.append((
            f"`{service_id}`", ", ".join(f"`{item}`" for item in dependencies) or "None",
            ", ".join(f"`http://localhost:{service_by_id[item]['port']}`" for item in dependencies) or "None",
        ))
        all_tables = service["tables"]
        generated_table = all_tables[0] if all_tables else "None"
        extra_tables = [table for table in all_tables if table != generated_table]
        data_detail_rows.append((
            f"`{service_id}`", f"`{service['database']}`", ", ".join(f"`{table}`" for table in all_tables),
            f"`{generated_table}`", ", ".join(f"`{table}`" for table in extra_tables) or "None",
        ))
    shared_database_rows = [
        (f"`{database}`", ", ".join(f"`{owner}`" for owner in owners))
        for database, values in grouped.items()
        if len(owners := values["services"]) > 1
    ]
    database_topology_rows = [
        (f"`{database}`", ", ".join(f"`{owner}`" for owner in values["services"]),
         ", ".join(f"`{table}`" for table in values["tables"]))
        for database, values in grouped.items()
    ]
    service_smell_rows = [
        (f"`{service['id']}`", ", ".join(f"`{smell}`" for smell in service.get("smells", [])))
        for service in services if service.get("smells")
    ]
    api_template_rows = [
        ("Health/readiness placeholder", "`GET /api/health`", "Controller returns service name and `UP`; this does not verify downstream or database health."),
        ("Collection read placeholder", "`GET /api/<resource>`", "Returns a static placeholder list; no repository query is implemented."),
        ("Create placeholder", "`POST /api/<resource>`", "Returns a static created marker; request data is not persisted and default Spring response is 200, despite OpenAPI declaring 201."),
    ]
    technical_doc = f"""# System Architecture and Design — {bank['name']}

> **Document status:** Generated system architecture and design baseline for a synthetic POC. Facts are drawn from the manifest, discovery pack, generated module files, and generator template. Proposed controls are labeled as recommendations; no production deployment or banking behavior is implied.

## 1. Document control and purpose

| Attribute | Value |
|---|---|
| System | {bank['name']} synthetic granular service estate |
| Architecture type | Intentionally over-decomposed Java/Spring Boot microservice POC |
| Primary use | Architecture discovery, migration analysis, decomposition and data-coupling exercises |
| Service inventory | {len(services)} Spring Boot modules, {len(grouped)} named MySQL databases |
| Runtime baseline | {app['runtime']['language']} {app['runtime']['java_version']}, {app['runtime']['framework']}, Maven |
| Source of truth | `landscape-manifest.yaml` for topology; `discovery-pack.yaml` for discovery assumptions |
| Generation | Regenerate from current workspace inputs with `python scripts/generate_discovery_docs.py` |

This document describes the current repository artifact and distinguishes it from a production target architecture. The code is scaffolding; where the manifest, OpenAPI files, configuration, and Java implementation differ, the difference is called out.

## 2. Executive architecture summary

The repository models a fictional retail-bank estate split into 16 independently named service modules across customer management, account management, payments, risk/compliance, and notification support. Each module is configured as a standalone Spring Boot process with its own HTTP port and a JDBC URL naming one of seven MySQL databases. The manifest declares synchronous service dependencies; each module's `application.yml` contains corresponding localhost downstream URLs.

The implemented runtime is substantially thinner than the declared architecture: controllers return placeholder maps/lists, the POST handler does not persist requests, and there is no generated HTTP client or service orchestration code. The generated JPA entity and V1 SQL file represent only the first table listed for each service. MySQL is therefore a local scaffolding dependency, not evidence of a complete data-backed application.

### Key architecture characteristics

| Area | Current design | Assessment |
|---|---|---|
| Service boundaries | 16 small modules mapped to 5 target bounded contexts plus notification support | Deliberately granular; validate cohesion before treating boundaries as target architecture |
| Communication | HTTP/JSON and manifest-declared synchronous dependencies | Configured URLs exist; outbound calls are not implemented in generated controllers |
| Persistence | Spring Data JPA and MySQL driver; 7 database names on local MySQL | Several databases are shared across services; schemas are placeholder-level |
| Deployment | One locally runnable Spring Boot module per service | No container, orchestrator, gateway, CI/CD, HA, or production network topology is provided |
| Security | Development credentials and no generated security middleware | Not production safe; authentication and authorization are discovery prompts only |
| Reliability | Proposed targets exist in discovery inputs | Not measured or implemented; no telemetry or failure-handling policy is included |

## 3. Scope, system context, and boundaries

### In scope

- Customer identity/profile, account/rules/lifecycle, payment lifecycle, ledger, risk, compliance, and notification service scaffolding.
- Service names, ports, teams, declared database/table mapping, and `depends_on` edges in the manifest.
- HTTP endpoint skeletons, local runtime configuration, JPA entity/SQL generation pattern, and current implementation gaps.

### Explicitly outside the repository boundary

- Customer, staff, mobile/web channel, API gateway, identity provider, external payment rail, clearing/settlement partner, fraud platform, and enterprise data platform implementations.
- Production network zoning, deployment manifests, secrets management, load balancing, autoscaling, backup/restore, disaster recovery, and release automation.
- Complete domain policies, authorization rules, contracts, error model, transaction boundaries, and regulatory control evidence.

### System context

The service landscape has no declared ingress or external integration. A caller is assumed to reach a service directly over its configured HTTP port in local development. The business overview contains illustrative people and channels, but those are not implemented runtime components.

## 4. Logical architecture

Target bounded contexts are sourced from the manifest. `notification-service` is not included in one of those target context lists and is shown as supporting capability. Arrows in the diagram point from a calling service to a declared dependency.

{logical_diagram}

### Context responsibilities and service membership

{markdown_table(['Target context', 'Service membership'], [(context['name'], ', '.join(f"`{sid}`" for sid in context['services'])) for context in landscape.get('target_bounded_contexts', [])] + [('Supporting capability', '`notification-service`')])}

These are analysis groupings, not evidence that the current source code has cohesive domain models. Shared databases and cross-context dependencies are retained intentionally as migration-analysis smells.

## 5. Runtime and physical architecture

The diagram reflects checked-in local configuration: each service has a configured HTTP port; database URLs point to `localhost:3306/<database>`. It is a developer-host view, not a production deployment design.

{physical_diagram}

### Process and network model

- Service process: standalone Spring Boot application launched from its own Maven module.
- Service listener: HTTP, with ports 8101–8116 as assigned in the manifest.
- Database endpoint: MySQL at `localhost:3306`; database name selected per service configuration.
- East-west intent: HTTP/JSON dependencies declared by `depends_on` and repeated in `eurosa.downstream` configuration.
- No gateway, ingress, broker, service mesh, external provider, TLS termination point, or production network segment is declared.

### Runtime technology and module layout

| Concern | Repository implementation |
|---|---|
| Language/runtime | Java 17 |
| Framework | Spring Boot 3.3.4 (parent version in each `pom.xml`) |
| Build | Maven; one `pom.xml` per service, no root multi-module POM |
| Web | `spring-boot-starter-web`; annotation-driven REST controller |
| Persistence | `spring-boot-starter-data-jpa`, MySQL Connector/J runtime driver |
| Boilerplate | Lombok optional dependency |
| Source structure | `granular-services/<service-id>/src/main/java/com/eurosa/bank/<service-id-without-hyphens>/` |
| Runtime config | `src/main/resources/application.yml` |
| API description | Per-module `openapi.yaml`, version 3.0.3 |
| Schema artifact | `src/main/resources/db/migration/V1__init.sql` |

## 6. Service and component catalog

{markdown_table(['Service component', 'Capability grouping', 'Team', 'Port', 'Declared dependencies', 'Database'], component_rows)}

### Per-service data mapping and generation coverage

The manifest lists intended tables. The generator creates one entity and one `CREATE TABLE` statement from the first table only. Additional manifest tables are not represented by the current per-service V1 SQL or generated entity.

{markdown_table(['Service', 'Database', 'Manifest tables', 'Generated V1/entity table', 'Declared but not generated here'], data_detail_rows)}

### Code component pattern

Each module contains `ServiceApplication` as the Spring Boot entry point, a `ServiceController` under `/api`, one minimal JPA entity, `application.yml`, `openapi.yaml`, and a V1 SQL file. There are no generated service/use-case classes, repositories, DTOs, domain policies, outbound clients, or controller-to-persistence wiring. This pattern is appropriate only as synthetic scaffolding.

## 7. Interfaces and integration design

### HTTP contract pattern

The current OpenAPI files are generated skeletons. Resource name is derived from the service ID by removing `-service` and replacing remaining hyphens with underscores.

{markdown_table(['Operation', 'Path pattern', 'Current behavior and contract gap'], api_template_rows)}

OpenAPI declares POST as `201 Created`, while the generated Spring controller returns a plain map without `ResponseEntity` or `@ResponseStatus`, so Spring's default response is 200. The specification has no schemas, parameters, error responses, security scheme, idempotency contract, pagination, or versioning policy.

### Declared downstream configuration

{markdown_table(['Calling service', 'Declared dependencies', 'Configured local downstream base URLs'], downstream_rows)}

These are configuration entries only. The generated controllers do not read `eurosa.downstream`, issue HTTP requests, apply timeouts, or implement the integration graph. Consequently, the payment and onboarding sequences in discovery materials are conceptual flows rather than executable end-to-end behavior.

### Interaction rules to define before implementation

- Define caller/callee ownership, request/response schemas, versioning, error vocabulary, correlation, authentication, and compatibility policy.
- Set connection and response timeouts per dependency; bound retries and restrict retries to operations whose idempotency semantics are explicit.
- Define payment idempotency keys, duplicate handling, status transitions, uncertain execution outcomes, and ledger reconciliation.
- Decide whether high-coupling synchronous calls should remain synchronous or move to durable asynchronous integration; no broker is currently declared.

## 8. Data architecture and persistence

### Database topology

{markdown_table(['Database', 'Service owners in manifest', 'Declared tables'], database_topology_rows)}

### Shared database relationships

{markdown_table(['Shared database', 'Services configured against it'], shared_database_rows)}

The current topology contradicts strict database-per-service ownership for customer, account, and payment domains. It is an explicit architecture smell. Cross-service schema changes can create coordinated release and access-control coupling even where HTTP modules are separate.

### Persistence implementation and migration caveats

- `spring.jpa.hibernate.ddl-auto` is set to `update`, so Hibernate may mutate schema at application startup.
- JDBC URLs include `createDatabaseIfNotExist=true`, `useSSL=false`, `allowPublicKeyRetrieval=true`, and `serverTimezone=UTC` for local development.
- SQL files use a Flyway-like directory/name, but the POM does not include Flyway. They are not automatically applied by a Flyway runtime in this generated module.
- Entity models contain only an auto-generated `Long id` and a generic `String name`; they do not model actual banking records, keys, relationships, constraints, audit columns, or lifecycle history.
- The generated POST controller does not persist to JPA. Database connectivity is configured but business persistence is not wired into requests.
- No backup, retention, encryption-at-rest, residency, data classification, or restore behavior is declared.

## 9. Configuration and deployment

### Configuration contract

| Property | Current source/default | Notes |
|---|---|---|
| HTTP port | `server.port`, fixed per service in `application.yml` | Port allocation is local and static |
| Application name | `spring.application.name`, service ID | Used for Spring application identity |
| JDBC URL | `jdbc:mysql://localhost:3306/<database>...` | Local host assumption; not externally configurable as a full URL |
| DB username | `DB_USERNAME`, fallback `root` | Development-only default |
| DB password | `DB_PASSWORD`, fallback `root` | Plain fallback in generated config; rotate/remove before shared environments |
| Downstream URLs | `eurosa.downstream.<service-id>` | Localhost URLs; no typed configuration client or call implementation is generated |

### Local runbook

1. Start a reachable MySQL instance on `localhost:3306`.
2. Set `DB_USERNAME` and `DB_PASSWORD` for the local instance, or use the development defaults only in an isolated sandbox.
3. Change directory to a service module and run `mvn spring-boot:run`.
4. Query `GET http://localhost:<port>/api/health` for the static controller response.

There is no checked-in `docker-compose.yml` in this repository snapshot, despite the README's reference to one. The service generator also resolves the manifest and output under a `sample-bank/` subdirectory, while the current files are at repository root; run-path alignment is required before relying on regeneration.

### Deployment target status

No deployable infrastructure target is specified. Production placement, replicas, network zones, traffic entry, secrets, resource requests/limits, health probes, rolling deployment policy, database HA, backups, and disaster recovery remain design inputs to obtain. The local physical diagram must not be used as a production topology.

## 10. Security architecture

### Implemented state

- No Spring Security dependency or authentication/authorization filter is generated.
- No OAuth/OIDC configuration, service credential, token validation, role mapping, or API security scheme appears in the contracts.
- Development DB credentials default to root/root and JDBC uses SSL disabled in the generated URL.
- No audit-event implementation, secrets provider, encryption policy, retention control, or dependency scanning configuration is included.

### Required design decisions (proposed)

1. Establish user and service identities, authentication flows, authorization policy, and trust boundaries.
2. Remove hardcoded credential defaults; inject secrets from an approved secret store and rotate them.
3. Define TLS for service/database traffic and encryption-at-rest requirements for each information class.
4. Add input validation, error sanitization, audit events, access review, dependency scanning, and secure build/release controls.
5. Determine privacy, retention, deletion, residency, and regional control requirements with qualified owners; EU/ZA labels alone are not a compliance assessment.

## 11. Quality attributes and cross-cutting design

Targets in the discovery pack are proposals for an exercise, not measured service objectives.

| Quality attribute | Proposed baseline | Design/implementation status |
|---|---|---|
| Availability | {discovery['nfr_discovery']['availability_target']} | No redundancy, health aggregation, or failover is described |
| Internal latency | p95 {discovery['nfr_discovery']['latency_targets']['internal_api_p95_ms']} ms | No telemetry or performance tests included |
| Recovery | RPO {discovery['nfr_discovery']['recovery']['rpo_minutes']} min; RTO {discovery['nfr_discovery']['recovery']['rto_minutes']} min | No backup/restore topology or recovery procedure implemented |
| Resilience | Timeouts, bounded safe retries, circuit breakers, graceful degradation | Not implemented in generated code |
| Observability | Structured logs, correlation ID, service metrics, distributed traces | No instrumentation or collection configuration present |
| Scalability | Stateless API horizontal scaling; database scaling assessed per domain | No deployment manifests or load evidence |

### Resilience and consistency implications

The manifest includes synchronous dependency chains and a distributed transaction smell in payment validation. If implemented literally without timeout and partial-failure policy, a downstream failure could propagate to callers. Payment execution and ledger recording span separate service/database boundaries, so atomicity cannot be assumed. The architecture needs an explicit pending/unknown state, idempotent replay behavior, reconciliation ownership, and customer communication policy before a real payment workflow is implemented.

## 12. Failure modes and design response

| Failure scenario | Current evidence/gap | Required design response |
|---|---|---|
| MySQL unavailable | Services are configured to use MySQL; no health/readiness dependency check is defined | Add readiness semantics, bounded connection behavior, alerts, backup and restore runbook |
| Downstream service unavailable | URLs are configured but no HTTP client/error policy exists | Add timeouts, bounded retry rules, circuit breakers and clear caller-facing errors |
| Payment execution outcome uncertain | No external rail or transaction protocol exists in the POC | Define durable payment state, idempotency, inquiry/reconciliation and escalation procedures |
| Ledger update fails after execution | Execution and ledger are separate services/databases | Define consistency model, retry/outbox or reconciliation mechanism, and operational ownership |
| Notification delivery fails | Notification service has no provider/channel implementation | Define delivery provider, retry schedule, consent, fallback and delivery status semantics |
| Credential exposure | Development credentials are in configuration defaults | Remove defaults, use secret injection, rotate credentials and audit access |

## 13. Architecture risks, smells, and recommended decisions

### Declared service smells

{markdown_table(['Service', 'Manifest smell tags'], service_smell_rows)}

### Prioritized design decisions

| Priority | Decision | Why it matters | Suggested owner |
|---|---|---|---|
| P0 | Define payment consistency and recovery model | Payment, status, and ledger responsibilities are split and currently only conceptual | Payments / operations |
| P0 | Define data ownership and eliminate shared-schema ambiguity | Three domains have multiple services configured to the same database | Domain/data owners |
| P0 | Set security baseline and remove development credentials | No security enforcement is present in generated modules | Security/platform |
| P1 | Validate service boundaries against business capabilities | Many services are intentionally granular and may create operational overhead | Product/domain architecture |
| P1 | Make contracts and status/error semantics explicit | OpenAPI files contain skeleton endpoints only | Service owners |
| P1 | Decide deployment platform and production topology | Only localhost configuration is present | Platform engineering |
| P2 | Add observability and failure testing | No telemetry, SLO evidence, or explicit resilience behavior exists | SRE/service teams |

## 14. Build, test, and generation model

- Each service is an independent Maven project, not an aggregate build.
- The POM includes web, JPA, MySQL runtime driver, Lombok, and the Spring Boot Maven plugin. No explicit test dependency or CI workflow is declared in the service module.
- The service generator is `scripts/generate_granular_services.py`; its current paths point beneath `sample-bank/`, inconsistent with the repository layout.
- The documentation generator is `scripts/generate_discovery_docs.py`; it consumes the root manifest/discovery pack and uses PyYAML and Pillow to render PNG diagrams.
- Generated sources, SQL, and OpenAPI are templates. Regenerating services may overwrite module files, so the source manifest and generator must be treated as authoritative for scaffold changes.

## 15. Traceability and evidence limits

| Architecture statement | Evidence source | Confidence |
|---|---|---|
| Service IDs, ports, teams, dependencies, smells, database/table declarations | `landscape-manifest.yaml` | Declared synthetic data |
| Runtime versions, dependencies, endpoints, controller behavior, entity/migration pattern | Service `pom.xml`, `application.yml`, `openapi.yaml`, Java sources, generator template | Observed in generated scaffold |
| Business flow, proposed NFRs, security prompts | `discovery-pack.yaml` | Synthetic discovery assumptions |
| Production capacity, real banking behavior, actual compliance, availability, recovery | Not present | Unknown; do not infer |

The logical and physical views explain the declared landscape and local config. They are not C4 certification, a production deployment design, or evidence that configured dependencies are invoked by running code.
"""

    nfr = discovery["nfr_discovery"]
    security = discovery["security_discovery"]
    ops = discovery["operational_discovery"]
    sre_doc = f"""# SRE and Operations — {bank['name']} Synthetic Services

> Generated operational baseline for a synthetic POC. Targets below are assumptions for exercises; they are not measured SLOs or implemented guarantees.

## Service level objectives (proposed)

- Availability: {nfr['availability_target']}.
- Health endpoint p95: {nfr['latency_targets']['health_check_p95_ms']} ms.
- Internal API p95: {nfr['latency_targets']['internal_api_p95_ms']} ms.
- Recovery point objective: {nfr['recovery']['rpo_minutes']} minutes; recovery time objective: {nfr['recovery']['rto_minutes']} minutes.

## Reliability practices to implement

{bullets(nfr['resilience'])}

## Observability

{bullets(nfr['observability'])}

## Deployment and local operation

- Deployment unit: {ops['deployment_unit']}.
- Local run: `{ops['local_run']}` (substitute a service ID).
- Local dependencies: {', '.join(ops['local_dependencies'])}.
- Health check: `{ops['health_endpoint']}`.
- Configuration: {ops['configuration']}.
- Release automation: {ops['release']}

## Ownership

{chr(10).join(f"- `{s['id']}`: {s.get('team', 'Unassigned')}" for s in services)}

## Runbooks to create

{bullets(ops['runbooks_to_define'])}

## Security and operational readiness

Controls to assess: {', '.join(security['controls_to_assess'])}. Identity assumptions: human access via {security['identity']['human_access']}; service access via {security['identity']['service_access']}. These are discovery prompts, not assertions that the generated services enforce these controls.

## Risks and gaps

- No production telemetry, incident history, deployment pipeline, or verified SLO evidence is included.
- Synchronous dependency chains can propagate latency and failures; establish timeouts, bounded retries, and circuit breakers before relying on downstream calls.
- Confirm database backup/restore, alert thresholds, escalation paths, and regional data handling before any production use.
"""

    OUT.mkdir(parents=True, exist_ok=True)
    outputs = (
        ("business", "business-overview.md", business_doc),
        ("technical-design", "technical-design.md", technical_doc),
        ("sre", "sre-operations.md", sre_doc),
    )
    for category, name, content in outputs:
        category_dir = OUT / category
        category_dir.mkdir(parents=True, exist_ok=True)
        (category_dir / name).write_text(content.rstrip() + "\n", encoding="utf-8")
    print(f"Generated 3 documents in {OUT}")


if __name__ == "__main__":
    main()
