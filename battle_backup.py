import random
import time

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
    "big_flame": {"label": "業火", "type": "big_attack", "power": 4.0, "mp": 0,"end_charge": True},
    "overheat":{"label":"周囲の温度が急激に下がる","type":"sign", "sign": "魔王は動けそうにない。"},
    "rest":{"label":"魔王が起き上がった","type":"sign", "sign": "魔王が構えた"}
}


class Character:
    def __init__(self,name,attack,hp,mp,charge_hp = 0):
        self.name = name
        self.attack = attack
        self.hp = hp
        self.max_hp = hp
        self.mp = mp
        self.max_mp = mp
        self.charge_hp = charge_hp
        self.is_charging = False

    def normal_attack(self,target):
        self.use_skill("normal_attack", target)

    def is_alive(self):
        return self.hp > 0

    def use_skill(self, key, target):
        skill = SKILLS[key]
        skill_type = skill.get("type", "attack")
        hits = skill.get("hits", 1)

        for i in range(hits):
            if skill_type in ["attack", "big_attack"]:
                damage = int(self.attack * skill["power"])
                print(f"{self.name}の{skill['label']}!{target.name}に{damage}ダメージ!!")
                target.hp -= damage

                if target.is_charging:
                    target.charge_hp -= damage

            elif skill_type == "heal":
                heal_point = int(skill.get("heal_power", 0))
                self.hp = min(self.max_hp, self.hp + heal_point)
                print(f"{self.name}の{skill['label']}!{self.name}のHPが{heal_point}回復した!!")

            if "charge_hp" in skill:
                self.charge_hp = skill["charge_hp"]
                self.is_charging = True

            elif skill_type == "sign":
                print(f"{skill['label']}")

            if "sign" in skill:
                print(skill["sign"])

            if skill.get("end_charge"):
                self.is_charging = False


class Hero(Character):
    def __init__(self, name, attack, hp, mp, tp):
        super().__init__(name, attack, hp, mp,)
        self.tp = tp
        self.max_tp = tp
        self.level = 1
        # 初期習得スキルをリストで持つ
        self.skills = ["body_slam", "consecutive_attacks", "heal" , "more_heal"]
        self.time_skills = ["skip","stop","repair"]

    def can_use_skill(self,skill):
        cost = SKILLS[skill]["mp"]
        if self.mp < cost:
            print("MPが足りない")
            return False
        else:
            self.mp -= cost
            return True

    def use_time_skill(self, target, key):
        """TPを消費して時間スキルを使う。
        戻り値: None=使えなかった / "skip"=敵ターンなし / "normal"=敵ターンあり"""
        skill = TIME_SKILLS[key]
        cost = skill["tp"]
        if self.tp < cost:
            print("TPが足りない")
            return None
        self.tp -= cost

        return skill["function"](self, target)


class Enemy(Character):
    def __init__(self, name, attack, hp, mp, chunks,is_two_actions = False):
        super().__init__(name, attack, hp, mp,)
        self.chunks = chunks
        self.queue = []
        self.is_two_actions = is_two_actions

    def choose_chunk(self):
        weights=[c["weight"] for c in self.chunks]
        return random.choices(self.chunks, weights=weights)[0]

    def refill_queue(self):
        if not self.queue:
            self.queue.extend(self.choose_chunk()["actions"])

    def boss_next_action(self):
        self.refill_queue()
        return self.queue.pop(0)

    def peek_next_action(self):
        self.refill_queue()
        return self.queue[0]


def get_command(prompt, valid_choices):
    while True:
        text = input(prompt)
        if text.isdigit() and int(text) in valid_choices:
            return int(text)
        print("有効なコマンドを入力してください")


def show_status(user):
    print("現在のステータス")
    print("勇者")
    print(f"HP:{user.hp}")
    print(f"MP:{user.mp}")
    print(f"TP:{user.tp}")


def select_and_use_skill(hero, enemy):
    menu = []
    valid_choices = [0]
    for i, key in enumerate(hero.skills, start=1):
        skill = SKILLS[key]
        menu.append(f"{i}: {skill['label']}(MP{skill['mp']})")
        valid_choices.append(i)
    prompt = "  ".join(menu) + "  0: 戻る > "
    choice = get_command(prompt, valid_choices)

    if choice == 0:
        return False

    selected_key = hero.skills[choice - 1]

    if hero.can_use_skill(selected_key):
        hero.use_skill(selected_key, enemy)
        return True
    else:
        return False


def select_and_use_time_skill(hero, enemy):
    menu = []
    valid_choices = [0]
    for i, key in enumerate(hero.time_skills, start=1):
        skill = TIME_SKILLS[key]
        menu.append(f"{i}: {skill['label']}(TP{skill['tp']})")
        valid_choices.append(i)
    prompt = "  ".join(menu) + "  0: 戻る > "
    choice = get_command(prompt, valid_choices)

    if choice == 0:
        return None

    selected_key = hero.time_skills[choice - 1]

    return hero.use_time_skill(enemy, selected_key)


def execute_stop_action(hero, enemy):
    while True:
        command = get_command("1: 攻撃  2: スキル > ", [1, 2])
        if command == 1:
            hero.use_skill("normal_attack", enemy)
            break
        elif command == 2:
            if select_and_use_skill(hero, enemy):
                break


