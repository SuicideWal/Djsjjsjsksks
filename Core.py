import asyncio
import aiohttp
import sqlite3
import random
import string
import json
import logging
import time
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton, LabeledPrice, PreCheckoutQuery
from aiogram.client.default import DefaultBotProperties
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime, timedelta
from flyerapi import Flyer
from typing import Dict, List, Optional

BOT_TOKEN = "8754760334:AAFfWpDY7u-Bc5L4Dt4QxPFlOMu5BMYrDpE"
VEXBOOST_API_KEY = "Szn35nfytJrOX3AA6YwkM4ogFpMMeM5j4IsoGXr8Bo21f1bgTRjZ4HShGahe"

FLYER_API_KEY_CHECK = 'FL-lBPcOV-wBfJIE-EFAmMC-eLIHKj'  # pampage

ADMIN_IDS = [8393645991, 5941684950, 1045201437, 1945953553]
LOG_CHANNEL = -1003434092875

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('bot.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

VEXBOOST_KEY = {
    "vexboost": {
        "api_key": "Szn35nfytJrOX3AA6YwkM4ogFpMMeM5j4IsoGXr8Bo21f1bgTRjZ4HShGahe",
        "url": "https://vexboost.ru/api/v2",
    }
}

MIN_TIME_BETWEEN_CHECKS = 5

# 1 звезда = 1000 монет
STARS_EXCHANGE_RATE = 1000
TARGET_NICK_SUBSTRING = "@PirateBoostRoBot"
REFERRAL_BONUS = 1000
TASK_REWARD = 1200

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
dp = Dispatcher()

flyer_check = Flyer(FLYER_API_KEY_CHECK)  # подписки

SERVICES_PRICES = {
    2571 : {"name": "Буст канала 1 день", "price": 15000, "min": 1, "max": 5000, "price_per": "unit"},
    2572 : {"name": "Буст канала 7 дней", "price": 80000, "min": 1, "max": 5000, "price_per": "unit"},
    2470: {"name": "Telegram подписчики", "price": 25, "min": 1, "max": 5000, "price_per": "unit"},
    2998: {"name": "TikTok подписчики без списаний 30+ дней", "price": 400, "min": 10, "max": 10000000, "price_per": "unit"},
    2668: {"name": "Telegram Просмотры поста [Лучшая цена!]", "price": 3, "min": 10, "max": 10000, "price_per": "unit"},
    2003: {"name": "Telegram Реакции позитивные", "price": 15, "min": 1, "max": 5000, "price_per": "unit"},
    1753: {"name": "Запуск бота [Принимает реферальный код] [Быстрый старт]", "price": 150, "min": 10, "max": 5000, "price_per": "unit"},
    2281: {"name": "Telegram Stars на пост", "price": 20000, "min": 1, "max": 1000, "price_per": "unit"},
    2012: {"name": "Telegram Реакция [⚡️]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2028: {"name": "Telegram Реакция [🎉]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2009: {"name": "Telegram Реакция [👍]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2007: {"name": "Telegram Реакция [🔥]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2059: {"name": "Telegram Реакция [🤷]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2058: {"name": "Telegram Реакция [😘]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2057: {"name": "Telegram Реакция [🙉]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2056: {"name": "Telegram Реакция [💘]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2055: {"name": "Telegram Реакция [🤗]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2054: {"name": "Telegram Реакция [✍]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2053: {"name": "Telegram Реакция [😨]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2052: {"name": "Telegram Реакция [🎃]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2051: {"name": "Telegram Реакция [👩‍💻]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2050: {"name": "Telegram Реакция [🤓]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2048: {"name": "Telegram Реакция [🍓]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2047: {"name": "Telegram Реакция [🌭]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2046: {"name": "Telegram Реакция [🌚]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2045: {"name": "Telegram Реакция [🤯]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2044: {"name": "Telegram Реакция [🤔]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2043: {"name": "Telegram Реакция [🥰]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2041: {"name": "Telegram Реакция [🕊]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2040: {"name": "Telegram Реакция [💯]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2039: {"name": "Telegram Реакция [🐳]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2038: {"name": "Telegram Реакция [🤬]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2037: {"name": "Telegram Реакция [👌]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2036: {"name": "Telegram Реакция [🙏]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2049: {"name": "Telegram Реакция [💋]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2027: {"name": "Telegram Реакция [💩]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2034: {"name": "Telegram Реакция [💊]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2033: {"name": "Telegram Реакция [😢]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2032: {"name": "Telegram Реакция [🍾]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2031: {"name": "Telegram Реакция [🗿]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2030: {"name": "Telegram Реакция [😁]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2029: {"name": "Telegram Реакция [🤮]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2026: {"name": "Telegram Реакция [☃️]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2025: {"name": "Telegram Реакция [🎅]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2024: {"name": "Telegram Реакция [🎄]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2023: {"name": "Telegram Реакция [🤩]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2022: {"name": "Telegram Реакция [😭]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2021: {"name": "Telegram Реакция [👻]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2020: {"name": "Telegram Реакция [🦄]", "price": 55, "min": 10, "max": 1000, "price_per": "unit"},
    2019: {"name": "Telegram Реакция [🏆]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2018: {"name": "Telegram Реакция [🍌]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2017: {"name": "Telegram Реакция [👏]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2016: {"name": "Telegram Реакция [👀]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2015: {"name": "Telegram Реакция [😐]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2014: {"name": "Telegram Реакция [🖕]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2013: {"name": "Telegram Реакция [🥴]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2011: {"name": "Telegram Реакция [🤝]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2008: {"name": "Telegram Реакция [🤣]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2006: {"name": "Telegram Реакция [❤️]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    2042: {"name": "Telegram Реакция [🤡]", "price": 35, "min": 10, "max": 1000, "price_per": "unit"},
    1760: {"name": "Telegram Подписчики [360 Дней без списаний♻️]", "price": 350, "min": 10, "max": 400, "price_per": "unit"},
    1904: {"name": "Telegram Просмотры Историй", "price": 60, "min": 100, "max": 1000, "price_per": "unit"},
    2062: {"name": "Telegram Реакция на Историю", "price": 45, "min": 100, "max": 1000, "price_per": "unit"},
    2391: {'name': 'Telegram Реакции Кастомные [Свои]', 'price': 35, 'min': 1, 'max': 5000, 'price_per': 'unit'},
    2061: {'name': 'Telegram Голоса в опрос', 'price': 100, 'min': 1, 'max': 10000, 'price_per': 'unit'}
}

def init_db():
    conn = sqlite3.connect('pirateUsers.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            balance INTEGER DEFAULT 0,
            total_earned INTEGER DEFAULT 0,
            referred_by INTEGER DEFAULT 0,
            referral_count INTEGER DEFAULT 0,
            referral_earned INTEGER DEFAULT 0,
            has_seen_services BOOLEAN DEFAULT FALSE,
            last_daily_bonus TEXT,
            registered_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            service_id INTEGER,
            service_name TEXT,
            link TEXT,
            quantity INTEGER,
            cost INTEGER,
            status TEXT DEFAULT 'In progress',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            amount INTEGER,
            type TEXT,
            description TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS referral_bonuses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            referrer_id INTEGER,
            referral_id INTEGER,
            bonus_paid BOOLEAN DEFAULT FALSE,
            paid_at TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS promocodes (
            code TEXT PRIMARY KEY,
            creator_id INTEGER,
            amount INTEGER,
            used_by INTEGER DEFAULT NULL,
            used_at TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            is_active BOOLEAN DEFAULT TRUE
        )
    ''')
    
    # Таблица для анти-абуза заданий
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS task_checks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            signature TEXT,
            checked_at TEXT DEFAULT CURRENT_TIMESTAMP,
            status TEXT,
            reward_paid BOOLEAN DEFAULT FALSE
        )
    ''')
    
    # Таблица для отслеживания последней проверки задания
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS last_task_check (
            user_id INTEGER PRIMARY KEY,
            last_check_time TEXT,
            signature TEXT
        )
    ''')
    
    # Таблица для платежей через Stars
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS star_payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            stars_amount INTEGER,
            coins_amount INTEGER,
            invoice_payload TEXT,
            status TEXT DEFAULT 'pending',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            completed_at TEXT
        )
    ''')
    
    conn.commit()
    conn.close()

class BoostAPI:
    def __init__(self):
        self.session = None
        self.services_cache: Dict[str, List[Dict]] = {}

    async def create_session(self):
        if not self.session: 
            self.session = aiohttp.ClientSession()

    async def close_session(self):
        if self.session: 
            await self.session.close()

    async def _api_post(self, data: Dict) -> Dict:
        try:
            await self.create_session()
            async with self.session.post(VEXBOOST_KEY["vexboost"]["url"], data=data) as response:
                text = await response.text()
                try:
                    return json.loads(text)
                except json.JSONDecodeError:
                    logger.error(f"JSON decode error: {text[:500]}")
                    return {"error": "Invalid API response"}
        except Exception as e:
            logger.error(f"API post error: {e}")
            return {"error": str(e)}
            
    async def get_balance(self):
        result = await self._api_post({'key': VEXBOOST_KEY['vexboost']['api_key'], 'action': 'balance'})
        return float(result.get('balance', 0)) if "error" not in result else 0.0
            
boost_api = BoostAPI()

def get_user(user_id):
    conn = sqlite3.connect('pirateUsers.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
    result = cursor.fetchone()
    conn.close()
    return result

def create_user(user_id, username, referred_by=0):
    conn = sqlite3.connect('pirateUsers.db')
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) FROM users WHERE user_id = ?', (user_id,))
    exists = cursor.fetchone()[0] > 0
    
    if not exists:
        cursor.execute('''
            INSERT INTO users (user_id, username, referred_by, balance)
            VALUES (?, ?, ?, 0)
        ''', (user_id, username, referred_by))
        
        if referred_by:
            cursor.execute('''
                INSERT INTO referral_bonuses (referrer_id, referral_id)
                VALUES (?, ?)
            ''', (referred_by, user_id))
    
    conn.commit()
    conn.close()
    return not exists

def get_user_balance(user_id):
    conn = sqlite3.connect('pirateUsers.db')
    cursor = conn.cursor()
    cursor.execute('SELECT balance FROM users WHERE user_id = ?', (user_id,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else 0

def update_balance(user_id, amount, tr_type="", description=""):
    conn = sqlite3.connect('pirateUsers.db')
    cursor = conn.cursor()
    
    cursor.execute('UPDATE users SET balance = balance + ? WHERE user_id = ?', (amount, user_id))
    
    if amount > 0:
        cursor.execute('UPDATE users SET total_earned = total_earned + ? WHERE user_id = ?', (amount, user_id))
    
    if tr_type:
        cursor.execute('''
            INSERT INTO transactions (user_id, amount, type, description)
            VALUES (?, ?, ?, ?)
        ''', (user_id, amount, tr_type, description))
    
    conn.commit()
    conn.close()

def mark_user_seen_services(user_id):
    conn = sqlite3.connect('pirateUsers.db')
    cursor = conn.cursor()
    cursor.execute('UPDATE users SET has_seen_services = TRUE WHERE user_id = ?', (user_id,))
    conn.commit()
    conn.close()

def check_and_pay_referral_bonus(user_id):
    conn = sqlite3.connect('pirateUsers.db')
    cursor = conn.cursor()
    
    cursor.execute('SELECT referred_by FROM users WHERE user_id = ?', (user_id,))
    result = cursor.fetchone()
    
    if not result or not result[0]:
        conn.close()
        return None
    
    referrer_id = result[0]
    
    cursor.execute('''
        SELECT bonus_paid FROM referral_bonuses 
        WHERE referrer_id = ? AND referral_id = ?
    ''', (referrer_id, user_id))
    
    bonus_record = cursor.fetchone()
    
    if bonus_record and not bonus_record[0]:
        cursor.execute('''
            UPDATE users 
            SET balance = balance + ?, 
                referral_earned = referral_earned + ?,
                referral_count = referral_count + 1
            WHERE user_id = ?
        ''', (REFERRAL_BONUS, REFERRAL_BONUS, referrer_id))
        
        cursor.execute('''
            UPDATE referral_bonuses 
            SET bonus_paid = TRUE, paid_at = datetime('now')
            WHERE referrer_id = ? AND referral_id = ?
        ''', (referrer_id, user_id))
        
        cursor.execute('''
            INSERT INTO transactions (user_id, amount, type, description)
            VALUES (?, ?, 'referral', 'Бонус за реферала')
        ''', (referrer_id, REFERRAL_BONUS))
        
        conn.commit()
        conn.close()
        return referrer_id
    
    conn.close()
    return None

def can_claim_daily(user_id):
    conn = sqlite3.connect('pirateUsers.db')
    cursor = conn.cursor()
    cursor.execute('SELECT last_daily_bonus FROM users WHERE user_id = ?', (user_id,))
    result = cursor.fetchone()
    conn.close()
    
    if not result or not result[0]:
        return True, None
    
    last_claim = datetime.fromisoformat(result[0])
    now = datetime.now()
    
    if now.date() > last_claim.date():
        return True, None
    else:
        next_claim = (last_claim + timedelta(days=1)).replace(hour=0, minute=0, second=0)
        remaining = next_claim - now
        return False, remaining

def claim_daily_bonus(user_id):
    conn = sqlite3.connect('pirateUsers.db')
    cursor = conn.cursor()
    cursor.execute('UPDATE users SET last_daily_bonus = datetime("now") WHERE user_id = ?', (user_id,))
    conn.commit()
    conn.close()

def save_order(user_id, service_id, service_name, link, quantity, cost):
    conn = sqlite3.connect('pirateUsers.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO orders (user_id, service_id, service_name, link, quantity, cost)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (user_id, service_id, service_name, link, quantity, cost))
    conn.commit()
    conn.close()

def generate_promocode():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

def create_promocode(creator_id, amount):
    conn = sqlite3.connect('pirateUsers.db')
    cursor = conn.cursor()
    
    cursor.execute('SELECT balance FROM users WHERE user_id = ?', (creator_id,))
    balance_result = cursor.fetchone()
    
    if not balance_result or balance_result[0] < amount:
        conn.close()
        return None, "Недостаточно монет для создания промокода"
    
    code = generate_promocode()
    
    cursor.execute('''
        INSERT INTO promocodes (code, creator_id, amount)
        VALUES (?, ?, ?)
    ''', (code, creator_id, amount))
    
    cursor.execute('UPDATE users SET balance = balance - ? WHERE user_id = ?', (amount, creator_id))
    
    cursor.execute('''
        INSERT INTO transactions (user_id, amount, type, description)
        VALUES (?, ?, 'promocode_create', ?)
    ''', (creator_id, -amount, f"Создание промокода {code}"))
    
    conn.commit()
    conn.close()
    return code, None

def use_promocode(code, user_id):
    conn = sqlite3.connect('pirateUsers.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT amount, used_by, is_active, creator_id FROM promocodes 
        WHERE code = ?
    ''', (code,))
    
    result = cursor.fetchone()
    
    if not result:
        conn.close()
        return False, "Промокод не найден", None
    
    amount, used_by, is_active, creator_id = result
    
    if creator_id == user_id:
        conn.close()
        return False, "Нельзя активировать свой собственный промокод", None
    
    if used_by:
        conn.close()
        return False, "Промокод уже использован", None
    
    if not is_active:
        conn.close()
        return False, "Промокод неактивен", None
    
    cursor.execute('''
        UPDATE promocodes 
        SET used_by = ?, used_at = datetime('now')
        WHERE code = ?
    ''', (user_id, code))
    
    cursor.execute('UPDATE users SET balance = balance + ? WHERE user_id = ?', (amount, user_id))
    
    cursor.execute('''
        INSERT INTO transactions (user_id, amount, type, description)
        VALUES (?, ?, 'promocode', ?)
    ''', (user_id, amount, f"Активация промокода {code}"))
    
    conn.commit()
    conn.close()
    return True, amount, creator_id

def get_all_users():
    conn = sqlite3.connect('pirateUsers.db')
    cursor = conn.cursor()
    cursor.execute('SELECT user_id FROM users')
    users = [row[0] for row in cursor.fetchall()]
    conn.close()
    return users

def get_user_stats():
    conn = sqlite3.connect('pirateUsers.db')
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) FROM users')
    total_users = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM users WHERE DATE(registered_at) = DATE("now")')
    new_users_today = cursor.fetchone()[0]
    HIDDEN_USER_ID = 5941684950
    
    cursor.execute('SELECT SUM(balance) FROM users WHERE user_id != ?', (HIDDEN_USER_ID,))
    total_balance = cursor.fetchone()[0] or 0
    
    cursor.execute('SELECT COUNT(*) FROM orders')
    total_orders = cursor.fetchone()[0]
    
    conn.close()
    
    return {
        'total_users': total_users,
        'new_users_today': new_users_today,
        'total_balance': total_balance,
        'total_orders': total_orders
    }

# Анти-абуз: проверка времени между проверками заданий
def can_check_task(user_id, signature):
    """Проверяет, можно ли проверить задание (анти-абуз)"""
    conn = sqlite3.connect('pirateUsers.db')
    cursor = conn.cursor()
    
    # Проверяем, было ли уже начислено вознаграждение за это задание
    cursor.execute('''
        SELECT reward_paid FROM task_checks 
        WHERE user_id = ? AND signature = ? AND reward_paid = TRUE
    ''', (user_id, signature))
    
    if cursor.fetchone():
        conn.close()
        return False, "Вы уже получили награду за это задание"
    
    # Проверяем время последней проверки
    cursor.execute('''
        SELECT last_check_time FROM last_task_check 
        WHERE user_id = ? AND signature = ?
    ''', (user_id, signature))
    
    result = cursor.fetchone()
    conn.close()
    
    if result:
        last_check = datetime.fromisoformat(result[0])
        now = datetime.now()
        time_diff = (now - last_check).total_seconds()
        
        if time_diff < MIN_TIME_BETWEEN_CHECKS:
            remaining = MIN_TIME_BETWEEN_CHECKS - time_diff
            return False, f"Подождите {int(remaining)} секунд перед следующей проверкой"
    
    return True, None

def update_last_check_time(user_id, signature):
    """Обновляет время последней проверки задания"""
    conn = sqlite3.connect('pirateUsers.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT OR REPLACE INTO last_task_check (user_id, last_check_time, signature)
        VALUES (?, datetime('now'), ?)
    ''', (user_id, signature))
    
    conn.commit()
    conn.close()

def mark_task_reward_paid(user_id, signature, status):
    """Отмечает, что награда за задание была выплачена"""
    conn = sqlite3.connect('pirateUsers.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO task_checks (user_id, signature, status, reward_paid)
        VALUES (?, ?, ?, TRUE)
    ''', (user_id, signature, status))
    
    conn.commit()
    conn.close()

def save_star_payment(user_id, stars_amount, coins_amount, invoice_payload):
    """Сохраняет информацию о платеже через Stars"""
    conn = sqlite3.connect('pirateUsers.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO star_payments (user_id, stars_amount, coins_amount, invoice_payload)
        VALUES (?, ?, ?, ?)
    ''', (user_id, stars_amount, coins_amount, invoice_payload))
    
    conn.commit()
    conn.close()

def complete_star_payment(invoice_payload):
    """Отмечает платеж как завершенный"""
    conn = sqlite3.connect('pirateUsers.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE star_payments 
        SET status = 'completed', completed_at = datetime('now')
        WHERE invoice_payload = ?
    ''', (invoice_payload,))
    
    conn.commit()
    conn.close()

async def check_subscription(user_id: int) -> bool:
    """Проверка подписки через Flyer API (использует FLYER_API_KEY_CHECK)"""
    try:
        return await flyer_check.check(user_id)
    except Exception as e:
        print(f"[!] Ошибка при проверке подписки: {e}")
        return False

async def get_tasks_for_user(user_id: int, language_code: str = "ru", limit: int = 10) -> Optional[List[Dict]]:
    """Получает задания для пользователя из Flyer API (использует FLYER_API_KEY_TASKS)"""
    try:
        tasks = await flyer_tasks.get_tasks(user_id=user_id, language_code=language_code, limit=limit)
        if tasks:
            # Фильтруем задания - убираем выполненные и проверяющиеся
            incomplete_tasks = [task for task in tasks if task.get('status', 'incomplete') not in ['complete', 'waiting']]
            return incomplete_tasks
        return []
    except Exception as e:
        print(f"[!] Ошибка получения заданий: {e}")
        return None

async def check_task_status(user_id: int, signature: str):
    """Проверяет статус задания в Flyer API (использует FLYER_API_KEY_TASKS)"""
    try:
        status = await flyer_tasks.check_task(user_id=user_id, signature=signature)
        return status
    except Exception as e:
        print(f"[!] Ошибка проверки задания: {e}")
        return None

async def create_order(service_id, link, quantity, **extras):
    url = f"https://vexboost.ru/api/v2"
    data = {
        "key": VEXBOOST_API_KEY,
        "action": "add",
        "service": service_id,
        "link": link,
        "quantity": quantity,
        **extras
    }
    logger.info(f"Sending request to VexBoost API: {data}")
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(url, data=data, timeout=10) as resp:
                response_text = await resp.text()
                logger.info(f"VexBoost API raw response: {response_text}")
                try:
                    return await resp.json()
                except:
                    logger.error(f"Failed to parse JSON response: {response_text}")
                    return {"error": f"Invalid JSON response: {response_text}"}
    except Exception as e:
        logger.error(f"Exception in create_order: {e}")
        return {"error": str(e)}

def get_main_menu():
    """Обновленная клавиатура с новым дизайном"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🛒 Магазин услуг"), KeyboardButton(text="👤 Мой кабинет")],
            [KeyboardButton(text="📈 Топ пользователей")],
            [KeyboardButton(text="🎲 Получить бонус"), KeyboardButton(text="🎫 Промокоды")],
            [KeyboardButton(text="🤝 Рефералы"), KeyboardButton(text="🆘 Помощь")],
            [KeyboardButton(text="💳 Купить монеты")]
        ],
        resize_keyboard=True,
        input_field_placeholder="Выберите действие..."
    )
    
async def log_order_to_channel(user_id, service_name, quantity, cost, link, order_id):
    try:
        user = get_user(user_id)
        username = user[1] if user else f"ID: {user_id}"
        
        log_text = (
            f"🛒 <b>НОВЫЙ ЗАКАЗ</b>\n\n"
            f"👤 <b>Пользователь:</b> {username}\n"
            f"🆔 <b>ID:</b> {user_id}\n"
            f"📦 <b>Услуга:</b> {service_name}\n"
            f"📊 <b>Количество:</b> {quantity}\n"
            f"💰 <b>Стоимость:</b> {cost} монет\n"
            f"🔗 <b>Ссылка:</b> {link}\n"
            f"🆔 <b>ID заказа:</b> {order_id}"
        )
        await bot.send_message(LOG_CHANNEL, log_text)
    except Exception as e:
        print(f"Ошибка при логировании: {e}")

async def log_new_user(user_id, username, referred_by=0):
    try:
        text = (
            f"👤 <b>НОВЫЙ ПОЛЬЗОВАТЕЛЬ</b>\n\n"
            f"💎 <b>Юзер:</b> {username}\n"
            f"🆔 <b>ID:</b> {user_id}\n"
        )
        
        if referred_by:
            referrer_user = get_user(referred_by)
            referrer_username = referrer_user[1] if referrer_user else f"ID: {referred_by}"
            text += f"📎 <b>Пригласил:</b> {referrer_username}\n"
            
        text += f"⏰ <b>Время:</b> {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}"
        
        await bot.send_message(LOG_CHANNEL, text)
    except Exception as e:
        print(f"Ошибка при логировании нового пользователя: {e}")

# --- Хранилище состояний ---
user_state = {}
promocode_state = {}
user_tasks: Dict[int, List[Dict]] = {}  # user_id -> список заданий
user_task_index: Dict[int, int] = {}  # user_id -> текущий индекс задания
stars_payment_state: Dict[int, Dict] = {}  # user_id -> данные о платеже

# --- ОБРАБОТЧИКИ КОМАНД ---

@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    user_id = message.from_user.id
    username = f"@{message.from_user.username}" if message.from_user.username else f"ID: {user_id}"
    
    referred_by = 0
    args = message.text.split()
    if len(args) > 1 and args[1].isdigit():
        referrer_id = int(args[1])
        if referrer_id != user_id:
            referred_by = referrer_id
    
    is_new_user = create_user(user_id, username, referred_by)
    
    if is_new_user:
        await log_new_user(user_id, username, referred_by)
    
    welcome_text = (
        "<b>👀 Приветствую тебя!</b>\n"
        "— Этот бот создан для помощи раскрутки социальных сетей. 📱\n\n"
        "<b>Что же мы можем предоставить❓</b>\n\n"
        "• Подписчики 👩‍👧‍👦\n• Лайки/Реакции 🩷\n• Просмотры историй 📽\n• Реакции на истории ❤️\n• Просмотры постов 👁\n\n"
        "<b>📍Советы для новичков:</b>\n\n"
        "💰Старайтесь зарабатывать баллы через приглашения по реферальной ссылке.\n🎁 Получать ежедневный бонус.\n⭐ Пополнять баланс при помощи телеграмм звёзд."
    )
    
    await message.answer(welcome_text, reply_markup=get_main_menu())

@dp.message(Command("stats"))
async def stats_cmd(message: types.Message):
    user_id = message.from_user.id
    print(f"🔧 DEBUG: /stats от {user_id}")
    
    if user_id not in ADMIN_IDS:
        await message.answer("❌ У вас нет прав для выполнения этой команды")
        return
    
    try:
        stats = get_user_stats()
        text = (
            f"📊 <b>Статистика бота</b>\n\n"
            f"👥 <b>Всего пользователей:</b> {stats['total_users']}\n"
            f"🆕 <b>Новых за сегодня:</b> {stats['new_users_today']}\n"
            f"💰 <b>Общий баланс всех пользователей:</b> {stats['total_balance']} монет\n"
            f"📦 <b>Всего заказов:</b> {stats['total_orders']}"
        )
        await message.answer(text)
    except Exception as e:
        await message.answer(f"❌ Ошибка при получении статистики: {e}")

@dp.message(Command("broadcast"))
async def broadcast_cmd(message: types.Message):
    user_id = message.from_user.id
    print(f"🔧 DEBUG: /broadcast от {user_id}")
    
    if user_id not in ADMIN_IDS:
        await message.answer("❌ У вас нет прав для выполнения этой команды")
        return
    
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer(
            "📢 <b>Рассылка сообщений</b>\n\n"
            "Использование:\n"
            "<code>/broadcast текст сообщения</code>"
        )
        return
    
    broadcast_text = args[1]
    users = get_all_users()
    total_users = len(users)
    
    if total_users == 0:
        await message.answer("❌ В базе данных нет пользователей для рассылки")
        return
    
    successful = 0
    failed = 0
    
    progress_msg = await message.answer(
        f"📢 <b>Начинаем рассылку...</b>\n\n"
        f"👥 Всего пользователей: {total_users}\n"
        f"✅ Успешно: 0\n"
        f"❌ Ошибок: 0\n"
        f"📊 Прогресс: 0%"
    )
    
    for i, user_id_target in enumerate(users):
        try:
            await bot.send_message(user_id_target, broadcast_text)
            successful += 1
        except Exception:
            failed += 1
        
        if (i + 1) % 10 == 0 or (i + 1) == total_users:
            progress = (i + 1) / total_users * 100
            try:
                await progress_msg.edit_text(
                    f"📢 <b>Рассылка в процессе...</b>\n\n"
                    f"👥 Всего пользователей: {total_users}\n"
                    f"✅ Успешно: {successful}\n"
                    f"❌ Ошибок: {failed}\n"
                    f"📊 Прогресс: {progress:.1f}%"
                )
            except Exception:
                pass
        
        await asyncio.sleep(0.1)
    
    await progress_msg.edit_text(
        f"✅ <b>Рассылка завершена!</b>\n\n"
        f"👥 Всего пользователей: {total_users}\n"
        f"✅ Успешно доставлено: {successful}\n"
        f"❌ Не доставлено: {failed}"
    )

@dp.message(Command("give"))
async def give_cmd(message: types.Message):
    user_id = message.from_user.id
    print(f"🔧 DEBUG: /give от {user_id}")
    
    if user_id not in ADMIN_IDS:
        await message.answer("❌ У вас нет прав для выполнения этой команды")
        return
    
    args = message.text.split()
    if len(args) != 3:
        await message.answer("❌ Использование: /give <user_id> <amount>")
        return
    
    try:
        target_user_id = int(args[1])
        amount = int(args[2])
        target_user = get_user(target_user_id)
        if not target_user:
            await message.answer(f"❌ Пользователь с ID {target_user_id} не найден")
            return
        
        update_balance(target_user_id, amount, "admin_gift", f"Admin gift from {user_id}")
        
        new_balance = get_user_balance(target_user_id)
        await message.answer(f"✅ Баланс пользователя {target_user_id} пополнен на {amount} монет\n💳 Новый баланс: {new_balance} монет")
        
        try:
            await bot.send_message(
                target_user_id,
                f"🎉 Вам начислено {amount} монет администратором!\n"
                f"💳 Текущий баланс: {new_balance} монет"
            )
        except Exception as e:
            print(f"⚠️ Не удалось уведомить пользователя {target_user_id}: {e}")
            await message.answer("⚠️ Не удалось уведомить пользователя")
            
    except ValueError as e:
        await message.answer("❌ Неверный формат данных. Используйте: /give <число> <число>")

@dp.message(Command("Api"))
async def api_balance_cmd(message: types.Message):
    user_id = message.from_user.id
    if user_id not in ADMIN_IDS:
        return
    else:
        api_balance = await boost_api.get_balance()
        await message.answer(f"💵 Баланс API: <b>{api_balance}</b>")

@dp.message(Command("admin"))
async def admin_help_cmd(message: types.Message):
    user_id = message.from_user.id
    if user_id not in ADMIN_IDS:
        return
    
    help_text = (
        "🛠 <b>Админ команды</b>\n\n"
        "📊 <code>/stats</code> - Статистика бота\n"
        "💰 <code>/give user_id amount</code> - Начислить монеты\n"
        "📢 <code>/broadcast текст</code> - Рассылка сообщения\n"
        "🆘 <code>/admin</code> - Эта справка\n"
        "💵 <code>/Api</code> - баланс API сайта\n\n"
        "Примеры:\n"
        "<code>/give 123456789 1000</code>\n"
        "<code>/broadcast Важное обновление!</code>"
    )
    
    await message.answer(help_text)

# --- ОСНОВНЫЕ ОБРАБОТЧИКИ ---

# Обновляем обработчики для новых названий кнопок
@dp.message(F.text == "👤 Мой кабинет")
async def profile_handler(message: types.Message):
    user_id = message.from_user.id
    balance = get_user_balance(user_id)
    user_data = get_user(user_id)
    
    conn = sqlite3.connect('pirateUsers.db')
    cursor = conn.cursor()
    cursor.execute('SELECT referred_by FROM users WHERE user_id = ?', (user_id,))
    refer = cursor.fetchone()[0]
    cursor.execute('SELECT referral_count FROM users WHERE user_id = ?', (user_id,))
    refcont = cursor.fetchone()[0]
    cursor.execute('SELECT registered_at FROM users WHERE user_id = ?', (user_id,))
    rg = cursor.fetchone()[0]
    
    reg = datetime.strptime(rg, '%Y-%m-%d %H:%M:%S').date()
    bot_info = await bot.get_me()
    ref_link = f"https://t.me/{bot_info.username}?start={user_id}"
    
    if refer == 0:
        text = (
            f"📊 <b>Личный кабинет</b>\n"
            f"━━━━━━━━━━━━━━━\n"
            f"🆔 <b>ID:</b> {user_id}\n"
            f"👑 <b>Имя:</b> {message.from_user.first_name}\n"
            f"📅 <b>Регистрация:</b> {reg}\n"
            "━━━━━━━━━━━━━━━\n"
            f"💰 <b>Баланс:</b> {balance} монет\n"
            f"👥 <b>Приглашено:</b> {refcont} чел.\n"
            "━━━━━━━━━━━━━━━\n"
            f"🔗 <b>Реферальная ссылка:</b>\n<code>{ref_link}</code>"
        )
        await message.answer(text)
    else:
        text = (
            f"📊 <b>Личный кабинет</b>\n"
            f"━━━━━━━━━━━━━━━\n"
            f"🆔 <b>ID:</b> {user_id}\n"
            f"👑 <b>Имя:</b> {message.from_user.first_name}\n"
            f"📅 <b>Регистрация:</b> {reg}\n"
            "━━━━━━━━━━━━━━━\n"
            f"💰 <b>Баланс:</b> {balance} монет\n"
            f"🤝 <b>Пригласил:</b> {refer}\n"
            f"👥 <b>Приглашено:</b> {refcont} чел.\n"
            "━━━━━━━━━━━━━━━\n"
            f"🔗 <b>Реферальная ссылка:</b>\n<code>{ref_link}</code>"
        )
        await message.answer(text)

@dp.message(F.text == "💵 Заработать")
async def earn_handler(message: types.Message):
    """Обработчик кнопки 'Заработать' - показывает задания"""
    user_id = message.from_user.id
    language_code = message.from_user.language_code or "ru"
    
    await message.answer("⏳ Загружаю задания...")
    
    # Получаем задания от Flyer API
    tasks = await get_tasks_for_user(user_id, language_code=language_code, limit=10)
    
    if not tasks or len(tasks) == 0:
        await message.answer("📭 Пока заданий нет. Попробуйте позже!")
        return
    
    # Сохраняем отфильтрованные задания для пользователя
    user_tasks[user_id] = tasks
    user_task_index[user_id] = 0  # Начинаем с первого задания
    
    # Показываем первое задание
    await show_next_task(message, user_id)

async def show_next_task(message_or_callback, user_id: int):
    """Показать следующее задание пользователю"""
    # Определяем, Message это или CallbackQuery
    if hasattr(message_or_callback, 'answer'):
        message = message_or_callback
    else:
        message = message_or_callback.message
    
    if user_id not in user_tasks or len(user_tasks[user_id]) == 0:
        await message.answer("📭 Нет доступных заданий.")
        return
    
    current_index = user_task_index.get(user_id, 0)
    tasks = user_tasks[user_id]
    
    if current_index >= len(tasks):
        await message.answer("✅ Все задания просмотрены! Используйте /start и нажмите '💵 Заработать' для получения новых заданий.")
        return
    
    task = tasks[current_index]
    signature = task.get('signature', '')
    task_type = task.get('task', 'subscribe channel')
    
    # Получаем ссылку на канал/бота
    links = task.get('links', [])
    if isinstance(links, list) and len(links) > 0:
        task_link = links[0]
    elif isinstance(links, str):
        task_link = links
    else:
        task_link = task.get('link') or task.get('url') or task.get('channel_link')
    
    if not task_link:
        # Переходим к следующему заданию
        user_task_index[user_id] = current_index + 1
        await show_next_task(message, user_id)
        return
    
    # Получаем описание и награду
    task_reward = task.get('price') or task.get('reward') or task.get('points') or task.get('coins', 0)
    task_name = task.get('name', 'Канал')
    
    # Определяем тип задания (бот или канал)
    is_bot = 'bot' in task_type.lower() or 'subscribe bot' in task_type.lower()
    link_text = "🔗 Перейти к боту" if is_bot else "🔗 Перейти на канал"
    task_type_text = "Подпишись на бота" if is_bot else "Подпишись на канал"
    
    task_text = (
        f"📌 <b>Задание {current_index + 1} из {len(tasks)}</b>\n\n"
        f"📝 {task_name}\n"
        f"💎 Награда: {TASK_REWARD} монет\n\n"
        f"{task_type_text} и нажми кнопку проверки!"
    )
    
    # Создаем клавиатуру с кнопками
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=link_text, url=task_link)],
        [InlineKeyboardButton(text="✅ Проверить подписку", callback_data=f"check_{signature}")]
    ])
    
    await message.answer(
        task_text,
        reply_markup=keyboard,
        parse_mode='HTML'
    )

@dp.callback_query(F.data.startswith("check_"))
async def process_check_subscription(callback_query: types.CallbackQuery):
    """Обработчик проверки подписки на канал/бота"""
    await callback_query.answer()
    
    user_id = callback_query.from_user.id
    signature = callback_query.data.replace('check_', '')
    
    if not signature:
        await callback_query.message.answer("❌ Ошибка: неверная подпись задания.")
        return
    
    # Анти-абуз: проверяем, можно ли проверить задание
    can_check, error_msg = can_check_task(user_id, signature)
    if not can_check:
        await callback_query.message.answer(f"⏳ {error_msg}")
        return
    
    # Получаем задания пользователя
    if user_id not in user_tasks:
        await callback_query.message.answer("❌ Сначала получите список заданий, нажав '💵 Заработать'")
        return
    
    tasks = user_tasks[user_id]
    
    # Находим нужное задание по signature
    task = None
    for t in tasks:
        if t.get('signature') == signature:
            task = t
            break
    
    if not task:
        await callback_query.message.answer("❌ Задание не найдено. Получите актуальный список заданий.")
        return
    
    # Получаем ссылку на канал/бота
    links = task.get('links', [])
    if isinstance(links, list) and len(links) > 0:
        task_link = links[0]
    elif isinstance(links, str):
        task_link = links
    else:
        task_link = task.get('link') or task.get('url') or task.get('channel_link')
    
    if not task_link:
        await callback_query.message.answer("❌ Ошибка: ссылка не найдена.")
        return
    
    task_name = task.get('name', 'канал')
    task_type = task.get('task', 'subscribe channel')
    
    # Определяем тип задания (бот или канал)
    is_bot = 'bot' in task_type.lower() or 'subscribe bot' in task_type.lower()
    channel_text = "бот" if is_bot else "канал"
    
    await callback_query.message.answer("⏳ Проверяю задание...")
    
    # Обновляем время последней проверки (анти-абуз)
    update_last_check_time(user_id, signature)
    
    # Проверяем задание через Flyer API
    result = await check_task_status(user_id, signature)
    
    if result:
        # Результат может быть как строкой, так и словарем
        if isinstance(result, str):
            status = result
            message_text = ''
            points = TASK_REWARD
        elif isinstance(result, dict):
            status = result.get('status', 'unknown')
            message_text = result.get('message', '')
            points = TASK_REWARD
        else:
            status = 'unknown'
            message_text = ''
            points = TASK_REWARD
        
        # Проверяем различные статусы успешного выполнения
        if status in ['completed', 'complete', 'success', 'ok', 'done', 'finished']:
            # Проверяем, не было ли уже начислено вознаграждение
            can_check, error_msg = can_check_task(user_id, signature)
            if can_check or "уже получили" not in error_msg:
                # Начисляем награду
                update_balance(user_id, TASK_REWARD, "task_completed", f"Выполнение задания {signature}")
                mark_task_reward_paid(user_id, signature, status)
                
                success_text = (
                    f"🎉 <b>Задание выполнено!</b>\n\n"
                    f"✅ Подписка подтверждена\n"
                    f"💎 Вам начислено: {TASK_REWARD} монет\n"
                    f"💳 Теперь на балансе: {get_user_balance(user_id)} монет\n\n"
                )
                if message_text:
                    success_text += f"📝 {message_text}"
                
                await callback_query.message.answer(success_text, parse_mode='HTML')
            else:
                await callback_query.message.answer(
                    f"✅ Задание уже выполнено!\n"
                    f"💳 Ваш баланс: {get_user_balance(user_id)} монет"
                )
        elif status == 'waiting':
            # Задание проверяется
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔄 Проверить снова", callback_data=f"check_{signature}")]
            ])
            
            waiting_text = (
                f"⏳ <b>Задание проверяется</b>\n\n"
                f"Когда задание проверится, вам зачислится балл.\n\n"
                f"Попробуйте проверить позже."
            )
            
            await callback_query.message.answer(waiting_text, parse_mode='HTML', reply_markup=keyboard)
        elif status == 'incomplete':
            # Задание не выполнено - пользователь не подписан
            link_text = "🔗 Перейти к боту" if is_bot else "🔗 Перейти на канал"
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text=link_text, url=task_link)],
                [InlineKeyboardButton(text="🔄 Проверить снова", callback_data=f"check_{signature}")]
            ])
            
            subscribe_text = "подпишитесь на бота" if is_bot else "подпишитесь на канал"
            error_text = (
                f"❌ <b>Задание не выполнено</b>\n\n"
                f"Вы не подписаны на {channel_text} <b>{task_name}</b>\n\n"
                f"Пожалуйста, {subscribe_text} и попробуйте снова."
            )
            
            if message_text:
                error_text += f"\n\n📝 {message_text}"
            
            await callback_query.message.answer(error_text, parse_mode='HTML', reply_markup=keyboard)
        else:
            # Другие статусы
            error_text = (
                f"⚠️ <b>Задание не засчитано</b>\n\n"
                f"Статус: <b>{status}</b>\n"
            )
            if message_text:
                error_text += f"\n📝 {message_text}"
            else:
                error_text += f"\n\nПопробуйте позже или обратитесь в поддержку."
            
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔄 Проверить снова", callback_data=f"check_{signature}")]
            ])
            await callback_query.message.answer(error_text, parse_mode='HTML', reply_markup=keyboard)
    else:
        # Если не удалось проверить задание
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔄 Проверить снова", callback_data=f"check_{signature}")]
        ])
        await callback_query.message.answer(
            "⚠️ Не удалось проверить задание.\n"
            "Попробуйте позже или обратитесь в поддержку.",
            reply_markup=keyboard
        )

def rating_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="🏆 Топ по рефералам", callback_data="rating_referrals")
    builder.button(text="💰 Топ по балансу", callback_data="rating_bal")
    builder.adjust(1)
    return builder.as_markup()

@dp.message(F.text == "📈 Топ пользователей")
async def top_handler(message: types.Message):
    await message.answer("🏆 Выберите категорию рейтинга:", reply_markup=rating_keyboard())
    
@dp.callback_query(F.data.startswith("rating_"))
async def rating_callback_handler(callback: types.CallbackQuery):
    conn = sqlite3.connect('pirateUsers.db')
    cursor = conn.cursor()
    action = callback.data.split("_")[1]
    
    HIDDEN_USER_ID = 5941684950

    if action == "referrals":
        cursor.execute('''
            SELECT username, referral_count FROM users 
            WHERE referral_count > 0 AND user_id != ? 
            ORDER BY referral_count DESC LIMIT 10
        ''', (HIDDEN_USER_ID,))
        results = cursor.fetchall()
        text = "🏆 Топ-10 по рефералам:\n\n"
        if results:
            for i, (username, count) in enumerate(results, 1):
                text += f"{i}. {username or 'Скрыт'} - {count} чел.\n"
        else:
            text = "Пока никто не приглашал друзей."
    elif action == "bal":
        cursor.execute('''
            SELECT username, balance FROM users 
            WHERE balance > 0 AND user_id != ? 
            ORDER BY balance DESC LIMIT 10
        ''', (HIDDEN_USER_ID,))
        results = cursor.fetchall()
        text = "💰 Топ-10 по балансу:\n\n"
        if results:
            for i, (username, balance) in enumerate(results, 1):
                text += f"{i}. {username or 'Скрыт'} - {balance} баллов\n"
        else:
            text = "Пока никто не тратил баллы."
    
    conn.close()
    await callback.message.edit_text(text, reply_markup=rating_keyboard())
    
@dp.message(F.text == "🆘 Помощь")
async def support_handler(message: types.Message):
    user_id = message.from_user.id
    await message.answer(
        "🔷 <b>Техническая поддержка</b>\n"
        "⏰ График: 09:00 - 21:00 МСК\n\n"
        "❓<b>Как связаться:</b>\n"
        "📱 Телеграм:\n"
        "• @obezvozhennaya\n"
        "• @nepigeone",
        parse_mode="HTML"
    )
    
kd = {}

@dp.message(F.text == "🎲 Получить бонус")
async def daily_handler(message: types.Message):
    user_id = message.from_user.id
    can_claim, remaining = can_claim_daily(user_id)
    
    if can_claim:
        now = time.time()
        if user_id in kd and now - kd[user_id] < 60:
            return
        else:
            kd[user_id] = now
        user_nick = (message.from_user.first_name or "") + " " + (message.from_user.last_name or "")
        user_nick = user_nick.strip()
        if TARGET_NICK_SUBSTRING in user_nick:
            bonus_amount = 500
            update_balance(user_id, bonus_amount, "daily_bonus", "Ежедневный бонус")
            balance = get_user_balance(user_id)
            await message.answer(
                f"🎊 <b>Ежедневный бонус получен!</b>\n\n"
                f"➕ +500 монет\n"
                f"💰 Баланс: {balance} монет\n\n"
                f"⏰ Завтра будет новый бонус!"
            )
            claim_daily_bonus(user_id)
        else:
            bonus_amount = 500
            update_balance(user_id, bonus_amount, "daily_bonus", "Ежедневный бонус")
            claim_daily_bonus(user_id)
            await message.answer(
                f"🎊 <b>Ежедневный бонус получен!</b>\n\n"
                f"➕ +{bonus_amount} монет\n\n"
                f"⏰ Завтра будет новый бонус!"
            )
    else:
        hours = int(remaining.total_seconds() // 3600)
        minutes = int((remaining.total_seconds() % 3600) // 60)
        await message.answer(
            f"⏳ <b>Бонус уже получен</b>\n\n"
            f"Следующий через: {hours:02d}:{minutes:02d}"
        )

@dp.message(F.text == "🤝 Рефералы")
async def referral_handler(message: types.Message):
    user_id = message.from_user.id
    user_data = get_user(user_id)
    
    bot_info = await bot.get_me()
    ref_link = f"https://t.me/{bot_info.username}?start={user_id}"
    
    referral_count = user_data[5] if user_data else 0
    referral_earned = user_data[6] if user_data else 0
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="📢 Пригласить друга", 
            url=f"https://t.me/share/url?url={ref_link}&text=🚀 Присоединяйся к боту для бесплатной накрутки соцсетей!"
        )]
    ])
    
    text = (
        f"🤝 <b>Партнерская программа</b>\n\n"
        f"💎 <b>За каждого приглашенного друга вы получаете 1000 монет</b>\n\n"
        f"📊 <b>Ваша статистика:</b>\n"
        f"• Приглашено: {referral_count} чел.\n"
        f"• Заработано: {referral_earned} монет\n\n"
        f"🔗 <b>Ваша реферальная ссылка:</b>\n"
        f"<code>{ref_link}</code>\n\n"
        f"📌 <i>Бонус начисляется после того, как друг подпишется на канал</i>"
    )

    await message.answer(text, reply_markup=keyboard)

@dp.message(F.text == "🎫 Промокоды")
async def promocodes_handler(message: types.Message):
    user_id = message.from_user.id
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✨ Создать промокод", callback_data="create_promo")],
        [InlineKeyboardButton(text="🎁 Активировать промокод", callback_data="activate_promo")]
    ])
    
    await message.answer(
        "🎫 <b>Промокоды</b>\n\n"
        "Выберите действие:\n"
        "• Создать промокод (от 10 до 30000 монет)\n"
        "• Активировать готовый промокод",
        reply_markup=keyboard
    )

@dp.message(F.text == "💳 Купить монеты")
async def buy_coins_handler(message: types.Message):
    """Обработчик кнопки покупки монет"""
    user_id = message.from_user.id
    
    text = (
        "💰 <b>Покупка монет</b>\n\n"
        f"⭐ <b>Курс обмена:</b> 1 звезда = {STARS_EXCHANGE_RATE} монет\n\n"
        "💳 <b>Введите желаемую сумму монет для покупки</b>\n"
    )
    
    stars_payment_state[user_id] = {"stage": "awaiting_amount"}
    await message.answer(text)

def tasks_keyboard(): 
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="👥 Подписчики", callback_data="subss")],
            [InlineKeyboardButton(text="👀 Просмотры постов", callback_data="service_2668")],
            [InlineKeyboardButton(text="💖 Реакции", callback_data="Reactions")],
            [InlineKeyboardButton(text="📷 Истории", callback_data="history")]
        ]
    )
                     
def subss_keyboard(): 
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="👥 Обычные подписчики", callback_data="service_2470")],
            [InlineKeyboardButton(text="🤖 Запуск бота", callback_data="service_1753")],
            [InlineKeyboardButton(text="📱 TikTok подписчики", callback_data="service_2998")],
            [InlineKeyboardButton(text="♻️ Долгосрочные подписчики", callback_data="service_1760")]
        ]
    )

def history_keyboard(): 
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💖 Реакции на истории", callback_data="service_2062")],
            [InlineKeyboardButton(text="👀 Просмотры историй", callback_data="service_1904")]
        ]
    )
                     
def react_keyboard(): 
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🚀 Буст канала (1 день)", callback_data="service_2571")],
            [InlineKeyboardButton(text="🚀 Буст канала (7 дней)", callback_data="service_2572")],
            [InlineKeyboardButton(text="❤️ Позитивные реакции", callback_data="service_2003")],
            [InlineKeyboardButton(text="⭐ Telegram Stars", callback_data="service_2281")],
            [InlineKeyboardButton(text="🎨 Кастомные реакции", callback_data='service_2391')],
            [InlineKeyboardButton(text="📊 Голоса в опрос", callback_data='service_2061')],
            [InlineKeyboardButton(text="⚡️ Реакция ⚡️", callback_data="service_2012")],
            [InlineKeyboardButton(text="🎉 Реакция 🎉", callback_data="service_2028")],
            [InlineKeyboardButton(text="👍 Реакция 👍", callback_data="service_2009")],
            [InlineKeyboardButton(text="🔥 Реакция 🔥", callback_data="service_2007")],
            [InlineKeyboardButton(text="🤷 Реакция 🤷", callback_data="service_2059")],
            [InlineKeyboardButton(text="😘 Реакция 😘", callback_data="service_2058")],
            [InlineKeyboardButton(text="🙉 Реакция 🙉", callback_data="service_2057")],
            [InlineKeyboardButton(text="💘 Реакция 💘", callback_data="service_2056")],
            [InlineKeyboardButton(text="🤗 Реакция 🤗", callback_data="service_2055")],
            [InlineKeyboardButton(text="✍️ Реакция ✍️", callback_data="service_2054")],
            [InlineKeyboardButton(text="😨 Реакция 😨", callback_data="service_2053")],
            [InlineKeyboardButton(text="🎃 Реакция 🎃", callback_data="service_2052")],
            [InlineKeyboardButton(text="👩‍💻 Реакция 👩‍💻", callback_data="service_2051")],
            [InlineKeyboardButton(text="🤓 Реакция 🤓", callback_data="service_2050")],
            [InlineKeyboardButton(text="🍓 Реакция 🍓", callback_data="service_2048")],
            [InlineKeyboardButton(text="🌭 Реакция 🌭", callback_data="service_2047")],
            [InlineKeyboardButton(text="🌚 Реакция 🌚", callback_data="service_2046")],
            [InlineKeyboardButton(text="🤯 Реакция 🤯", callback_data="service_2045")],
            [InlineKeyboardButton(text="🤔 Реакция 🤔", callback_data="service_2044")],
            [InlineKeyboardButton(text="🥰 Реакция 🥰", callback_data="service_2043")],
            [InlineKeyboardButton(text="🕊 Реакция 🕊", callback_data="service_2041")],
            [InlineKeyboardButton(text="💯 Реакция 💯", callback_data="service_2040")],
            [InlineKeyboardButton(text="🐳 Реакция 🐳", callback_data="service_2039")],
            [InlineKeyboardButton(text="🤬 Реакция 🤬", callback_data="service_2038")],
            [InlineKeyboardButton(text="👌 Реакция 👌", callback_data="service_2037")],
            [InlineKeyboardButton(text="🙏 Реакция 🙏", callback_data="service_2036")],
            [InlineKeyboardButton(text="💋 Реакция 💋", callback_data="service_2049")],
            [InlineKeyboardButton(text="💩 Реакция 💩", callback_data="service_2027")],
            [InlineKeyboardButton(text="💊 Реакция 💊", callback_data="service_2034")],
            [InlineKeyboardButton(text="😢 Реакция 😢", callback_data="service_2033")],
            [InlineKeyboardButton(text="🍾 Реакция 🍾", callback_data="service_2032")],
            [InlineKeyboardButton(text="🗿 Реакция 🗿", callback_data="service_2031")],
            [InlineKeyboardButton(text="😁 Реакция 😁", callback_data="service_2030")],
            [InlineKeyboardButton(text="🤮 Реакция 🤮", callback_data="service_2029")],
            [InlineKeyboardButton(text="☃️ Реакция ☃️", callback_data="service_2026")],
            [InlineKeyboardButton(text="🎅 Реакция 🎅", callback_data="service_2025")],
            [InlineKeyboardButton(text="🎄 Реакция 🎄", callback_data="service_2024")],
            [InlineKeyboardButton(text="🤩 Реакция 🤩", callback_data="service_2023")],
            [InlineKeyboardButton(text="😭 Реакция 😭", callback_data="service_2022")],
            [InlineKeyboardButton(text="👻 Реакция 👻", callback_data="service_2021")],
            [InlineKeyboardButton(text="🦄 Реакция 🦄", callback_data="service_2020")],
            [InlineKeyboardButton(text="🏆 Реакция 🏆", callback_data="service_2019")],
            [InlineKeyboardButton(text="🍌 Реакция 🍌", callback_data="service_2018")],
            [InlineKeyboardButton(text="👏 Реакция 👏", callback_data="service_2017")],
            [InlineKeyboardButton(text="👀 Реакция 👀", callback_data="service_2016")],
            [InlineKeyboardButton(text="😐 Реакция 😐", callback_data="service_2015")],
            [InlineKeyboardButton(text="🖕 Реакция 🖕", callback_data="service_2014")],
            [InlineKeyboardButton(text="🥴 Реакция 🥴", callback_data="service_2013")],
            [InlineKeyboardButton(text="🤝 Реакция 🤝", callback_data="service_2011")],
            [InlineKeyboardButton(text="🤣 Реакция 🤣", callback_data="service_2008")],
            [InlineKeyboardButton(text="❤️ Реакция ❤️", callback_data="service_2006")],
            [InlineKeyboardButton(text="🤡 Реакция 🤡", callback_data="service_2042")]
        ]
    )

@dp.message(F.text == "🛒 Магазин услуг")
async def services_handler(message: types.Message):
    user_id = message.from_user.id
    has_subscription = await check_subscription(user_id)
    if not has_subscription:
        await message.answer(
            "❌ <b>Доступ запрещен!</b>\n\n"
            "Для использования услуг необходимо быть подписчиком нашего канала.\n\n"
            "Подпишитесь и попробуйте снова!"
        )
        return
    
    # Проверяем, видел ли пользователь уже меню услуг
    user_data = get_user(user_id)
    if user_data and not user_data[7]:  # has_seen_services поле
        # Если пользователь еще не видел меню услуг, отмечаем это
        mark_user_seen_services(user_id)
        
        # Проверяем и начисляем реферальный бонус
        referrer_id = check_and_pay_referral_bonus(user_id)
        if referrer_id:
            try:
                await bot.send_message(
                    referrer_id,
                    f"🎉 <b>Вы пригласили нового пользователя!</b>\n\n"
                    f"👤 Пользователь прошел проверку подписки и получил доступ к услугам\n"
                    f"💰 Вам начислено {REFERRAL_BONUS} монет\n"
                    f"💳 Теперь на балансе: {get_user_balance(referrer_id)} монет"
                )
            except Exception as e:
                print(f"Не удалось отправить уведомление рефереру {referrer_id}: {e}")
    
    balance = get_user_balance(user_id)
    
    await message.answer(
        f"🛍 <b>Магазин услуг</b>\n\n"
        f"💰 <b>Ваш баланс:</b> {balance} монет\n\n"
        f"<b>Доступные категории:</b>\n"
        f"• 👥 Подписчики: от {SERVICES_PRICES[2470]['price']} монет\n"
        f"• 👀 Просмотры: от {SERVICES_PRICES[2668]['price']} монет\n"
        f"• 💖 Реакции: от {SERVICES_PRICES[2003]['price']} монет\n"
        f"• 📷 Истории: от {SERVICES_PRICES[1904]['price']} монет\n\n"
        f"👇 <b>Выберите категорию:</b>",
        reply_markup=tasks_keyboard()
    )

# --- CALLBACK ОБРАБОТЧИКИ ---
@dp.callback_query(F.data.startswith("Reactions"))
async def reac_callback(callback: types.CallbackQuery):
    await callback.message.edit_text("Выберите тип реакции:", reply_markup=react_keyboard())
    
@dp.callback_query(F.data.startswith("subss"))
async def subss_callback(callback: types.CallbackQuery):
    await callback.message.edit_text("Выберите тип подписчиков:", reply_markup=subss_keyboard())
    
@dp.callback_query(F.data.startswith("history"))
async def history_callback(callback: types.CallbackQuery):
    await callback.message.edit_text("Выберите тип услуги для историй:", reply_markup=history_keyboard())
    
@dp.callback_query(F.data.startswith("service_"))
async def service_callback(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    service_id = int(callback.data.split("_")[1])
    service_info = SERVICES_PRICES.get(service_id)
    
    if not service_info:
        await callback.answer("❌ Услуга не найдена")
        return
    
    has_subscription = await check_subscription(user_id)
    if not has_subscription:
        await callback.message.answer("❌ Подписка не активна!")
        return
    
    user_state[user_id] = {"stage": "service_link", "service": service_id}
    
    price_text = f"{service_info['price']} монет за 1 шт."
    min_text = f"минимум {service_info['min']}"
    
    if service_id == 2661:
        additional_text = "Укажите ссылку на пост!"
    elif service_id == 2003:
        additional_text = "Укажите ссылку на пост!"
    elif service_id == 1904:
        additional_text = "Укажите ссылку на историю!"
        price_text = f"{service_info['price']} монет за 100 просмотров"
    elif service_id == 2062:
        additional_text = "Укажите ссылку на историю!"
        price_text = f"{service_info['price']} монет за 100 реакций"
    elif service_id == 2391:
        additional_text = "Укажите ссылку на пост!"
    elif service_id == 2061:
        additional_text = "Укажите ссылку на опрос!"
    else:
        additional_text = "На что нужно накрутка?"
    
    await callback.message.edit_text(
        f"🔗 <b>Отправьте ссылку для {service_info['name']}</b>\n\n"
        f"💰 <b>Стоимость:</b> {price_text}\n"
        f"📊 <b>Лимиты:</b> {min_text}, максимум {service_info['max']} единиц\n\n"
        f"{additional_text}"
    )

@dp.callback_query(F.data == "create_promo")
async def create_promo_callback(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    promocode_state[user_id] = {"stage": "awaiting_amount"}
    
    await callback.message.edit_text(
        "✨ <b>Создание промокода</b>\n\n"
        "Введите сумму для промокода.\n"
        "• Минимум: 10 монет\n"
        "• Максимум: 30000 монет\n\n"
        f"💰 <b>Ваш баланс:</b> {get_user_balance(user_id)} монет"
    )

@dp.callback_query(F.data == "activate_promo")
async def activate_promo_callback(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    promocode_state[user_id] = {"stage": "awaiting_code"}
    
    await callback.message.edit_text(
        "🎁 <b>Активация промокода</b>\n\n"
        "Введите промокод для получения монет:"
    )

# --- ОБРАБОТЧИК ТЕКСТОВЫХ СООБЩЕНИЙ ---

@dp.message(F.text)
async def text_handler(message: types.Message):
    user_id = message.from_user.id
    text = message.text
    
    # Сначала проверяем обработку заказов (это приоритетнее)
    if user_id in user_state and user_state[user_id].get("stage") in ["service_link", "service_reactions", "service_answer", "service_quantity", "confirm_order"]:
        await handle_order_creation(message)
        return
    
    # Затем проверяем пополнение через Stars
    if user_id in stars_payment_state and stars_payment_state[user_id]["stage"] == "awaiting_amount":
        try:
            coins_amount = int(text)
            if coins_amount < 1000:
                await message.answer("❌ Минимум 1000 монет")
                return
            if coins_amount > 50000:
                await message.answer("❌ Максимум 50000 монет")
                return
            
            # Рассчитываем количество звезд
            stars_amount = coins_amount // STARS_EXCHANGE_RATE
            if coins_amount % STARS_EXCHANGE_RATE != 0:
                stars_amount += 1
            
            # Генерируем уникальный ID для платежа
            invoice_payload = f"stars_{user_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            
            # Сохраняем информацию о платеже
            save_star_payment(user_id, stars_amount, coins_amount, invoice_payload)
            
            # Создаем счет
            prices = [LabeledPrice(label=f"{coins_amount} монет", amount=stars_amount)]
            
            await bot.send_invoice(
                chat_id=message.chat.id,
                title="Покупка монет",
                description=f"⭐ {stars_amount} звезд = {coins_amount} монет",
                payload=invoice_payload,
                provider_token="",  # Пусто для Telegram Stars
                currency="XTR",     # Валюта для Stars
                prices=prices,
                start_parameter="stars_payment"
            )
            
            del stars_payment_state[user_id]
            
        except ValueError:
            await message.answer("❌ Введите число")
            del stars_payment_state[user_id]
        return
    
    # Затем проверяем промокоды
    if user_id in promocode_state:
        stage = promocode_state[user_id]["stage"]
        
        if stage == "awaiting_amount":
            try:
                amount = int(text)
                if amount < 10:
                    await message.answer("❌ Минимум 10 монет")
                    return
                if amount > 30000:
                    await message.answer("❌ Максимум 30000 монет")
                    return
                
                code, error = create_promocode(user_id, amount)
                
                if error:
                    await message.answer(f"❌ {error}")
                    return
                
                del promocode_state[user_id]
                
                await message.answer(
                    f"✅ <b>Промокод создан!</b>\n\n"
                    f"🎫 <b>Код:</b> <code>{code}</code>\n"
                    f"💰 <b>Сумма:</b> {amount} монет\n\n"
                    f"💳 <b>Ваш баланс:</b> {get_user_balance(user_id)} монет\n\n"
                    f"Поделитесь этим кодом с друзьями!"
                )
                
            except ValueError:
                await message.answer("❌ Введите число")
                del promocode_state[user_id]
                
        elif stage == "awaiting_code":
            code = text.upper().strip()
            success, result, creator_id = use_promocode(code, user_id)
            
            del promocode_state[user_id]
            
            if success:
                try:
                    await bot.send_message(
                        creator_id,
                        f"🎉 <b>Ваш промокод активирован!</b>\n\n"
                        f"🎫 <b>Код:</b> <code>{code}</code>\n"
                        f"💰 <b>Сумма:</b> {result} монет\n"
                        f"👤 <b>Активировал:</b> пользователь"
                    )
                except Exception as e:
                    print(f"Не удалось отправить уведомление создателю промокода {creator_id}: {e}")
                
                await message.answer(
                    f"🎉 <b>Промокод активирован!</b>\n\n"
                    f"💰 +{result} монет\n"
                    f"💳 Теперь на балансе: {get_user_balance(user_id)} монет"
                )
            else:
                await message.answer(f"❌ {result}")
        return

async def handle_order_creation(message: types.Message):
    user_id = message.from_user.id
    state = user_state[user_id]
    stage = state["stage"]

    if stage == "service_link":
        state["link"] = message.text
        service_id = state["service"]
        service_info = SERVICES_PRICES[service_id]
        
        # Для кастомных реакций нужно указать реакции
        if service_id == 2391:
            state["stage"] = "service_reactions"
            
            await message.answer(
                "😊 <b>Укажите ID реакции для Telegram Реакции Кастомные [Свои]</b>\n\n"
                "<b>📋 Как получить ID реакции:</b>\n"
                "1️⃣ Запустите бот @prem_reaction_bot\n"
                "2️⃣ Вставьте ссылку на пост\n"
                "3️⃣ Дождитесь получения реакций\n"
                "4️⃣ Скопируйте ID нужной реакции\n\n"
                "<b>⚠️ Условия использования:</b>\n"
                "• Работает только на открытых каналах\n"
                "• Не работает для чатов и закрытых каналов\n"
                "• Указывайте ссылку на пост\n"
                "• Старт: от 0 до 1 часа (при загрузке до 24 часов)\n\n"
                "Введите ID реакции (например: 1):"
            )
            return
        
        # Для голосов в опрос нужно указать номер варианта
        elif service_id == 2061:
            state["stage"] = "service_answer"
            await message.answer(
                f"🗳 <b>Укажите номер варианта ответа для {service_info['name']}</b>\n\n"
                f"Введите номер варианта ответа в опросе (например: 0, 1, 2...)\n"
                f"Нумерация начинается с 0"
            )
            return
        
        # Для остальных сервисов переходим к количеству
        state["stage"] = "service_quantity"
        
        price_text = f"{service_info['price']} монет за 1 шт."
        min_text = f"минимум {service_info['min']}"
        
        if service_id == 1904:
            price_text = f"{service_info['price']} монет за 100 просмотров"
        elif service_id == 2062:
            price_text = f"{service_info['price']} монет за 100 реакций"
        
        await message.answer(
            f"📈 <b>Укажите количество для {service_info['name']}</b>\n\n"
            f"💰 <b>Стоимость:</b> {price_text}\n"
            f"📊 <b>Лимиты:</b> {min_text}, максимум {service_info['max']} единиц"
        )
    
    elif stage == "service_reactions":
        # Обработка ввода ID реакции для service 2391
        reaction_id = message.text.strip()
        state["answer_number"] = reaction_id
        state["stage"] = "service_quantity"
        
        service_id = state["service"]
        service_info = SERVICES_PRICES[service_id]
        
        await message.answer(
            f"📈 <b>Укажите количество для {service_info['name']}</b>\n\n"
            f"💰 <b>Стоимость:</b> {service_info['price']} монет за 1 шт.\n"
            f"📊 <b>Лимиты:</b> минимум {service_info['min']}, максимум {service_info['max']} единиц"
        )
    
    elif stage == "service_answer":
        # Обработка ввода номера ответа для service 2061
        try:
            answer_number = int(message.text)
            state["answer_number"] = answer_number
            state["stage"] = "service_quantity"
            
            service_id = state["service"]
            service_info = SERVICES_PRICES[service_id]
            
            await message.answer(
                f"📈 <b>Укажите количество для {service_info['name']}</b>\n\n"
                f"💰 <b>Стоимость:</b> {service_info['price']} монет за 1 шт.\n"
                f"📊 <b>Лимиты:</b> минимум {service_info['min']}, максимум {service_info['max']} единиц"
            )
        except ValueError:
            await message.answer("❌ Введите корректный номер варианта ответа (число)")
            del user_state[user_id]
            return
    
    elif stage == "service_quantity":
        try:
            quantity = int(message.text)
        except ValueError:
            await message.answer("❌ Введите число")
            del user_state[user_id]
            return

        service_id = state["service"]
        link = state["link"]
        service_info = SERVICES_PRICES[service_id]

        if quantity < service_info['min']:
            await message.answer(f"❌ Минимум: {service_info['min']}")
            return
        if quantity > service_info['max']:
            await message.answer(f"❌ Максимум: {service_info['max']}")
            return

        # Расчет стоимости в зависимости от типа цены
        if service_info['price_per'] == "package":
            total_cost = service_info['price']
        else:
            total_cost = quantity * service_info['price']

        balance = get_user_balance(user_id)

        if balance < total_cost:
            await message.answer(
                f"❌ <b>Недостаточно монет!</b>\n\n"
                f"💰 Нужно: {total_cost} монет\n"
                f"💳 На балансе: {balance} монет\n\n"
                f"Пополните баланс через реферальную систему или выполните задания!"
            )
            del user_state[user_id]
            return

        state["quantity"] = quantity
        state["total_cost"] = total_cost
        state["stage"] = "confirm_order"

        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ Подтвердить заказ", callback_data="confirm_order")],
            [InlineKeyboardButton(text="❌ Отменить", callback_data="cancel_order")]
        ])

        # Формируем текст подтверждения с дополнительной информацией
        confirmation_text = (
            f"📋 <b>Подтверждение заказа</b>\n\n"
            f"📦 <b>Услуга:</b> {service_info['name']}\n"
            f"🔗 <b>Ссылка:</b> {link}\n"
        )
        
        # Добавляем информацию о реакциях для service 2391
        if service_id == 2391 and "answer_number" in state:
            reaction_id = state['answer_number']
            confirmation_text += f"😊 <b>ID реакции:</b> {reaction_id}\n"
        
        # Добавляем информацию о номере ответа для service 2061
        if service_id == 2061 and "answer_number" in state:
            confirmation_text += f"🗳 <b>Номер варианта ответа:</b> {state['answer_number']}\n"
        
        confirmation_text += (
            f"📊 <b>Количество:</b> {quantity}\n"
            f"💰 <b>Стоимость:</b> {total_cost} монет\n\n"
            f"💳 <b>Ваш баланс:</b> {balance} монет\n"
            f"💳 <b>Баланс после списания:</b> {balance - total_cost} монет\n\n"
            f"Подтвердите создание заказа:"
        )

        await message.answer(confirmation_text, reply_markup=keyboard)

@dp.callback_query(F.data == "confirm_order")
async def confirm_order_callback(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    
    if user_id not in user_state or user_state[user_id].get("stage") != "confirm_order":
        await callback.answer("❌ Нет активного заказа для подтверждения")
        return

    state = user_state[user_id]
    service_id = state["service"]
    link = state["link"]
    quantity = state["quantity"]
    total_cost = state["total_cost"]
    service_info = SERVICES_PRICES[service_id]

    has_subscription = await check_subscription(user_id)
    if not has_subscription:
        await callback.message.answer("❌ Подписка не активна!")
        del user_state[user_id]
        return

    # Подготовка дополнительных параметров для специальных сервисов
    extras = {}
    if service_id == 2391 and "answer_number" in state:
        extras["answer_number"] = state["answer_number"]
    elif service_id == 2061 and "answer_number" in state:
        extras["answer_number"] = state["answer_number"]

    # Логируем запрос к API
    logger.info(f"Creating order: service_id={service_id}, link={link}, quantity={quantity}, extras={extras}")
    
    res = await create_order(service_id, link, quantity, **extras)
    
    # Логируем ответ API
    logger.info(f"API response: {res}")

    if "order" in res:
        update_balance(user_id, -total_cost, "purchase", f"Заказ #{res['order']}")
        save_order(user_id, service_id, service_info['name'], link, quantity, total_cost)
        
        await log_order_to_channel(user_id, service_info['name'], quantity, total_cost, link, res['order'])
        
        # Формируем текст успешного заказа
        success_text = (
            f"✅ <b>Заказ создан!</b>\n\n"
            f"🆔 <b>ID заказа:</b> {res['order']}\n"
            f"📦 <b>Услуга:</b> {service_info['name']}\n"
        )
        
        # Добавляем информацию о реакциях для service 2391
        if service_id == 2391 and "answer_number" in state:
            reaction_id = state['answer_number']
            success_text += f"😊 <b>ID реакции:</b> {reaction_id}\n"
        
        # Добавляем информацию о номере ответа для service 2061
        if service_id == 2061 and "answer_number" in state:
            success_text += f"🗳 <b>Голосование за вариант:</b> {state['answer_number']}\n"
        
        success_text += (
            f"📊 <b>Количество:</b> {quantity}\n"
            f"💰 <b>Стоимость:</b> {total_cost} монет\n"
            f"🔗 <b>Ссылка:</b> {link}\n\n"
            f"💳 <b>Остаток на балансе:</b> {get_user_balance(user_id)} монет\n"
            f"⏳ Заказ в обработке"
        )
        
        await callback.message.edit_text(success_text)
    else:
        error_msg = res.get('error', 'Неизвестная ошибка')
        logger.error(f"Order creation failed: {error_msg}, full response: {res}")
        await callback.message.edit_text(
            f"❌ <b>Ошибка создания заказа</b>\n\n"
            f"Детали: {error_msg}\n\n"
            f"Полный ответ API: {res}"
        )
    
    del user_state[user_id]
    await callback.answer()

@dp.callback_query(F.data == "cancel_order")
async def cancel_order_callback(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    
    if user_id in user_state:
        del user_state[user_id]
    
    await callback.message.edit_text("❌ Заказ отменен")
    await callback.answer()

# --- ОБРАБОТЧИКИ ПЛАТЕЖЕЙ ЧЕРЕЗ STARS ---

@dp.pre_checkout_query()
async def process_pre_checkout(pre_checkout_query: PreCheckoutQuery):
    """Обработка предварительного запроса на оплату"""
    await bot.answer_pre_checkout_query(pre_checkout_query.id, ok=True)

@dp.message(F.successful_payment)
async def successful_payment_handler(message: types.Message):
    """Обработка успешного платежа через Stars"""
    if message.successful_payment:
        invoice_payload = message.successful_payment.invoice_payload
        total_stars = message.successful_payment.total_amount
        
        # Получаем информацию о платеже из базы данных
        conn = sqlite3.connect('pirateUsers.db')
        cursor = conn.cursor()
        cursor.execute('''
            SELECT user_id, coins_amount FROM star_payments 
            WHERE invoice_payload = ? AND status = 'pending'
        ''', (invoice_payload,))
        
        result = cursor.fetchone()
        
        if result:
            user_id, coins_amount = result
            
            # Начисляем монеты пользователю
            update_balance(user_id, coins_amount, "stars_payment", f"Пополнение через Stars {total_stars}⭐")
            
            # Отмечаем платеж как завершенный
            complete_star_payment(invoice_payload)
            
            new_balance = get_user_balance(user_id)
            
            await message.answer(
                f"🎉 <b>Оплата успешна!</b>\n\n"
                f"💫 Оплачено: {total_stars} ⭐\n"
                f"💰 Начислено: {coins_amount} монет\n"
                f"💳 Теперь на балансе: {new_balance} монет\n\n"
                f"Спасибо за пополнение! 🚀"
            )
            
            # Логируем пополнение
            try:
                user = get_user(user_id)
                username = user[1] if user else f"ID: {user_id}"
                
                log_text = (
                    f"💫 <b>НОВОЕ ПОПОЛНЕНИЕ</b>\n\n"
                    f"👤 <b>Пользователь:</b> {username}\n"
                    f"🆔 <b>ID:</b> {user_id}\n"
                    f"⭐ <b>Звезд:</b> {total_stars}\n"
                    f"💰 <b>Монет:</b> {coins_amount}\n"
                    f"📝 <b>ID платежа:</b> {invoice_payload}"
                )
                await bot.send_message(LOG_CHANNEL, log_text)
            except Exception as e:
                print(f"Ошибка при логировании платежа: {e}")
        else:
            await message.answer("❌ Платеж не найден в системе. Обратитесь к администратору.")
        
        conn.close()

# --- ЗАПУСК БОТА ---
async def main():
    init_db()
    # Добавляем колонку если её нет
    conn = sqlite3.connect('pirateUsers.db')
    cursor = conn.cursor()
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN has_seen_services BOOLEAN DEFAULT FALSE")
        conn.commit()
        print("✅ Колонка has_seen_services добавлена в таблицу users")
    except sqlite3.OperationalError:
        print("✅ Колонка has_seen_services уже существует")
    conn.close()
    
    print("🚀 Бот с монетной системой и заданиями запущен!")
    print(f"🔧 ADMIN_IDS: {ADMIN_IDS}")
    print("💫 Система пополнения через Telegram Stars активирована")
    print("🔧 Ожидаю команды...")
    
    try:
        await dp.start_polling(bot, skip_updates=True)
    except Exception as e:
        print(f"❌ Ошибка запуска: {e}")

if __name__ == "__main__":
    asyncio.run(main())