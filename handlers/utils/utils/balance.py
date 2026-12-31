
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
        raise ValueError("Белгісіз медиа түрі")

    return await db.get_price(media_type)


async def has_enough_balance(
    user_id: int,
    media_type: str
) -> bool:
    price = await get_media_price(media_type)
    balance = await get_user_balance(user_id)

    return balance >= price


async def purchase_media(
    user_id: int,
    media_type: str
) -> bool:
    if media_type not in ("photo", "video"):
        return False

    user = await db.get_user(user_id)

    if not user:
        return False

    if user["blocked"] or not user["age_verified"]:
        return False

    price = await get_media_price(media_type)

    return await db.charge_balance(user_id, price)


async def get_referral_reward(user_id: int) -> float:
    count = await db.count_referrals(user_id)

    if count >= 100:
        return REFERRAL_REWARD_100

    if count >= 50:
        return REFERRAL_REWARD_50

    return REFERRAL_REWARD_DEFAULT


async def reward_referrer(
    inviter_id: int,
    invited_id: int
):
    inviter = await db.get_user(inviter_id)
    invited = await db.get_user(invited_id)

    if not inviter or not invited:
        return False, 0.0

    if inviter["blocked"] or invited["blocked"]:
        return False, 0.0

    if not invited["age_verified"]:
        return False, 0.0

    if inviter_id == invited_id:
        return False, 0.0

    reward = await get_referral_reward(inviter_id)

    success = await db.register_referral(
        inviter_id,
        invited_id,
        reward
    )

    if not success:
        return False, 0.0

    return True, reward
