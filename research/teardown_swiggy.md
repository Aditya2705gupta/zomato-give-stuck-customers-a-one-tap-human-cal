# Swiggy app walk-through, for comparison with Zomato (Android, 18 Dec 2026)

Walked on Aditya's own phone, at his request, to compare how a stuck customer reaches help on Swiggy versus
Zomato. Browse only: nothing was paid, ordered, sent or rated. A pizza was added to the cart to see checkout and
removed straight after. Location was granted "only this time" and the account was logged in with his
permission. No support option was submitted, so what happens after the first help screen isn't observed here.
Raw screens are in `research/screens/swiggy/` (git-ignored; not committed).

**Limit:** the account's only past order is an Instamart (grocery) order from Jan 2026, with no live food order.
So the help screens below are for a *past* order. Help during a live, late food order may offer more (for
example a chat). Don't claim Swiggy has no chat on live orders. Claim only what was seen.

| # | Step | Screen file | Taps | Seconds (est.) | What slowed or confused a customer here |
|---|---|---|---|---|---|
| 1 | Open app | 01_open.png | 1 | 5 | A location-permission sheet blocks the whole app until location is granted or typed |
| 2 | Home | 07_home_clear.png | 1 | 3 | A coach-mark tooltip has to be dismissed first. Home has no help entry (same as Zomato) |
| 3 | Search "pizza" | 09_search.png | 2 | 5 | Fine: results tolerate a typo |
| 4 | Restaurant | 10_restaurant.png | 1 | 3 | Fine |
| 5 | Item options | 11_add.png | 1 | 5 | Crust/size sheet before adding. Clear |
| 6 | Cart | 13_cart.png, 14_cart.png | 2 | 6 | An "add ₹36 more to cut the delivery fee" upsell interrupts on the way to the cart |
| 7 | Bill | 15_bill_policy.png | 1 | 5 | ₹114 item becomes ₹183 (+60%). "Orders are non-refundable once placed" is in faint grey, last on the page |
| 8 | Account → Help | 25_account.png, 26_help.png | 2 | 4 | **Help is a labelled button at the top of the account page**: 2 taps from home |
| 9 | Order → issue | 27_prev_orders.png, 28_order_help.png | 2 | 5 | Picks the order, then shows plain issue types. No bot asks which order again |
| 10 | "Did not receive" | 29_not_received.png | 1 | 3 | **The only option is "Email us — we will revert within 24–48 hrs".** No call, no callback, no chat |

## Zomato vs Swiggy: reaching a person

| | Zomato (teardown.md) | Swiggy (this walk) |
|---|---|---|
| Where help is | 6th row in the profile's "Food delivery" list, below Gold, rewards, a credit card and a game | "Help" button at the top of the account page |
| Taps from home to help | about 4, after scrolling | 2 |
| Order context | Bot asks to "select the order" again even when opened from that order | Order is picked once and then shown issue types |
| Way to reach a person | None visible (order cards and "End chat") | None seen: email, reply in 24–48 hrs |
| Cancellation terms at checkout | 100% charge in grey below six upsells | "Non-refundable once placed" in faint grey at the bottom |

**What this means for the idea:** Swiggy makes help easier to *find*, but neither app lets a stuck customer
reach a person quickly. A one-tap callback on Zomato would beat both apps on the step that matters most,
not just copy Swiggy.

## What Swiggy does well
- Help is labelled and visible on the account page, not buried among offers.
- Issue types are written in the customer's words ("I did not receive this order").
- The refund status card ("0 active refunds") sits at the top of Help.

## Privacy
Screens with Aditya's name, phone, address, locality or orders: 06, 07, 19, 20, 24 (address bar), 25 (name and
phone), 27 (order items and locality), 09, 10, 18 (nearby sectors), 17, 21, 22 (phone number). None of these may be
used as they are. Screens without personal details: 01–05, 08, 11–16, 26, 28, 29. The login-code screen was
deleted. Nothing has been copied to report/screens/ yet.

Personal details removed: no (raw screens only; crop before use)
