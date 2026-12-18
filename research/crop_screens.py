"""Copy deck screens from research/screens/ to report/screens/, cropped or covered so nothing personal shows."""
from PIL import Image, ImageDraw

S, O = "research/screens/", "report/screens/"
# out name: (source, crop box l,t,r,b, boxes to cover in cropped coords)
JOBS = {
    "01_gold_popup_on_open.png": ("01_open.png", (0, 880, 1080, 2392), []),
    "02_search_results.png": ("05_search_results.png", (0, 120, 1080, 2180), []),
    "03_item_page.png": ("07_item.png", (0, 380, 1080, 2340), []),
    "04_cart_offers.png": ("10_cart_top.png", (0, 280, 1080, 2340), []),
    "05_cart_vip_upsell.png": ("11_cart_mid.png", (0, 265, 1080, 900), []),
    "06_bill_summary.png": ("13_bill_breakdown.png", (0, 590, 1080, 1590), []),
    "07_cancellation_policy.png": ("12_cart_bill.png", (0, 1550, 1080, 1700), []),
    "08_profile_help_buried.png": ("18_profile_middle.png", (0, 730, 1080, 1650), []),
    "09_profile_more_no_help.png": ("17_profile_bottom.png", (0, 1100, 1080, 2100), []),
    "10_order_detail_support_link.png": ("23_order_detail.png", (0, 120, 1080, 440), []),
    # bot greeting: cover the first name and every order row (restaurants, dates, items)
    "11_support_bot_select_order.png": ("24_order_support.png", (0, 120, 1080, 1700),
                                        [(95, 215, 250, 280), (35, 392, 828, 1425)]),
}

for out, (src, box, covers) in JOBS.items():
    im = Image.open(S + src).convert("RGB").crop(box)
    d = ImageDraw.Draw(im)
    for c in covers:
        d.rectangle(c, fill=(60, 62, 70))
    im.save(O + out)
    print(out, im.size)
