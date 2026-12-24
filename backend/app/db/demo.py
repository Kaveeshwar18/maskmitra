"""Accounts for visitors who want to look around without registering.

Every visitor gets a new account, so nobody can see what another visitor typed. It starts with
example chats, and it is deleted after a day.
"""

from datetime import timedelta
from uuid import UUID, uuid4

from sqlalchemy import delete, func

from app.db.conversations import save_exchange
from app.db.engine import open_session
from app.db.models import User
from app.masking.mask import mask
from app.masking.vault import Vault

# Questions, and answers as an AI would give them: with labels, because it never saw the values.
CHATS = [
    [
        (
            "Is Rocky@123 a good password?",
            "Your password was removed before the message reached me, so I only see "
            "[REMOVED_PASSWORD]. In general, use at least 14 characters, and another password for "
            "every account.",
        ),
    ],
    [
        (
            "mera naam rahul verma hai, parcel abhi tak nahi aaya. complaint likho. "
            "pata: Flat 302, Sai Residency, Koramangala, Bengaluru 560034, mail rahul@example.com",
            "Namaste,\n\nmera parcel abhi tak nahi mila hai. Kripya bataiye ki woh kab aayega.\n\n"
            "Pata: [ADDRESS_1]\nEmail: [EMAIL_1]\n\nDhanyavaad\n[NAME_1]",
        ),
    ],
    [
        (
            "Write a short letter to my bank. My name is Priya Sharma, my PAN is ABCPE1234F and my "
            "phone is 98765 43210. I lost my debit card.",
            "Subject: Lost debit card\n\nDear Sir or Madam,\n\nI have lost my debit card. Please block "
            "it and send me a new one. My PAN is [PAN_1], and you can reach me on [PHONE_1].\n\n"
            "Yours faithfully\n[NAME_1]",
        ),
        (
            "Now as an SMS, and please leave out 9876543210",
            "I lost my debit card. Please block it and send me a new one. PAN [PAN_1]. [NAME_1]\n\n"
            "I left out [PHONE_1], as you asked.",
        ),
    ],
]


def create_demo_user() -> UUID:
    """Create an account that nobody can log in to with a password, and return its ID."""
    with open_session() as db:
        yesterday = func.now() - timedelta(days=1)
        old = delete(User).where(User.email.like("demo-%@demo.invalid"), User.created_at < yesterday)
        db.execute(old)
        user = User(email=f"demo-{uuid4()}@demo.invalid", password_hash="no password")
        db.add(user)
    for chat in CHATS:
        vault, conversation_id = Vault(), None
        for question, answer in chat:
            exchange = [
                {"role": "user", "content": mask(question, vault)[0]},
                {"role": "assistant", "content": answer},
            ]
            conversation_id = save_exchange(user.id, conversation_id, exchange, vault, None)
            vault.new.clear()  # these values are saved now
    return user.id
