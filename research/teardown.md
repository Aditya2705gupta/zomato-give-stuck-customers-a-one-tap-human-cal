# Zomato app teardown (Android, 18 Dec 2026)

Walked on Aditya's own phone (realme 14 Pro 5G), logged in, Veg mode on, Gold not active. Browse only:
nothing was paid, ordered, sent, rated or changed. One pizza was added to the cart to see checkout and removed
again straight after. The support bot was opened but no option was picked, because picking an order posts a
chat message. So this walk shows how a customer *reaches* support. What happens after the bot's first question
is not observed here; for that, use the review quotes in RESEARCH.md.

Seconds are my estimates for a customer who knows the app. Raw screens are in `research/screens/` (not committed).

| # | Step | Screen file | Taps | Seconds (est.) | What slowed or confused a customer here |
|---|---|---|---|---|---|
| 1 | Open app | 01_open.png | 1 | 4 | A full-screen "Join Gold for 3 months at ₹1" sheet covers home before anything else. One more tap to close it. |
| 2 | Home | 02_home.png | 1 | 3 | Home is a credit-card banner, offer chips and a "Bytes" tooltip. No help or "your order" entry point anywhere on home. |
| 3 | Search | 03_search_open.png, 04_search_typed.png | 1 + typing | 5 | Fine. Recent searches and dish tiles are shown up front. |
| 4 | Results | 05_search_results.png | 1 | 4 | Clear: restaurants with ratings, offers and 25–30 min ETAs. The old cart bar from another restaurant stays pinned at the bottom. |
| 5 | Restaurant menu | 06_restaurant.png | 1 | 3 | Opens deep in "Best in Pizza". The restaurant's name, rating and ETA header is scrolled off, so you lose context. |
| 6 | Item page | 07_item.png | 1 | 4 | Good: size picker with prices, default pre-selected, price on the button. |
| 7 | Add to cart | 08_add_to_cart.png | 1 | 2 | Instant. A "You will love pairing it with" cross-sell and an "Unlock Flat ₹180 OFF, add ₹214 more" nudge appear right away. |
| 8 | Cart | 09_cart.png, 10_cart_top.png | 2 | 5 | Opens under a second full-screen sheet ("Save ₹117.50 with coupon"). A ₹300 dining voucher is pre-ticked as "ADDED". |
| 9 | Cart, scrolled | 11_cart_mid.png, 12_cart_bill.png | 2 swipes | 8 | A paid "Skip the queue with VIP at ₹50" add-on, plus a Gold upsell, a donation ask and a tip ask. The "100% cancellation charge" line sits at the very bottom in small grey text. |
| 10 | Bill breakdown | 13_bill_breakdown.png | 1 | 5 | ₹235 item becomes ₹317.73 to pay: packaging ₹11.75, delivery ₹39, platform ₹14.99, GST ₹16.99. The breakdown is behind a tap; the cart only shows the total. Stopped here, before "Place Order". |
| 11 | Reopen app | 14_reopen_notif_prompt.png | 1 | 2 | A notification-permission prompt on reopen (declined with "Not now"). |
| 12 | Profile, looking for help | 15_profile.png, 16_profile_scrolled.png, 17_profile_bottom.png | 1 + 4 swipes | 15 | No "Help" or "Support" entry at the top or under "More". The scan past Gold, Money, Rewards, credit card, gift cards, enterprise and hand cricket finds nothing. |
| 13 | Found help | 18_profile_middle.png, 20_profile_food_delivery.png | 2 swipes back | 6 | Help is "Online ordering help", the 6th row of "Food delivery", between "Order on train" and "Hidden Restaurants". |
| 14 | Support bot | 19_help_home.png | 1 | 3 | Opens straight into "Zomato Support" chat: "please select the order for which you seek support". Only order cards and "Other previous orders"; no text box, no call, no "talk to a person". The only other control is "End chat". |
| 15 | Orders list | 21_orders.png, 22_orders_delivered.png | 2 + 1 swipe | 6 | Order cards offer "Reorder" but no help button. Failed-payment orders are shown in red with no "where's my money?" link. |
| 16 | Order details | 23_order_detail.png | 1 | 3 | A small green "Support" text link sits top-right. The phone icon calls the restaurant, not Zomato. |
| 17 | Support from the order | 24_order_support.png | 1 | 3 | Opens the same bot, which again asks you to "select the order", even though you came from that order's page. |

