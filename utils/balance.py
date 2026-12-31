
# utils/balance.py

import database as db

from config import (
    REFERRAL_REWARD_DEFAULT,
    REFERRAL_REWARD_50,
    REFERRAL_REWARD_100,
)


async def get_user_balance(user_id: int) -> float:
    return await db.get_balance(user_id)


async def get_media_price(media_type: str) -> float:
    if media_type not in ("photo", "video"):
        return 0.0

    return await db.get_price(media_type)


async def has_enough_balance(
    user_id: int,
    media_type: str,
) -> bool:
    price = await get_media_price(media_type)
    balance = await get_user_balance(user_id)

    return balance >= price


async def purchase_media(
    user_id: int,
    media_type: str,
) -> bool:
    user = await db.get_user(user_id)

    if not user:
        return False

    if user["blocked"] or user["age_denied"]:
        return False

    if not user["age_verified"]:
        return False

    price = await get_media_price(media_type)

    if price <= 0:
        return False

    return await db.charge_balance(user_id, price)


async def get_referral_reward(inviter_id: int = None) -> float:
    referrals = await db.count_referrals(inviter_id)

    if referrals >= 100:
        return float(REFERRAL_REWARD_100)

    if referrals >= 50:
        return float(REFERRAL_REWARD_50)

    return float(REFERRAL_REWARD_DEFAULT)


async def reward_referrer(
    inviter_id: int,
    invited_id: int,
) -> bool:
    if inviter_id == invited_id:
        return False

    inviter = await db.get_user(inviter_id)
    invited = await db.get_user(invited_id)

    if not inviter or not invited:
        return False

    if inviter["blocked"] or invited["blocked"]:
        return False

    if inviter["age_denied"] or invited["age_denied"]:
        return False

    if not inviter["age_verified"] or not invited["age_verified"]:
        return False

    reward = await get_referral_reward(inviter_id)

    return await db.register_referral(
        inviter_id=inviter_id,
        invited_id=invited_id,
        reward=reward,
    )
