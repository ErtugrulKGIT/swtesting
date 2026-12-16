# Test design

Requirement IDs used for traceability:

| ID | Requirement |
|----|-------------|
| R-P1 | Negative subtotal raises `ValueError`; zero is valid |
| R-P2 | Premium: 15% for subtotal >= 10000, otherwise 10% |
| R-P3 | Non-premium: 5% with coupon, otherwise 0%; premium and coupon do not stack |
| R-P4 | Shipping free for subtotal >= 15000; below: premium 500, non-premium express 1500, otherwise 1000 |
| R-P5 | total = subtotal - discount + shipping; discount rounded down; shipping decided on the original subtotal |
| R-O1 | Invalid order (duplicate id, unknown SKU, quantity <= 0, price <= 0, insufficient stock) raises `ValueError` and changes nothing |
| R-O2 | Valid order (including quantity == stock) reduces stock, stores total, status PLACED |
| R-O3 | Only PLACED can be shipped; shipping sets SHIPPED, stock unchanged |
| R-O4 | Only PLACED can be cancelled; cancelling sets CANCELLED and restores stock exactly once |
| R-O5 | SHIPPED and CANCELLED are terminal; invalid transitions raise `ValueError` and change nothing |
| R-O6 | Shipping or cancelling an unknown order id raises `KeyError` |

## 1. Equivalence partitions and boundary values

### Subtotal (discount, shipping, total)

| Partition | Class | Representative / boundary values |
|-----------|-------|----------------------------------|
| Invalid | subtotal < 0 | -1 |
| Valid | 0 <= subtotal < 10000 | 0, 1, 9999 |
| Valid | 10000 <= subtotal < 15000 | 10000, 10001, 14999 |
| Valid | subtotal >= 15000 | 15000, 15001, 100000 |

Boundaries: -1/0 (validity), 9999/10000 (discount), 14999/15000 (shipping).

### Order input

| Parameter | Valid classes | Invalid classes | Boundaries |
|-----------|---------------|-----------------|------------|
| order_id | not seen before | already used (also after cancel) | - |
| sku | present in stock | not in stock | - |
| quantity | 1 .. stock | <= 0, > stock | -1, 0, 1, stock-1, stock, stock+1 |
| unit_price | >= 1 | <= 0 | -100, 0, 1 |

Stock of a SKU is a nonnegative integer; a SKU with stock 0 accepts no order.

## 2. Decision tables

### Discount (conditions: T = subtotal >= 10000, P = premium, C = coupon)

Complete table (negative subtotal is handled separately, R-P1):

| Rule | T | P | C | Discount |
|------|---|---|---|----------|
| 1 | Y | Y | Y | 15 |
| 2 | Y | Y | N | 15 |
| 3 | N | Y | Y | 10 |
| 4 | N | Y | N | 10 |
| 5 | Y | N | Y | 5 |
| 6 | Y | N | N | 0 |
| 7 | N | N | Y | 5 |
| 8 | N | N | N | 0 |

Reduced table (`-` = don't care):

| Rule | T | P | C | Discount | Merges | Justification |
|------|---|---|---|----------|--------|---------------|
| A | Y | Y | - | 15 | 1, 2 | discounts do not stack, coupon has no effect for premium |
| B | N | Y | - | 10 | 3, 4 | same |
| C | - | N | Y | 5 | 5, 7 | non-premium coupon discount does not depend on the threshold |
| D | - | N | N | 0 | 6, 8 | no discount, threshold irrelevant |

### Shipping (conditions: F = subtotal >= 15000, P = premium, E = express)

Complete table:

| Rule | F | P | E | Fee |
|------|---|---|---|-----|
| 1 | Y | Y | Y | 0 |
| 2 | Y | Y | N | 0 |
| 3 | Y | N | Y | 0 |
| 4 | Y | N | N | 0 |
| 5 | N | Y | Y | 500 |
| 6 | N | Y | N | 500 |
| 7 | N | N | Y | 1500 |
| 8 | N | N | N | 1000 |

Reduced table:

| Rule | F | P | E | Fee | Merges | Justification |
|------|---|---|---|-----|--------|---------------|
| A | Y | - | - | 0 | 1-4 | free shipping overrides both flags |
| B | N | Y | - | 500 | 5, 6 | premium rate wins over express |
| C | N | N | Y | 1500 | 7 | |
| D | N | N | N | 1000 | 8 | |

The tests run all 8 rules of each complete table
(`test_discount_full_decision_table`, `test_shipping_full_decision_table`)
and additional boundary values for the reduced rules.

## 3. State-transition table

States: PLACED (initial), SHIPPED, CANCELLED. Unknown id is not a state.

| Current state | ship | cancel |
|---------------|------|--------|
| (new order) | - | - |
| PLACED | SHIPPED (stock unchanged) | CANCELLED (stock restored) |
| SHIPPED | ValueError | ValueError |
| CANCELLED | ValueError | ValueError |
| unknown id | KeyError | KeyError |

Invalid transitions must leave state and stock unchanged.

## 4. Traceability

| Requirement | Tests |
|-------------|-------|
| R-P1 | `test_discount_negative_subtotal_raises`, `test_discount_zero_subtotal_is_valid`, `test_shipping_negative_subtotal_raises`, `test_shipping_zero_subtotal_is_valid`, `test_total_negative_subtotal_raises`, `test_total_zero_subtotal_is_just_shipping` |
| R-P2 | `test_premium_discount_boundary`, `test_premium_with_coupon_does_not_stack`, `test_discount_full_decision_table` |
| R-P3 | `test_non_premium_coupon_gives_five_percent`, `test_non_premium_without_coupon_gets_nothing`, `test_premium_with_coupon_does_not_stack` |
| R-P4 | `test_free_shipping_at_threshold`, `test_premium_shipping_below_threshold`, `test_non_premium_express_shipping`, `test_standard_shipping_below_threshold`, `test_shipping_full_decision_table` |
| R-P5 | `test_order_total_examples`, `test_discount_is_rounded_down`, `test_shipping_eligibility_uses_original_subtotal` |
| R-O1 | `test_invalid_order_raises_and_changes_nothing`, `test_duplicate_order_id_raises_and_changes_nothing`, `test_duplicate_id_rejected_even_after_cancel`, `test_sequential_orders_deplete_stock` |
| R-O2 | `test_successful_order_records_state`, `test_flags_are_passed_to_pricing`, `test_order_exactly_available_stock_is_allowed`, `test_order_one_below_stock_is_allowed`, `test_constructor_copies_stock` |
| R-O3 | `test_ship_placed_order`, `test_ship_shipped_order_raises`, `test_ship_cancelled_order_raises` |
| R-O4 | `test_cancel_placed_order_restores_stock`, `test_stock_restored_exactly_once`, `test_orders_are_independent` |
| R-O5 | `test_ship_shipped_order_raises`, `test_cancel_shipped_order_raises`, `test_ship_cancelled_order_raises`, `test_cancel_cancelled_order_raises` |
| R-O6 | `test_ship_unknown_order_raises_keyerror`, `test_cancel_unknown_order_raises_keyerror` |
