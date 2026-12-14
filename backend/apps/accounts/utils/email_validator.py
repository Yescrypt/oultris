"""
YESCRYPT — Email tekshiruv utility
====================================
- Faqat real domenlar ruxsat etiladi
- Bir martalik (disposable) emaillar bloklangan
- DNS MX record tekshiruvi
"""

import re
import socket
import dns.resolver
from django.core.exceptions import ValidationError


# ============================================================
# RUXSAT ETILGAN DOMENLAR (whitelist)
# Faqat shu domenlardan ro'yxatdan o'tish mumkin
# ============================================================
ALLOWED_DOMAINS = {
    # Google
    'gmail.com', 'googlemail.com',
    # Microsoft
    'outlook.com', 'hotmail.com', 'hotmail.co.uk', 'live.com',
    'live.co.uk', 'msn.com',
    # Yahoo
    'yahoo.com', 'yahoo.co.uk', 'yahoo.fr', 'yahoo.de',
    'yahoo.it', 'yahoo.es', 'yahoo.ca', 'yahoo.com.au',
    # Russian providers
    'mail.ru', 'inbox.ru', 'bk.ru', 'list.ru', 'internet.ru',
    'yandex.ru', 'yandex.com', 'yandex.ua', 'yandex.by',
    'yandex.kz', 'ya.ru', 'rambler.ru',
    # Uzbek providers
    'umail.uz', 'mail.uz',
    # European
    'gmx.com', 'gmx.de', 'gmx.net', 'gmx.at', 'gmx.ch',
    'web.de', 't-online.de', 'freenet.de',
    'orange.fr', 'sfr.fr', 'free.fr', 'laposte.net',
    'libero.it', 'virgilio.it', 'tim.it',
    # Other popular
    'icloud.com', 'me.com', 'mac.com',
    'protonmail.com', 'proton.me',
    'tutanota.com', 'tutanota.de',
    'zoho.com', 'zohomail.com',
    'fastmail.com', 'fastmail.fm',
    'pm.me',
    # Corporate/edu (umumiy pattern — quyida alohida tekshiriladi)
}

# ============================================================
# BLOKLANGAN DOMENLAR (disposable / temporary email services)
# ============================================================
DISPOSABLE_DOMAINS = {
    # Eng mashhur disposable servislar
    'mailinator.com', 'guerrillamail.com', 'guerrillamail.net',
    'guerrillamail.org', 'guerrillamail.biz', 'guerrillamail.de',
    'sharklasers.com', 'guerrillamailblock.com', 'grr.la',
    'guerrillamail.info', 'spam4.me', 'trashmail.com',
    'trashmail.me', 'trashmail.net', 'trashmail.at',
    'trashmail.io', 'trashmail.xyz', 'dispostable.com',
    'yopmail.com', 'yopmail.fr', 'cool.fr.nf', 'jetable.fr.nf',
    'nospam.ze.tc', 'nomail.xl.cx', 'mega.zik.dj',
    'speed.1s.fr', 'courriel.fr.nf', 'moncourrier.fr.nf',
    'monemail.fr.nf', 'monmail.fr.nf',
    'tempmail.com', 'temp-mail.org', 'temp-mail.io',
    'tempinbox.com', 'tempinbox.co.uk', 'throwam.com',
    'throwam.net', 'mailnull.com', 'spamgourmet.com',
    'spamgourmet.net', 'spamgourmet.org', 'spamherelots.com',
    'spamhereplease.com', 'maildrop.cc', 'mailnesia.com',
    'mailnull.com', 'trashmail.de', 'trashmail.fr',
    'discard.email', 'discardmail.com', 'discardmail.de',
    'fakeinbox.com', 'fakemailgenerator.com', 'filzmail.com',
    'getairmail.com', 'gettempmail.com', 'mt2009.com',
    'mt2014.com', 'nwldx.com', 'okrent.us',
    'sogetthis.com', 'spikio.com', 'suremail.info',
    'tempe-mail.com', 'tempemails.net', 'tmail.com',
    'tmail.io', 'tmail.org', 'tmails.net',
    'trash-mail.at', 'trash-mail.com', 'trash-mail.de',
    'trash-mail.ga', 'trash-mail.io', 'trash-mail.me',
    'trash2009.com', 'trashdevil.com', 'trashdevil.de',
    'trashemail.de', 'trashimail.de', 'trashmail.gq',
    'trashmail.io', 'trashmail.me', 'trashmail.network',
    'trashmail.org', 'trashmail.se', 'trashmailer.com',
    'trashmails.com', 'trashspam.com', 'trbvm.com',
    'trickmail.net', 'tryalert.com', 'turual.com',
    'twinmail.de', 'tyldd.com', 'uggsrock.com',
    'umail.net', 'undo.it', 'upliftnow.com',
    'uplipht.com', 'uroid.com', 'username.e4ward.com',
    'venompen.com', 'veryrealemail.com', 'vidchart.com',
    'viditag.com', 'viewcastmedia.com', 'viewcastmedia.net',
    'viewcastmedia.org', 'vikingsonly.com', 'vipe.tech',
    'vipxxx.ga', 'visal007.tk', 'visal168.ga',
    '10minutemail.com', '10minutemail.net', '10minutemail.org',
    '10minutemail.co.za', '10minutemail.de', '10minutemail.eu',
    '10minutemail.info', '10minutemail.ru', '10minutemail.us',
    '20minutemail.com', '33mail.com',
    'mailnow.top', 'spamfree24.org', 'spam.la',
    'spaml.de', 'spaml.com', 'spamoff.de',
    'e4ward.com', 'mailbucket.org', 'mailfs.com',
    'mailguard.me', 'mailimate.com', 'mailme.gq',
    'mailme.ir', 'mailme24.com', 'mailmetrash.com',
    'mailmoat.com', 'mailnow.top', 'mailnull.com',
    'mailpick.biz', 'mailproxsy.com', 'mailrock.biz',
    'mailscrap.com', 'mailseal.de', 'mailshell.com',
    'mailsiphon.com', 'mailslapping.com', 'mailslite.com',
    'mailsmalle.com', 'mailsponge.com', 'mailsucker.net',
    'mailt.com', 'mailtemp.info', 'mailtothis.com',
    'mailtrash.net', 'mailtv.net', 'mailtv.tv',
    'mailzilla.com', 'mailzilla.org',
    'throwaway.email', 'throwam.com', 'spamgourmet.net',
    'spamhole.com', 'spamify.com', 'spaminmotion.com',
    'spamkill.info', 'spaml.de', 'spaml.com',
    'fakemails.net', 'jetable.net', 'nowmymail.net',
    'safetypost.de', 'shortmail.net', 'temporaryemail.net',
    'temporaryemail.us', 'temporaryforwarding.com',
    'temporaryinbox.com', 'temporarymail.org',
    'thankyou2010.com', 'thecloudindex.com', 'thisisnotmyrealemail.com',
    'thismail.net', 'thismail.ru',
    'bigprofessor.so', 'crazymailing.com', 'emaildienst.de',
    'emailgo.de', 'emailias.com', 'emailinfive.com',
    'emailisvalid.com', 'emaill.de', 'emailllc.com',
    'emailo.pro', 'emailproxsy.com', 'emailresort.com',
    'emailsensei.com', 'emailspam.info', 'emailsy.info',
    'emailtmp.com', 'emailto.de', 'emailxfer.com',
    'emailz.cf', 'emailz.ga', 'emailz.gq', 'emailz.ml',
    'emeil.in', 'emeil.ir', 'emeraldwebmail.com',
}

