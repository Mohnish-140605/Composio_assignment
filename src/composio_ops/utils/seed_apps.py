import os
import pandas as pd

def generate_seed():
    categories = {
        "CRM and Sales": [
            "Salesforce", "HubSpot", "Pipedrive", "Zoho CRM", "Close",
            "Freshsales", "Keap", "Copper", "Insightly", "Nimble"
        ],
        "Support and Helpdesk": [
            "Zendesk", "Freshdesk", "Intercom", "Help Scout", "Front",
            "Gorgias", "Kustomer", "Gladly", "Zohodesk", "Kayako"
        ],
        "Communications and Messaging": [
            "Slack", "Microsoft Teams", "Discord", "Twilio", "Zoom",
            "WhatsApp Business", "Telegram", "Sendbird", "Mattermost", "RingCentral"
        ],
        "Marketing, Ads, Email and Social": [
            "Mailchimp", "ActiveCampaign", "SendGrid", "Twitter API", "Facebook Graph API",
            "LinkedIn Marketing", "Klaviyo", "Marketo", "Buffer", "Hootsuite"
        ],
        "Ecommerce": [
            "Shopify", "WooCommerce", "BigCommerce", "Magento", "Stripe Checkout",
            "Square", "Etsy API", "Gumroad", "Lemon Squeezy", "Snipcart"
        ],
        "Data, SEO and Scraping": [
            "Ahrefs", "Semrush", "Clearbit", "Apollo.io", "Scrapingbee",
            "Apify", "Moz", "SerpApi", "Hunter.io", "BrightData"
        ],
        "Developer, Infra and Data platforms": [
            "GitHub", "GitLab", "AWS", "Google Cloud", "Supabase",
            "Vercel", "Netlify", "Datadog", "Snowflake", "Sentry"
        ],
        "Productivity and Project Management": [
            "Notion", "Asana", "Jira", "Trello", "ClickUp",
            "Linear", "Monday.com", "Airtable", "Todoist", "Coda"
        ],
        "Finance and Fintech": [
            "Stripe", "Plaid", "QuickBooks", "Xero", "Brex",
            "Ramp", "Wise", "Square API", "PayPal", "Gusto"
        ],
        "AI, Research and Media-native": [
            "OpenAI", "Anthropic", "Hugging Face", "Midjourney", "ElevenLabs",
            "Replicate", "Pinecone", "Weaviate", "Perplexity", "Cohere"
        ]
    }

    data = []
    for cat, apps in categories.items():
        for app in apps:
            data.append({"Category": cat, "App Name": app})

    df = pd.DataFrame(data)
    
    os.makedirs('data', exist_ok=True)
    df.to_csv('data/apps_seed.csv', index=False)
    print(f"Generated data/apps_seed.csv with {len(df)} apps.")

if __name__ == '__main__':
    generate_seed()
