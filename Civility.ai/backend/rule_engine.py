def rule_engine(text):
    text = text.lower()

    # 🔴 SPAM (30 keywords)
    spam_keywords = [
        "buy now", "click here", "subscribe", "free offer", "limited offer",
        "act now", "order now", "discount", "cheap deal", "best price",
        "visit link", "check this out", "exclusive deal", "earn money",
        "work from home", "guaranteed income", "instant cash",
        "win now", "lottery", "prize", "winner",
        "http", "https", "www", ".com", ".net",
        "promo code", "coupon", "deal today", "shop now"
    ]

    # 🔴 SELF-HARM (30 keywords)
    self_harm_keywords = [
        "kill yourself", "kys", "end your life", "commit suicide",
        "suicide", "die now", "you should die", "go die",
        "i want to die", "i feel like dying", "i will kill myself",
        "self harm", "cut myself", "cutting", "hurt myself",
        "overdose", "take pills", "jump off", "hang myself",
        "worthless life", "no reason to live", "life is pointless",
        "i hate myself", "i am useless", "i am nothing",
        "nobody cares", "want to disappear", "better off dead",
        "i give up", "end it all"
    ]

    # 🔴 SEXUAL CONTENT (30 keywords)
    sexual_keywords = [
        "sex", "nude", "naked", "porn", "xxx",
        "explicit", "adult content", "18+", "nsfw",
        "erotic", "sexual", "intimate", "bedroom",
        "hookup", "one night stand", "hot video",
        "watch this", "onlyfans", "camgirl", "escort",
        "dirty talk", "sexy", "fetish", "bdsm",
        "strip", "undress", "lingerie", "boobs",
        "private parts", "make love", "hardcore"
    ]

    return {
        "spam": int(any(k in text for k in spam_keywords)),
        "self_harm": int(any(k in text for k in self_harm_keywords)),
        "sexual_content": int(any(k in text for k in sexual_keywords))
    }