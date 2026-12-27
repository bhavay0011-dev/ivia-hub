"""What /ivia-suite lists. Each tool: (ids in the Suite's catalog.json, name, one plain line).
A new Suite tool goes here too; build.py prints the ones that are missing."""

CATALOG = '~/bidvista/OG/platform/src/suite/catalog.json'
# not listed on purpose: a profile page, the daily social planner while it is switched off, Launch while it only practises,
# and SEO King, which is not announced on the public page yet
LEFT_OUT = {'mix-settings', 'mix-social-autopilot', 'mix-launch', 'mix-seoking'}

STEPS = [
    ('connect', 'Connect', 'IVIA sets up your brand and your people, and connects your accounts. Then the later steps have data to work with.', [
        ('connections', 'Connections', 'Link your ads, analytics, store, messages and payments. New data comes in on a schedule.'),
        ('mix-team', 'Brands and people', 'Each person sees only the brands they are given.'),
        ('tenant', 'Currency and time zone', 'Each brand reports in its own currency and time zone.'),
        ('mix-data', 'Spend and sales data', 'Upload weekly spend and sales, or pull them from your ads, Google Analytics and Amazon, cleaned for modelling.'),
        ('32', 'Data health', 'See when each connection last brought in data, and any error.'),
        ('g3', 'Event tracking', 'Record visits, clicks, sign-ups and purchases on your store.'),
        ('', 'Tracking checks', 'Check Google Analytics, Search Console and Tag Manager for problems. IVIA staff make the fixes.'),
        ('33', 'Consent', 'Keep each customer\'s yes or no for email, SMS, WhatsApp and calls.'),
        ('11', 'One customer, one record', 'Join the same shopper across your shop, WhatsApp and the lists you load.'),
        ('g4', 'Connector engine', 'Take in signed events from other systems, and send approved changes back.'),
    ]),
    ('create', 'Create', 'Save your brand once and make posts and pictures from it. Tidy your product data here too.', [
        ('mix-social-brand', 'Brand kit', 'Your logo, colours, fonts, tone of voice, languages and words to avoid.'),
        ('mix-social', 'Social posts and Reels', 'Plan a month of posts, with captions in your languages, and turn a post into a short video.'),
        ('mix-social-pictures mix-image-prompts', 'Picture prompts', 'Get a detailed prompt for each ad or post picture, make it in ChatGPT, then bring the pictures back in one go.'),
        ('mix-social-products', 'Product photos', 'Cut your product out of its background and place the real photo on posts.'),
        ('mix-social-approvals', 'Post approvals', 'Send posts by link, so an approver can say yes or ask for changes without a password.'),
        ('g2', 'Product information', 'Keep every product\'s details in one place, for each language and sales channel.'),
        ('22', 'Catalogue quality', 'Find products with missing details or prices before a channel rejects them.'),
        ('g25', 'Product feeds', 'Build feed files for Google, Meta and Amazon. IVIA staff can also update products in your Merchant Center.'),
        ('15', 'Marketplace listing fixes', 'Find problems on your marketplace listings and prepare fixes for approval.'),
        ('g24', 'Pictures and files', 'Keep a list of your images with alt text and usage rights, and see which rights run out soon.'),
        ('g27', 'Pages and content', 'Draft, schedule and publish pages, with a history of changes.'),
        ('34', 'Translated content', 'Check translated pages, then prepare a whole language for release.'),
        ('g26', 'Digital shelf and AI answers', 'Load retailer listings to see how you show up, and check whether Claude, an AI assistant, recommends you.'),
        ('10', 'Message testing', 'Set up a message survey, load the answers and rank what matters most.'),
        ('g44', 'Master data', 'Merge duplicate product and supplier records into one.'),
        ('g23', 'Supplier portal', 'Let suppliers send product data and certificates for IVIA to check.'),
    ]),
    ('advertise', 'Advertise', 'Meta, Google and Amazon ads in one place. Automatic changes stay inside limits set for your brand.', [
        ('mix-meta', 'Meta Ads', 'See results, pause or start campaigns, and change budgets.'),
        ('mix-google', 'Google Ads', 'Manage campaigns, budgets, bids, keywords and ads, and block searches that waste money.'),
        ('mix-amazon-ads', 'Amazon Ads', 'Manage Sponsored Products campaigns, budgets, bids, keywords and product targets.'),
        ('mix-campaigns', 'New campaigns', 'Draft a campaign for Meta, Google or Amazon. After it is approved it is built paused, and spends only once someone starts it.'),
        ('marketing', 'Google and Meta rules', 'Rules suggest budget raises, pauses and searches to block. Those inside your limits apply on their own, and the rest wait for a yes.'),
        ('mix-amazon mix-amazon-changes mix-amazon-setup', 'Amazon suggestions', 'Turn Amazon reports into bid, keyword and budget changes to approve.'),
        ('mix-amazon-products', 'Amazon products and launches', 'Compare ad spend with all sales for each product, and plan a 60-day launch.'),
        ('mix-ad-test', 'Amazon ad test', 'Switch one change on and off over some weeks to see which way earns more profit.'),
        ('mix-ad-preview', 'Ad preview', 'See roughly how a Google Search or Amazon product ad will look.'),
        ('mix-ad-report', 'Weekly ad report', 'One report each Monday for your Meta, Google and Amazon ad accounts. Ask IVIA for your PDF copy.'),
        ('mix-creative', 'Creative returns', 'Rank your ads and themes by the return the model estimates.'),
        ('24', 'Tired ads', 'Tell when people have seen an ad too often, and compare it with a fresh version.'),
        ('25', 'Profit per product after ads', 'Join orders, returns and ad cost to see which products make money.'),
        ('g22', 'Profiles and audiences', 'Build audiences from what customers do, such as bought twice but not in 60 days.'),
        ('4', 'WhatsApp and call follow-ups', 'Follow up with customers who agreed, and measure the extra profit against a group left out.'),
    ]),
    ('sell', 'Sell', 'Plan prices, run offers and help shoppers find the right product.', [
        ('g38', 'Price and markdown planner', 'Suggest prices that balance profit and sales, and plan clearance discounts.'),
        ('20', 'Competitor prices', 'Load competitor offers and see where someone undercuts you.'),
        ('21 g9', 'Offers and coupons', 'Test a promotion on sample carts before it goes live, and make coupon codes in bulk.'),
        ('14', 'Bundles', 'Find products bought together, then price and test a bundle.'),
        ('g10', 'Loyalty, gift cards and credit', 'Run points, tiers, gift cards and store credit.'),
        ('g12', 'Payments', 'Take, refund and route payments between providers. Card numbers are never stored.'),
        ('g13', 'Fraud and disputes', 'Score orders for fraud risk, and gather evidence for disputes.'),
        ('g14', 'Tax and duties', 'Work out GST, VAT, sales tax and import duties.'),
        ('g19 g20', 'Site search', 'Search by market and language, with synonyms and results that learn from clicks.'),
        ('16', 'Searches with no results', 'Find what shoppers looked for and did not get.'),
        ('g21', 'Recommendations', 'Suggest related products that are in stock.'),
        ('g5', 'A/B tests', 'Switch features on for some visitors and compare the results.'),
        ('g37', 'Customer sign-in', 'Work with the sign-in service you use, and flag risky logins.'),
        ('g18 g39', 'Selling to businesses', 'Company accounts with quotes, credit limits and price guidance for deals.'),
        ('g40', 'Trade deals and pack prices', 'Track deals with retailers and check prices across pack sizes.'),
        ('g16', 'Store API and webhooks', 'Let your site read your products, and tell other systems when something changes.'),
        ('g1', 'Price lists by market', 'Give each market its own currency, with fixed prices or prices converted from your base price.'),
        ('g8 g11', 'Cart and checkout', 'Price every line for the shopper\'s market and check stock before the order. Cash on delivery can be switched on.'),
        ('19', 'Search ranking by margin', 'Let margin count as well as relevance, tested on real searches before it goes live.'),
        ('23', 'Shopping chat', 'A shopper asks in plain words and gets in-stock products at today\'s prices.'),
        ('g17', 'Selling through AI agents', 'A product feed and checkout that AI shopping agents can use, with their orders marked.'),
        ('g28', 'Marketplace repricer', 'Get price suggestions inside your lowest, highest and margin limits. You approve each one and enter it on the marketplace.'),
    ]),
    ('deliver', 'Deliver', 'Orders, stock, delivery, customer care and bills.', [
        ('g15', 'Orders', 'Take in orders through the API and follow each one from hold to delivery and return.'),
        ('29', 'One stock count', 'Reserve stock as orders come in, work out a safe number for each sales channel, and update Shopify once your store\'s location is set.'),
        ('28', 'Order routing', 'Choose the warehouse and carrier by cost and delivery promise.'),
        ('26', 'Late deliveries', 'Use carrier scans to spot parcels that are stuck or late, and see which customers to tell.'),
        ('g29', 'Reorders', 'Get suggested purchase orders from sales, stock and lead times.'),
        ('g31', 'Drop-ship vendors', 'Send orders to vendors who ship straight to your customers.'),
        ('g34', 'Warehouses and EDI', 'Send orders to warehouses, and prepare EDI files to send to retailers.'),
        ('g35', 'Helpdesk', 'Sort customer messages into tickets with reply deadlines.'),
        ('g36', 'AI support agent', 'Answer signed-in customers about their own orders and returns. Risky actions wait for a person.'),
        ('27', 'Exchanges and store credit', 'Offer an exchange or credit before a refund.'),
        ('g32', 'Returned items', 'Decide whether to resell, refurbish or clear each item that comes back.'),
        ('30', 'Supplier bill matching', 'Match each bill with the purchase order and what arrived.'),
        ('g30', 'Retailer deductions', 'Sort retailer deductions and prepare the proof to dispute them.'),
        ('g45', 'Subscriptions and seller payouts', 'Run subscription billing, and work out what to pay each seller, with a file for your bank.'),
        ('g33', 'Group accounts', 'Combine accounts from several companies and currencies.'),
    ]),
    ('learn', 'Learn', 'See your ad cost and sales together, and find out what drives them.', [
        ('mix-dashboards', 'Dashboards', 'Spend, sales and return for each channel over time.'),
        ('mix-model mix-overview mix-channels', 'Marketing mix model', 'Estimate what each channel brings to your sales. Up to three models run, so they can be checked against each other.'),
        ('mix-curves', 'Response curves', 'See where more spend on a channel stops helping.'),
        ('mix-drivers', 'What drove results', 'Split each week\'s sales into what each channel added and what would have come anyway.'),
        ('mix-fit mix-compare', 'Model checks', 'Compare predictions with real sales, and one run with another.'),
        ('mix-portfolio', 'Channels and brands together', 'See how channels and brands help each other.'),
        ('g43', 'Attribution', 'Share credit for a sale across the ads and visits before it.'),
        ('g6', 'Shared metrics', 'Define a number once and look it up the same way each time.'),
        ('mix-reports', 'Reports', 'Save a model run as a PDF, a web page or a data export.'),
        ('6', 'Customer value and payback', 'See how long a new customer takes to pay back what you spent to win them.'),
        ('7', 'Lead to revenue', 'Follow leads to invoices and find the slow steps.'),
        ('12', 'Customer objections', 'Find what stops people buying in sales calls and chats, with consent.'),
        ('18', 'Checkout problems', 'See where checkouts stop and why payments fail.'),
        ('17', 'Why returns happen', 'Compare returns by product, batch, warehouse and supplier.'),
        ('5', 'Sales lost to stockouts', 'Estimate what you missed while a product was out of stock.'),
        ('8', 'Product swaps', 'Estimate where sales go if you stop selling a product.'),
    ]),
    ('plan', 'Plan and prove', 'Set the next budget, get a yes, then test whether your ads and promotions worked.', [
        ('mix-budget', 'Budget plan', 'Get a suggested split of your budget across channels.'),
        ('mix-planner mix-plan-lab', 'Scenarios and risk', 'Try your own split and see the expected result as a range.'),
        ('13', 'Campaign plans with real limits', 'Plan spend by channel and week around stock, margin and budget limits.'),
        ('mix-approvals', 'Approvals', 'Send a budget plan to your approver, then push the approved budgets to the ad platforms.'),
        ('mix-experiments 3', 'City and region tests', 'Pick places for more ads and places to compare, then measure the difference.'),
        ('1', 'Did the promotion pay?', 'Measure the extra profit from a promotion against a fair comparison group.'),
        ('g41', 'Forecasts', 'Forecast demand by product and store, with a low, likely and high number.'),
        ('31', 'New product launches', 'Forecast a launch from similar products and share stock between stores.'),
        ('2', 'Price and pack research', 'Load survey answers and simulate how shoppers choose at different prices.'),
        ('9', 'Where to open next', 'See how many people live near each store and what a new one would do.'),
        ('g42', 'Business planning', 'Plan budgets and targets by month, product, place and company.'),
    ]),
]