def my_turn(hero, enemy):
    while True:
        command = get_command("1: 攻撃  2: スキル  3: タイムスキル  0: 逃げる > ", [0, 1, 2, 3])
        if command == 1:
            hero.use_skill("normal_attack", enemy)
            if hero.max_tp > hero.tp:
                hero.tp += 1
                print("tpが補充された")
            break

        elif command == 2:
            if select_and_use_skill(hero, enemy):
                break

        elif command == 0:
            return "escape"

        elif command == 3:
            result = select_and_use_time_skill(hero, enemy)
            if result is None:
                continue          # 戻る or TP不足 → メニューに戻る
            if result == "skip":
                return "skip"     # 敵ターンなし
            break                 # "normal" → 敵ターンあり


# ===== 時間スキルの処理 =====
# 戻り値: "skip" = 敵ターンを飛ばす / "normal" = 敵ターンが来る

def do_stop(hero, enemy):
    for i in range(2):
        if enemy.is_alive():
            print(f"時間が止まっている(残り{2 - i}ターン)")
            execute_stop_action(hero, enemy)
    print("時間が動き出した")
    return "normal"


def do_skip(hero, target):
    skipped_action = target.boss_next_action()
    next_action = target.peek_next_action()
    print("未来に逃げた")

    # 読まれていた：飛ばせずに食らう
    if SKILLS[skipped_action].get("no_skip"):
        print("「読めているぞ！！」")
        print("逃げる先を読まれていた！！")
        target.use_skill(skipped_action, hero)
        return "skip"

    # 飛ばした行動が大技だった
    if SKILLS[skipped_action].get("type") == "big_attack":
        print("周囲がえぐれている。大技を撃たれていたようだ。")
        if SKILLS[next_action].get("no_skip"):
            target.charge_hp = SKILLS[skipped_action].get("charge_hp", 40)
            target.is_charging = True
        else:
            target.is_charging = False

    # 次の行動のヒント
    if SKILLS[next_action].get("no_skip"):
        print(f"{target.name}からものすごい気迫を感じる。だが、隙だらけだ！")
    elif SKILLS[next_action].get("type") == "big_attack":
        print(f"{target.name}からものすごい気迫を感じる。")

    return "skip"


def do_repair(hero, enemy):
    hero.hp = hero.max_hp
    hero.mp = hero.max_mp
    print("勇者の時が巻き戻る。HPとMPが最大まで戻った。")
    return "normal"


# 関数を定義したあとに置くこと（先に書くとNameError）
TIME_SKILLS = {
    "skip":   {"label": "タイムスキップ", "tp": 2, "function": do_skip},
    "stop":   {"label": "タイムストップ", "tp": 3, "function": do_stop},
    "repair": {"label": "リペア",         "tp": 5, "function": do_repair},
}


# 将来の雑魚敵用
def enemy_turn(attacker,target):
    attacker.normal_attack(target)


def boss_enemy_turn(attacker,target,command):
    if attacker.is_charging == True and attacker.charge_hp <= 0:
        print(f"{target.name}の体勢が崩れた！大技を阻止した！")
        attacker.is_charging = False
        attacker.queue = []
        return
    if attacker.is_two_actions and command == "normal_attack":
        attacker.use_skill("extra_attack",target)
    attacker.use_skill(command,target)


def start_battle(hero, enemies):
    turn = 0
    # 生きている敵だけを取り出すリスト内包表記が超便利！
    alive_enemies = [e for e in enemies if e.is_alive()]
    while hero.is_alive() and alive_enemies:
        turn += 1
        print(f"\n--{turn}ターン目--")
        show_status(hero)
        action = my_turn(hero, enemies)

        if action == "escape":
            print("戦闘から離脱した")
            return "escape"

        elif action != "skip" and alive_enemies:
            boss_enemy_turn(enemies, hero, enemies.boss_next_action())

    if not hero.is_alive():
        print("敗北...")
        return "lose"
    elif not alive_enemies:
        print(f"{enemies.name}が倒れた！!")
        return "win"


hero = Hero("勇者",10,100,100,5)
boss = Enemy("魔王",10,200,70,BOSS_CHUNKS)
boss_2 = Enemy("魔王",11,300,70,BOSS_2_CHUNKS,is_two_actions = True)

result = start_battle(hero,boss)

if result == "win":
    print("\n魔王は不敵に笑っている。")
    time.sleep(1.2)  # 1.2秒の静寂
    print("「ククク...感謝するぞ！勇者よ！！」")
    time.sleep(1.5)
    print("「貴様のおかげでこの忌々しい枷から解放される！！」")
    time.sleep(1.5)
    print("\n……バキンッ！！\n")
    time.sleep(1.0)
    print("魔王の鎧が砕けた！！")
    time.sleep(1.2)
    print("「ここからは本気でやり合おう！」\n")
    input("▼")

    final_result = start_battle(hero, boss_2)
    if final_result == "win":
        print("\n「バカな……この俺が……完全に敗れるとは……！」")
        time.sleep(1.5)
        print("魔王は光となって消滅した。")
        print("――こうして、世界に真の平和が戻った！！")