"""
CISC 121 Project - Move-In Packing Priority with Quick Sort
------------------------------------------------------------
Each item/box has: label, weight_kg, fragility (1-5), priority (1-5).
We compute one "packing score" per item and sort items from HIGHEST score
to LOWEST score with a hand-written Quick Sort (Lomuto partition).
Every important moment of the sort is recorded as a "step" so the user can
replay the algorithm in the Gradio interface.

No built-in sorting (sorted(), list.sort()) is used in this file.
"""

import os
import random
import gradio as gr

COLUMNS = ["label", "weight_kg", "fragility", "priority"]
MAX_ITEMS = 15          # keeps the animation readable on one screen
MAX_WEIGHT = 200        # kg, sanity limit for a single box


# ---------------------------------------------------------------------------
# 1. The scoring rule (the "abstraction" of a box into one number)
# ---------------------------------------------------------------------------
def packing_score(item):
    """Higher score = unload/unpack sooner, so it goes near the truck door.

    priority  x 3 : how soon you need it in the new place (biggest factor)
    fragility x 2 : fragile boxes are loaded last so nothing is stacked on them
    weight / 10   : small bonus so heavy boxes are handled while you're fresh
    """
    return round(3 * item["priority"] + 2 * item["fragility"] + item["weight_kg"] / 10, 2)


# ---------------------------------------------------------------------------
# 2. Input validation: turn the table into a clean list of item dicts
# ---------------------------------------------------------------------------
def is_blank(value):
    text = str(value).strip().lower()
    return value is None or text == "" or text == "nan" or text == "none"


def parse_table(table):
    """Validate the user's table. Raises gr.Error with a helpful message."""
    rows = table.values.tolist() if hasattr(table, "values") else (table or [])
    items = []
    for row_number, row in enumerate(rows, start=1):
        # Skip rows that are completely empty (Gradio often adds one)
        all_blank = True
        for cell in row:
            if not is_blank(cell):
                all_blank = False
        if all_blank:
            continue

        if len(row) < 4:
            raise gr.Error(f"Row {row_number} needs 4 values: label, weight_kg, fragility, priority.")
        label = str(row[0]).strip()
        if is_blank(row[0]):
            raise gr.Error(f"Row {row_number}: the label is empty. Give the box a name, e.g. 'Kitchen 1'.")

        try:
            weight = float(row[1])
        except (TypeError, ValueError):
            raise gr.Error(f"Row {row_number} ({label}): weight_kg must be a number, got '{row[1]}'.")
        if weight <= 0 or weight > MAX_WEIGHT:
            raise gr.Error(f"Row {row_number} ({label}): weight_kg must be between 0 and {MAX_WEIGHT}.")

        levels = []
        for name, value in (("fragility", row[2]), ("priority", row[3])):
            try:
                number = float(value)
            except (TypeError, ValueError):
                raise gr.Error(f"Row {row_number} ({label}): {name} must be a whole number from 1 to 5.")
            if number != int(number) or number < 1 or number > 5:
                raise gr.Error(f"Row {row_number} ({label}): {name} must be a whole number from 1 to 5, got {value}.")
            levels.append(int(number))

        item = {"label": label, "weight_kg": weight, "fragility": levels[0], "priority": levels[1]}
        item["score"] = packing_score(item)
        items.append(item)

    if len(items) == 0:
        raise gr.Error("The table is empty. Add at least one item or press 'Generate random items'.")
    if len(items) > MAX_ITEMS:
        raise gr.Error(f"Please use at most {MAX_ITEMS} items so the animation stays readable.")
    return items