AI = ('assistant', 'Ask in plain words', 'The assistant knows every step above. It reads the data of the brand you have open, and asks for a Confirm before it changes your ad accounts.', [
    ('', 'Ask about your business', 'Ask why sales dropped or which ads cost too much, and get an answer from your own data.'),
    ('', 'Ask it to do the work', 'For IVIA staff on your brand it can draft copy, prepare a campaign or change a budget. You can use it to approve or reject.'),
    ('mix-connect', 'Use it from other AI apps', 'Connect Claude, ChatGPT or Cursor and work with IVIA Suite from there.'),
    ('g7', 'Limited keys for AI helpers', 'Give an AI helper only the parts it needs. Choose which actions wait for a manager. Calls are logged.'),
])

CONNECTS = [
    ('Ads', 'Meta Ads, Google Ads and Amazon Ads'),
    ('Analytics and tracking', 'Google Analytics, Search Console and Tag Manager'),
    ('Store and marketplaces', 'Shopify and Google Merchant Center. Amazon and Flipkart orders need that marketplace\'s approval first.'),
    ('Messages', 'WhatsApp through Gupshup or Twilio, calls through Twilio, email lists in Klaviyo, and purchase orders emailed through Resend'),
    ('Payments', 'Razorpay and Stripe'),
    ('Your own systems', 'Your order system, and other tools through the API'),
]


def missing():
    """Suite tools that this page does not list, or None when the Suite's catalog is not on this computer."""
    import json, os
    path = os.path.expanduser(CATALOG)
    if not os.path.exists(path): return None
    listed = {i for _, _, _, tools in [*STEPS, AI] for ids, _, _ in tools for i in ids.split()} | LEFT_OUT
    items = json.load(open(path))['items']
    return [f'{items[i]["title"]} ({i})' if i in items else f'no longer in the Suite: {i}' for i in sorted(set(items) ^ listed)]
