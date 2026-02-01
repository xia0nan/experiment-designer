# Example: Checkout CTA Copy Test

## Summary
- Title: Checkout CTA copy update
- Decision type: ship_or_kill
- Product area: Checkout
- Feature surface: Primary CTA button
- Motivation: Increase checkout completion rate

## Hypothesis
If we change the CTA copy from "Continue" to "Buy Now", then checkout completion rate increases,
because the call-to-action reduces cognitive friction.

## Metrics
- Primary: checkout_completion_rate (binary)
- Guardrails: refund_rate, page_load_time

## Population and Randomization
- Eligibility: Logged-in users with items in cart
- Unit: user
- Allocation: control 0.5, treatment 0.5

## Power Plan
- Baseline rate: 0.42
- MDE: 0.03
- Required sample size: 82000
- Planned duration (days): 21

## Risks
- novelty: First 48h spike may fade (medium)
- interference: Shared checkout flow could leak treatment (low)

## Analysis Plan
- Statistical test: two_proportion_z_test
- Stopping rule: duration_complete_or_power_met
- Segmentation plan: new_vs_returning