# ---------------------------------------------------------------------------
# 3. Quick Sort that records every step
# ---------------------------------------------------------------------------
def quick_sort_steps(items):
    """Sort items by score (descending). Returns (sorted_items, steps)."""
    arr = items[:]                      # work on a copy, never the user's list
    placed = [False] * len(arr)         # True once an item is in its final spot
    steps = []

    def record(lo, hi, msg, pivot=None, j=None, i=None, swap=None):
        steps.append({"arr": arr[:], "placed": placed[:], "lo": lo, "hi": hi,
                      "pivot": pivot, "j": j, "i": i, "swap": swap, "msg": msg})

    def partition(lo, hi):
        pivot_item = arr[hi]            # Lomuto: last item is the pivot
        i = lo                          # next slot for an item that beats the pivot
        record(lo, hi, f"Pick '{pivot_item['label']}' (score {pivot_item['score']}) as the pivot "
                       f"for positions {lo}-{hi}.", pivot=hi, i=i)
        for j in range(lo, hi):
            # Compare the current item with the pivot
            record(lo, hi, f"Compare '{arr[j]['label']}' ({arr[j]['score']}) with pivot "
                           f"({pivot_item['score']}).", pivot=hi, j=j, i=i)
            if arr[j]["score"] > pivot_item["score"]:
                # Higher score belongs on the left side, so move it to slot i
                arr[i], arr[j] = arr[j], arr[i]
                record(lo, hi, f"'{arr[i]['label']}' scores higher, so it moves left to position {i}.",
                       pivot=hi, i=i, swap=(i, j))
                i += 1
        # Put the pivot between the "higher" group and the "lower" group
        arr[i], arr[hi] = arr[hi], arr[i]
        placed[i] = True
        record(lo, hi, f"Pivot '{arr[i]['label']}' is now in its final position {i}.",
               swap=(i, hi))
        return i

    def quick_sort(lo, hi):
        if lo > hi:                     # empty range: nothing to do
            return
        if lo == hi:                    # one item is already in place
            placed[lo] = True
            record(lo, hi, f"'{arr[lo]['label']}' is alone in its section, so it is already in place.")
            return
        p = partition(lo, hi)
        quick_sort(lo, p - 1)           # sort the higher-score side
        quick_sort(p + 1, hi)           # sort the lower-score side

    quick_sort(0, len(arr) - 1)
    record(0, len(arr) - 1, "Done! Every box is in its final position.")
    return arr, steps


# ---------------------------------------------------------------------------
# 4. Drawing one step as HTML "boxes"
# ---------------------------------------------------------------------------
STYLES = {  # state -> (border colour, tag text)
    "placed": ("#2e8b57", "placed"),
    "swap": ("#d64545", "moving"),
    "pivot": ("#e0a100", "pivot"),
    "compare": ("#2f6fd6", "comparing"),
    "active": ("#7a5a2f", ""),
    "idle": ("#c8bba6", ""),
}

LEGEND = (
    "<div style='display:flex;gap:14px;flex-wrap:wrap;font-size:14px;margin-bottom:6px'>"
    "<span><b style='color:#e0a100'>■</b> pivot</span>"
    "<span><b style='color:#2f6fd6'>■</b> being compared</span>"
    "<span><b style='color:#d64545'>■</b> swapping</span>"
    "<span><b style='color:#2e8b57'>■</b> in final position</span>"
    "<span style='opacity:.45'>■ outside the section being sorted</span>"
    "<span>▼ next slot for a higher score</span></div>"
)


def box_state(step, k):
    swap = step["swap"]
    if swap is not None and (k == swap[0] or k == swap[1]):
        return "swap"
    if step["placed"][k]:
        return "placed"
    if k == step["pivot"]:
        return "pivot"
    if k == step["j"]:
        return "compare"
    if step["lo"] <= k <= step["hi"]:
        return "active"
    return "idle"


def render_step(steps, index):
    if not steps:
        return "<p>Press <b>Sort with Quick Sort</b> to start the simulation.</p>"
    index = max(0, min(int(index), len(steps) - 1))
    step = steps[index]
    top_score = 0
    for item in step["arr"]:
        if item["score"] > top_score:
            top_score = item["score"]

    cards = []
    for k, item in enumerate(step["arr"]):
        state = box_state(step, k)
        colour, tag = STYLES[state]
        faded = "opacity:.45;" if state == "idle" else ""
        marker = "▼" if k == step["i"] else "&nbsp;"
        bar = int(100 * item["score"] / top_score) if top_score > 0 else 0
        cards.append(
            f"<div style='text-align:center;{faded}'>"
            f"<div style='font-size:14px;color:#2f6fd6'>{marker}</div>"
            f"<div style='width:92px;padding:8px 6px;background:#d9b98a;color:#3b2a14;"
            f"border:4px solid {colour};border-radius:6px'>"
            f"<div style='font-weight:700;font-size:13px;overflow-wrap:anywhere'>{item['label']}</div>"
            f"<div style='font-size:12px'>score {item['score']}</div>"
            f"<div style='height:6px;background:#f3e6cf;margin-top:4px'>"
            f"<div style='height:6px;width:{bar}%;background:#7a5a2f'></div></div>"
            f"<div style='font-size:11px;min-height:14px'>{tag}</div></div>"
            f"<div style='font-size:12px'>#{k}</div></div>")

    return (LEGEND
            + f"<p><b>Step {index + 1} of {len(steps)}:</b> {step['msg']}</p>"
            + "<div style='display:flex;gap:8px;flex-wrap:wrap'>" + "".join(cards) + "</div>")


