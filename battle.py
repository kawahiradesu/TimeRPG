import random
import time
from game_data import SKILLS
from game_data import BOSS_CHUNKS
from game_data import BOSS_2_CHUNKS
from game_data import LEVEL_TABLE
from game_data import SLIME_CHUNKS
from game_data import WIZARD_CHUNKS
from game_data import WEAPONS

def do_stop(hero, enemies):
    for i in range(2):
        # 生きている敵がまだいるかチェック
        if any(e.is_alive() for e in enemies):
            print(f"時間が止まっている(残り{2 - i}ターン)")
            execute_stop_action(hero, enemies)
    print("時間が動き出した")
    return "normal"

def do_skip(hero, enemies):
    print("未来に逃げた！")
    alive_enemies = [e for e in enemies if e.is_alive()]

    for target in alive_enemies:
        skipped_action = target.boss_next_action()
        next_action = target.peek_next_action()

        if SKILLS[skipped_action].get("no_skip"):
            print(f"{target.name}：「読めているぞ！！」")
            print("逃げる先を読まれていた！！")
            target.use_skill(skipped_action, hero)
        
        elif SKILLS[skipped_action].get("type") == "big_attack":
            print(f"{target.name}の大技をやり過ごしたようだ。")
            if SKILLS[next_action].get("no_skip"):
                target.charge_hp = SKILLS[skipped_action].get("charge_hp", 40)
                target.is_charging = True
            else:
                target.is_charging = False
                target.is_invincible = False
                        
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

TIME_SKILLS = {
    "skip":   {"label": "タイムスキップ", "tp": 2, "function":do_skip,},
    "stop":   {"label": "タイムストップ", "tp": 3, "function":do_stop},
    "repair": {"label": "リペア",        "tp": 5, "function":do_repair},
}

class Character:
    def __init__(self,name,attack,hp,mp,charge_hp = 0,is_invincible = False):
        self.name = name
        self.attack = attack
        self.hp = hp
        self.max_hp = hp
        self.mp = mp
        self.max_mp = mp
        self.charge_hp = charge_hp
        self.is_charging = False
        self.is_invincible = is_invincible

    def normal_attack(self,target):
        self.use_skill("normal_attack", target)

    def summon(self,enemies):
        pass

    def is_alive(self):
        return self.hp > 0

    def use_skill(self, key, target, enemies=None):
        skill = SKILLS[key]
        skill_type = skill.get("type", "attack")
        hits = skill.get("hits", 1)

        for i in range(hits):
            if skill_type in ["attack", "big_attack"]:
                damage = int(self.attack * skill["power"])
                if target.is_invincible:
                    damage = 0
                print(f"{self.name}の{skill['label']}!{target.name}に{damage}ダメージ!!")
                target.hp -= damage

                if target.is_charging:
                    target.charge_hp -= damage

                if not target.is_alive():
                    print(f"{target.name}は倒れた！！")
                    break

            elif skill_type == "heal":
                heal_point = int(skill.get("heal_power", 0))
                self.hp = min(self.max_hp, self.hp + heal_point)
                print(f"{self.name}の{skill['label']}!{self.name}のHPが{heal_point}回復した!!")

            elif skill_type == "summon":
                self.summon(enemies)

            elif skill_type == "invincible":
                self.is_invincible = True

            if "charge_hp" in skill:
                self.charge_hp = skill["charge_hp"]
                self.is_charging = True

            if skill_type == "sign":
                print(f"{skill['label']}")

            if "sign" in skill:
                print(skill["sign"])

            if skill.get("invincible"):
                self.is_invincible = True

            if skill.get("end_charge"):
                self.is_charging = False

            if skill.get("end_invincible"):
                self.is_invincible = False
                print(f"{self.name}の無敵状態が解除された！")

