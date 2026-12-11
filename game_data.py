BOSS_CHUNKS = [
    {"weight": 4, "actions": ["normal_attack",]},
    {"weight": 2, "actions": ["charge_big", "big", "big"]},
    {"weight": 2, "actions": ["charge_attack", "big"]},
    {"weight": 3, "actions": ["crash"]},
    {"weight": 3, "actions": ["W_slash"]},
    {"weight": 3, "actions": ["daring_smile","normal_attack","crash","W_slash"]}
]

BOSS_2_CHUNKS = [
    {"weight": 2, "actions": ["Heat","flame","flame","flame_slash","convergence","big_flame","overheat",]},
    {"weight": 4, "actions": ["normal_attack",]},
    {"weight": 3, "actions": ["V_slash",]},
    {"weight": 2, "actions": ["charge_W","W_big","chase_big"]},
]

SLIME_CHUNKS = [
    {"weight": 5, "actions": ["normal_attack"]},
    {"weight": 3, "actions": ["body_slam"]},
    {"weight": 3, "actions": ["acidic"]},
    {"weight": 4, "actions": ["slime_charge", "slime_split"]},
]
WIZARD_CHUNKS = [
    {"weight": 5, "actions": ["flame"]},
    {"weight": 3, "actions": ["masic_charge","curse"]},
]

SKILLS = {
    "extra_attack": {"label": "攻撃", "type": "attack", "power": 0.7, "mp": 0},
    "normal_attack": {"label": "攻撃", "type": "attack", "power": 1.0, "mp": 0},
    "body_slam": {"label": "体当たり", "type": "attack", "power": 2.0, "mp": 5},
    "consecutive_attacks": {"label": "連撃", "type": "attack", "power": 1.0, "mp": 8, "hits": 3}, 
    "charge_attack": {"label": "流れるような攻撃",  "type": "attack", "power": 0.8, "mp": 0, "sign": "魔王の力が高まった。大技が来る"},
    "big": {"label": "大斬撃", "type": "big_attack", "power": 3.0, "mp": 0,"end_charge": True},
    "W_big": {"label": "2連大斬撃", "type": "big_attack", "power": 3.5, "mp": 0, "charge_hp": 40, "sign": "追撃が来る！しかし隙だらけだ！！"},
    "chase_big": {"label": "二連大斬撃・追撃","type": "big_attack","power": 3.5,"mp": 0,"end_charge": True,"no_skip": True,},
    "charge_big": {"label": "溜め", "type": "charge", "power": 0.0, "mp": 0, "charge_hp":50,"sign": "魔王は力を溜めている。隙だらけだ！！"},
    "charge_W": {"label": "溜め", "type": "sign", "power": 0.0, "mp": 0, "sign": "大斬撃の構えだ！！"},
    "heal":{"label":"ヒール", "type": "heal", "power": 0.0, "mp":5,"heal_power":25},
    "more_heal": {"label": "モアヒール", "type": "heal", "power": 0.0, "mp": 15, "heal_power": 45},
    "crash":{"label":"叩きつける","type":"attack","power":1.8,},
    "W_slash":{"label":"二連斬","type":"attack","power":0.7,"hits": 2},
    "daring_smile":{"label":"様子を見ている。","type":"sign", "sign": "魔王は不敵に笑っている…"},
    "Heat":{"label":"大気が歪む","type":"sign", "sign": "凄まじい熱気が辺りを包む"},
    "V_slash":{"label":"無双斬り","type":"attack","power":0.5,"hits": 5},
    "flame":{"label": "烈火", "type": "attack", "power": 1.6,},
    "flame_slash":{"label": "火焔斬り", "type": "attack", "power": 2.0,},
    "convergence":{"label":"収束","type": "charge", "power": 0.0, "mp": 0, "charge_hp":50,"sign": "熱気が魔王に収束する。辺りの熱気が引いていく。魔王は隙だらけだ！！"},
    "big_flame": {"label": "業火", "type": "big_attack", "power": 4.2, "mp": 0,"end_charge": True},
    "overheat":{"label":"周囲の温度が急激に下がる","type":"sign", "sign": "魔王は動けそうにない。"},
    "rest":{"label":"魔王が起き上がった","type":"sign", "sign": "魔王が構えた"},
    "acidic":{"label":"酸性の液","type": "attack", "power": 1.2,},
    "slime_charge": {
        "label": "体を大きく膨らませた",
        "type": "charge",
        "power": 0.0,
        "mp": 0,
        "charge_hp": 10,  # Lv1勇者の体当たり(10ダメ)で一発ブレイク！
        "sign": "スライムがプルプル震えている……分裂しそうだ！！"
    },
    "slime_split": {
        "label": "分裂",
        "type": "summon",
        "power": 0.0,
        "mp": 0,
        "end_charge": True
    },
    "masic_charge": {
        "label": "魔力チャージ",
        "type": "charge",
        "power": 0.0,
        "mp": 0,
        "invincible": True, 
        "sign": "魔法の壁に閉じこもり魔力を溜めている……！"
    },
    "curse":{
        "label": "呪い", "type": "big_attack", "power": 5.0, "mp": 0,"end_invincible": True
    }

}

LEVEL_TABLE = {
    2: {"req_exp": 20, "hp": 20, "mp": 20, "attack": 2, "skill": "consecutive_attacks"},
    3: {"req_exp": 40, "hp": 20, "mp": 25, "attack": 1, "skill": "more_heal"},
    4: {"req_exp": 60, "hp": 20, "mp": 25, "attack": 2, "skill": None},
}

WEAPONS = {
    "Dagger":{"name":"ダガー","turn":1,"wp":1,"power":0.6,"attack_count":2,"type":"atk","effect":None},
    "Shield":{"name":"盾","turn":1,"wp":1,"type":"def","cutting":0.7,"effect":None},
    "Claymore":{"name":"クレイモア","turn":2,"wp":3,"power":2.0,"attack_count":1,"type":"atk","effect":"inflict_chargeHp"},
    "Halberd":{"name":"ハルバード","turn":1,"wp":5,"power":5.0,"attack_count":1,"type":"atk","effect":None}
}