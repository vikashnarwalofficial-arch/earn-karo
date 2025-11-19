import requests
from bs4 import BeautifulSoup
import telegram
import asyncio
import schedule
import time
import hashlib

# ======== APNI DETAILS YAHAN DAAL DO ========
YOUR_EARNKARO_REFERRAL_CODE = "your_referral_code"  # jaise: 1A2B3C ya jo bhi ho
# Example referral format: https://ekaro.in/enkr2025.....?ref=1A2B3C

TELEGRAM_BOT_TOKEN = "123456789:AAFxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"  # BotFather se
TELEGRAM_CHANNEL_USERNAME = "@yourchannelusername"  # jaise @BestDealsIndia

# Optional: agar private channel hai to channel ID daal do (-100xxxxxxx)
# TELEGRAM_CHANNEL_ID = -1001234567890

posted_hashes = set()  # duplicate post na ho isliye

def get_earnkaro_deals():
    url = "https://earnkaro.com/deals"
    headers = {"User-Agent": "Mozilla/5.0"}
    
    try:
        r = requests.get(url, headers=headers, timeout=15)
        soup = BeautifulSoup(r.text, 'html.parser')
        deals = []

        # EarnKaro ke current structure ke hisab se (Nov 2025 tak kaam karega)
        cards = soup.find_all('div', class_='deal-card')[:15]  # top 15 deals
        
        for card in cards:
            try:
                title = card.find('h3').get_text(strip=True)
                try:
                    discount = card.find('span', class_='discount').get_text(strip=True)
                except:
                    discount = ""
                
                link_tag = card.find('a', href=True)
                original_link = "https://earnkaro.com" + link_tag['href']
                
                # EarnKaro ka affiliate link banate hain
                affiliate_link = f"{original_link}?ref={YOUR_EARNKARO_REFERRAL_CODE}"
                
                caption = f"""
*{title}*

{discount}

[🛒 Deal Lelo]({affiliate_link})

Via @YourChannel | More deals → @YourChannel
                """
                
                # Duplicate check ke liye hash
                deal_hash = hashlib.md5(title.encode()).hexdigest()
                
                if deal_hash not in posted_hashes:
                    deals.append({
                        'caption': caption,
                        'link': affiliate_link,
                        'hash': deal_hash
                    })
                    posted_hashes.add(deal_hash)
                    
            except Exception as e:
                continue
                
        return deals
    except:
        return []

async def post_to_telegram():
    bot = telegram.Bot(token=TELEGRAM_BOT_TOKEN)
    deals = get_earnkaro_deals()
    
    if not deals:
        print("Koi naya deal nahi mila.")
        return
        
    for deal in deals[:5]:  # ek baar mein zyada se zyada 5 post
        try:
            await bot.send_message(
                chat_id=TELEGRAM_CHANNEL_USERNAME,
                text=deal['caption'],
                parse_mode='Markdown',
                disable_web_page_preview=False
            )
            print(f"Posted: {deal['caption'][:50]}...")
            time.sleep(10)  # Telegram rate limit se bachne ke liye
        except Exception as e:
            print("Error posting:", e)

def job():
    print("Checking new deals from EarnKaro...")
    asyncio.run(post_to_telegram())

# Har 2 ghante mein check karega
schedule.every(2).hours.do(job)

# Pehli baar turant chalao
job()

print("EarnKaro Auto Poster Bot started!")
while True:
    schedule.run_pending()
    time.sleep(60)
