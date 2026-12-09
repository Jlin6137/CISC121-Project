# Move-In Packing Priority with Quick Sort

## Chosen Problem
When moving into a new place, you want the boxes you need first (and the fragile ones) to come off the truck first. This app gives every box a single **packing score** and sorts the boxes into an unpacking order.

## Chosen Algorithm: Quick Sort
- **Why it fits:** the list is small (1–15 boxes), unordered, and only needs to be ranked by one number. Quick Sort sorts in place and its partition step is easy to show visually: one pivot box, "higher than pivot" boxes moved left, "lower" boxes stay right.
- **Preconditions:** none on order (the input can be in any order). Every box needs a non-empty label, a weight between 0 and 200 kg, and fragility/priority as whole numbers from 1 to 5. The app checks every row before sorting and shows an error naming the bad row.
- **Assumption:** ties in score may come out in either order, because Quick Sort is not stable. This is fine here since equal scores mean equal urgency.
- **Scoring rule:** `score = 3 × priority + 2 × fragility + weight_kg ÷ 10`. Priority matters most (what you need first), fragility next (fragile boxes are loaded last so nothing is stacked on them), weight is a small tie-breaker.

## Demo
|[Input table](screenshots/Input.png)|
|[Quick Sort mid-step showing pivot and comparison](screenshots/Sorting.qt)|
|[Final ranked result](screenshots/Result.png)|

## Problem Breakdown & Computational Thinking

**Decomposition**
1. Read and validate the table of boxes.
2. Compute a packing score for each box.
3. Quick Sort: pick a pivot, partition around it, recurse on each side.
4. Record each comparison and swap as a step.
5. Show the steps, then the final ranked list and an explanation.

**Pattern recognition**
- Every partition repeats the same loop: compare a box to the pivot, and if it scores higher, swap it into the next left slot.
- The same "partition, then sort each side" pattern repeats on smaller and smaller sections until each section has 0 or 1 boxes.

**Abstraction**
- Shown: each box's label and score, the pivot, the box being compared, swaps, the active section, boxes already in their final spot, and the "next slot" marker.
- Hidden: the recursion call stack, raw weight/fragility/priority on the cards (they are folded into the score), and Python details like list copies.

**Algorithm design (input → process → output)**
- Input: a Gradio table (`list` of rows: `str` label, `float` weight, `int` fragility, `int` priority), or randomly generated boxes.
- Process: validation → score → recorded Quick Sort (Lomuto partition, descending).
- Output: step-by-step HTML visualization with slider and Previous/Next buttons, final ranked table, and a plain-language explanation.

```mermaid
flowchart TD
    A[User enters or generates boxes] --> B{Every row valid?}
    B -- No --> C[Show error naming the row] --> A
    B -- Yes --> D[Compute packing score for each box]
    D --> E[Quick Sort on whole list]
    E --> F{Section has 2+ boxes?}
    F -- No --> G[Mark box as placed]
    F -- Yes --> H[Pick last box as pivot]
    H --> I[Compare each box to pivot, swap higher ones left]
    I --> J[Move pivot to its final spot]
    J --> K[Quick Sort left side and right side] --> F
    G --> L[All sections done]
    L --> M[Show step-by-step replay, ranked list, explanation]
```

## Steps to Run (local)
```bash
git clone <your-repo-url>
cd <repo-folder>
pip install -r requirements.txt
python app.py
```
Then open http://localhost:7860. Run the tests with `python test_app.py`.

**Deploying on Render:** create a Web Service from this repo with build command `pip install -r requirements.txt` and start command `python app.py`. The app reads Render's `PORT` variable automatically.

## Render Link
https://cisc121-project-qkr7.onrender.com

## Testing

Automated tests are in `test_app.py`. They compare the Quick Sort result with Python's `sorted()` (used only for checking).

| Test | Input | Expected | Actual |
|---|---|---|---|
| Typical | 3 mixed boxes | highest score first | ✅ passed |
| Single item | 1 box | same box, 1 step | ✅ passed |
| All equal scores | 6 identical boxes | no crash, all same score | ✅ passed |
| Already sorted | scores descending | unchanged order | ✅ passed |
| Reverse sorted | scores ascending | fully reversed | ✅ passed |
| Random | 200 random lists of 1–15 boxes | matches `sorted()` every time | ✅ passed |
| Input not changed | 2 boxes | user's list unchanged | ✅ passed |
| Bad weight | weight = "heavy" | error: weight_kg must be a number | ✅ shown |
| Out of range | fragility = 7 | error: must be 1 to 5 | ✅ shown |
|[Error message for invalid input](screenshots/EmptyError.png)|
|[All tests passing](screenshots/Tests.png)|

<!-- TODO: add screenshots of a run and of one error message -->

## Author & AI Acknowledgment
Author: <!-- TODO: your name -->

AI use (Level 4): <!-- TODO: describe honestly, e.g. "Claude (Anthropic) helped draft app.py, test_app.py and this README; I reviewed, tested and edited them." -->