class Hero(Character):
    def __init__(self, name, attack, hp, mp, tp):
        super().__init__(name, attack, hp, mp,)
        self.tp = tp
        self.max_tp = tp
        self.level = 1
        self.exp = 0
        # 初期習得スキルをリストで持つ
        self.skills = ["body_slam","heal",]
        self.time_skills = ["skip","stop","repair"]

    def gain_exp(self, amount):
        self.exp += amount
        print(f"{self.name}は{amount}の経験値を獲得した！(現在のEXP: {self.exp})")

        # 次のレベルのデータが LEVEL_TABLE にあり、かつ経験値が足りている間ループ
        while (self.level + 1) in LEVEL_TABLE:
            next_level = self.level + 1
            data = LEVEL_TABLE[next_level]

            if self.exp >= data["req_exp"]:
                self.exp -= data["req_exp"]  # 必要分を消費（余った分は持ち越し）
                self.level = next_level
                self.max_hp += data["hp"]
                self.max_mp += data["mp"]
                self.attack += data["attack"]
                
                # レベルアップのご褒美にHPとMPを全回復！
                self.hp = self.max_hp
                self.mp = self.max_mp

                print(f"\n★レベルアップ！ {self.name}はレベル {self.level} になった！！")
                print(f"最大HP+{data['hp']}  最大MP+{data['mp']}  攻撃力+{data['attack']} (HP・MP全回復！)")

                # 新しいスキルの習得チェック
                new_skill = data.get("skill")
                if new_skill and new_skill not in self.skills:
                    self.skills.append(new_skill)
                    print(f"新しいスキル【{SKILLS[new_skill]['label']}】を習得した！！")
            else:
                break
    
    def can_use_skill(self,skill):
        cost = SKILLS[skill]["mp"]
        if self.mp < cost:
            print("MPが足りない")
            return False
        else:
            return True
    
    def use_time_skill(self, enemies, skill):
        skill = TIME_SKILLS[skill]
        cost = skill["tp"]
        if self.tp < cost:
            print("TPが足りない")
            return None
        else:
            self.tp -= cost

        return skill["function"](self,enemies)
    
    def cul_mp(self, skill):
        cost = SKILLS[skill]["mp"]
        self.mp -= cost

class Enemy(Character):
    def __init__(self, name, attack, hp, mp, chunks,exp=10,is_two_actions = False,base_name=None):
        super().__init__(name, attack, hp, mp,)
        self.base_name = base_name or name
        self.chunks = chunks
        self.queue = []
        self.is_two_actions = is_two_actions
        self.exp = exp

    def choose_chunk(self):
        weights=[c["weight"] for c in self.chunks]
        return random.choices(self.chunks, weights=weights)[0]

    def summon(self,enemies):
        alive_enemies = [e for e in enemies if e.is_alive()]
        if alive_enemies is not None and len(alive_enemies) < 3: 
            new_slime = Enemy(
                        name=f"{self.base_name}{chr(65 + len(enemies))}",  # スライムB, スライムC...と自動で名前がつく！
                        attack=self.attack,
                        hp=self.max_hp,
                        mp=self.max_mp,
                        chunks=self.chunks,
                        exp=self.exp,
                        base_name= self.base_name
                        )
            enemies.append(new_slime)
            print(f"{self.name}が分裂した！{new_slime.name}が現れた！！")
        else:
            print(f"{self.name}は分裂しようとしたが、これ以上増えられなかった！")
        

    def refill_queue(self):
        if not self.queue:
            self.queue.extend(self.choose_chunk()["actions"])

    def boss_next_action(self):
        self.refill_queue()
        return self.queue.pop(0)

    def peek_next_action(self):
        self.refill_queue()     
        return self.queue[0]

class WeaponAbility:
    def __init__(self):
        self.max_wp = 5
        self.wp = self.max_wp
        self.wepNow = None
        self.restTurn = 0

    def equip(self, weapon_key):
        select_wep = WEAPONS[weapon_key]
        if self.restTurn > 0:
            print(f"{WEAPONS[self.wepNow]["name"]}を装備中！！{select_wep["name"]}は装備できなかった！！")
            return False

        elif self.wp < select_wep["wp"]:
            print(f"WPが足りない!{select_wep["name"]}は装備できない！")
            return False

        else:
            self.wp -= select_wep["wp"]
            self.wepNow = weapon_key
            self.restTurn = select_wep["turn"]
            print(f"{select_wep["name"]}を装備した！！")
            return True

    def on_turn_end(self):
        if self.restTurn > 0:
            self.restTurn -= 1
            if self.restTurn == 0:
                print(f"{WEAPONS[self.wepNow]["name"]}が解除された！！")
                self.wepNow = None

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

def select_and_use_skill(hero, enemies):
    menu = []
    valid_choices = [0]
    for i ,key in enumerate(hero.skills,start=1):
        skill = SKILLS[key]
        menu.append(f"{i}: {skill['label']}(MP{skill['mp']})")
        valid_choices.append(i)
    prompt = "  ".join(menu) + "  0: 戻る > "
    choice = get_command(prompt, valid_choices)

    if choice == 0:
        return False

    selected_key = hero.skills[choice - 1]
    skill_type = SKILLS[selected_key].get("type", "attack")

    # 回復スキルなら敵を選ばず発動
    if skill_type == "heal":
        if hero.can_use_skill(selected_key):
            hero.cul_mp(selected_key)
            hero.use_skill(selected_key, hero)
            return True
        return False

    # 攻撃スキルならターゲットを選ぶ
    target = select_enemies(enemies)
    if target is None:
        return False

    if hero.can_use_skill(selected_key):
        hero.cul_mp(selected_key)
        hero.use_skill(selected_key, target)
        return True
    return False