Totals: browse to checkout was about 12 taps and 50 seconds, with 3 interruptions (Gold sheet, coupon sheet,
notification prompt). Home to the first support question was 3 taps and about 6 swipes, around 25 seconds,
and only because I already knew where to look.

## Friction points

1. **Help is hard to find** (15_profile.png, 16_profile_scrolled.png, 17_profile_bottom.png, 18_profile_middle.png).
   Home has no help entry. In the profile, help is a row called "Online ordering help", 6th in "Food delivery".
   Gold, rewards, a credit card, gift cards and a cricket game all rank above it. A customer whose food is late
   is already anxious, and here they have to scan a long settings list to find the way out.
2. **The bot asks for context it already has** (23_order_detail.png, 24_order_support.png). Tapping
   "Support" on an order's own page opens a chat that asks "please select the order for which you seek support".
   The app knows which order it is but makes the customer pick it again from a list. This is the first step of
   the "automated loop" that reviewers describe (RESEARCH.md, Google Play, Sep 2026).
3. **No visible way to reach a person** (19_help_home.png, 24_order_support.png). The support screen has only
   order cards and "End chat": no text box, no "call me", no "talk to an agent". The 24×7 support the Play
   Store listing promises is not visible at the moment a customer looks for it. This is the gap the one-tap
   callback idea targets.
4. **The checkout pushes extras while hiding the cost of cancelling** (09_cart.png, 11_cart_mid.png, 12_cart_bill.png,
   13_bill_breakdown.png). Before paying, the customer sees a coupon sheet, a pre-ticked voucher, a ₹50 "VIP
   skip the queue" add-on, a Gold upsell, a donation ask and a tip ask. The 100% cancellation charge is a
   grey line below all of these. The fees add 35% to the item price (₹235 to ₹317.73) and sit behind a tap.
   Customers who later hit a delay find out about the cancellation charge too late, which matches the fee
   complaints in RESEARCH.md.
5. **Failed payments have no next step** (21_orders.png). Two orders show "Payment failed" in red with only a
   "Reorder" button. A customer who wonders whether money left their account has nowhere to ask except the
   buried bot.

## What the app does well

- Browsing is fast and clear: search, results, ratings, ETAs and a size picker with prices on the button. Add to
  cart took one tap and showed no errors.
- The bill is itemised honestly once opened, and it says which charge goes to whom ("Goes to them for their
  time & effort", "decided & charged by the restaurant").
- The order-details page does link to support, and the bot lists recent orders with their status, so the
  starting point for a context-aware callback already exists.

## Screens for the deck (report/screens/)

Copied unchanged because nothing personal is on them (each re-read to confirm):

- `restaurant_menu.png` ← 06_restaurant.png
- `item_page.png` ← 07_item.png
- `added_to_cart.png` ← 08_add_to_cart.png

The other evidence screens show Aditya's address, name, phone number, order history or search history. Image
tools (Python/Pillow, sips) were blocked in this unattended run, so they have **not** been copied.
`research/crop_screens.py` already holds the crop and cover boxes for them: cart offers, VIP upsell, bill summary,
cancellation line, profile help rows, order-details "Support" link, and the support bot with the name and all
order rows covered. Run `.venv/bin/python research/crop_screens.py` from the project folder, then open every
output in `report/screens/` to confirm nothing personal is left before using it. Never copy anything from
`research/screens/` directly.

## Privacy check of every saved screen

| Screen | Personal content | Status |
|---|---|---|
| 01, 02, 14 | Home address in header | stays in research/screens |
| 03 | Recent searches | stays |
| 04, 05 | Existing cart from another restaurant (05); 04 not used | stays |
| 06, 07, 08 | None | copied to report/screens |
| 09–13 | Delivery address; 11 and 12 also show name and phone number | stays (crop boxes in crop_screens.py exclude them) |
| 15–18, 20 | First name; 15 shows saved preferences | stays (crops exclude the name) |
| 19, 24 | First name, past orders, dates and items | stays (crop covers them) |
| 21, 22, 23 | Order history, localities, amounts, order ID | stays (23's crop keeps only the header) |

Personal details removed: yes