# ============================================================
# SHUBHALI PATTERN LER (regex)
# ============================================================
SUSPICIOUS_PATTERNS = [
    r'^\d{8,}@',           # 8+ raqamdan iborat username
    r'^[a-z]{1,2}\d{6,}@', # 1-2 harf + 6+ raqam (bot pattern)
    r'(spam|trash|temp|fake|junk|disposable|throwaway)',  # kalit so'zlar
    r'^test\d*@',          # test email
    r'^noreply@',          # noreply
]


def is_disposable_email(email: str) -> bool:
    """Email bir martalik (disposable) ekanligini tekshiradi"""
    domain = email.split('@')[-1].lower()
    return domain in DISPOSABLE_DOMAINS


def is_allowed_domain(email: str) -> bool:
    """
    Email domenini tekshiradi.
    Whitelist da bo'lsa — True.
    Aks holda MX record tekshiriladi (korporativ/edu emaillar uchun).
    """
    domain = email.split('@')[-1].lower()

    # Whitelist da bormi?
    if domain in ALLOWED_DOMAINS:
        return True

    # MX record tekshiruvi (korporativ emaillar uchun)
    try:
        mx_records = dns.resolver.resolve(domain, 'MX', lifetime=3.0)
        if mx_records:
            return True
    except Exception:
        pass

    return False


def has_suspicious_pattern(email: str) -> bool:
    """Shubhali pattern borligini tekshiradi"""
    email_lower = email.lower()
    for pattern in SUSPICIOUS_PATTERNS:
        if re.search(pattern, email_lower):
            return True
    return False


def validate_email_domain(email: str):
    """
    Asosiy email validatsiya funksiyasi.
    Serializer da ishlatiladi.

    Raises:
        ValidationError: Agar email qabul qilinmasa
    """
    email = email.strip().lower()

    # 1. Disposable email tekshiruvi
    if is_disposable_email(email):
        raise ValidationError(
            "Bir martalik (disposable) email manzillar qabul qilinmaydi. "
            "Haqiqiy email manzilingizni kiriting."
        )

    # 2. Shubhali pattern tekshiruvi
    if has_suspicious_pattern(email):
        raise ValidationError(
            "Bu email manzil qabul qilinmaydi. "
            "Haqiqiy email manzilingizni kiriting."
        )

    # 3. Domen tekshiruvi (whitelist + MX)
    if not is_allowed_domain(email):
        raise ValidationError(
            "Bu email domeni qabul qilinmaydi. "
            "Gmail, Outlook, Yahoo, Yandex, Mail.ru yoki korporativ email ishlating."
        )

    return email