# ---------------------------------------------------------------------------
# 5. Gradio callbacks
# ---------------------------------------------------------------------------
SAMPLE_LABELS = ["Kitchen plates", "Bedding", "Books", "Laptop", "Winter coats", "Toiletries",
                 "Lamp", "Shoes", "Pots & pans", "Desk supplies", "Mirror", "Board games",
                 "Towels", "Snacks", "Glassware", "Tools"]


def generate_items():
    """Make a fresh random dataset so the app is not tied to one example."""
    count = random.randint(6, 10)
    labels = SAMPLE_LABELS[:]
    random.shuffle(labels)
    return [[labels[n], round(random.uniform(2, 25), 1), random.randint(1, 5), random.randint(1, 5)]
            for n in range(count)]


def run_sort(table):
    items = parse_table(table)
    sorted_items, steps = quick_sort_steps(items)
    final_rows = [[rank, it["label"], it["weight_kg"], it["fragility"], it["priority"], it["score"]]
                  for rank, it in enumerate(sorted_items, start=1)]
    first, last = sorted_items[0], sorted_items[-1]
    explanation = (
        f"**Packing plan for {len(sorted_items)} items** (sorted in {len(steps)} recorded steps)\n\n"
        f"- Load the truck in **reverse** order of this list, so rank 1 ends up by the door.\n"
        f"- Unpack **{first['label']}** first (score {first['score']}): priority {first['priority']}, "
        f"fragility {first['fragility']}.\n"
        f"- **{last['label']}** can wait until last (score {last['score']}).\n"
        f"- Items with equal scores may appear in either order (Quick Sort is not stable)."
    )
    slider = gr.update(minimum=0, maximum=max(len(steps) - 1, 1), value=0)
    return steps, slider, render_step(steps, 0), final_rows, explanation


def step_back(steps, index):
    new_index = max(int(index) - 1, 0)
    return new_index, render_step(steps, new_index)


def step_forward(steps, index):
    new_index = min(int(index) + 1, max(len(steps) - 1, 0))
    return new_index, render_step(steps, new_index)


# ---------------------------------------------------------------------------
# 6. Interface layout
# ---------------------------------------------------------------------------
with gr.Blocks(title="Move-In Packing Priority - Quick Sort") as demo:
    gr.Markdown(
        "# Move-in packing priority with Quick Sort\n"
        "Enter your boxes below (or generate random ones), then sort them. Each box gets a "
        "**packing score = 3 × priority + 2 × fragility + weight_kg ÷ 10**. Higher scores are "
        "unpacked first. Fragility and priority are whole numbers from 1 (low) to 5 (high).")

    table = gr.Dataframe(value=generate_items(), headers=COLUMNS,
                         datatype=["str", "number", "number", "number"],
                         col_count=(4, "fixed"), row_count=(8, "dynamic"),
                         interactive=True, label="Your items (click a cell to edit, add rows at the bottom)")
    with gr.Row():
        random_btn = gr.Button("Generate random items")
        sort_btn = gr.Button("Sort with Quick Sort", variant="primary")

    gr.Markdown("## Step-by-step simulation\nUse the slider or the buttons to replay each comparison and swap.")
    viz = gr.HTML(render_step([], 0))
    step_slider = gr.Slider(minimum=0, maximum=1, step=1, value=0, label="Step")
    with gr.Row():
        back_btn = gr.Button("◀ Previous step")
        next_btn = gr.Button("Next step ▶")

    gr.Markdown("## Result")
    explanation = gr.Markdown()
    result = gr.Dataframe(headers=["rank", "label", "weight_kg", "fragility", "priority", "score"],
                          interactive=False, label="Final unpacking order (highest score first)")
    steps_state = gr.State([])

    random_btn.click(generate_items, outputs=table)
    sort_btn.click(run_sort, inputs=table,
                   outputs=[steps_state, step_slider, viz, result, explanation])
    step_slider.change(render_step, inputs=[steps_state, step_slider], outputs=viz)
    back_btn.click(step_back, inputs=[steps_state, step_slider], outputs=[step_slider, viz])
    next_btn.click(step_forward, inputs=[steps_state, step_slider], outputs=[step_slider, viz])


if __name__ == "__main__":
    # Render provides the port in the PORT environment variable
    demo.launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", 7860)))
