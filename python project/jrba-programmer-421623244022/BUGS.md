# Billing Bug Fix Summary

| # | Function | What goes wrong | Cause in the code | Fix | How I found it |
|---|---|---|---|---|---|
| 1 | `round_up_kg` | Fractional weights are truncated instead of rounded up. | `int(weight_kg)` removed the fractional part. | Used `math.ceil(weight_kg)` and kept a minimum of 1 kg. | A pytest test failed for `2.3`, which returned 2 instead of 3. |
| 2 | `chargeable_weight` | The smaller actual or volumetric weight was used. | The function called `min(actual_kg, volumetric)`. | Changed it to `max(actual_kg, volumetric)` before rounding. | Tests for volumetric 4.8 kg and actual 7.2 kg returned the wrong value. |
| 3 | `parse_amount` | Amount text containing commas raised `ValueError`. | Commas were not removed before `int()`. | Removed both `Rs` and `,` before converting to an integer. | The `Rs 1,250` check raised `invalid literal for int()`. |
| 4 | `discount_percent` | Exact 5,000 and 20,000 boundaries received no or the wrong discount. | The code used strict `monthly_amount > minimum`. | Changed both slab comparisons to `>=`. | Boundary tests failed at exactly Rs 5,000 and Rs 20,000. |
| 5 | `add_line` | One call could leak invoice lines into a later call. | `lines=[]` was a mutable default object shared across calls. | Used `lines=None` and created a new list inside the function. | A second call incorrectly returned both descriptions. |
| 6 | `invoice_total` | The first invoice line was skipped. | The subtotal loop began at `range(1, len(lines))`. | Changed it to `range(len(lines))` so every line is included. | Multiple-line and one-line tests returned zero or partial totals. |