def select_and_use_time_skill(hero, enemy):
    menu = []
    valid_choices = [0]
    for i ,key in enumerate(hero.time_skills,start=1):
        skill = TIME_SKILLS[key]
        menu.append(f"{i}: {skill['label']}(TP{skill['tp']})")
        valid_choices.append(i)
    prompt = "  ".join(menu) + "  0: 戻る > "
    choice = get_command(prompt, valid_choices)

    if choice == 0:
        return None
 
    selected_key = hero.time_skills[choice - 1]

    return hero.use_time_skill(enemy, selected_key)

def select_enemies(enemies):

    alive_enemies = [e for e in enemies if e.is_alive()]
    
    # 生きている敵が1体だけなら選ばせずに即決定（テンポアップ！）
    if len(alive_enemies) == 1:
        return alive_enemies[0]
    
    menu = []
    valid_choices = [0]
    for i ,enemy in enumerate(alive_enemies,start=1):
        menu.append(f"{i} : {enemy.name}")
        valid_choices.append(i)
    prompt = "  ".join(menu) + "  0: 戻る > "
    choice = get_command(prompt, valid_choices)
    
    if choice == 0:
        return None

    return alive_enemies[choice - 1]

def execute_stop_action(hero, enemies):
    while True:
        command = get_command("1: 攻撃  2: スキル > ", [1, 2])
        if command == 1:
            target = select_enemies(enemies)
            if target is None:
                continue
            hero.use_skill("normal_attack", target)
            break
        elif command == 2:
            if select_and_use_skill(hero, enemies):
                break
                
def my_turn(hero,enemies):    
    while True:
        command = get_command(("1: 攻撃  2: スキル 3: タイムスキル  0: 逃げる > "), [0, 1, 2, 3,])
        if command == 1:
            target = select_enemies(enemies)
            if target is None:  # 「0: 戻る」を押したらコマンド選択に戻る
                continue
            hero.use_skill("normal_attack", target)
            if hero.max_tp > hero.tp:
                hero.tp += 1
                print("tpが補充された")
            break

        elif command == 2:
            if select_and_use_skill(hero,enemies):
                break
        
        elif command == 0:
            return "escape"

        elif command == 3:
            result = select_and_use_time_skill(hero, enemies)
            if result is None:
                continue
            if result == "skip":
                return "skip"
            break

#将来の雑魚敵用
def enemy_turn(attacker,target):
    attacker.normal_attack(target)

def boss_enemy_turn(attacker, target, command, enemies=None):
    if attacker.is_charging == True and attacker.charge_hp <= 0:
        print(f"{attacker.name}の体勢が崩れた！大技を阻止した！")
        attacker.is_charging = False
        attacker.queue = []
        return
    if attacker.is_two_actions and command == "normal_attack":
        attacker.use_skill("extra_attack", target, enemies)
    attacker.use_skill(command, target, enemies)

def start_battle(hero, enemies):
    turn = 0
    print(f"{enemies[0].name}があらわれた！！")
    while hero.is_alive() and any(e.is_alive() for e in enemies):
        turn += 1
        print(f"\n--{turn}ターン目--")
        show_status(hero)
        action = my_turn(hero, enemies)

        if action == "escape":
            print("戦闘から離脱した")
            return "escape"


        alive_enemies = [e for e in enemies if e.is_alive()]
        if action != "skip" and alive_enemies:
            for enemy in alive_enemies:
                if hero.is_alive():
                    boss_enemy_turn(enemy, hero, enemy.boss_next_action(), enemies)

    if not hero.is_alive():
        print("敗北...")
        return "lose"
    else:
        print("すべての敵を倒した！！")
        total_exp = sum(e.exp for e in enemies) 
        hero.gain_exp(total_exp)
        return "win"
    
hero = Hero("勇者", attack=5, hp=40, mp=30, tp=5)
boss = Enemy("魔王",10,200,70,BOSS_CHUNKS)
boss_2 = Enemy("魔王",12,300,70,BOSS_2_CHUNKS,is_two_actions = True)
slime = Enemy("スライム",5,30,10,SLIME_CHUNKS)
wizard = Enemy("西の魔法使い",7,40,20,WIZARD_CHUNKS)

start_battle(hero,[slime])
def boss_battle( ):
    result = start_battle(hero,[boss])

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

        final_result = start_battle(hero, [boss_2])
        if final_result == "win":
            print("\n「バカな……この俺が……完全に敗れるとは……！」")
            time.sleep(1.5)
            print("魔王は光となって消滅した。")
            print("――こうして、世界に真の平和が戻った！！")